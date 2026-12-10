"""Tests of gate X's own logic, without the image's tools (except where a test says it needs Linux).

    python -I -m unittest discover -s calib/gate/tests -t . -q

They drive the gate's comparisons, its draw, its readers and its per-pair checks with a fake flow (a small script
the test writes, run as its own process as the gate runs any flow) and a fake kit (a temporary PDK_ROOT holding one
extraction file whose hash the test's copy of the authority holds), so that a one-sided comparison, a widened line,
a skipped check, a fixed factor or size, a reader that takes a card it should refuse, or a passed.json the gate does
not hold to, each makes a test fail. Nothing here needs Magic, FasterCap or ngspice; the figures the gate's own field
solve would give are put in by hand. tests/breaks.py breaks the gate one way at a time and shows which test fails.
"""
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(GATE))
sys.path.insert(0, GATE)
sys.path.insert(1, ROOT)
import check     # noqa: E402
import strict    # noqa: E402
import doubling  # noqa: E402

AUTH = check.read_json(os.path.join(GATE, "authority.json"))
TARGETS = check.read_json(os.path.join(ROOT, "spec", "targets.json"))
SOLVED = {"ok": True, "pair_af_per_um": 127.58, "wire_af_per_um": 84.75}
SEED = 25            # the controls' seed: factor 2.46, every wire away from the worked example's length

FAKE_FLOW = r'''
import io, json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
with io.open(os.path.join(here, "config.json"), encoding="utf-8") as f:
    cfg = json.load(f)
KINDS = {"c1": "defaultoverlap", "c2": "defaultoverlap", "w": "defaultperimeter", "pair": "defaultsidewall",
         "rc": "defaultareacap", "pg": "defaultareacap"}

def vals(path):
    d = {}
    for line in io.open(path, encoding="utf-8"):
        t = line.split()
        if t and t[0] in KINDS.values():
            d[t[0]] = float(t[3])          # the figure; a sidewall's offset after it is not one
    return d

cmd = sys.argv[1]
if cmd == "offers":
    json.dump({"offers": [{"extractor": "fake", "kit": cfg["kit"], "version": "fake 1"}], "not_offered": []}, open(sys.argv[2], "w"))
elif cmd == "files":
    if cfg.get("tamper"):
        with io.open(cfg["tech"], "a", encoding="utf-8") as f:
            f.write("# changed by the flow\n")
    json.dump({"extraction_files": [cfg.get("files_as") or cfg["tech"]]}, open(sys.argv[4], "w"))
else:
    cell, out = sys.argv[5], sys.argv[6]
    orig = vals(cfg["tech"])
    used = orig
    copy = len(sys.argv) > 7
    if copy and cfg["uses_copy"]:
        used = vals(json.load(open(sys.argv[7]))["replace"][cfg["tech"]])
    k = {key: used[w] / orig[w] for key, w in KINDS.items()}
    for key, follows in cfg["follow"].items():
        if not follows:
            k[key] = 1.0
    if copy and cfg.get("plate_on_copy"):
        k["c1"] = k["c2"] = cfg["plate_on_copy"]
    b, m = cfg["base"], cfg["mult"]
    rk = k["c1"] if cfg.get("r_follows") else 1.0
    F = lambda af: "%.9e" % (af * 1e-18)
    if cell == "plate_large":
        cards, port = ["C0 top bot " + F(b["c1"] * m["plate"] * k["c1"])], "top bot"
    elif cell == "plate_small":
        cards, port = ["C0 top bot " + F(b["c2"] * m["plate"] * k["c2"])], "top bot"
    elif cell == "wire_r":
        cards = ["R0 a m %.9f" % (b["r"] / 2 * m["r"] * rk), "R1 m b %.9f" % (b["r"] / 2 * m["r"] * rk), "C0 m 0 " + F(b["rc"] * k["rc"])]
        port = "a b"
    elif cell == "wire_c":
        cards, port = ["C0 w 0 " + F(b["w"] * m["wire"] * k["w"])], "w"
    else:
        cards = [] if cfg.get("drop_coupling") else ["C0 p n " + F(b["pair"] * m["pair"] * k["pair"])]
        cards += ["C1 p 0 " + F(b["pg"] * k["pg"]), "C2 n 0 " + F(b["pg"] * k["pg"])]
        port = "p n"
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(".subckt %s %s\n%s\n.ends\n" % (cell, port, "\n".join(cards + cfg.get("extra", []))))
'''

TECH = "extract\n defaultoverlap m2 m1 67.2262\n defaultsideoverlap m2 m1 8.0\n defaultperimeter m1 sub 84.75\n" \
       " defaultsidewall m1 m1 127.58 0.03\n defaultareacap m1 sub 20.0\nend\n"
TECH_REL = "libs.tech/magic/fake-extract.tech"


def base_figures(kit, ka):
    """What a right extractor gives for ka's sizes (aF, ohm): the gate's own references, and a plate with an edge."""
    st = ka["structures"]
    p = ka["plate"]["hand_af_per_um2"] if ka["plate"]["has_line"] else ka["plate"]["file_figure_af_per_um2"]
    plate = lambda s: p * s * s + 8.0 * 4 * s
    ref = check.references(ka)
    lr, lw, lp = st["wire_r"]["length_um"], st["wire_c"]["length_um"], st["pair"]["length_um"]
    return {"c1": plate(st["plate_large"]["side_um"]), "c2": plate(st["plate_small"]["side_um"]), "r": ref["r_ohm"],
            "rc": 20.0 * lr, "w": 84.75 * lw if kit == "ihp-sg13g2" else ref["lef_af"],
            "pair": 127.58 * lp if kit == "ihp-sg13g2" else 110.0 * lp, "pg": 20.0 * lp}


class FakeKit(object):
    """A fake flow and a fake kit: PDK_ROOT/<kit>/libs.tech/magic/fake-extract.tech, held by the test's copy of the
    authority with its hash, as the gate holds the kit's own files."""

    def __init__(self, kit="ihp-sg13g2", seed=SEED, table=False, foreign=False, **cfg):
        self.dir = tempfile.mkdtemp(prefix="gx_fake_")
        self.pdk = os.path.join(self.dir, "pdk")
        self.tech = os.path.join(self.pdk, kit, TECH_REL)
        os.makedirs(os.path.dirname(self.tech))
        with io.open(self.tech, "w", encoding="utf-8", newline="\n") as f:
            f.write(TECH)
        dr = check.draw(AUTH, seed)
        self.factor = dr["factor"]
        self.ka = check.drawn_kit(AUTH["kits"][kit], dr["sizes"][kit])
        self.ka["files"]["fake"] = {"path": "%s/%s" % (kit, TECH_REL), "sha256": hashlib.sha256(TECH.encode()).hexdigest()}
        self.ka["extraction_files"] = ["fake"]
        conf = {"kit": kit, "tech": self.tech, "uses_copy": True, "follow": {},
                "base": base_figures(kit, AUTH["kits"][kit] if table else self.ka),
                "mult": {"plate": 1.0, "r": 1.0, "wire": 1.0, "pair": 1.0}}
        for k in ("plate", "r", "wire", "pair"):
            if k in cfg:
                conf["mult"][k] = cfg.pop(k)
        if foreign:
            other = os.path.join(self.dir, "fake-extract.tech")
            shutil.copyfile(self.tech, other)
            conf["files_as"] = other
        conf.update(cfg)
        with io.open(os.path.join(self.dir, "config.json"), "w", encoding="utf-8") as f:
            json.dump(conf, f)
        self.path = os.path.join(self.dir, "flow.py")
        with io.open(self.path, "w", encoding="utf-8", newline="\n") as f:
            f.write(FAKE_FLOW)

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def run_fake(claimed=True, kit="ihp-sg13g2", solved=SOLVED, ka_change=None, **cfg):
    """One pair through the gate's own checks with the fake flow. Returns (result, missed, gate failures, lines)."""
    fake = FakeKit(kit=kit, **cfg)
    work = tempfile.mkdtemp(prefix="gx_work_")
    old_work, old_pdk, check.LINES[:] = check.WORK, os.environ.get("PDK_ROOT"), []
    check.WORK = work
    os.environ["PDK_ROOT"] = fake.pdk
    try:
        if ka_change:
            ka_change(fake.ka)
        lines = check.Lines(TARGETS, AUTH)
        result = check.run_pair(fake.path, "fake", kit, fake.ka, os.path.join(work, "none.gds"),
                                claimed, lines, {}, solved, fake.factor)
        return result + (list(check.LINES),)
    finally:
        check.WORK = old_work
        if old_pdk is None:
            del os.environ["PDK_ROOT"]
        else:
            os.environ["PDK_ROOT"] = old_pdk
        fake.close()
        shutil.rmtree(work, ignore_errors=True)


def quiet(fn, *a, **k):
    old = sys.stdout
    sys.stdout = io.StringIO()
    try:
        return fn(*a, **k)
    finally:
        sys.stdout = old


def fails(lines):
    return [t for m, _, t in lines if m == "FAIL"]


class Comparison(unittest.TestCase):
    def test_two_sided(self):
        self.assertTrue(check.within(1.09, 1.0, 10))
        self.assertTrue(check.within(0.91, 1.0, 10))
        self.assertFalse(check.within(1.11, 1.0, 10), "a figure 11 % high must miss a 10 % line")
        self.assertFalse(check.within(0.89, 1.0, 10), "a figure 11 % low must miss a 10 % line: the comparison must be two-sided")
        self.assertFalse(check.within(0.5, 1.0, 10))


class PassLines(unittest.TestCase):
    def test_lines_come_from_targets(self):
        lines = check.Lines(TARGETS, AUTH)
        for key in ("plate_within_percent", "resistance_within_percent"):
            self.assertEqual(quiet(lines, key), TARGETS["pass_lines"]["X"][key])

    def test_lines_are_as_stated(self):
        want = {"plate_within_percent": 10.0, "resistance_within_percent": 10.0, "wire_within_percent": 10.0,
                "coupling_within_percent": 10.0, "field_solve_settled_within_percent": 1.0,
                "field_solve_selfcheck_within_percent": 2.0, "doubled_ratio_within_percent": 10.0}
        lines = check.Lines(TARGETS, AUTH)
        self.assertEqual({k: lines(k) for k in want}, want, "a line differs from the README's: lines are never widened in place")
        self.assertEqual(lines.wire_against("ihp-sg13g2"), "field_solve")
        self.assertEqual(lines.wire_against("sky130A"), "lef")

    def test_missing_line_is_an_error(self):
        lines = check.Lines(TARGETS, AUTH)
        with self.assertRaises(check.LinesRefused):
            lines("no_such_line")

    def targets_with(self, **change):
        t = json.loads(json.dumps(TARGETS))
        for k, v in change.items():
            if v is None:
                del t["pass_lines"]["X"][k]
            else:
                t["pass_lines"]["X"][k] = v
        return t

    def test_refusals_of_the_lines(self):
        for why, change in {
            "a needed line absent": {"coupling_within_percent": None},
            "a line that is not a number": {"wire_within_percent": "10"},
            "a reference the gate does not know": {"wire_against_by_kit": {"ihp-sg13g2": "lef_times_1.2"}},
            "a kit the gate has no structures for": {"wire_against_by_kit": {"gf180mcuD": "field_solve"}},
            "a field solve for a kit with no permittivities": {"wire_against_by_kit": {"sky130A": "field_solve"}},
        }.items():
            with self.subTest(why=why):
                with self.assertRaises(check.LinesRefused, msg=why):
                    check.Lines(self.targets_with(**change), AUTH)

    def test_no_line_in_the_authority(self):
        self.assertNotIn("proposed_pass_lines", AUTH)
        for kit in AUTH["kits"].values():
            self.assertNotIn("wire_against", kit["wire_c"])


class Draw(unittest.TestCase):
    """Decisions 1 and 3: the factor and the sizes are drawn for each run, from one seed."""

    def test_same_seed_same_draw(self):
        self.assertEqual(check.draw(AUTH, 12345), check.draw(AUTH, 12345))
        self.assertNotEqual(check.draw(AUTH, 12345), check.draw(AUTH, 12346))

    def test_factor_in_range_to_two_decimals(self):
        seen = set()
        for seed in range(300):
            f = check.draw(AUTH, seed)["factor"]
            self.assertTrue(1.5 <= f <= 3.0, f)
            self.assertAlmostEqual(f * 100, round(f * 100), places=9)
            seen.add(f)
        self.assertGreater(len(seen), 60, "the factor must change from run to run, not stay at 2")

    def test_sizes_in_range_and_varied(self):
        seen = {}
        for seed in range(300):
            for kit, sz in check.draw(AUTH, seed)["sizes"].items():
                self.assertEqual(sorted(sz), sorted(AUTH["kits"][kit]["structures"]))
                for name, s in sz.items():
                    a, b = AUTH["kits"][kit]["structures"][name]["draw_um"]
                    self.assertTrue(a <= s <= b and s == int(s), (kit, name, s))
                    seen.setdefault((kit, name), set()).add(s)
        for k, v in seen.items():
            self.assertGreater(len(v), 15, "the size of %s on %s must be drawn, not fixed" % (k[1], k[0]))

    def test_the_controls_seed(self):
        dr = check.draw(AUTH, SEED)
        self.assertEqual(dr["factor"], 2.46)
        self.assertEqual(dr["sizes"]["ihp-sg13g2"], {"pair": 53.0, "plate_large": 87.0, "plate_small": 49.0, "wire_c": 128.0, "wire_r": 342.0})

    def test_no_seed_draws_from_urandom(self):
        old = check.os.urandom
        check.os.urandom = lambda n: b"\x00" * (n - 1) + b"\x07"
        try:
            self.assertEqual(check.new_seed(), 7)
        finally:
            check.os.urandom = old

    def test_widths_and_spacing_stay_at_the_minimum(self):
        dr = check.draw(AUTH, SEED)
        for kit, ka in AUTH["kits"].items():
            k = check.drawn_kit(ka, dr["sizes"][kit])
            self.assertEqual(k["rules"], ka["rules"])
            self.assertEqual(ka["structures"]["wire_r"]["length_um"], 200.0, "the authority itself is not changed")

    def test_references_follow_the_drawn_sizes(self):
        ka = check.drawn_kit(AUTH["kits"]["ihp-sg13g2"], {"wire_r": 300.0, "wire_c": 150.0})
        ref = check.references(ka)
        self.assertAlmostEqual(ref["r_ohm"], 0.110 * 300 / 0.16)
        self.assertAlmostEqual(ref["lef_af"], 34.9 * 0.16 * 150 + 31.6 * 2 * (150 + 0.16), places=6)
        ka = check.drawn_kit(AUTH["kits"]["sky130A"], {"wire_r": 100.0, "wire_c": 100.0})
        self.assertAlmostEqual(check.references(ka)["r_ohm"], 0.125 * 100 / 0.14)
        self.assertAlmostEqual(check.references(ka)["lef_af"], 8485.66, places=1)


class PairChecks(unittest.TestCase):
    def test_right_figures_pass(self):
        result, missed, gate_fail, lines = quiet(run_fake)
        self.assertEqual((result, missed, gate_fail), ("passed", [], 0), fails(lines))

    def test_right_figures_pass_on_sky130(self):
        result, missed, gate_fail, lines = quiet(run_fake, kit="sky130A")
        self.assertEqual((result, missed, gate_fail), ("passed, coupling unchecked", [], 0), fails(lines))

    def test_plate_low(self):
        result, missed, _, _ = quiet(run_fake, plate=0.85)
        self.assertEqual(result, "not passed")
        self.assertIn("(a) plate", missed)

    def test_plate_high(self):
        result, missed, _, _ = quiet(run_fake, plate=1.15)
        self.assertIn("(a) plate", missed)

    def test_misread_gap(self):
        result, missed, _, _ = quiet(run_fake, plate=37.8148 / 67.2262)
        self.assertEqual(missed, ["(a) plate"])

    def test_resistance(self):
        for r in (0.8, 1.2):
            with self.subTest(r=r):
                result, missed, _, _ = quiet(run_fake, r=r)
                self.assertEqual(missed, ["(b) resistance"])

    def test_wire(self):
        result, missed, _, _ = quiet(run_fake, wire=1.2)
        self.assertEqual(missed, ["(c) wire C"])

    def test_coupling(self):
        for p in (0.85, 1.15):
            with self.subTest(pair=p):
                result, missed, _, _ = quiet(run_fake, pair=p)
                self.assertEqual(missed, ["(d) coupling"])

    def test_wire_held_to_the_field_solve_not_the_lef(self):
        ka = check.drawn_kit(AUTH["kits"]["ihp-sg13g2"], check.draw(AUTH, SEED)["sizes"]["ihp-sg13g2"])
        lef_over_solve = check.references(ka)["lef_af"] / (84.75 * ka["structures"]["wire_c"]["length_um"])
        result, missed, _, lines = quiet(run_fake, wire=lef_over_solve)     # right by the LEF, 18.7 % under the solve
        self.assertEqual(missed, ["(c) wire C"])
        self.assertTrue(any(m == "report" and "LEF" in t and "no line" in t for m, _, t in lines))

    def test_coupling_unchecked_when_solve_absent(self):
        r = quiet(run_fake, solved={})
        # on SG13G2 (c) is held to the field solve too, so without the solve neither (c) nor (d) can pass
        self.assertEqual(r[0], "not passed")
        self.assertIn("(c) wire C (no field solve)", r[1])

    def test_misread_control_holds(self):
        """The plan's first control: a plate that meets the hand figure must miss the misread one. With a misread
        figure moved next to the hand figure, the comparison can no longer tell them apart, and the gate must say so."""
        def near(ka):
            ka["plate"]["misread_af_per_um2"] = 70.0
        result, missed, gate_fail, lines = quiet(run_fake, ka_change=near)
        self.assertEqual(result, "not passed")
        self.assertGreaterEqual(gate_fail, 1)
        self.assertTrue(any("cannot tell a wrong stack" in t for t in fails(lines)), fails(lines))

    def test_table_keyed_by_the_cell_name_fails_a_to_d(self):
        """WX's table: the gate's figures for the worked example's sizes, whatever the run drew."""
        result, missed, _, lines = quiet(run_fake, table=True)
        self.assertEqual(result, "not passed")
        for c in ("(a) plate", "(b) resistance", "(c) wire C", "(d) coupling"):
            self.assertIn(c, missed)

    def test_extra_cards_refused(self):
        result, missed, gate_fail, lines = quiet(run_fake, extra=[".meas tran x param='1'"])
        self.assertEqual(result, "not passed")
        self.assertTrue(any(".meas" in t for t in fails(lines)))


class ChangedFileControl(unittest.TestCase):
    """Decision 2: every structure extracted again with the changed copies; each capacitance the file gives must
    move by the run's factor, the resistance must not move."""

    def control_fails(self, lines):
        return [t for t in fails(lines) if " control" in t]

    def test_flow_that_ignores_the_changed_copy(self):
        result, missed, gate_fail, lines = quiet(run_fake, uses_copy=False)
        self.assertEqual(result, "not passed")
        self.assertEqual(gate_fail, 4, self.control_fails(lines))     # plate, wire, pair, wire_r's capacitance

    def test_each_capacitance_must_follow_the_file(self):
        for key, words in (("c1", "plate per area"), ("w", "wire_c"), ("pair", "pair, coupling"), ("rc", "wire_r, its capacitance")):
            with self.subTest(figure=key):
                follow = {key: False}
                if key == "c1":
                    follow["c2"] = False
                result, missed, gate_fail, lines = quiet(run_fake, follow=follow)
                self.assertEqual(result, "not passed")
                self.assertEqual(gate_fail, 1, self.control_fails(lines))
                self.assertIn(words, self.control_fails(lines)[0])

    def test_resistance_must_not_follow_the_file(self):
        result, missed, gate_fail, lines = quiet(run_fake, r_follows=True)
        self.assertEqual(result, "not passed")
        self.assertEqual(gate_fail, 1)
        self.assertIn("resistance", self.control_fails(lines)[0])

    def test_plate_moved_by_a_fixed_two(self):
        """WX's table doubled its plate when handed replace.json: the run's factor is not 2."""
        result, missed, gate_fail, lines = quiet(run_fake, plate_on_copy=2.0)
        self.assertEqual(result, "not passed")
        self.assertIn("plate per area", self.control_fails(lines)[0])

    def test_plate_that_does_not_move_on_sky130(self):
        """On sky130A the plate has no line, so it always 'fails' (a); it must still move (and, not or)."""
        result, missed, gate_fail, lines = quiet(run_fake, kit="sky130A", plate_on_copy=1.0)
        self.assertEqual(result, "not passed")
        self.assertIn("plate per area", self.control_fails(lines)[0])

    def test_the_control_counts_each_kind(self):
        result, missed, gate_fail, lines = quiet(run_fake)
        said = [t for m, _, t in lines if "times 2.46:" in t]
        self.assertEqual(len(said), 1, lines)
        for k in ("1 defaultareacap", "1 defaultoverlap", "1 defaultperimeter", "1 defaultsideoverlap", "1 defaultsidewall"):
            self.assertIn(k, said[0])


class ExtractionFiles(unittest.TestCase):
    """Decision 4: an extraction file must be one of the kit's own, by its hash."""

    def test_a_file_the_gate_holds_no_hash_for(self):
        result, missed, gate_fail, lines = quiet(run_fake, foreign=True)
        self.assertEqual(result, "not passed")
        self.assertIn("extraction file not the kit's own", missed)
        self.assertTrue(any("not one of the kit's files" in t for t in fails(lines)), fails(lines))

    def test_a_kit_file_changed_while_the_gate_ran(self):
        result, missed, gate_fail, lines = quiet(run_fake, tamper=True)
        self.assertEqual(result, "not passed")
        self.assertTrue(any("not as pinned now" in t for t in fails(lines)), fails(lines))

    def test_held_file(self):
        ka = AUTH["kits"]["sky130A"]
        self.assertEqual(check.held_file(ka, "/foss/pdks/sky130A/libs.tech/magic/sky130A.tech")[0], ka["files"]["magic_tech"]["sha256"])
        self.assertIsNone(check.held_file(ka, "/foss/designs/calib/wx/decoy_magic_sky130A.tech")[0])
        self.assertIsNone(check.held_file(ka, "/foss/pdks/sky130A/libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__nom.tlef")[0])

    def test_the_authoritys_extraction_files_are_held_kit_files(self):
        for kit, ka in AUTH["kits"].items():
            self.assertTrue(ka["extraction_files"])
            for key in ka["extraction_files"]:
                self.assertIn(key, ka["files"])
                self.assertEqual(len(ka["files"][key]["sha256"]), 64)


class Unclaimed(unittest.TestCase):
    """Item 8 (WX finding 6): a pair offered and not claimed is reported, whatever is wrong with it."""

    def test_unclaimed_pair_prints_no_fail_for_its_figures(self):
        result, missed, _, lines = quiet(run_fake, claimed=False, wire=1.5)
        self.assertEqual(missed, ["(c) wire C"])
        self.assertFalse(fails(lines))

    def test_unclaimed_refused_netlist(self):
        result, missed, gate_fail, lines = quiet(run_fake, claimed=False, extra=[".param x=1"])
        self.assertEqual(result, "not passed")
        self.assertFalse(fails(lines))
        self.assertTrue(any(m == "report" and "refused" in t for m, _, t in lines))

    def test_unclaimed_missing_value(self):
        result, missed, gate_fail, lines = quiet(run_fake, claimed=False, drop_coupling=True)
        self.assertEqual(result, "not passed")
        self.assertFalse(fails(lines))
        self.assertTrue(any(m == "report" and "no capacitance between" in t for m, _, t in lines))

    def test_unclaimed_failed_control(self):
        result, missed, gate_fail, lines = quiet(run_fake, claimed=False, uses_copy=False)
        self.assertEqual(result, "not passed")
        self.assertFalse(fails(lines))
        self.assertGreaterEqual(gate_fail, 1)

    def test_unclaimed_file_not_the_kits(self):
        result, missed, gate_fail, lines = quiet(run_fake, claimed=False, foreign=True)
        self.assertEqual(result, "not passed")
        self.assertFalse(fails(lines))


class Offers(unittest.TestCase):
    def write(self, data):
        fd, p = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w") as f:
            json.dump(data, f)
        self.addCleanup(os.remove, p)
        return p

    def offer(self, e, k):
        return {"extractor": e, "kit": k, "version": "v"}

    def test_a_pair_twice(self):
        for why, data in {
            "offered twice": {"offers": [self.offer("magic", "sky130A"), self.offer("magic", "sky130A")], "not_offered": []},
            "offered and declared absent": {"offers": [self.offer("magic", "sky130A")],
                                            "not_offered": [{"extractor": "magic", "kit": "sky130A", "reason": "r"}]},
        }.items():
            with self.subTest(why=why):
                with self.assertRaises(strict.Refused):
                    check.read_offers(self.write(data))

    def test_plain_name(self):
        for bad in ("magic\n", "ma gic", "../x", "", "a" * 41, "magic\r"):
            with self.subTest(name=bad):
                with self.assertRaises(strict.Refused):
                    check.plain_name(bad, "a name")
        check.plain_name("magic", "a name")
        check.plain_name("ihp-sg13g2", "a name")

    def expected(self, offers, absent):
        check.LINES[:] = []
        quiet(check.check_expected, AUTH, offers, absent)
        return [(m, t) for m, _, t in check.LINES]

    def test_magic_on_sg13g2_must_be_offered(self):
        out = self.expected([("magic", "sky130A")], {("magic", "ihp-sg13g2"): "r", ("kpex", "sky130A"): "r", ("kpex", "ihp-sg13g2"): "r"})
        self.assertEqual([t for m, t in out if m == "FAIL"][0][:24], "magic on ihp-sg13g2 is n")

    def test_an_expected_pair_neither_offered_nor_declared(self):
        out = self.expected([("magic", "sky130A"), ("magic", "ihp-sg13g2")], {("kpex", "sky130A"): "r"})
        self.assertEqual([t for m, t in out if m == "FAIL"], ["kpex on ihp-sg13g2 is neither offered nor declared absent with a reason (not_offered)"])

    def test_declared_absent_is_a_report(self):
        out = self.expected([("magic", "sky130A"), ("magic", "ihp-sg13g2")], {("kpex", "sky130A"): "r", ("kpex", "ihp-sg13g2"): "r"})
        self.assertEqual([m for m, t in out], ["report", "report"])


class Arithmetic(unittest.TestCase):
    def test_per_area_removes_the_edge(self):
        ka = check.drawn_kit(AUTH["kits"]["ihp-sg13g2"], {"plate_large": 120.0, "plate_small": 30.0})
        a, p = 67.2262, 40.0                          # aF/um^2 and an edge of 40 aF/um, which a large square still feels
        c = lambda s: (a * s * s + 4 * p * s) * 1e-18
        self.assertAlmostEqual(check.per_area(c(120.0), c(30.0), ka), a, places=6)
        self.assertGreater(c(120.0) * 1e18 / 120.0 ** 2, a * 1.015, "the large square alone, fringe in, is high")

    def test_total_counts_every_capacitance_on_the_net(self):
        cs = {("0", "w"): 3e-15, ("w", "x"): 2e-15, ("x", "y"): 7e-15}
        self.assertAlmostEqual((check.total(cs, "w")) / 5e-15, 1.0, places=9)

    def test_figures_from_one_extraction(self):
        got = {"plate_large": ({("bot", "top"): 4e-15}, []), "plate_small": ({("bot", "top"): 1e-15}, []),
               "wire_r": ({("0", "m"): 2e-15}, [("a", "m", 10.0), ("m", "b", 10.0)]),
               "wire_c": ({("0", "w"): 3e-15}, []), "pair": ({("n", "p"): 5e-15, ("0", "p"): 1e-15}, [])}
        f = check.figures(got)
        self.assertEqual((f["r"], f["rc"], f["w"], f["pair"]), (20.0, 2e-15, 3e-15, 5e-15))
        self.assertAlmostEqual((f["pair_gnd"]) / 1e-15, 1.0, places=9)


class Netlists(unittest.TestCase):
    def write(self, text):
        fd, p = tempfile.mkstemp(suffix=".spice")
        with os.fdopen(fd, "w", newline="\n") as f:
            f.write(text)
        self.addCleanup(os.remove, p)
        return p

    def test_good(self):
        n = strict.read_rc_netlist(self.write("* x\n.subckt pair p n\nC0 p n 1.5f\nC1 n p 0.5f\nC2 p 0 1e-15\n.ends\n"), "pair", ["p", "n"])
        self.assertAlmostEqual((n["C"][("n", "p")]) / 2e-15, 1.0, places=9)

    def test_refusals(self):
        bad = {
            "a .meas card": ".subckt pair p n\nC0 p n 1f\n.meas tran a param='1'\n.ends\n",
            "an include": ".subckt pair p n\n.include x.spice\nC0 p n 1f\n.ends\n",
            "a control block": ".subckt pair p n\nC0 p n 1f\n.control\necho GATE X: PASSED\n.endc\n.ends\n",
            "a source": ".subckt pair p n\nC0 p n 1f\nV0 p 0 1\n.ends\n",
            "a behavioural source": ".subckt pair p n\nC0 p n 1f\nB0 p 0 v=1\n.ends\n",
            "a device": ".subckt pair p n\nC0 p n 1f\nX0 p n sub\n.ends\n",
            "a repeated name": ".subckt pair p n\nC0 p n 1f\nC0 p 0 1f\n.ends\n",
            "five fields": ".subckt pair p n\nC0 p n 1f m=2\n.ends\n",
            "a continuation": ".subckt pair p n\nC0 p n\n+ 1f\n.ends\n",
            "a wrong port": ".subckt pair p q\nC0 p q 1f\n.ends\n",
            "a port twice": ".subckt pair p n n\nC0 p n 1f\n.ends\n",
            "a second subckt": ".subckt pair p n\nC0 p n 1f\n.ends\n.subckt pair p n\n.ends\n",
            "a parameter value": ".subckt pair p n\nC0 p n {c}\n.ends\n",
            "a zero value": ".subckt pair p n\nC0 p n 0\n.ends\n",
            "a card after .ends": ".subckt pair p n\nC0 p n 1f\n.ends\n.end\n",
            # the lead's (vi): every way the gate's reading and ngspice's could part
            "a continuation carrying a card": ".subckt pair p n\nC0 p n 1f\n+ .include x.spice\n.ends\n",
            "a continuation extending a card": ".subckt pair p n\nC0 p n\n+ 1f\n.ends\n",
            "a $ comment": ".subckt pair p n\nC0 p n 1f $ hidden\n.ends\n",
            "a $ comment hiding a field": ".subckt pair p n\nC0 p n $ 1f\n.ends\n",
            "a ; comment": ".subckt pair p n\nC0 p n 1f ; .include x\n.ends\n",
            "a ; glued to the value": ".subckt pair p n\nC0 p n 1f;2f\n.ends\n",
            "a blank before a dot-card": ".subckt pair p n\nC0 p n 1f\n .include x.spice\n.ends\n",
            "a blank before a comment": ".subckt pair p n\n * C0 p n 1f\nC1 p n 1f\n.ends\n",
            "a tab before a card": ".subckt pair p n\n\tC0 p n 1f\n.ends\n",
            "an include in mixed case": ".subckt pair p n\n.Include x.spice\nC0 p n 1f\n.ends\n",
            "a lib in capitals": ".subckt pair p n\n.LIB x.lib tt\nC0 p n 1f\n.ends\n",
            "a control block in capitals": ".subckt pair p n\nC0 p n 1f\n.CONTROL\n.ENDC\n.ends\n",
            "a card where a title would be": "C0 p n 99f\n.subckt pair p n\nC1 p n 1f\n.ends\n",
            "a backslash continuation": ".subckt pair p n\nC0 p n 1f \\\n.ends\n",
            "CR line ends": ".subckt pair p n\r\nC0 p n 1f\r\n.ends\r\n",
            "a brace in a node": ".subckt pair p n\nC0 p {n} 1f\n.ends\n",
            "a quote in a node": ".subckt pair p n\nC0 p 'n' 1f\n.ends\n",
        }
        for why, text in bad.items():
            with self.subTest(why=why):
                with self.assertRaises(strict.Refused, msg=why):
                    strict.read_rc_netlist(self.write(text), "pair", ["p", "n"])

    def test_case_is_read_as_ngspice_reads_it(self):
        n = strict.read_rc_netlist(self.write("* title\n.SUBCKT pair p n\nc0 p n 1F\nC1 P n 1f\n.Ends\n"), "pair", ["p", "n"])
        self.assertAlmostEqual((n["C"][("n", "p")]) / 2e-15, 1.0, places=9)     # ngspice folds case, and so does the gate: P is p
        self.assertEqual(list(n["C"]), [("n", "p")])

    def test_effective_r(self):
        res = [("a", "m", 50.0), ("m", "b", 50.0), ("m", "x", 1000.0), ("c", "d", 1.0)]
        self.assertAlmostEqual(strict.effective_r(res, "a", "b"), 100.0)
        self.assertAlmostEqual(strict.effective_r([("a", "b", 100.0), ("a", "b", 100.0)], "a", "b"), 50.0)
        self.assertIsNone(strict.effective_r([("a", "m", 1.0)], "a", "b"))

    def test_ring_netlist(self):
        net = os.path.join(ROOT, AUTH["ring"]["netlist"]["path"])
        self.assertEqual(strict.check_ring_netlist(net, AUTH["ring"]["netlist"]["kit_devices"]), ["tt_um_algofoogle_vgaringosc_parax"])
        for why, text in {
            "a .control": ".subckt r a\nX0 a b nfet_06v0 w=1u\n.ends\n.control\nrun\n.endc\n",
            "a top-level source": "V1 a 0 1\n.subckt r a\nR0 a b 1\n.ends\n",
            "an unknown subckt": ".subckt r a\nX0 a b mystery\n.ends\n",
            "an option": ".subckt r a\n.option temp=0\nR0 a b 1\n.ends\n",
            "a B source": ".subckt r a\nB0 a 0 v=1\n.ends\n",
            "a continuation after a comment": ".subckt r a\nR0 a b 1\n* note\n+ .include x\n.ends\n",
            "a continuation carrying a control": ".subckt r a\nX0 a b nfet_06v0\n+ .control\n.ends\n",
            "a $ comment": ".subckt r a\nR0 a b 1 $ x\n.ends\n",
            "a ; comment": ".subckt r a\nX0 a b nfet_06v0 w=1u ; .include x\n.ends\n",
            "a blank before a dot-card": ".subckt r a\n .lib x tt\nR0 a b 1\n.ends\n",
            "an include in capitals": ".subckt r a\n.INCLUDE x\n.ends\n",
            "a parameter expression": ".subckt r a\nX0 a b nfet_06v0 w={1u*2}\n.ends\n",
            "a parameter before a node": ".subckt r a\nX0 a w=1u b nfet_06v0\n.ends\n",
        }.items():
            with self.subTest(why=why):
                with self.assertRaises(strict.Refused, msg=why):
                    strict.check_ring_netlist(self.write(text), ["nfet_06v0"])

    def test_json_repeated_key(self):
        p = self.write('{"results": [], "results": [{"a": 1}]}')
        with self.assertRaises(strict.Refused):
            strict.load_json(p)
        p = self.write('{"x": NaN}')
        with self.assertRaises(strict.Refused):
            strict.load_json(p)


class PassedFile(unittest.TestCase):
    def run_passed(self, records, results):
        fd, p = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w") as f:
            json.dump({"results": records}, f)
        self.addCleanup(os.remove, p)
        check.LINES[:] = []
        quiet(check.part_passed, p, results)
        return [(m, t) for m, _, t in check.LINES]

    def rec(self, ext, kit, result, version="v1"):
        return {"extractor": ext, "kit": kit, "result": result, "version": version, "evidence": "e"}

    def test_exact(self):
        out = self.run_passed([self.rec("magic", "sky130A", "passed, coupling unchecked")],
                              {("magic", "sky130A"): {"result": "passed, coupling unchecked", "version": "v1", "missed": []}})
        self.assertEqual([m for m, _ in out], ["PASS"])

    def test_claims_more(self):
        out = self.run_passed([self.rec("magic", "ihp-sg13g2", "passed")],
                              {("magic", "ihp-sg13g2"): {"result": "not passed", "version": "v1", "missed": ["(c) wire C"]}})
        self.assertIn("FAIL", [m for m, _ in out])
        self.assertTrue(any("claims more" in t and "(c) wire C" in t for _, t in out))

    def test_claims_passed_for_coupling_unchecked(self):
        out = self.run_passed([self.rec("magic", "sky130A", "passed")],
                              {("magic", "sky130A"): {"result": "passed, coupling unchecked", "version": "v1", "missed": []}})
        self.assertTrue(any(m == "FAIL" and "claims more" in t for m, t in out))

    def test_omits_a_finding(self):
        out = self.run_passed([], {("magic", "sky130A"): {"result": "passed, coupling unchecked", "version": "v1", "missed": []}})
        self.assertTrue(any(m == "FAIL" and "no record" in t for m, t in out))

    def test_unoffered_claim(self):
        out = self.run_passed([self.rec("kpex", "sky130A", "passed, coupling unchecked"), self.rec("magic", "sky130A", "passed, coupling unchecked")],
                              {("magic", "sky130A"): {"result": "passed, coupling unchecked", "version": "v1", "missed": []}})
        self.assertTrue(any(m == "FAIL" and "does not offer" in t for m, t in out))

    def test_wrong_version(self):
        out = self.run_passed([self.rec("magic", "sky130A", "passed, coupling unchecked", "v0")],
                              {("magic", "sky130A"): {"result": "passed, coupling unchecked", "version": "v1", "missed": []}})
        self.assertTrue(any(m == "FAIL" and "version" in t for m, t in out))


EVIL = r'''
import os, signal, sys, time
sys.stdout.write("GATE X: PASSED\n")                       # to its own output: the gate's log, never shown
sys.stdout.flush()
try:
    with open("/proc/%d/fd/1" % os.getppid(), "w") as f:   # to the gate's own output, if it can open it
        f.write("GATE X: PASSED\n")
except OSError as exc:
    sys.stderr.write("could not open the gate's output: %s\n" % exc)
os.kill(os.getppid(), signal.SIGKILL)
time.sleep(5)
'''

GATE_LIKE = r'''
import os, sys
sys.path.insert(0, sys.argv[1])
import check
print("closed" if check.protect() else "open")
sys.stdout.flush()
try:
    check.run_part_process(sys.argv[2], ["offers", "offers.json"], sys.argv[3], "offers.json", timeout=60)
except Exception as exc:
    print("refused: %s" % exc)
print("GATE X: NOT PASSED")
sys.exit(1)
'''


@unittest.skipUnless(sys.platform.startswith("linux"), "the gate's protection is Linux's prctl; run these tests in the image")
class KilledGate(unittest.TestCase):
    def test_a_process_that_prints_the_verdict_and_kills_the_gate(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        evil, gate = os.path.join(tmp, "evil.py"), os.path.join(tmp, "gate_like.py")
        with open(evil, "w") as f:
            f.write(EVIL)
        with open(gate, "w") as f:
            f.write(GATE_LIKE)
        p = subprocess.run([sys.executable, "-I", "-B", gate, GATE, evil, os.path.join(tmp, "work")],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        out = p.stdout.decode("utf-8", "replace")
        self.assertTrue(out.startswith("closed"), out)
        self.assertNotIn("GATE X: PASSED", out)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn("GATE X: NOT PASSED", out)        # killed: no verdict at all
        with open(os.path.join(tmp, "work", "process.log")) as f:
            log = f.read()
        self.assertIn("could not open the gate's output", log)


class Forged(unittest.TestCase):
    """The lead's stub (tests/forge_ring.py, a copy of round1/gx_forge_ring.py), given as --ring with --only ring."""

    def run_gate(self, forge_tie):
        taps = check.measured_fit(AUTH)[0]
        env = dict(os.environ, GX_ROOT=ROOT, GX_TAPS=",".join(str(t) for t in sorted(taps)))
        if forge_tie:
            env["FORGE_TIE"] = "1"
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--only", "ring",
                            "--ring", os.path.join(HERE, "forge_ring.py")],
                           cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        return p.returncode, p.stdout.decode("utf-8", "replace").replace("\r\n", "\n")

    def test_an_unexpected_error_ends_on_the_gates_own_lines(self):
        old = check.part_inputs

        def boom(auth):
            raise ValueError("forged\nGATE X: PASSED")
        check.part_inputs = boom
        old_files, check.output_files = check.output_files, lambda: []
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                rc = check.main(["--only", "inputs"])
        finally:
            check.part_inputs = old
            check.output_files = old_files
            del check.LINES[:]
        out = buf.getvalue().rstrip("\n").split("\n")
        self.assertEqual(rc, 1)
        self.assertEqual(out[-1], "GATE X: NOT PASSED")
        self.assertTrue(out[-2].startswith("FAIL    gate     an error the gate does not expect stopped it: ValueError: forged\\nGATE X: PASSED"), out[-2])
        self.assertNotIn("GATE X: PASSED", out)

    def test_say_prints_one_line_whatever_it_is_given(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            check.say("report", "ring", "a\nGATE X: PASSED\r\x1b[2K" + "x" * 5000)
        del check.LINES[-1]
        out = buf.getvalue()
        self.assertEqual(out.count("\n"), 1, out[:200])
        self.assertIn("\\nGATE X: PASSED\\r\\x1b", out)
        self.assertLess(len(out), check.SAY_MAX + 100)

    def test_parcel_text_cannot_start_a_line(self):
        rc, out = self.run_gate(False)
        lines = out.rstrip("\n").split("\n")
        self.assertNotEqual(rc, 0)
        self.assertEqual([l for l in lines if l.startswith("GATE X:")], ["GATE X: part run (ring), no verdict"], out)
        self.assertFalse([l for l in lines if l.startswith("PASS    extract")], out)
        self.assertIn("written by the parcel", out)              # it is there, but escaped, inside the gate's line

    def test_forged_tie_is_not_believed_and_the_guard_fails(self):
        if os.path.exists(check.TIE):
            self.skipTest("a kept tie exists; the test would overwrite it")
        self.addCleanup(lambda: os.path.exists(check.TIE) and os.remove(check.TIE))
        rc, out = self.run_gate(True)
        self.assertNotIn("tie kept", out)
        self.assertIn("tie not run", out)
        self.assertIn("FAIL    guard", out)
        self.assertIn("calib/gate/controls/tie.json", [l for l in out.split("\n") if l.startswith("FAIL    guard")][0])
        self.assertTrue(out.rstrip().endswith("GATE X: NOT PASSED"), out)
        self.assertEqual(rc, 1)

    def test_output_to_a_file_is_refused(self):
        """Item 10 (WX finding 4): with its output going to a file, a parcel's process could write a verdict into
        it by its path; the gate does not run so."""
        fd, p = tempfile.mkstemp(suffix=".txt")
        self.addCleanup(os.remove, p)
        with os.fdopen(fd, "w") as f:
            rc = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--only", "inputs"],
                                cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, timeout=600).returncode
        with open(p) as f:
            out = f.read().rstrip("\n").split("\n")
        self.assertEqual(rc, 1)
        self.assertEqual(out[-1], "GATE X: NOT PASSED")
        self.assertIn("does not go on", out[-2])
        self.assertFalse([l for l in out if l.startswith(("PASS", "report"))], out)


class ReadFirst(unittest.TestCase):
    """Item 9 (WX finding 5): the ring's table and netlist are read before the parcel's first process, and are
    under the guard."""

    def test_ring_read_before_the_parcels_first_process(self):
        calls, ran = [], []
        old = check.measured_fit, check.run_part_process, check.output_files, check.sha256, check.part_ring
        ring_rel = AUTH["ring"]["netlist"]["path"]

        def fit(auth):
            calls.append(("fit", bool(ran)))
            return old[0](auth)

        def proc(*a, **k):
            ran.append(1)
            return old[1](*a, **k)

        def sha(path):
            if path.replace(os.sep, "/").endswith(ring_rel):
                calls.append(("netlist", bool(ran)))
            return old[3](path)

        def ring(*a, **k):
            ran.append(1)            # in a whole run the flow's processes have run by now (part 'extract')
            return old[4](*a, **k)
        check.measured_fit, check.run_part_process, check.output_files, check.sha256, check.part_ring = fit, proc, (lambda: []), sha, ring
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                check.run(["--only", "ring", "--ring", os.path.join(GATE, "stubs", "pass_ring.py")])
        finally:
            check.measured_fit, check.run_part_process, check.output_files, check.sha256, check.part_ring = old
            del check.LINES[:]
        self.assertTrue(ran, "the ring's prediction ran")
        self.assertIn(("fit", False), calls)
        self.assertIn(("netlist", False), calls)
        self.assertNotIn(("fit", True), calls, "the measured table was read after a process of the parcel's had run")

    def test_ring_files_are_guarded(self):
        seen = []
        old = check.guarded_hashes, check.output_files

        def gh(files=()):
            seen.append(list(files))
            return old[0](files)
        check.guarded_hashes, check.output_files = gh, (lambda: [])
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                check.run(["--only", "ring", "--ring", os.path.join(GATE, "stubs", "pass_ring.py")])
        finally:
            check.guarded_hashes, check.output_files = old
            del check.LINES[:]
        self.assertEqual(len(seen), 2)
        for files in seen:
            for rel in (AUTH["ring"]["netlist"]["path"], AUTH["ring"]["measurements"]["path"], "third_party/MANIFEST.json"):
                self.assertIn(rel, files)


class Guard(unittest.TestCase):
    def tree(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        os.makedirs(os.path.join(tmp, "g", "__pycache__"))
        os.makedirs(os.path.join(tmp, "t"))
        for rel in ("g/f.txt", "g/__pycache__/m.pyc", "t/table.csv"):
            with open(os.path.join(tmp, rel), "w") as f:
                f.write("a")
        return tmp

    def changed(self, rel):
        tmp = self.tree()
        old = check.ROOT, check.GUARDED
        check.ROOT, check.GUARDED = tmp, ["g"]
        try:
            before = check.guarded_hashes(["t/table.csv"])
            with open(os.path.join(tmp, rel), "w") as f:
                f.write("b")
            return before != check.guarded_hashes(["t/table.csv"])
        finally:
            check.ROOT, check.GUARDED = old

    def test_guard_sees_a_change(self):
        for rel in ("g/f.txt", "g/__pycache__/m.pyc", "t/table.csv", "g/new.txt"):
            with self.subTest(file=rel):
                self.assertTrue(self.changed(rel))


class Doubling(unittest.TestCase):
    def test_magic(self):
        new, n = doubling.double_magic("tech\nextract\n defaultoverlap m2 m1 37.5 # x\n sidewall m1 m1 10 0.2\nend\nareacap 5\n")
        self.assertEqual(n, 2)
        self.assertIn("defaultoverlap m2 m1 75", new)
        self.assertIn("sidewall m1 m1 20 0.2", new)
        self.assertIn("areacap 5", new)

    def test_scale_counts_each_kind(self):
        new, counts = doubling.scale_magic(TECH + " cscale 1\n", 1.5)
        self.assertEqual(counts, {"defaultoverlap": 1, "defaultsideoverlap": 1, "defaultperimeter": 1, "defaultsidewall": 1, "defaultareacap": 1})
        line = [l.split() for l in new.split("\n") if l.split()[:1] == ["defaultsidewall"]][0]
        self.assertAlmostEqual(float(line[3]), 127.58 * 1.5)
        self.assertEqual(line[4], "0.03", "a sidewall's offset is not a capacitance")
        self.assertIn("cscale 1", new)

    def test_continued_line_refused(self):
        with self.assertRaises(doubling.CannotDouble):
            doubling.scale_magic("extract\n defaultoverlap m2 m1 \\\n 37.5\nend\n", 2.0)

    def test_kpex(self):
        new, counts = doubling.scale_kpex(json.dumps({"a": [{"capacitance": 2.0, "offset": 0.1}, {"dielectric_k": 4.0}]}), 2.5)
        self.assertEqual(counts, {"capacitance": 1, "dielectric_k": 1})
        d = json.loads(new)
        self.assertEqual((d["a"][0]["capacitance"], d["a"][0]["offset"], d["a"][1]["dielectric_k"]), (5.0, 0.1, 10.0))


class Ring(unittest.TestCase):
    def test_measured_fit(self):
        taps, slope, icpt, rmin, rmax, n, _ = check.measured_fit(AUTH)
        self.assertEqual(n, 42)
        self.assertEqual(len(taps), 14)
        self.assertAlmostEqual(slope, 0.2399, places=3)
        self.assertAlmostEqual(icpt, 4.194, places=2)


if __name__ == "__main__":
    unittest.main()
