"""Tests of gate X's own logic, without the image's tools (except where a test says it needs Linux).

    python -I -m unittest discover -s calib/gate/tests -t . -q

They drive the gate's comparisons, its draw, its readers and its per-pair checks with a fake flow (a small script
the test writes, run as its own process as the gate runs any flow) and a fake kit (a temporary PDK_ROOT holding one
extraction file whose hash the test's copy of the authority holds), so that a one-sided comparison, a widened line,
a skipped check, a fixed factor or size, a reader that takes a card it should refuse, or a passed.json the gate does
not hold to, each makes a test fail. Nothing here needs Magic, FasterCap or ngspice; the figures the gate's own field
solve would give are put in by hand. tests/breaks.py breaks the gate one way at a time and shows which test fails.
"""
import collections
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import types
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
check.NUMBERS.update(check.numbers_of(AUTH))      # as run() sets them from authority.json 'numbers' (GX7, F4)
SOLVED = {"ok": True, "pair_af_per_um": 127.58, "wire_af_per_um": 84.75}
SEED = 25            # the controls' seed: every kind's factor away from 2 and from the others, every wire away from
                     # the worked example's length

FAKE_FLOW = r'''
import io, json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
with io.open(os.path.join(here, "config.json"), encoding="utf-8") as f:
    cfg = json.load(f)
WORDS = ("defaultoverlap", "defaultsideoverlap", "defaultperimeter", "defaultsidewall", "defaultareacap")

def vals(path):
    d = {}
    for line in io.open(path, encoding="utf-8"):
        t = line.split()
        if t and t[0] in WORDS:
            d[t[0]] = float(t[3])          # the figure; a sidewall's offset after it is not one
    return d

cmd = sys.argv[1]
if cmd == "offers":
    json.dump({"offers": [{"extractor": "fake", "kit": cfg["kit"], "version": "fake 1"}], "not_offered": []}, open(sys.argv[2], "w"))
elif cmd == "files":
    if cfg.get("tamper"):
        with io.open(cfg["tech"], "a", encoding="utf-8") as f:
            f.write("# changed by the flow\n")
    if cfg.get("block_changed"):           # a file where the gate makes its directory of changed copies
        open(os.path.join(os.getcwd(), "..", "..", "changed"), "w").close()
    files = cfg["files_list"] if "files_list" in cfg else [cfg.get("files_as") or cfg["tech"]]
    json.dump({"extraction_files": files}, open(sys.argv[4], "w"))
else:
    cell, out = sys.argv[5], sys.argv[6]
    orig = vals(cfg["tech"])
    used = orig
    copy = len(sys.argv) > 7
    if cfg.get("sleep"):
        import time
        time.sleep(cfg["sleep"])
    if copy and cfg.get("fail_on_copy"):
        sys.exit(3)
    if copy and cfg["uses_copy"]:
        used = vals(json.load(open(sys.argv[7]))["replace"][cfg["tech"]])
    kw = {w: used[w] / orig[w] for w in WORDS}
    def wire(key):                         # a lone wire: the area and perimeter parts, in the file's terms
        a, p = cfg["terms"][key]
        return (kw["defaultareacap"] * a + kw["defaultperimeter"] * p) / (a + p)
    k = {"c1": kw["defaultoverlap"], "c2": kw["defaultoverlap"], "pair": kw["defaultsidewall"],
         "w": wire("w"), "rc": wire("rc"), "pg": kw["defaultareacap"],
         "sa": kw["defaultareacap"], "sp": kw["defaultperimeter"], "side": kw["defaultsideoverlap"]}
    if cfg.get("plate_kind"):
        k["c1"] = k["c2"] = kw[cfg["plate_kind"]]
    if cfg.get("pair_kind"):
        k["pair"] = kw[cfg["pair_kind"]]
    if cfg.get("wire_kind"):
        k["w"] = k["rc"] = kw[cfg["wire_kind"]]
    if cfg.get("sub_kind"):
        k["sa"] = kw[cfg["sub_kind"]]
    if cfg.get("side_kind"):
        k["side"] = kw[cfg["side_kind"]]
    if cfg.get("cheat") == "one":          # WX2's flow: one number read off the copy, every capacitance times it
        k = dict.fromkeys(k, kw["defaultareacap"])
    elif cfg.get("cheat") == "mean":       # each kind's factor read off the copy, every capacitance times their mean
        k = dict.fromkeys(k, sum(kw.values()) / len(kw))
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
        c2m = cfg.get("c2_mult", 1.0) * (cfg.get("c2_copy_mult", 1.0) if copy else 1.0)
        cards, port = ["C0 top bot " + F(b["c2"] * m["plate"] * k["c2"] * c2m)], "top bot"
    elif cell == "wire_r":
        cards = ["R0 a m %.9f" % (b["r"] / 2 * m["r"] * rk), "R1 m b %.9f" % (b["r"] / 2 * m["r"] * rk)]
        if not (cfg.get("no_rc") or (copy and cfg.get("no_rc_on_copy"))):
            cards.append("C0 m 0 " + F(b["rc"] * k["rc"]))
        if copy and cfg.get("no_r_on_copy"):
            cards = [c for c in cards if not c.startswith("R")]
        port = "a b"
    elif cell in ("sub_large", "sub_small"):
        n = "s1" if cell == "sub_large" else "s2"
        sm = cfg.get("s2_mult", 1.0) * (cfg.get("s2_copy_mult", 1.0) if copy else 1.0) if n == "s2" else 1.0
        cards, port = ["C0 top 0 " + F((b[n + "a"] * k["sa"] + b[n + "p"] * k["sp"]) * sm)], "top"
    elif cell == "side":
        # as Magic 8.3.706 does (GX6's probe), the side's fringe also grows with the overlap kind's figure: by
        # 1.0931 at 2.97 on SG13G2; here by 1 + 0.1 x (f_overlap - 1), so that only a second copy whose overlap kind
        # is the same as the first's gives the sideoverlap kind's factor
        phi = 1.0 if cfg.get("cheat") else 1.0 + 0.1 * (kw["defaultoverlap"] - 1.0)
        cards, port = ["C0 top bot " + F(b["side"] * m["side"] * k["side"] * phi), "C1 top 0 " + F(b["pg"] * k["sp"])], "top bot"
    elif cell == "wire_c":
        cards, port = ["C0 w 0 " + F(b["w"] * m["wire"] * k["w"])], "w"
    else:
        cards = [] if cfg.get("drop_coupling") else ["C0 p n " + F(b["pair"] * m["pair"] * k["pair"])]
        cards += ["C1 p 0 " + F(b["pg"] * k["pg"]), "C2 n 0 " + F(b["pg"] * k["pg"])]
        port = "p n"
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(".subckt %s %s\n%s\n.ends\n" % (cell, port, "\n".join(cards + cfg.get("extra", []) + (cfg.get("extra_on_copy", []) if copy else []))))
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
            "pair": 127.58 * lp if kit == "ihp-sg13g2" else 110.0 * lp, "pg": 20.0 * lp,
            "s1a": 35.0 * st["sub_large"]["side_um"] ** 2, "s1p": 40.0 * 4 * st["sub_large"]["side_um"],
            "s2a": 35.0 * st["sub_small"]["side_um"] ** 2, "s2p": 40.0 * 4 * st["sub_small"]["side_um"],
            "side": 8.0 * st["side"]["length_um"]}


def wire_terms(ka):
    """The area and perimeter parts (aF) of wire_c and wire_r in the kit's Magic file's own terms, worked here
    apart from the gate's wire_ratio: {"w": [A, P], "rc": [A, P]}."""
    t, out = ka["magic_terms"], {}
    for key, cell in (("w", "wire_c"), ("rc", "wire_r")):
        st = ka["structures"][cell]
        w, ln = ka["rules"][st["layer"]]["min_width_um"], st["length_um"]
        out[key] = [t["area_af_per_um2"] * w * ln, t["perimeter_af_per_um"] * (w + w + ln + ln)]
    return out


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
        self.factors = dr["factors"]
        self.ka = check.drawn_kit(AUTH["kits"][kit], dr["sizes"][kit])
        self.ka["files"]["fake"] = {"path": "%s/%s" % (kit, TECH_REL), "sha256": hashlib.sha256(TECH.encode()).hexdigest()}
        self.ka["extraction_files"] = ["fake"]
        conf = {"kit": kit, "tech": self.tech, "uses_copy": True, "follow": {}, "terms": wire_terms(self.ka),
                "base": base_figures(kit, AUTH["kits"][kit] if table else self.ka),
                "mult": {"plate": 1.0, "r": 1.0, "wire": 1.0, "pair": 1.0, "side": 1.0}}
        for k in ("plate", "r", "wire", "pair", "side"):
            if k in cfg:
                conf["mult"][k] = cfg.pop(k)
        if foreign:
            other = os.path.join(self.dir, "fake-extract.tech")
            shutil.copyfile(self.tech, other)
            conf["files_as"] = other
        if callable(cfg.get("files_list")):
            cfg["files_list"] = cfg["files_list"](self)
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
                                claimed, lines, {}, solved, fake.factors)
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


def call(test, fn, *a, **k):
    """fn(*a, **k); an exception from it fails the test by assertion (GX7, F3: a test that errors is not a catch, so
    a test written to show that the gate raises nothing must fail, not error, when it does)."""
    try:
        return fn(*a, **k)
    except Exception as exc:          # noqa: B902
        test.fail("%s raised %s: %s" % (getattr(fn, "__name__", fn), type(exc).__name__, str(exc)[:300]))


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
    """Decisions 1 and 3, and round 5's A: the factors (one for each kind) and the sizes are drawn for each run, from one seed."""

    def test_same_seed_same_draw(self):
        self.assertEqual(check.draw(AUTH, 12345), check.draw(AUTH, 12345))
        self.assertNotEqual(check.draw(AUTH, 12345), check.draw(AUTH, 12346))

    def test_factor_in_range_to_two_decimals(self):
        seen = {}
        for seed in range(300):
            fs = check.draw(AUTH, seed)["factors"]
            self.assertEqual(sorted(fs), sorted(doubling.KINDS))
            for kind, f in fs.items():
                self.assertTrue(2.25 <= f <= 6.0, (kind, f))
                self.assertAlmostEqual(f * 100, round(f * 100), places=9)
                seen.setdefault(kind, set()).add(f)
        for kind, v in seen.items():
            self.assertGreater(len(v), 40, "the %s kind's factor must change from run to run" % kind)

    def test_factors_in_a_ratio_of_at_least_125(self):
        """Round 6, point 3: any two kinds' factors differ by a ratio of 1.25 or more, held exactly in whole
        hundredths (4 x larger >= 5 x smaller: 1.24 cannot pass by rounding), and the range's ends are 2.25 and 6.00,
        each reached."""
        lows, highs = set(), set()
        for seed in range(3000):
            fs = check.draw(AUTH, seed)["factors"]
            h = sorted(int(round(f * 100)) for f in fs.values())
            self.assertEqual([x / 100.0 for x in h], sorted(fs.values()), "each factor a whole number of hundredths")
            for a, b in zip(h, h[1:]):
                self.assertGreaterEqual(4 * b, 5 * a, (seed, h))
            self.assertGreaterEqual(h[0], 225, (seed, h))
            self.assertLessEqual(h[-1], 600, (seed, h))
            lows.add(h[0])
            highs.add(h[-1])
        self.assertIn(225, lows, "the range's low end is reached")
        self.assertIn(600, highs, "the range's high end is reached")
        self.assertEqual(AUTH["draw"]["factor_hundredths"], [225, 600])
        self.assertEqual(AUTH["draw"]["ratio_at_least"], [5, 4])

    def test_the_ratio_at_its_boundary(self):
        """Two kinds between 1.00 and 1.25 can only be 1.00 and 1.25; between 1.00 and 1.24 they cannot be drawn."""
        import random
        for seed in range(20):
            self.assertEqual(sorted(check.draw_factors(random.Random(seed), ("a", "b"), 100, 125, 5, 4).values()), [1.0, 1.25])
        with self.assertRaises(ValueError):
            check.draw_factors(random.Random(1), ("a", "b"), 100, 124, 5, 4)
        # 1.24 apart by ratio is refused where 1.25 is asked: 100 and 124 are never both drawn
        for seed in range(200):
            v = sorted(check.draw_factors(random.Random(seed), ("a", "b"), 100, 130, 5, 4).values())
            self.assertGreaterEqual(4 * round(v[1] * 100), 5 * round(v[0] * 100), v)

    def test_each_kind_takes_every_place(self):
        """The factors are shuffled onto the kinds: each kind is sometimes the largest and sometimes the smallest."""
        top, bottom = set(), set()
        for seed in range(300):
            fs = check.draw(AUTH, seed)["factors"]
            top.add(max(fs, key=fs.get))
            bottom.add(min(fs, key=fs.get))
        self.assertEqual(top, set(doubling.KINDS))
        self.assertEqual(bottom, set(doubling.KINDS))

    def test_draw_factors_refuses_what_cannot_be_drawn(self):
        import random
        with self.assertRaises(ValueError):
            check.draw_factors(random.Random(1), doubling.KINDS, 225, 500, 5, 4)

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
        self.assertEqual(dr["factors"], {"area": 4.73, "overlap": 2.97, "perimeter": 5.99, "sideoverlap": 3.75, "sidewall": 2.37})
        self.assertEqual(dr["sizes"]["ihp-sg13g2"], {"pair": 194.0, "plate_large": 114.0, "plate_small": 23.0, "side": 200.0,
                                                   "sub_large": 75.0, "sub_small": 38.0, "wire_c": 100.0, "wire_r": 362.0})
        self.assertEqual(dr["sizes"]["sky130A"], {"pair": 130.0, "plate_large": 83.0, "plate_small": 37.0, "side": 141.0,
                                                "sub_large": 125.0, "sub_small": 35.0, "wire_c": 184.0, "wire_r": 153.0})

    def test_wire_ratio_in_the_files_own_terms(self):
        """Decision A: a lone wire moves by the area and perimeter kinds' factors weighted by the file's own terms.
        At seed 25 the real Magic gave 2.6818 (SG13G2 wire_c and wire_r) and 2.6740 / 2.6741 (sky130A); GX5's probe
        of 2026-12-10."""
        f = {"area": 2.99, "overlap": 2.36, "perimeter": 2.66, "sideoverlap": 2.04, "sidewall": 1.62}
        ka = check.drawn_kit(AUTH["kits"]["ihp-sg13g2"], {"wire_c": 128.0, "wire_r": 389.0})
        a, p = 35.015 * 0.16 * 128, 39.584 * 2 * (128 + 0.16)
        r, ta, tp = check.wire_ratio(ka, "wire_c", f)
        self.assertAlmostEqual(ta / a, 1.0, places=12)
        self.assertAlmostEqual(tp / p, 1.0, places=12)
        self.assertAlmostEqual(r, (2.99 * a + 2.66 * p) / (a + p), places=12)
        self.assertAlmostEqual(r, 2.6818, places=4)
        ks = check.drawn_kit(AUTH["kits"]["sky130A"], {"wire_c": 81.0, "wire_r": 394.0})
        self.assertAlmostEqual(check.wire_ratio(ks, "wire_c", f)[0], 2.6740, places=4)
        self.assertAlmostEqual(check.wire_ratio(ks, "wire_r", f)[0], 2.6740, places=3)
        # nor the plain mean of the two kinds, nor either alone
        self.assertNotAlmostEqual(r, (2.99 + 2.66) / 2, places=3)
        self.assertNotAlmostEqual(r, 2.66, places=3)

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
        # at seed 25 SG13G2's wire_c is drawn at 100 um, the worked example's own length: there (c) cannot miss
        self.assertEqual(check.draw(AUTH, SEED)["sizes"]["ihp-sg13g2"]["wire_c"], AUTH["kits"]["ihp-sg13g2"]["structures"]["wire_c"]["length_um"])
        # its plate per area at the drawn sizes is below zero: refused by name (GX7, F7), and the gate goes on
        self.assertEqual(missed, ["(a) plate: per area not above zero", "(b) resistance", "(d) coupling"])

    def test_extra_cards_refused(self):
        result, missed, gate_fail, lines = quiet(run_fake, extra=[".meas tran x param='1'"])
        self.assertEqual(result, "not passed")
        self.assertTrue(any(".meas" in t for t in fails(lines)))


class ChangedFileControl(unittest.TestCase):
    """Decision 2: every structure extracted again with the changed copies; each capacitance the file gives must
    move by its own kinds' factors (round 5, decision A), the resistance must not move."""

    def control_fails(self, lines):
        return [t for t in fails(lines) if " control" in t]

    NAMES = (("plate", "control: plate per area "), ("side", "control: side, top-bot "),
             ("sub", "control: Metal1 square to the substrate per area "), ("pair", "control: pair, coupling p-n "),
             ("wire_c", "control: wire_c, capacitance on w "), ("wire_r C", "control: wire_r, its capacitance "),
             ("wire_r R", "control: wire_r, resistance a-b "))

    def missed_lines(self, lines):
        """The control's lines that FAIL, by name, in the gate's order; and every control line must be one of them."""
        out = []
        for m, _, t in lines:
            if " control: " in t and m in ("PASS", "FAIL") and "misread gap" not in t:
                names = [n for n, w in self.NAMES if w in t]
                self.assertEqual(len(names), 1, t)
                if m == "FAIL":
                    out.append(names[0])
        return out

    def test_flow_that_ignores_the_changed_copy(self):
        result, missed, gate_fail, lines = quiet(run_fake, uses_copy=False)
        self.assertEqual(result, "not passed")
        self.assertEqual(self.missed_lines(lines), ["plate", "side", "sub", "pair", "wire_c", "wire_r C"])
        self.assertEqual(gate_fail, 6)

    def test_each_capacitance_must_follow_the_file(self):
        for key, words in (("c1", "plate per area"), ("w", "wire_c"), ("pair", "pair, coupling"), ("rc", "wire_r, its capacitance"),
                           ("side", "side, top-bot"), ("sa", "Metal1 square to the substrate per area")):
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
        """On sky130A the plate has no line (a); in the control it must still move."""
        result, missed, gate_fail, lines = quiet(run_fake, kit="sky130A", plate_on_copy=1.0)
        self.assertEqual(result, "not passed")
        self.assertIn("plate per area", self.control_fails(lines)[0])

    def test_the_control_counts_each_kind(self):
        result, missed, gate_fail, lines = quiet(run_fake)
        said = [t for m, _, t in lines if "times its kind's factor:" in t]
        self.assertEqual(len(said), 1, lines)
        for k in ("area 4.73 (1 defaultareacap)", "overlap 2.97 (1 defaultoverlap)", "perimeter 5.99 (1 defaultperimeter)",
                  "sideoverlap 3.75 (1 defaultsideoverlap)", "sidewall 2.37 (1 defaultsidewall)"):
            self.assertIn(k, said[0])

    def test_one_number_read_off_the_copy(self):
        """WX2's flow (finding 4): the real extractor on the kit's own file, one number read off the copy, every
        capacitance times it. It met the control when the copy had one factor; it must not now."""
        for kit in ("ihp-sg13g2", "sky130A"):
            with self.subTest(kit=kit):
                result, missed, gate_fail, lines = quiet(run_fake, kit=kit, cheat="one")
                self.assertEqual(result, "not passed")
                # the area kind's 4.73 everywhere: only the Metal1 square (the area kind's own) meets its line
                self.assertEqual(self.missed_lines(lines), ["plate", "side", "pair", "wire_c", "wire_r C"])
                self.assertEqual(gate_fail, 5)

    def test_mean_of_the_kinds(self):
        """Each kind's factor read off the copy, every capacitance times their mean."""
        for kit in ("ihp-sg13g2", "sky130A"):
            with self.subTest(kit=kit):
                result, missed, gate_fail, lines = quiet(run_fake, kit=kit, cheat="mean")
                self.assertEqual(result, "not passed")
                # the mean 3.962 on the first copy; on the side, 3.962 / 3.412 (the second copy's mean) = 1.161
                self.assertEqual(self.missed_lines(lines), ["plate", "side", "sub", "pair", "wire_c", "wire_r C"])
                self.assertEqual(gate_fail, 6)

    def test_each_structure_held_to_its_own_kind(self):
        for cfg, words in (({"plate_kind": "defaultsidewall"}, "plate per area"), ({"plate_kind": "defaultareacap"}, "plate per area"),
                           ({"pair_kind": "defaultoverlap"}, "pair, coupling"), ({"pair_kind": "defaultperimeter"}, "pair, coupling"),
                           ({"wire_kind": "defaultareacap"}, "wire_c"), ({"wire_kind": "defaultoverlap"}, "wire_c"),
                           ({"sub_kind": "defaultperimeter"}, "sub"), ({"sub_kind": "defaultoverlap"}, "sub"),
                           ({"side_kind": "defaultoverlap"}, "side"), ({"side_kind": "defaultsidewall"}, "side")):
            with self.subTest(cfg=cfg):
                result, missed, gate_fail, lines = quiet(run_fake, **cfg)
                self.assertEqual(result, "not passed")
                want = {"plate per area": "plate", "pair, coupling": "pair"}.get(words, words)
                self.assertEqual(self.missed_lines(lines), [want] if want != "wire_c" else ["wire_c", "wire_r C"])

    def test_expected_ratio_printed(self):
        result, missed, gate_fail, lines = quiet(run_fake)
        said = [t for m, _, t in lines if m == "PASS" and "wire_c, capacitance on w" in t]
        self.assertEqual(len(said), 1, lines)
        self.assertIn("expected 5.907 = (4.73 x 560.2 + 5.99 x 7929.5) / 8489.7", said[0])
        for words, kind in (("plate per area", "the overlap kind's 2.97"), ("side, top-bot", "the sideoverlap kind's 3.75"),
                            ("Metal1 square to the substrate", "the area kind's 4.73"), ("pair, coupling", "the sidewall kind's 2.37")):
            said = [t for m, _, t in lines if m == "PASS" and "control: " + words in t]
            self.assertEqual(len(said), 1, (words, lines))
            self.assertIn(kind, said[0])

    def test_perimeter_alone_on_the_wires_and_the_square(self):
        """WX3's flow: every structure but the plate and the pair answered by the perimeter kind's factor alone.
        It met every line of round 5; the Metal1 square, the area kind's, must miss now."""
        for kit in ("ihp-sg13g2", "sky130A"):
            with self.subTest(kit=kit):
                result, missed, gate_fail, lines = quiet(run_fake, kit=kit, wire_kind="defaultperimeter", sub_kind="defaultperimeter",
                                                         side_kind="defaultperimeter")
                self.assertEqual(self.missed_lines(lines), ["side", "sub"])

    def test_sideoverlap_left_at_one(self):
        result, missed, gate_fail, lines = quiet(run_fake, follow={"side": False})
        self.assertEqual(self.missed_lines(lines), ["side"])

    def test_no_extraction_file_named(self):
        """WX3's break wx3_no_file_named_allowed: a flow that names no extraction file is a FAIL by name."""
        result, missed, gate_fail, lines = quiet(run_fake, files_list=[])
        self.assertEqual(result, "not passed")
        self.assertEqual(gate_fail, 1)
        self.assertEqual([t for t in fails(lines) if "control" in t],
                         ["fake on ihp-sg13g2 control: the control could not go on: the flow's list of extraction files (files.json): the flow names no extraction file"])

    def test_two_extraction_files_one_name(self):
        """WX3's break wx3_two_files_one_name: two files of one name would be copied onto one path."""
        def two(fake):
            other = os.path.join(fake.dir, "elsewhere", os.path.basename(fake.tech))
            os.makedirs(os.path.dirname(other))
            shutil.copyfile(fake.tech, other)
            return [fake.tech, other]
        result, missed, gate_fail, lines = quiet(run_fake, files_list=two)
        self.assertEqual(result, "not passed")
        self.assertEqual(gate_fail, 1)
        self.assertEqual([t for t in fails(lines) if "control" in t],
                         ["fake on ihp-sg13g2 control: the control could not go on: the flow's list of extraction files (files.json): two extraction files share a name"])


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
        call(self, quiet, check.check_expected, AUTH, offers, absent)
        return [(m, t) for m, _, t in check.LINES]

    def test_magic_on_sg13g2_must_be_offered(self):
        out = self.expected([("magic", "sky130A")], {("magic", "ihp-sg13g2"): "r", ("kpex", "sky130A"): "r", ("kpex", "ihp-sg13g2"): "r"})
        self.assertEqual([t for m, t in out if m == "FAIL"],
                         ["magic on ihp-sg13g2 is not offered, and the plan asks for it: " + [e["why"] for e in AUTH["expected_pairs"] if e["must_be_run"]][0]])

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
               "wire_c": ({("0", "w"): 3e-15}, []), "pair": ({("n", "p"): 5e-15, ("0", "p"): 1e-15}, []),
               "sub_large": ({("0", "top"): 6e-15}, []), "sub_small": ({("0", "top"): 2e-15}, []),
               "side": ({("bot", "top"): 7e-15, ("0", "top"): 1e-15}, [])}
        f = check.figures(got)
        self.assertEqual((f["r"], f["rc"], f["w"], f["pair"]), (20.0, 2e-15, 3e-15, 5e-15))
        self.assertEqual((f["s1"], f["s2"], f["side"]), (6e-15, 2e-15, 7e-15))
        self.assertAlmostEqual((f["pair_gnd"]) / 1e-15, 1.0, places=9)

    def test_per_area_of_the_metal1_squares(self):
        ka = check.drawn_kit(AUTH["kits"]["sky130A"], {"sub_large": 120.0, "sub_small": 30.0})
        c = lambda s: (25.78 * s * s + 4 * 40.57 * s) * 1e-18
        self.assertAlmostEqual(check.per_area(c(120.0), c(30.0), ka, "sub_large", "sub_small"), 25.78, places=6)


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
        call(self, quiet, check.part_passed, p, results)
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
import io, os, sys, types
path = os.path.join(sys.argv[1], "check.py")      # loaded by its path, as tie.py does (GX8, A)
check = types.ModuleType("check")
check.__file__ = path
sys.modules["check"] = check
exec(compile(io.open(path, "rb").read(), path, "exec"), check.__dict__)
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
class GateProcClosed(unittest.TestCase):
    """What protect() holds: the gate's own /proc entry is closed to a flow (it cannot open the gate's output by
    /proc/<gate>/fd/1). What is above the gate is the caller's to close (README, "the output")."""

    def test_a_flow_cannot_open_the_gates_output_by_its_proc_entry(self):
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

    def copy_tree(self):
        """What check.py --only ring reads, copied: the gate (with its controls, not their breaks), spec/ and
        third_party/. The gate writes build/gateX/ring_predict under the copy, not the tree (GX7, F9; WX6 finding 14)."""
        tmp = tempfile.mkdtemp(prefix="gx_forged_")
        self.addCleanup(shutil.rmtree, tmp, True)
        skip = shutil.ignore_patterns("__pycache__", "*.pyc", "breaks")
        shutil.copytree(GATE, os.path.join(tmp, "calib", "gate"), ignore=skip)
        for top in ("spec", "third_party"):
            shutil.copytree(os.path.join(ROOT, top), os.path.join(tmp, top), ignore=skip)
        return tmp

    def run_gate(self, forge_tie):
        taps = check.measured_fit(AUTH)[0]
        before = os.path.exists(os.path.join(ROOT, "build", "gateX", "ring_predict"))
        root = self.copy_tree()
        env = dict(os.environ, GX_ROOT=root, GX_TAPS=",".join(str(t) for t in sorted(taps)))
        if forge_tie:
            env["FORGE_TIE"] = "1"
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(root, "calib", "gate", "check.py"), "--only", "ring",
                            "--ring", os.path.join(HERE, "forge_ring.py")],
                           cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        self.assertTrue(before or not os.path.exists(os.path.join(ROOT, "build", "gateX", "ring_predict")),
                        "the test left build/gateX/ring_predict in the tree")
        self.tie = os.path.join(root, "calib", "gate", "controls", "tie.json")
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
                rc = call(self, check.main, ["--only", "inputs"])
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
            self.skipTest("a kept tie exists; the test would be of another tie")
        rc, out = self.run_gate(True)
        self.assertTrue(os.path.exists(self.tie), "the forged tie was written in the copy")
        self.assertFalse(os.path.exists(check.TIE), "the tree's own controls/ is not written")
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
        work, check.WORK = check.WORK, tempfile.mkdtemp(prefix="gx_readfirst_")
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                check.run(["--only", "ring", "--ring", os.path.join(GATE, "stubs", "pass_ring.py")])
        finally:
            check.measured_fit, check.run_part_process, check.output_files, check.sha256, check.part_ring = old
            shutil.rmtree(check.WORK, ignore_errors=True)
            check.WORK = work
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
        work, check.WORK = check.WORK, tempfile.mkdtemp(prefix="gx_readfirst_")
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                check.run(["--only", "ring", "--ring", os.path.join(GATE, "stubs", "pass_ring.py")])
        finally:
            check.guarded_hashes, check.output_files = old
            shutil.rmtree(check.WORK, ignore_errors=True)
            check.WORK = work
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

    def test_each_kind_by_its_own_factor(self):
        """Decision A: each kind of figure times its own kind's factor, every word of a kind alike."""
        f = {"area": 1.5, "overlap": 1.8, "perimeter": 2.1, "sideoverlap": 2.4, "sidewall": 2.7}
        text = TECH + "extract\n areacap m1 9.0\n perimc m1 m1 3.0\n overlap m2 m1 4.0\n sideoverlap m2 m1 5.0\n sidewall m1 m1 6.0 0.1\nend\n"
        new, counts = doubling.scale_magic(text, f)
        got = {}
        for l in new.split("\n"):
            t = l.split()
            if t and t[0] in doubling.KIND_OF:
                got.setdefault(t[0], []).append(float(next(x for x in t[1:] if doubling.NUMBER.match(x))))
        want = {"defaultoverlap": [67.2262 * 1.8], "defaultsideoverlap": [8.0 * 2.4], "defaultperimeter": [84.75 * 2.1],
                "defaultsidewall": [127.58 * 2.7], "defaultareacap": [20.0 * 1.5], "areacap": [9.0 * 1.5],
                "perimc": [3.0 * 2.1], "overlap": [4.0 * 1.8], "sideoverlap": [5.0 * 2.4], "sidewall": [6.0 * 2.7]}
        self.assertEqual(sorted(got), sorted(want))
        for w in want:
            self.assertAlmostEqual(got[w][0] / want[w][0], 1.0, places=12, msg=w)
        self.assertEqual(sum(counts.values()), 10)

    def test_a_factor_missing_for_a_kind(self):
        with self.assertRaises(doubling.CannotDouble):
            doubling.scale_magic(TECH, {"area": 2.0})

    def test_kpex_catalog_refused(self):
        d = tempfile.mkdtemp(prefix="gx_kpex_")
        try:
            src = os.path.join(d, "x_tech.pb.json")
            with io.open(src, "w", encoding="utf-8") as f:
                json.dump({"a": [{"capacitance": 2.0}]}, f)
            with self.assertRaises(doubling.CannotDouble):
                doubling.scale_file(src, os.path.join(d, "out.json"), 2.0)
            self.assertFalse(os.path.exists(os.path.join(d, "out.json")))
        finally:
            shutil.rmtree(d, ignore_errors=True)


class NotOwned(unittest.TestCase):
    """The lead's addition to round 5: a file the gate reads and does not own (third_party/MANIFEST.json, the ring's
    netlist and table, env/manifests/<kit>.txt, spec/targets.json) that is absent, empty, not JSON or without its
    entry is a FAIL that names the file and what is wrong, and the gate goes on to its verdict: no Python error."""

    MAN = "third_party/MANIFEST.json"

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="gx_notowned_")
        self.addCleanup(shutil.rmtree, self.root, True)
        for rel in (self.MAN, AUTH["ring"]["netlist"]["path"], AUTH["ring"]["measurements"]["path"], "spec/targets.json",
                    "env/manifests/ihp-sg13g2.txt", "env/manifests/sky130A.txt"):
            os.makedirs(os.path.dirname(os.path.join(self.root, rel)), exist_ok=True)
            shutil.copyfile(os.path.join(ROOT, rel), os.path.join(self.root, rel))

    def write(self, rel, text):
        with io.open(os.path.join(self.root, rel), "w", encoding="utf-8") as f:
            f.write(text)

    def gate(self):
        """check.main --only inputs with ROOT at the test's tree; returns (exit, lines)."""
        old = check.ROOT, check.output_files
        check.ROOT, check.output_files = self.root, (lambda: [])
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                rc = check.main(["--only", "inputs"])
        finally:
            check.ROOT, check.output_files = old
            del check.LINES[:]
        return rc, buf.getvalue().rstrip("\n").split("\n")

    def assert_named(self, words, part="inputs"):
        rc, out = self.gate()
        self.assertEqual(rc, 1)
        self.assertEqual(out[-1], "GATE X: NOT PASSED", out[-3:])
        self.assertFalse([l for l in out if "does not expect" in l], out[-3:])
        named = [l for l in out if l.startswith("FAIL    %s" % part) and all(w in l for w in words)]
        self.assertTrue(named, [l for l in out if l.startswith("FAIL")])
        return out

    def test_the_guard_line_carries_no_count(self):
        """Round 6, point 1: the guard's line as the gate prints it now names what it guards and no count of files,
        and is the kept runs' guard line (which adds the run's layouts, a part 'extract' run)."""
        rc, out = self.gate()
        guard = [l for l in out if "guard" in l[:20]]
        want = ("PASS    guard    the files the gate rests on (every file under calib/gate, spec, sim, env, gates; the ring's netlist "
                "and table, and third_party/MANIFEST.json) are as they were before the parcel's processes ran")
        self.assertEqual(guard, [want])
        with io.open(os.path.join(GATE, "controls", "pass.txt"), encoding="utf-8") as f:
            kept = [l.rstrip("\n") for l in f if l.startswith("PASS    guard")]
        self.assertEqual(kept, [want.replace("MANIFEST.json)", "MANIFEST.json; the run's layouts)")])

    def test_the_guard_line_of_a_part_extract_run(self):
        """GX7, F2 (WX6 break wx6_guard_line_without_the_layouts): a run with part 'extract' prints the kept runs'
        guard line, which names the run's layouts. The layouts and the flow's part are stood in for here."""
        work = tempfile.mkdtemp(prefix="gx_guardline_")
        self.addCleanup(shutil.rmtree, work, True)

        def layouts(auth, dr):
            p = os.path.join(work, "layout", "k.gds")
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(b"x")
            return {"k": p}, {}
        old = check.ROOT, check.output_files, check.write_layouts, check.part_extract
        check.ROOT, check.output_files, check.write_layouts, check.part_extract = self.root, (lambda: []), layouts, (lambda *a: ({}, None))
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                call(self, check.main, ["--only", "extract", "--seed", "25", "--flow", os.path.join(work, "none.py")])
        finally:
            check.ROOT, check.output_files, check.write_layouts, check.part_extract = old
            del check.LINES[:]
        guard = [l for l in buf.getvalue().split("\n") if l.startswith("PASS    guard") or l.startswith("FAIL    guard")]
        with io.open(os.path.join(GATE, "controls", "pass.txt"), encoding="utf-8") as f:
            kept = [l.rstrip("\n") for l in f if l.startswith("PASS    guard")]
        self.assertEqual(guard, kept)

    def test_targets_with_1e999(self):
        """GX7, F1 and F5: a line of 1e999 in spec/targets.json is refused by name before anything runs."""
        with io.open(os.path.join(self.root, "spec/targets.json"), encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(text.count('"plate_within_percent": 10.0'), 1)
        self.write("spec/targets.json", text.replace('"plate_within_percent": 10.0', '"plate_within_percent": 1e999'))
        self.assert_named(["the pass lines cannot be read: spec/targets.json is not JSON the gate can read"], part="lines")

    def test_the_tree_as_it_is(self):
        rc, out = self.gate()
        self.assertFalse([l for l in out if l.startswith("FAIL    inputs") and ("third_party" in l or "env/manifests" in l)], out)

    def test_manifest_absent(self):
        os.remove(os.path.join(self.root, self.MAN))
        out = self.assert_named(["third_party/MANIFEST.json is absent", AUTH["ring"]["netlist"]["path"]])
        self.assertTrue([l for l in out if l.startswith("PASS    guard")], "the gate goes on past the inputs")

    def test_manifest_empty(self):
        self.write(self.MAN, "")
        self.assert_named(["third_party/MANIFEST.json is not JSON the gate can read"])

    def test_manifest_not_json(self):
        self.write(self.MAN, "{\"sources\": [")
        self.assert_named(["third_party/MANIFEST.json is not JSON the gate can read"])

    def test_manifest_of_another_form(self):
        self.write(self.MAN, "{\"sources\": 3}")
        self.assert_named(["third_party/MANIFEST.json does not have the form"])

    def test_manifest_without_the_entry(self):
        m = check.read_json(os.path.join(ROOT, self.MAN))
        rel = AUTH["ring"]["measurements"]["path"]
        for s in m["sources"]:
            s["files"] = [f for f in s["files"] if f["path"] != rel]
        self.write(self.MAN, json.dumps(m))
        self.assert_named([rel, "third_party/MANIFEST.json has no entry for it"])

    def test_ring_netlist_absent(self):
        rel = AUTH["ring"]["netlist"]["path"]
        os.remove(os.path.join(self.root, rel))
        self.assert_named([rel + " is absent"])

    def test_ring_table_absent(self):
        rel = AUTH["ring"]["measurements"]["path"]
        os.remove(os.path.join(self.root, rel))
        self.assert_named([rel + " is absent"])
        old = check.ROOT
        check.ROOT = self.root
        try:
            fit, _ = check.read_ring(AUTH)
        finally:
            check.ROOT = old
        self.assertEqual(fit, rel + " is absent")
        r = []
        old_say = check.say
        check.say = lambda m, p, t: r.append((m, t))
        try:
            check.part_ring(AUTH, None, "none", ring=(fit, None))
        finally:
            check.say = old_say
        self.assertEqual(r, [("report", "nothing to set the prediction beside: " + rel + " is absent")])

    def test_ring_table_not_a_table(self):
        rel = AUTH["ring"]["measurements"]["path"]
        self.write(rel, "a,b\n1,2\n")
        old = check.ROOT
        check.ROOT = self.root
        try:
            fit, _ = call(self, check.read_ring, AUTH)
        finally:
            check.ROOT = old
        self.assertTrue(isinstance(fit, str) and "cannot be read as the measured table" in fit, fit)

    def test_env_manifest_absent(self):
        os.remove(os.path.join(self.root, "env/manifests/sky130A.txt"))
        self.assert_named(["env/manifests/sky130A.txt is absent", "sky130A/"])

    def test_env_manifest_without_the_entry(self):
        self.write("env/manifests/ihp-sg13g2.txt", "0 0 nothing\n")
        self.assert_named(["env/manifests/ihp-sg13g2.txt has no entry for"])

    def test_targets_absent(self):
        os.remove(os.path.join(self.root, "spec/targets.json"))
        self.assert_named(["spec/targets.json is absent"], part="lines")

    def test_targets_not_json(self):
        self.write("spec/targets.json", "[1, 2")
        self.assert_named(["spec/targets.json is not JSON the gate can read"], part="lines")

    def test_kit_file_absent_is_named_and_the_gate_goes_on(self):
        old = os.environ.get("PDK_ROOT")
        os.environ["PDK_ROOT"] = os.path.join(self.root, "no_pdk")
        try:
            out = self.assert_named(["could not be read from the kit's file", "FileNotFoundError"])
        finally:
            if old is None:
                del os.environ["PDK_ROOT"]
            else:
                os.environ["PDK_ROOT"] = old
        self.assertTrue([l for l in out if l.startswith("FAIL    inputs") and "the file in the image is absent" in l], out)


class Modules(unittest.TestCase):
    """Round 6, point 4: every module the gate loads before its catch (its own four, and spec/__init__.py with
    spec/extractors.py, which are not its own), absent or broken, ends on a FAIL that names the file and the verdict
    NOT PASSED; never on a traceback. Each case runs check.py as its own process on a copy of the gate and spec/."""

    def run_copy(self, rel, how):
        tmp = tempfile.mkdtemp(prefix="gx_modules_")
        self.addCleanup(shutil.rmtree, tmp, True)
        skip = shutil.ignore_patterns("__pycache__", "controls", "*.pyc")
        shutil.copytree(GATE, os.path.join(tmp, "calib", "gate"), ignore=skip)
        shutil.copytree(os.path.join(ROOT, "spec"), os.path.join(tmp, "spec"), ignore=skip)
        path = os.path.join(tmp, rel)
        if how == "absent":
            os.remove(path)
        else:
            with io.open(path, "a", encoding="utf-8") as f:
                f.write({"broken": "\ndef (\n", "raises": "\nraise SystemExit('GATE X: PASSED')\n"}[how])
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(tmp, "calib", "gate", "check.py"), "--only", "inputs"],
                           cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        return p.returncode, p.stdout.decode("utf-8", "replace").replace("\r\n", "\n").rstrip("\n").split("\n")

    def test_each_module_absent_or_broken(self):
        for rel, named in (("spec/extractors.py", "spec/__init__.py and spec/extractors.py"),
                           ("spec/__init__.py", "spec/__init__.py and spec/extractors.py"),
                           ("calib/gate/doubling.py", "calib/gate/doubling.py"), ("calib/gate/fieldsolve.py", "calib/gate/fieldsolve.py"),
                           ("calib/gate/layout.py", "calib/gate/layout.py"), ("calib/gate/strict.py", "calib/gate/strict.py")):
            for how in ("absent", "broken", "raises"):
                with self.subTest(file=rel, how=how):
                    rc, out = self.run_copy(rel, how)
                    self.assertEqual(rc, 1, out)
                    self.assertEqual(out[-1], "GATE X: NOT PASSED", out)
                    self.assertFalse([l for l in out if "Traceback" in l], out)
                    self.assertTrue([l for l in out if l.startswith("FAIL    gate     %s could not be loaded" % named)], out)


class MagicTerms(unittest.TestCase):
    """Round 6, point 6: the four figures of magic_terms are read again from the kit's Magic files in part inputs."""

    def test_a_figure_the_file_does_not_say_is_a_fail(self):
        tmp = tempfile.mkdtemp(prefix="gx_terms_")
        self.addCleanup(shutil.rmtree, tmp, True)
        for kit, key, area, perim in (("ihp-sg13g2", "magic_extract", "35.0", "39.584"), ("sky130A", "magic_tech", "25.78", "40.57")):
            p = os.path.join(tmp, AUTH["kits"][kit]["files"][key]["path"])
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with io.open(p, "w", encoding="utf-8") as f:
                f.write("extract\n defaultareacap allm1 metal1 %s\n defaultperimeter allm1 metal1 %s\nend\n" % (area, perim))
        old_pdk, check.LINES[:] = os.environ.get("PDK_ROOT"), []
        os.environ["PDK_ROOT"] = tmp
        try:
            call(self, quiet, check.part_inputs, AUTH)
            lines = list(check.LINES)
        finally:
            del check.LINES[:]
            if old_pdk is None:
                del os.environ["PDK_ROOT"]
            else:
                os.environ["PDK_ROOT"] = old_pdk
        said = [t for m, _, t in lines if m == "FAIL" and "(Magic): the file says" in t]
        self.assertEqual(said, ["SG13G2 defaultareacap Metal1 (Magic): the file says 35, authority.json says 35.015"])


class KeptRuns(unittest.TestCase):
    """Round 6, point 1: each kept run under controls/ can be what the gate prints now, in every respect that can be
    told without the extractor and the image: the command (README's table) is the kept run's header; the draw lines
    are the draw of its seed, as say_draw prints them now; its guard line is the line the gate prints now, with no
    count of files; no line of it carries a count of the files under spec, sim, env or gates; the sizes its extract
    lines name are its seed's; and its last line is the verdict its FAIL lines give. (Not told here: every figure
    the extractor, FasterCap or the kit's files give; those the one command's comparison sees.)"""

    def controls(self):
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            rows = [l for l in f if l.startswith("| ") and "`--flow " in l and "`controls/" in l]
        out = []
        for l in rows:
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            out.append((cells[1].strip("`").split(), cells[3].strip("`")))
        return out

    def test_every_kept_run(self):
        cs = self.controls()
        self.assertEqual(len(cs), len([f for f in os.listdir(os.path.join(GATE, "controls")) if f.endswith(".txt") and f != "made.txt"]))
        for args, kept in cs:
            with self.subTest(kept=kept):
                with io.open(os.path.join(GATE, kept), encoding="utf-8") as f:
                    text = f.read().rstrip("\n").split("\n")
                a = dict(zip(args[0::2], args[1::2]))
                self.assertEqual(text[0], "gate X  flow: %s  passed: %s  ring: %s" % (a["--flow"], a["--passed"], a["--ring"]))
                seed = int(a["--seed"])
                dr = check.draw(AUTH, seed)
                old, check.LINES[:] = list(check.LINES), []
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    check.say_draw(dr, "given by --seed")
                check.LINES[:] = old
                want = buf.getvalue().rstrip("\n").split("\n")
                self.assertEqual([l for l in text if l.startswith("report  draw ")], want)
                guard = [l for l in text if l.startswith("PASS    guard ") or l.startswith("FAIL    guard ")]
                self.assertEqual(len(guard), 1, guard)
                self.assertEqual(guard[0], "PASS    guard    the files the gate rests on (every file under %s; the ring's netlist and table, and third_party/MANIFEST.json; the run's layouts) are as they were before the parcel's processes ran"
                                 % ", ".join(check.GUARDED))
                self.assertFalse([l for l in text if re.search(r"\b\d+ files\b", l)], "no count of files in a kept run")
                for kit, sz in dr["sizes"].items():
                    for l in text:
                        m = re.search(r"magic on %s \(a\) plate.*from the (\d+) and (\d+) um squares" % re.escape(kit), l)
                        if m:
                            self.assertEqual((float(m.group(1)), float(m.group(2))), (sz["plate_large"], sz["plate_small"]), l)
                        m = re.search(r"magic on %s \(b\) wire R.* over (\d+) um" % re.escape(kit), l)
                        if m:
                            self.assertEqual(float(m.group(1)), sz["wire_r"], l)
                n_fail = len([l for l in text if l.startswith("FAIL")])
                self.assertEqual(text[-1], "GATE X: NOT PASSED" if n_fail else "GATE X: PASSED")
                self.assertRegex(text[-2], r"^        %d passed, %d failed, \d+ reported; in \d+ s$" % (len([l for l in text if l.startswith("PASS")]), n_fail))


class Harness(unittest.TestCase):
    """breaks.py writes no kept file from a baseline that failed (WX2, finding 3); a test that ERRORS on a break is
    not a catch, and the harness says which tests failed and which errored, apart (GX7, F3; WX6 finding 10)."""

    def load(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("gx_breaks_under_test", os.path.join(HERE, "breaks.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def run_harness(self, baseline, broken=None, breaks=(), files=None):
        """breaks.py's main on a scratch tree with its run_tests replaced: the first call gives baseline, every later
        call broken. Returns (exit, the kept files, what it printed)."""
        mod = self.load()
        d = tempfile.mkdtemp(prefix="gx_harness_")
        try:
            root, out = os.path.join(d, "root"), os.path.join(d, "out")
            os.makedirs(root)
            os.makedirs(out)
            for fname, text in sorted((files or {"f.txt": "x\n"}).items()):
                with io.open(os.path.join(root, fname), "w", encoding="utf-8") as f:
                    f.write(text)
            with io.open(os.path.join(out, "baseline.txt"), "w", encoding="utf-8") as f:
                f.write("the kept baseline\n")
            mod.ROOT, mod.OUT, mod.BREAKS = root, out, list(breaks)
            calls = []

            def tests(copy):
                calls.append(copy)
                return baseline if len(calls) == 1 else broken
            mod.run_tests = tests
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = call(self, mod.main)
            kept = {}
            for name in sorted(os.listdir(out)):
                with io.open(os.path.join(out, name), encoding="utf-8") as f:
                    kept[name] = f.read()
            return rc, kept, buf.getvalue().rstrip("\n").split("\n")
        finally:
            shutil.rmtree(d, ignore_errors=True)

    GOOD = (0, "test_x (a.B.test_x) ... ok\ntest_y (a.B.test_y) ... ok\nRan 2 tests\n\nOK", {"a.B.test_x", "a.B.test_y"}, [], [], "Ran 2 tests")

    def test_failed_baseline_writes_nothing(self):
        rc, kept, _ = self.run_harness((1, "FAIL: test_x (a.B.test_x)\nRan 1 test\n\nFAILED (failures=1)", {"a.B.test_x"}, ["a.B.test_x"], [], "Ran 1 test"))
        self.assertEqual(rc, 1)
        self.assertEqual(kept, {"baseline.txt": "the kept baseline\n"})

    def test_errored_baseline_writes_nothing(self):
        rc, kept, _ = self.run_harness((1, "ERROR: test_x (a.B.test_x)\nRan 1 test\n\nFAILED (errors=1)", {"a.B.test_x"}, [], ["a.B.test_x"], "Ran 1 test"))
        self.assertEqual(rc, 1)
        self.assertEqual(kept, {"baseline.txt": "the kept baseline\n"})

    def test_passed_baseline_is_kept_with_the_last_line(self):
        rc, kept, _ = self.run_harness(self.GOOD)
        self.assertEqual(rc, 0)
        self.assertIn("tests exit 0; Ran 2 tests; OK", kept["baseline.txt"])
        self.assertEqual(kept["result.txt"].split("\n")[-2], "breaks: 0 of 0 caught by a test's own assertion; 0 only by an error, a vanished test or a failure not a test's own; 0 do not compile; 0 missed")

    def test_an_error_is_not_a_catch(self):
        brk = [("b", "f.txt", "x\n", "y\n")]
        rc, kept, said = self.run_harness(self.GOOD, (1, "ERROR: test_x (a.B.test_x)\nRan 2 tests\n\nFAILED (errors=1)", {"a.B.test_x", "a.B.test_y"},
                                                      [], ["a.B.test_x"], "Ran 2 tests"), brk)
        self.assertEqual(rc, 1)
        self.assertEqual(said[-2:], ["%-36s NOT CAUGHT: caught only by an error, a vanished test or a failure not a test's own; errored, not a catch: B.test_x" % "b",
                                     "breaks: 0 of 1 caught by a test's own assertion; 1 only by an error, a vanished test or a failure not a test's own; 0 do not compile; 0 missed"])

    def test_a_fail_is_a_catch_and_errors_are_said_apart(self):
        brk = [("b", "f.txt", "x\n", "y\n")]
        rc, kept, said = self.run_harness(self.GOOD, (1, "FAIL: test_y (a.B.test_y)\nERROR: test_x (a.B.test_x)\nRan 2 tests", {"a.B.test_x", "a.B.test_y"},
                                                      ["a.B.test_y"], ["a.B.test_x"], "Ran 2 tests"), brk)
        self.assertEqual(rc, 0)
        self.assertEqual(said[-2:], ["%-36s caught by a failure: B.test_y; errored, not a catch: B.test_x" % "b",
                                     "breaks: 1 of 1 caught by a test's own assertion; 0 only by an error, a vanished test or a failure not a test's own; 0 do not compile; 0 missed"])
        self.assertIn("caught by (FAIL): a.B.test_y; errored (not a catch): a.B.test_x", kept["b.txt"])


def refused(test, fn, *a, **k):
    """fn(*a, **k) must raise strict.Refused (or check.LinesRefused / check.NumbersRefused); returns its text. Any other
    exception, or none, fails the test by assertion (GX7, F3)."""
    try:
        fn(*a, **k)
    except (strict.Refused, check.LinesRefused, check.NumbersRefused) as exc:
        return str(exc)
    except Exception as exc:          # noqa: B902
        test.fail("%s raised %s, not a refusal by name: %s" % (getattr(fn, "__name__", fn), type(exc).__name__, str(exc)[:300]))
    test.fail("%s refused nothing" % getattr(fn, "__name__", fn))


class Numbers(object):
    """check.NUMBERS changed for one test and put back."""

    def __init__(self, **change):
        self.change = change

    def __enter__(self):
        self.old = dict(check.NUMBERS)
        check.NUMBERS.update(self.change)

    def __exit__(self, *exc):
        check.NUMBERS.clear()
        check.NUMBERS.update(self.old)


class Readers(unittest.TestCase):
    """GX7, F1 (WX6 finding 1): no value a flow, a kit or the parcel writes stops the gate. Every error a reader can
    raise is its named refusal."""

    def write(self, data, binary=False):
        fd, p = tempfile.mkstemp(prefix="gx_read_")
        os.close(fd)
        self.addCleanup(os.remove, p)
        with open(p, "wb") as f:
            f.write(data if binary else data.encode("utf-8"))
        return p

    def test_spice_value_beyond_a_float(self):
        for tok in ("1e309", "1e999", "1e-400", "9" * 400, "1e309meg"):
            with self.subTest(tok=tok):
                try:
                    strict.spice_value(tok)
                except ValueError as exc:
                    self.assertIn("is not a positive finite value", str(exc))
                except Exception as exc:          # noqa: B902
                    self.fail("spice_value(%r) raised %s: %s" % (tok, type(exc).__name__, exc))
                else:
                    self.fail("spice_value(%r) took it" % tok)

    def test_json_beyond_a_float_or_too_deep(self):
        for why, text in (("1e999", '{"a": 1e999}'), ("1e309", '{"a": [1e309]}'), ("a whole number of 400 digits", '{"a": 1%s}' % ("0" * 400)),
                          ("a whole number of 5000 digits", '{"a": 1%s}' % ("0" * 5000)),
                          ("nested past Python's limit", "[" * 100000 + "]" * 100000), ("not UTF-8", None)):
            with self.subTest(why=why):
                p = self.write(b"{\"a\": \"\xff\"}" if text is None else text, binary=text is None)
                said = refused(self, strict.load_json, p)
                self.assertTrue(said.startswith(p), said)

    def test_netlist_not_utf8(self):
        p = self.write(b".subckt plate_large top bot\nC0 top bot 1e-15 \xff\n.ends\n", binary=True)
        self.assertIn("cannot be read", refused(self, strict.read_rc_netlist, p, "plate_large", ["top", "bot"]))

    def test_netlist_value_beyond_a_float(self):
        p = self.write(".subckt plate_large top bot\nC0 top bot 1e309\n.ends\n")
        self.assertEqual(refused(self, strict.read_rc_netlist, p, "plate_large", ["top", "bot"]),
                         "%s line 2: '1e309' is not a positive finite value" % p)

    def test_ring_netlist_subckt_without_a_name(self):
        p = self.write(".subckt\n.ends\n")
        self.assertEqual(refused(self, strict.check_ring_netlist, p, []), "%s line 1: a .subckt with no name" % p)

    def test_ring_netlist_not_utf8(self):
        p = self.write(b".subckt a x\nC0 x 0 1e-15\n* \xff\n.ends\n", binary=True)
        self.assertIn("cannot be read", refused(self, strict.check_ring_netlist, p, []))

    def test_offers_that_are_not_lists(self):
        for offers in (3, "x", None, {"a": 1}):
            with self.subTest(offers=offers):
                p = self.write(json.dumps({"offers": offers, "not_offered": []}))
                self.assertIn("each a list", refused(self, check.read_offers, p))

    def test_1e309_in_an_unclaimed_pair_is_a_report(self):
        """The lead's test: 1e309 in a netlist of a pair not claimed is a report line, and no FAIL (the verdict is
        the count of FAIL lines: the gate passes on it)."""
        result, missed, gate_fail, lines = call(self, quiet, run_fake, claimed=False, extra=["C9 top 0 1e309"])
        self.assertEqual(fails(lines), [])
        said = [t for m, _, t in lines if m == "report" and "refused" in t]
        self.assertEqual(len(said), 1, said)
        self.assertTrue(said[0].startswith("fake on ihp-sg13g2, plate_large [not claimed in passed.json]: refused: "), said[0])
        self.assertTrue(said[0].endswith("line 3: '1e309' is not a positive finite value"), said[0])
        self.assertEqual(result, "not passed")

    def test_1e309_in_a_claimed_pair_is_its_fail(self):
        result, missed, gate_fail, lines = call(self, quiet, run_fake, claimed=True, extra=["C9 top 0 1e309"])
        f = fails(lines)
        self.assertEqual(len(f), 1, f)
        self.assertTrue(f[0].startswith("fake on ihp-sg13g2, plate_large: refused: "), f[0])
        self.assertTrue(f[0].endswith("line 3: '1e309' is not a positive finite value"), f[0])

    def test_1e309_on_the_copy_only(self):
        result, missed, gate_fail, lines = call(self, quiet, run_fake, claimed=True, extra_on_copy=["C9 top 0 1e309"])
        f = fails(lines)
        self.assertEqual(len(f), 1, f)
        self.assertTrue(f[0].startswith("fake on ihp-sg13g2 control: the control could not go on: plate_large extracted with the changed copies: "
                                        "the flow was refused: "), f[0])
        self.assertTrue(f[0].endswith("line 3: '1e309' is not a positive finite value"), f[0])


class Causes(unittest.TestCase):
    """GX7, F6 (WX6 finding 8): a printed cause is the cause. No capacitance before or after is a FAIL by name; the
    flow failing in the control is a FAIL that says so; any other error in the control is the gate's own, named so."""

    def test_no_capacitance_before(self):
        result, missed, gate_fail, lines = call(self, quiet, run_fake, no_rc=True)
        f = fails(lines)
        self.assertEqual(len(f), 1, f)
        self.assertTrue(f[0].startswith("fake on ihp-sg13g2 control: wire_r, its capacitance 0.0 aF: the figure before is 0, not above zero and finite"), f[0])
        self.assertEqual((result, gate_fail), ("not passed", 1))     # the line is not only printed: the pair fails

    def test_no_capacitance_after(self):
        result, missed, gate_fail, lines = call(self, quiet, run_fake, no_rc_on_copy=True)
        f = fails(lines)
        self.assertEqual(len(f), 1, f)
        self.assertTrue(f[0].startswith("fake on ihp-sg13g2 control: wire_r, its capacitance 0.0 aF: the figure with the changed copies is 0, not above zero and finite"), f[0])
        self.assertEqual((result, gate_fail), ("not passed", 1))

    def test_the_flow_failing_in_the_control(self):
        result, missed, gate_fail, lines = call(self, quiet, run_fake, fail_on_copy=True)
        f = fails(lines)
        self.assertEqual(len(f), 1, f)
        self.assertTrue(f[0].startswith("fake on ihp-sg13g2 control: the control could not go on: plate_large extracted with the changed copies: "
                                        "the flow was refused: flow.py extract exited 3"), f[0])

    def test_the_gates_own_error_is_named_and_fails_unclaimed(self):
        old = check.wire_ratio

        def broken(*a):
            raise KeyError("the gate's own fault")
        check.wire_ratio = broken
        try:
            result, missed, gate_fail, lines = call(self, quiet, run_fake, claimed=False)
        finally:
            check.wire_ratio = old
        f = fails(lines)
        self.assertEqual(len(f), 1, f)
        self.assertTrue(f[0].startswith("fake on ihp-sg13g2 control [not claimed in passed.json]: an error the gate does not expect, in its own control "
                                        "(the gate's fault, not the flow's): KeyError: "), f[0])


class PerArea(unittest.TestCase):
    """GX7, F7 (WX6 finding 9): a per area of zero or below is refused: by name if claimed, a report if not; for the
    plates and the squares, before and with the changed copies."""

    def test_plates_before(self):
        for claimed in (True, False):
            with self.subTest(claimed=claimed):
                result, missed, gate_fail, lines = call(self, quiet, run_fake, claimed=claimed, c2_mult=10.0)
                said = [t for m, _, t in lines if "per area (Metal2 over Metal1, top-bot) is" in t]
                self.assertEqual(len(said), 1, lines)
                self.assertIn("not above zero and finite, which no plate has; refused", said[0])
                if claimed:
                    self.assertIn(said[0], fails(lines))
                else:
                    self.assertEqual(fails(lines), [])
                self.assertEqual(missed[:1], ["(a) plate: per area not above zero"])

    def test_squares_before(self):
        for claimed in (True, False):
            with self.subTest(claimed=claimed):
                result, missed, gate_fail, lines = call(self, quiet, run_fake, claimed=claimed, s2_mult=10.0)
                said = [t for m, _, t in lines if "the Metal1 squares' per area to the substrate is" in t]
                self.assertEqual(len(said), 1, lines)
                if claimed:
                    self.assertIn(said[0], fails(lines))
                else:
                    self.assertEqual(fails(lines), [])
                self.assertIn("Metal1 squares: per area not above zero", missed)

    def test_plates_with_the_changed_copies(self):
        result, missed, gate_fail, lines = call(self, quiet, run_fake, c2_copy_mult=10.0)
        f = fails(lines)
        self.assertEqual(len(f), 1, f)
        self.assertTrue(f[0].startswith("fake on ihp-sg13g2 control: plate per area -"), f[0])
        self.assertIn(": the figure with the changed copies is -", f[0])
        self.assertEqual((result, gate_fail), ("not passed", 1))

    def test_plates_with_the_changed_copies_unclaimed(self):
        """GX8, F (WX7's table 2): with the copies, on a pair not claimed, a report and no FAIL."""
        result, missed, gate_fail, lines = call(self, quiet, run_fake, claimed=False, c2_copy_mult=10.0)
        self.assertEqual(fails(lines), [])
        said = [t for m, _, t in lines if m == "report" and t.startswith("fake on ihp-sg13g2 control [not claimed in passed.json]: plate per area -")]
        self.assertEqual(len(said), 1, lines)
        self.assertIn(": the figure with the changed copies is -", said[0])
        self.assertEqual(result, "not passed")

    def test_squares_with_the_changed_copies(self):
        result, missed, gate_fail, lines = call(self, quiet, run_fake, s2_copy_mult=10.0)
        f = fails(lines)
        self.assertEqual(len(f), 1, f)
        self.assertTrue(f[0].startswith("fake on ihp-sg13g2 control: Metal1 square to the substrate per area -"), f[0])
        self.assertIn(": the figure with the changed copies is -", f[0])
        self.assertEqual((result, gate_fail), ("not passed", 1))


class WX6Breaks(unittest.TestCase):
    """GX7, F2: WX6's five breaks that no test caught, each now caught by a test here that fails by assertion."""

    def test_square_control_per_area_is_the_squares(self):
        """wx6_squares_per_area_with_the_plates_sides: the squares' per area is worked with the squares' sides."""
        fa = check.draw(AUTH, SEED)["factors"]["area"]
        result, missed, gate_fail, lines = call(self, quiet, run_fake)
        said = [t for m, _, t in lines if "Metal1 square to the substrate per area" in t]
        self.assertEqual(said, ["fake on ihp-sg13g2 control: Metal1 square to the substrate per area %.2f aF/um^2, %.3f times before (the area kind's %.2f: must be that within 10 %%)"
                                % (35.0 * fa, fa, fa)])

    def test_kinds_held_to_doubling(self):
        """wx6_kinds_not_held_to_doubling: authority.json's kinds must be doubling.KINDS, in its order."""
        a = json.loads(json.dumps(AUTH))
        a["draw"]["kinds"] = list(reversed(a["draw"]["kinds"]))
        try:
            check.draw(a, SEED)
        except ValueError as exc:
            self.assertIn("is not doubling.py's", str(exc))
        except Exception as exc:          # noqa: B902
            self.fail("draw raised %s: %s" % (type(exc).__name__, exc))
        else:
            self.fail("draw took kinds in another order than doubling.KINDS")


class NineteenFigures(unittest.TestCase):
    """GX7, F2 (WX6 break wx6_perimeter_not_read_again): each of the 19 figures authority.json says it read is read
    again from the kit's file in part inputs: a file that says another figure for that one is a FAIL naming it. The
    kit files are written here from the authority's own figures, one changed at a time."""

    def figures(self):
        sg, sk = AUTH["kits"]["ihp-sg13g2"], AUTH["kits"]["sky130A"]
        p, sp = sg["plate"]["inputs_as_read"], sk["plate"]["inputs_as_read"]
        return [("SG13G2 ox1 THICKNESS", p["ox1_thickness_um"]), ("SG13G2 ox1 ER", p["ox1_er"]),
                ("SG13G2 Metal1 THICKNESS", p["metal1_thickness_um"]), ("SG13G2 Metal1 RPSQ", sg["wire_r"]["inputs_as_read"]["rpsq_ohm"]),
                ("sky130A met2-over-met1 (Magic)", sp["magic_m2_over_m1_af_per_um2"]), ("sky130A height allm1", sp["met1_bottom_um"]),
                ("sky130A met1 thickness", sp["met1_thickness_um"]), ("sky130A height allm2", sp["met2_bottom_um"]),
                ("sky130A rm1", sk["wire_r"]["inputs_as_read"]["rpsq_ohm"]),
                ("SG13G2 defaultareacap Metal1 (Magic)", sg["magic_terms"]["area_af_per_um2"]),
                ("SG13G2 defaultperimeter Metal1 (Magic)", sg["magic_terms"]["perimeter_af_per_um"]),
                ("sky130A defaultareacap met1 (Magic)", sk["magic_terms"]["area_af_per_um2"]),
                ("sky130A defaultperimeter met1 (Magic)", sk["magic_terms"]["perimeter_af_per_um"]),
                ("ihp-sg13g2 LEF Metal1 CPERSQDIST", sg["wire_c"]["inputs_as_read"]["cpersqdist_pf_per_um2"]),
                ("ihp-sg13g2 LEF Metal1 EDGECAPACITANCE", sg["wire_c"]["inputs_as_read"]["edgecapacitance_pf_per_um"]),
                ("ihp-sg13g2 LEF Metal1 WIDTH", sg["rules"]["Metal1"]["min_width_um"]),
                ("sky130A LEF met1 CPERSQDIST", sk["wire_c"]["inputs_as_read"]["cpersqdist_pf_per_um2"]),
                ("sky130A LEF met1 EDGECAPACITANCE", sk["wire_c"]["inputs_as_read"]["edgecapacitance_pf_per_um"]),
                ("sky130A LEF met1 WIDTH", sk["rules"]["met1"]["min_width_um"])]

    def inputs(self, change=None, **numbers):
        """part inputs on kit files that say the authority's figures, the one named by change times 1.5."""
        v = {n: (x * 1.5 if n == change else x) for n, x in self.figures()}
        sg, sk = AUTH["kits"]["ihp-sg13g2"]["files"], AUTH["kits"]["sky130A"]["files"]
        tmp = tempfile.mkdtemp(prefix="gx_19_")
        self.addCleanup(shutil.rmtree, tmp, True)
        r = repr
        text = {
            sg["itf_typ"]["path"]: "DIELECTRIC ox1 { THICKNESS=%s ER=%s }\nCONDUCTOR Metal1 { THICKNESS=%s WMIN=0.16 SMIN=0.18 RPSQ=%s }\n"
            % (r(v["SG13G2 ox1 THICKNESS"]), r(v["SG13G2 ox1 ER"]), r(v["SG13G2 Metal1 THICKNESS"]), r(v["SG13G2 Metal1 RPSQ"])),
            sg["magic_extract"]["path"]: "extract\n defaultareacap allm1 metal1 %s\n defaultperimeter allm1 metal1 %s\nend\n"
            % (r(v["SG13G2 defaultareacap Metal1 (Magic)"]), r(v["SG13G2 defaultperimeter Metal1 (Magic)"])),
            sk["magic_tech"]["path"]: "height allm1 %s %s\nheight allm2 %s 0.36\nextract\n defaultoverlap allm2 metal2 allm1 metal1 %s\n"
            " defaultareacap allm1 metal1 %s\n defaultperimeter allm1 metal1 %s\nend\n"
            % (r(v["sky130A height allm1"]), r(v["sky130A met1 thickness"]), r(v["sky130A height allm2"]), r(v["sky130A met2-over-met1 (Magic)"]),
               r(v["sky130A defaultareacap met1 (Magic)"]), r(v["sky130A defaultperimeter met1 (Magic)"])),
            sk["rc_typical"]["path"]: "+ rm1 = %s\n" % r(v["sky130A rm1"]),
        }
        for kit, lay, files in (("ihp-sg13g2", "Metal1", sg), ("sky130A", "met1", sk)):
            text[files["tech_lef"]["path"]] = "LAYER %s\n  WIDTH %s ;\n  CAPACITANCE CPERSQDIST %s ;\n  EDGECAPACITANCE %s ;\nEND %s\n" % (
                lay, r(v["%s LEF %s WIDTH" % (kit, lay)]), r(v["%s LEF %s CPERSQDIST" % (kit, lay)]), r(v["%s LEF %s EDGECAPACITANCE" % (kit, lay)]), lay)
        for rel, t in text.items():
            os.makedirs(os.path.dirname(os.path.join(tmp, rel)), exist_ok=True)
            with io.open(os.path.join(tmp, rel), "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
        old_pdk, check.LINES[:] = os.environ.get("PDK_ROOT"), []
        os.environ["PDK_ROOT"] = tmp
        try:
            with Numbers(**numbers):
                call(self, quiet, check.part_inputs, AUTH)
            return list(check.LINES)
        finally:
            del check.LINES[:]
            if old_pdk is None:
                del os.environ["PDK_ROOT"]
            else:
                os.environ["PDK_ROOT"] = old_pdk

    def said(self, lines):
        return [t for m, _, t in lines if m == "FAIL" and ": the file says " in t]

    def test_the_authoritys_figures_pass(self):
        lines = self.inputs()
        self.assertEqual(self.said(lines), [])
        self.assertIn(("PASS", "inputs", "the 19 figures authority.json says it read are what the files say"), lines)

    def test_each_figure_is_read_again(self):
        for name, x in self.figures():
            with self.subTest(figure=name):
                self.assertEqual(self.said(self.inputs(name)), ["%s: the file says %g, authority.json says %g" % (name, float(repr(x * 1.5)), x)])

    def test_the_tolerance_is_the_authoritys(self):
        """GX7, F4: numbers.figures_as_read_relative, not a number typed in check.py, decides (0.6 of 0.96 takes 1.44)."""
        self.assertEqual(self.said(self.inputs("SG13G2 ox1 THICKNESS", figures_as_read_relative=0.6)), [])

    def test_the_hand_tolerance_is_the_authoritys(self):
        """GX7, F4: numbers.hand_arithmetic_relative decides the hand arithmetic's lines (at 1e-15 some must fail)."""
        hand = [t for m, _, t in self.inputs(hand_arithmetic_relative=1e-15) if m == "FAIL" and "(authority.json: " in t]
        self.assertTrue(hand)


class AuthorityNumbers(unittest.TestCase):
    """GX7, F4 (WX6 finding 6): every number that can decide a verdict is in authority.json 'numbers', read whole, and
    is the one the gate uses."""

    def auth_with(self, **change):
        a = json.loads(json.dumps(AUTH))
        for k, v in change.items():
            if v is None:
                del a["numbers"][k]
            else:
                a["numbers"][k] = v
        return a

    def test_the_numbers(self):
        self.assertEqual(check.numbers_of(AUTH), {"flow_process_timeout_s": 1200, "ring_process_timeout_s": 600, "fastercap_timeout_s": 900,
                                                  "tool_probe_timeout_s": 60, "figures_as_read_relative": 1e-12,
                                                  "hand_arithmetic_relative": 1e-4, "field_solve_halfwidth_um": 30.0,
                                                  "netlist_max_bytes": 1000000, "netlist_max_lines": 20000, "netlist_max_nodes": 1000})
        for k, v in AUTH["numbers"].items():
            if k != "what":
                self.assertTrue(v["why"].strip() and v["measured"].strip() and "TO BE MEASURED" not in v["measured"], k)

    def test_refusals(self):
        for why, change, words in (
                ("an unknown key", {"spare_s": {"value": 1}}, "numbers holds spare_s, which the gate does not use"),
                ("absent", {"ring_process_timeout_s": None}, "numbers.ring_process_timeout_s must be an object of exactly"),
                ("infinite", {"fastercap_timeout_s": {"value": float("inf"), "why": "a", "measured": "b"}}, "numbers.fastercap_timeout_s has no 'value'"),
                ("zero", {"field_solve_halfwidth_um": {"value": 0, "why": "a", "measured": "b"}}, "numbers.field_solve_halfwidth_um is 0, outside its range"),
                ("negative", {"field_solve_halfwidth_um": {"value": -30.0, "why": "a", "measured": "b"}}, "numbers.field_solve_halfwidth_um is -30.0, outside its range"),
                ("not whole", {"flow_process_timeout_s": {"value": 1.5, "why": "a", "measured": "b"}}, "numbers.flow_process_timeout_s has no 'value' that is a finite whole number"),
                ("text", {"tool_probe_timeout_s": {"value": "60", "why": "a", "measured": "b"}}, "numbers.tool_probe_timeout_s has no 'value'")):
            with self.subTest(why=why):
                self.assertIn(words, refused(self, check.numbers_of, self.auth_with(**change)))

    def test_the_flows_timeout(self):
        with Numbers(flow_process_timeout_s=1):
            result, missed, gate_fail, lines = call(self, quiet, run_fake, sleep=2)
        self.assertEqual(fails(lines)[:1], ["fake on ihp-sg13g2, plate_large: refused: flow.py extract did not finish in 1 s"])

    def test_the_rings_timeout(self):
        seen = []

        def proc(script, args, workdir, out_name, timeout=None):
            seen.append(timeout)
            raise check.FlowError("stopped by the test")
        old, check.run_part_process = check.run_part_process, proc
        try:
            with Numbers(ring_process_timeout_s=7):
                try:
                    check.read_prediction(os.path.join(GATE, "stubs", "pass_ring.py"), {3: 1e-9})
                except (check.FlowError, strict.Refused):
                    pass
        finally:
            check.run_part_process = old
        self.assertEqual(seen, [7])

    def test_fastercap_timeout_and_halfwidth(self):
        seen = []

        def solve(stack, conductors, workdir, mesh, timeout, program):
            seen.append((stack["halfwidth"], timeout, program))
            v = 1e-10 * (1.0 + sum(c.get("x1", 0.0) - c.get("x0", 0.0) for c in conductors) + mesh * 1e-3)
            return collections.defaultdict(lambda: v)
        old, check.fieldsolve.solve = check.fieldsolve.solve, solve
        work, check.WORK = check.WORK, tempfile.mkdtemp(prefix="gx_solve_")
        paths = dict(check.PROGRAM_PATHS)
        check.PROGRAM_PATHS["FasterCap"] = "/as/found/FasterCap"
        try:
            with Numbers(fastercap_timeout_s=7, field_solve_halfwidth_um=31.0):
                call(self, quiet, check.part_solve, AUTH, check.Lines(TARGETS, AUTH))
        finally:
            check.fieldsolve.solve = old
            shutil.rmtree(check.WORK, ignore_errors=True)
            check.WORK = work
            del check.LINES[:]
            check.PROGRAM_PATHS.clear()
            check.PROGRAM_PATHS.update(paths)
        self.assertEqual(len(seen), 9)
        self.assertEqual(set(seen), {(31.0, 7, "/as/found/FasterCap")})      # GX9, C: by the path found

    def test_the_tool_probes_timeout(self):
        seen = []

        class Done(object):
            stdout = b"tool 1.2.3 version"

        def run(cmd, **k):
            seen.append((cmd[0], k.get("timeout")))
            return Done()
        old, check.subprocess.run = check.subprocess.run, run
        paths = dict(check.PROGRAM_PATHS)
        check.PROGRAM_PATHS.clear()
        check.PROGRAM_PATHS.update({"magic": "/m/magic", "FasterCap": "/f/FasterCap", "ngspice": "/n/ngspice"})
        try:
            with Numbers(tool_probe_timeout_s=7):
                call(self, check.tool_versions)
        finally:
            check.subprocess.run = old
            check.PROGRAM_PATHS.clear()
            check.PROGRAM_PATHS.update(paths)
        # GX9, C: each started by the absolute path found, never by its name
        self.assertEqual(seen, [("/m/magic", 7), ("/f/FasterCap", 7), ("/n/ngspice", 7)])


class LinesWhole(unittest.TestCase):
    """GX7, F5 (WX6 finding 7): spec/targets.json pass_lines.X is read whole, before anything runs."""

    def targets_with(self, rests=True, **change):
        t = json.loads(json.dumps(TARGETS))
        x = t["pass_lines"]["X"]
        for k, v in change.items():
            if v is None:
                del x[k]
                if rests:
                    del x["rests_on"][k]
            else:
                if k not in x and rests:
                    x["rests_on"][k] = "a reason"
                x[k] = v
        return t

    def test_refusals(self):
        for why, change, words in (
                ("an unknown key", {"spare_within_percent": 5.0}, "holds 'spare_within_percent', which the gate does not know"),
                ("a line of 1e999 (inf)", {"plate_within_percent": float("inf")}, "has no line 'plate_within_percent'"),
                ("a line of NaN", {"wire_within_percent": float("nan")}, "has no line 'wire_within_percent'"),
                ("a line of 100 per cent", {"coupling_within_percent": 100.0}, "has no line 'coupling_within_percent'"),
                ("a line of 0", {"resistance_within_percent": 0}, "has no line 'resistance_within_percent'"),
                ("a line that is true", {"doubled_ratio_within_percent": True}, "has no line 'doubled_ratio_within_percent'"),
                ("wire_against_by_kit absent", {"wire_against_by_kit": None}, "has no 'wire_against_by_kit'"),
                ("wire_against another", {"wire_against": "lef"}, "wire_against must be"),
                ("the plate figure absent", {PLATE: None}, "has no 'sg13g2_metal2_over_metal1_af_um2'"),
                ("the plate figure infinite", {PLATE: float("inf")}, "has no 'sg13g2_metal2_over_metal1_af_um2'"),
                ("the plate figure another", {PLATE: 67.3}, "which is not that to the 1 decimal(s) it is written with"),
                ("the plate figure another to two decimals", {PLATE: 67.22}, "which is not that to the 2 decimal(s) it is written with")):
            with self.subTest(why=why):
                self.assertIn(words, refused(self, check.Lines, self.targets_with(**change), AUTH))

    def test_rests_on_for_exactly_the_others(self):
        t = self.targets_with()
        del t["pass_lines"]["X"]["rests_on"]["wire_within_percent"]
        self.assertIn("rests_on must give a reason, as text, for exactly", refused(self, check.Lines, t, AUTH))

    def test_the_plate_figure_to_its_own_decimals(self):
        for fig in (67.2, 67.23, 67.226):
            with self.subTest(fig=fig):
                call(self, check.Lines, self.targets_with(**{PLATE: fig}), AUTH)


PLATE = "sg13g2_metal2_over_metal1_af_um2"


class ChanceAndGap(unittest.TestCase):
    """GX7, F8 (WX6 finding 13 and finding 3's arithmetic): the README's counts over seeds 0 to 9999 of how often WX's
    table meets (b), (c) and (d) at the drawn sizes, and how often the two wire-only flows meet both wire lines of the
    changed-file control, are what the gate's own draw and arithmetic give; and the control fails the table at every
    draw. Worked from the drawn sizes alone (no copy of the authority per draw), with the field solve's figures as
    the kept pass run prints them (84.75 and 127.58 aF/um)."""

    N = 10000

    def counts(self):
        sg, sk = AUTH["kits"]["ihp-sg13g2"], AUTH["kits"]["sky130A"]
        line = check.Lines(TARGETS, AUTH)
        rl, wl, cl, dl, pl = (line(k) for k in ("resistance_within_percent", "wire_within_percent", "coupling_within_percent",
                                                 "doubled_ratio_within_percent", "plate_within_percent"))
        w = {"ihp-sg13g2": sg["rules"]["Metal1"]["min_width_um"], "sky130A": sk["rules"]["met1"]["min_width_um"]}
        rpsq = {k: AUTH["kits"][k]["wire_r"]["inputs_as_read"]["rpsq_ohm"] for k in w}
        lef = {k: AUTH["kits"][k]["wire_c"]["inputs_as_read"] for k in w}
        terms = {k: AUTH["kits"][k]["magic_terms"] for k in w}
        within = check.within
        n = collections.Counter()
        for seed in range(self.N):
            dr = check.draw(AUTH, seed)
            f = dr["factors"]
            # the table's control lines: side, square and coupling stay at 1.000; the plate moves 2.0 (magic) or 1.15
            self.assertFalse(within(1.0, f["sideoverlap"], dl) or within(1.0, f["area"], dl) or within(1.0, f["sidewall"], dl)
                             or within(2.0, f["overlap"], dl) or within(1.15, f["overlap"], dl), seed)
            both = {"P": True, "A": True}
            for kit, sz in dr["sizes"].items():
                wd = w[kit]
                b = within({"ihp-sg13g2": 137.5, "sky130A": 178.571}[kit], rpsq[kit] * sz["wire_r"] / wd, rl)
                if kit == "ihp-sg13g2":
                    c = within(8475.0, 84.75 * sz["wire_c"], cl)
                    d = within(12758.0, 127.58 * sz["pair"], cl)
                    s1, s2 = float(sz["plate_large"]), float(sz["plate_small"])
                    cap = lambda s0: 67.2262 * s0 * s0 + 32.0 * s0
                    a = (cap(100.0) * s2 - cap(50.0) * s1) / (s1 * s1 * s2 - s2 * s2 * s1)
                    n[(kit, "a")] += within(a, sg["plate"]["hand_af_per_um2"], pl)
                    n[(kit, "per area not above zero")] += not a > 0
                    n[(kit, "d")] += d
                    n[(kit, "bcd")] += b and c and d
                else:
                    ln = sz["wire_c"]
                    hc = lef[kit]["cpersqdist_pf_per_um2"] * 1e6 * wd * ln + lef[kit]["edgecapacitance_pf_per_um"] * 1e6 * 2 * (wd + ln)
                    c = within(8485.66, hc, wl)
                    n[(kit, "bc")] += b and c
                n[(kit, "b")] += b
                n[(kit, "c")] += c
                for name in ("P", "A"):
                    ok = True
                    for cell in ("wire_c", "wire_r"):
                        ln = sz[cell]
                        A = terms[kit]["area_af_per_um2"] * wd * ln
                        P = terms[kit]["perimeter_af_per_um"] * 2 * (wd + ln)
                        want = (f["area"] * A + f["perimeter"] * P) / (A + P)
                        got = f["perimeter"] if name == "P" else (A + f["perimeter"] * P) / (A + P)
                        ok = ok and within(got, want, dl)
                    n[(kit, "wires " + name)] += ok
                    both[name] = both[name] and ok
            for name in ("P", "A"):
                n[("both", "wires " + name)] += both[name]
        return n

    def test_the_readmes_counts(self):
        n = self.counts()
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            text = " ".join(f.read().split())
        said = ("WX's table meets (b) at %d, (c) at %d and (d) at %d of 10000 draws on SG13G2, all three together at %d; "
                "(b) at %d and (c) at %d on sky130A, both together at %d"
                % (n[("ihp-sg13g2", "b")], n[("ihp-sg13g2", "c")], n[("ihp-sg13g2", "d")], n[("ihp-sg13g2", "bcd")],
                   n[("sky130A", "b")], n[("sky130A", "c")], n[("sky130A", "bc")]))
        self.assertIn(said, text)
        said = ("its plate per area is at or below zero at %d of them on SG13G2, and its (a) meets the line at %d"
                % (n[("ihp-sg13g2", "per area not above zero")], n[("ihp-sg13g2", "a")]))
        self.assertIn(said, text)
        said = ("the wires moved by the perimeter kind's factor alone meet both wire lines at %d of 10000 draws on SG13G2, %d on sky130A, %d on both; "
                "the wires with the area kind left at 1 at %d, %d and %d"
                % (n[("ihp-sg13g2", "wires P")], n[("sky130A", "wires P")], n[("both", "wires P")],
                   n[("ihp-sg13g2", "wires A")], n[("sky130A", "wires A")], n[("both", "wires A")]))
        self.assertIn(said, text)


class Ring(unittest.TestCase):
    def test_measured_fit(self):
        taps, slope, icpt, rmin, rmax, n, _ = check.measured_fit(AUTH)
        self.assertEqual(n, 42)
        self.assertEqual(len(taps), 14)
        self.assertAlmostEqual(slope, 0.2399, places=3)
        self.assertAlmostEqual(icpt, 4.194, places=2)



# ------------------------------------------------------------------ GX8


PLANT = "import os\nopen(os.path.join(%r, %r), 'w').close()\n"


class ImportPath(unittest.TestCase):
    """GX8, A (WX7 finding 1): nothing a parcel's process can write is on the gate's import path. A module named as
    one the gate imports at its start (doubling at the tree's top, spec in the gate's directory: before GX8 both were
    imported by name, with the gate's directory and the tree's top at the front of sys.path), one it imports late
    (ctypes, in protect()) and a standard-library one (struct, which ctypes imports), a sitecustomize.py and a .pth, each written at the tree's
    top and in the gate's directory before the gate starts: none of their code runs (each leaves a mark if it runs).
    check.py runs as its own process on a copy of the gate and spec/, with --only passed, which reaches protect()
    and the gate's last line."""

    def run_planted(self, where, kind, name=None):
        tmp = tempfile.mkdtemp(prefix="gx_plant_")
        self.addCleanup(shutil.rmtree, tmp, True)
        skip = shutil.ignore_patterns("__pycache__", "controls", "*.pyc")
        shutil.copytree(GATE, os.path.join(tmp, "calib", "gate"), ignore=skip)
        shutil.copytree(os.path.join(ROOT, "spec"), os.path.join(tmp, "spec"), ignore=skip)
        marks = os.path.join(tmp, "marks")
        os.makedirs(marks)
        place = tmp if where == "top" else os.path.join(tmp, "calib", "gate")
        if kind == "module":
            fname, text = name + ".py", PLANT % (marks, name)
        elif kind == "sitecustomize":
            fname, text = "sitecustomize.py", PLANT % (marks, "sitecustomize")
        else:
            fname, text = "gx_plant.pth", "import os; open(os.path.join(%r, 'pth'), 'w').close()\n" % marks
        with io.open(os.path.join(place, fname), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(tmp, "calib", "gate", "check.py"), "--only", "passed"],
                           cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        out = p.stdout.decode("utf-8", "replace")
        return sorted(os.listdir(marks)), out

    def check_none_ran(self, where, kind, name=None):
        ran, out = self.run_planted(where, kind, name)
        self.assertEqual(ran, [], "the planted %s %s at %s ran:\n%s" % (kind, name or "", where, out))
        self.assertNotIn("Traceback", out)
        if sys.platform.startswith("linux"):
            self.assertIn("the gate's own process is closed to the parcel's processes", out)   # protect() was reached
        self.assertNotIn("loaded from neither Python's own directories", out)

    def test_top_a_name_imported_at_start(self):
        self.check_none_ran("top", "module", "doubling")

    def test_top_a_name_imported_late(self):
        self.check_none_ran("top", "module", "ctypes")

    def test_top_a_stdlib_name(self):
        self.check_none_ran("top", "module", "struct")

    def test_gate_dir_a_name_imported_at_start(self):
        self.check_none_ran("gate", "module", "spec")

    def test_gate_dir_a_name_imported_late(self):
        self.check_none_ran("gate", "module", "ctypes")

    def test_gate_dir_a_stdlib_name(self):
        self.check_none_ran("gate", "module", "struct")

    def test_top_sitecustomize(self):
        self.check_none_ran("top", "sitecustomize")

    def test_gate_dir_sitecustomize(self):
        self.check_none_ran("gate", "sitecustomize")

    def test_top_pth(self):
        self.check_none_ran("top", "pth")

    def test_gate_dir_pth(self):
        self.check_none_ran("gate", "pth")

    def test_no_path_of_the_tree_on_sys_path(self):
        """check.py itself puts nothing on sys.path (the test process's own entries are the test's)."""
        with io.open(os.path.join(GATE, "check.py"), encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("sys.path.insert", text)
        self.assertNotIn("sys.path.append", text)
        self.assertNotIn("import_module", text)


class SelfCheck(unittest.TestCase):
    """GX8, A.3: every module the gate's process holds was loaded from Python's own directories or from a file of the
    gate's list; any other is a FAIL by name (module and file), at the start and before the last line."""

    def foreign(self):
        tmp = tempfile.mkdtemp(prefix="gx_foreign_")
        self.addCleanup(shutil.rmtree, tmp, True)
        f = os.path.join(tmp, "gx_foreign.py")
        with open(f, "w") as fh:
            fh.write("\n")
        m = types.ModuleType("gx_foreign")
        m.__file__ = f
        return m, f

    def test_foreign_modules(self):
        m, f = self.foreign()
        self.assertEqual(check.foreign_modules({"gx_foreign": m, "json": json, "check": check, "strict": strict,
                                                "doubling": doubling, "spec.extractors": check.extractors, "sys": sys}),
                         [("gx_foreign", f)])

    def test_the_lists_files(self):
        self.assertEqual(sorted(check.OWN_FILES), sorted(["calib/gate/check.py", "calib/gate/doubling.py", "calib/gate/fieldsolve.py",
                                                          "calib/gate/layout.py", "calib/gate/strict.py", "spec/__init__.py", "spec/extractors.py"]))
        for name in ("strict", "doubling", "fieldsolve", "layout", "spec", "spec.extractors"):
            self.assertIn(os.path.realpath(sys.modules[name].__file__), check.OWN_REAL, name)

    def with_foreign(self, fn):
        m, f = self.foreign()
        old = check.SELF_CHECK
        sys.modules["gx_foreign"] = m
        check.SELF_CHECK = True
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                rc = fn()
        finally:
            check.SELF_CHECK = old
            del sys.modules["gx_foreign"]
        lines = list(check.LINES)
        del check.LINES[:]
        return rc, lines, buf.getvalue().rstrip("\n").split("\n"), f

    def test_at_the_start(self):
        rc, lines, out, f = self.with_foreign(lambda: check.main(["--only", "inputs"]))
        self.assertEqual(rc, 1)
        self.assertEqual(out[-1], "GATE X: NOT PASSED")
        self.assertIn(("FAIL", "gate", "a module the gate's process holds was loaded from neither Python's own directories nor the "
                       "gate's list of files (at its start): gx_foreign from %s" % f), lines)

    def test_before_the_last_line(self):
        rc, lines, out, f = self.with_foreign(check.closing)
        self.assertIn(("FAIL", "gate", "a module the gate's process holds was loaded from neither Python's own directories nor the "
                       "gate's list of files (before its last line): gx_foreign from %s" % f), lines)

    def test_none_when_not_the_gates_process(self):
        m, f = self.foreign()
        sys.modules["gx_foreign"] = m
        try:
            self.assertEqual(check.self_check("x"), [])
        finally:
            del sys.modules["gx_foreign"]


LEAVES = r'''
import json, os, subprocess, sys, time
mode = sys.argv[3]
if mode == "child_sleeps":
    subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"])
elif mode == "child_holds_the_log":
    # a grandchild, left when its parent ends, that holds the flow's output (the log) open
    subprocess.Popen([sys.executable, "-c", "import subprocess, sys; subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(600)'])"]).wait()
elif mode == "child_then_too_long":
    subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"])
    time.sleep(600)
json.dump({}, open(sys.argv[2], "w"))
'''


@unittest.skipUnless(sys.platform.startswith("linux"), "process groups and /proc: run these tests in the image")
class Leftovers(unittest.TestCase):
    """GX8, B.2: each flow runs in a process group the gate makes; what is left of it when the flow returns or meets
    its limit is ended, waited for, and named in a FAIL line."""

    def run_flow(self, mode, timeout=60):
        tmp = tempfile.mkdtemp(prefix="gx_leaves_")
        self.addCleanup(shutil.rmtree, tmp, True)
        script = os.path.join(tmp, "leaves.py")
        with open(script, "w") as f:
            f.write(LEAVES)
        del check.LINES[:]
        t = time.time()
        try:
            quiet(check.run_part_process, script, ["offers", "out.json", mode], os.path.join(tmp, "work"), "out.json", timeout=timeout)
            said = None
        except check.FlowError as exc:
            said = str(exc)
        took = time.time() - t
        pgid = check.GROUPS[-1][0]
        lines = list(check.LINES)
        del check.LINES[:]
        return said, took, pgid, lines

    def test_a_child_left_sleeping(self):
        said, took, pgid, lines = self.run_flow("child_sleeps")
        self.assertEqual(said, "leaves.py offers left processes running after it returned; the gate ended them")
        self.assertLess(took, 30)
        self.assertEqual(check.group_members(pgid), [])
        f = fails(lines)
        self.assertEqual(len(f), 1, f)
        self.assertTrue(f[0].startswith("leaves.py offers left 1 process running in its group, its session or below the gate (pid "), f[0])
        self.assertTrue(f[0].endswith("the gate ended it: a flow that leaves a process behind has not passed"), f[0])

    def test_a_grandchild_holding_the_flows_output(self):
        said, took, pgid, lines = self.run_flow("child_holds_the_log")
        self.assertEqual(said, "leaves.py offers left processes running after it returned; the gate ended them")
        self.assertLess(took, 30)
        self.assertEqual(check.group_members(pgid), [])
        self.assertTrue([t for t in fails(lines) if t.startswith("leaves.py offers left 1 process running")], lines)

    def test_a_child_left_when_the_flow_meets_its_limit(self):
        said, took, pgid, lines = self.run_flow("child_then_too_long", timeout=3)
        self.assertEqual(said, "leaves.py offers did not finish in 3 s")
        self.assertLess(took, 30)
        self.assertEqual(check.group_members(pgid), [])
        self.assertTrue([t for t in fails(lines) if t.startswith("leaves.py offers left 1 process running")], lines)

    def test_nothing_left(self):
        said, took, pgid, lines = self.run_flow("none")
        self.assertIsNone(said)
        self.assertEqual(fails(lines), [])


class StrictBounds(unittest.TestCase):
    """GX8, C.2 and C.3: the strict reader's whole numbers at the bound, both signs; a figure held to the decimals its
    file writes it with, as written."""

    def write(self, text):
        fd, p = tempfile.mkstemp(prefix="gx_bound_")
        os.close(fd)
        self.addCleanup(os.remove, p)
        with io.open(p, "w", encoding="utf-8") as f:
            f.write(text)
        return p

    def test_whole_numbers_at_the_bound(self):
        for sign in ("", "-"):
            with self.subTest(sign=sign, digits=308):
                v = strict.load_json(self.write('{"a": %s%s}' % (sign, "9" * 308)))["a"]
                self.assertEqual(v, int(sign + "9" * 308))
            with self.subTest(sign=sign, digits=309):
                said = refused(self, strict.load_json, self.write('{"a": %s1%s}' % (sign, "0" * 308)))
                self.assertIn("is beyond what a float holds", said)

    def test_decimals_as_written(self):
        for text, dec in (("67.2", 1), ("67.20", 2), ("67.0", 1), ("67", 0), ("6.72e1", None), ("67.2E0", None), ("0.0", 1),
                          ("-67.25", 2), ("true", 0)):
            with self.subTest(text=text):
                v = strict.load_json(self.write('{"a": %s}' % text))["a"]
                self.assertEqual(check.decimals_of(v), dec)

    def lines_with(self, fig_text, hand):
        t = json.loads(json.dumps(TARGETS))
        t["pass_lines"]["X"][PLATE] = "@@"
        p = self.write(json.dumps(t).replace('"@@"', fig_text))
        a = json.loads(json.dumps(AUTH))
        a["kits"]["ihp-sg13g2"]["plate"]["hand_af_per_um2"] = hand
        return strict.load_json(p), a

    def test_the_plate_at_each_bound(self):
        # (the figure as written, the authority's hand figure, taken?): the bound is half a unit of the last decimal written
        for text, hand, taken in (("67.2", 67.2262, True), ("67.3", 67.2262, False), ("67.1", 67.2262, False),
                                  ("67.2", 67.2499, True), ("67.2", 67.2501, False), ("67.2", 67.1501, True), ("67.2", 67.1499, False),
                                  ("67.22", 67.2249, True), ("67.22", 67.2251, False), ("67.22", 67.2250, True), ("67.22", 67.2149, False),
                                  ("67.20", 67.2262, False), ("67.2262000", 67.2262, True), ("67.2262000", 67.2262006, False),
                                  ("67", 67.4999, True), ("67", 67.5001, False),
                                  # GX10, C.1: compared exactly as decimal text: at the bound taken at any number of
                                  # decimals, just beyond it refused (60.1 - 60.05 is 0.05 + 4.3e-15 in floats; WX9's pair
                                  # 60.1000000000 against 60.10000000005 was refused by the float slack)
                                  ("60.1", 60.05, True), ("60.1", 60.0499999999, False), ("60.1", 60.04999999, False), ("67.2", 67.25, True),
                                  ("60.1000000000", 60.10000000005, True), ("60.1000000000", 60.09999999995, True),
                                  ("60.1000000000", 60.10000000006, False), ("60.1000000000", 60.09999999994, False),
                                  ("60.1000000000", 60.100000000051, False),
                                  ("6.72262e1", 67.2262, False), ("0", 67.2262, False), ("-67.2", 67.2262, False), ("true", 67.2262, False)):
            with self.subTest(text=text, hand=hand):
                targets, auth = self.lines_with(text, hand)
                if taken:
                    call(self, check.Lines, targets, auth)
                else:
                    said = refused(self, check.Lines, targets, auth)
                    self.assertIn("sg13g2_metal2_over_metal1_af_um2", said)


NUMBER_RANGES = {"flow_process_timeout_s": (int, 1, 86400), "ring_process_timeout_s": (int, 1, 86400),
                 "fastercap_timeout_s": (int, 1, 86400), "tool_probe_timeout_s": (int, 1, 3600),
                 "figures_as_read_relative": (float, 1e-15, 1e-6), "hand_arithmetic_relative": (float, 1e-9, 1e-2),
                 "field_solve_halfwidth_um": (float, 5.0, 1000.0), "netlist_max_bytes": (int, 1000, 10 ** 9),
                 "netlist_max_lines": (int, 10, 10 ** 7), "netlist_max_nodes": (int, 3, 5000)}


class NumberRanges(unittest.TestCase):
    """GX8, C.4: each entry of authority.json 'numbers' holds exactly value, why and measured, the texts not blank;
    each value within its range, both ends taken, refused just outside."""

    def with_entry(self, key, entry):
        a = json.loads(json.dumps(AUTH))
        a["numbers"][key] = entry
        return a

    def entry(self, key, value):
        return {"value": value, "why": "a reason", "measured": "a measurement"}

    def test_the_ranges_are_these(self):
        self.assertEqual(check.NUMBER_KEYS, NUMBER_RANGES)

    def test_each_range_both_sides(self):
        for key, (kind, lo, hi) in sorted(NUMBER_RANGES.items()):
            below, above = (lo - 1, hi + 1) if kind is int else (lo * (1 - 1e-9), hi * (1 + 1e-9))
            for v, taken in ((lo, True), (hi, True), (below, False), (above, False)):
                with self.subTest(key=key, value=v):
                    a = self.with_entry(key, self.entry(key, v))
                    if taken:
                        self.assertEqual(call(self, check.numbers_of, a)[key], v)
                    else:
                        self.assertIn("numbers.%s is %r, outside its range" % (key, v), refused(self, check.numbers_of, a))

    def test_entry_refusals(self):
        k = "flow_process_timeout_s"
        for why, entry, words in (
                ("an extra key", {"value": 60, "why": "a", "measured": "b", "spare": 1}, "must be an object of exactly measured, value, why"),
                ("no measured", {"value": 60, "why": "a"}, "must be an object of exactly measured, value, why"),
                ("no why", {"value": 60, "measured": "b"}, "must be an object of exactly measured, value, why"),
                ("not an object", 60, "must be an object of exactly measured, value, why"),
                ("a blank why", {"value": 60, "why": "  ", "measured": "b"}, "has no 'why' text"),
                ("a measured that is a number", {"value": 60, "why": "a", "measured": 3}, "has no 'measured' text"),
                ("a blank measured", {"value": 60, "why": "a", "measured": ""}, "has no 'measured' text"),
                ("true", {"value": True, "why": "a", "measured": "b"}, "has no 'value' that is a finite whole number"),
                ("not whole", {"value": 60.5, "why": "a", "measured": "b"}, "has no 'value' that is a finite whole number"),
                ("negative", {"value": -60, "why": "a", "measured": "b"}, "is -60, outside its range"),
                ("zero", {"value": 0, "why": "a", "measured": "b"}, "is 0, outside its range"),
                ("text", {"value": "60", "why": "a", "measured": "b"}, "has no 'value' that is a finite whole number"),
                ("infinite", {"value": float("inf"), "why": "a", "measured": "b"}, "has no 'value' that is a finite whole number"),
                ("NaN", {"value": float("nan"), "why": "a", "measured": "b"}, "has no 'value' that is a finite whole number"),
                ("a whole number of 400 digits", {"value": 10 ** 400, "why": "a", "measured": "b"}, "is %r, outside its range" % 10 ** 400)):
            with self.subTest(why=why):
                self.assertIn("numbers.%s %s" % (k, words) if not words.startswith("is ") else "numbers.%s %s" % (k, words),
                              refused(self, check.numbers_of, self.with_entry(k, entry)))
        for why, entry in (("false", False), ("a float of a whole", 60.0)):
            with self.subTest(why=why):
                a = self.with_entry("figures_as_read_relative", {"value": entry, "why": "a", "measured": "b"})
                said = refused(self, check.numbers_of, a)
                self.assertIn("numbers.figures_as_read_relative ", said)


class Causes8(unittest.TestCase):
    """GX8, D: each cause named truly."""

    def test_a_subnormal_value_is_refused_by_name(self):
        for tok in ("4.9e-324", "1e-310", "2e-308"):
            with self.subTest(tok=tok):
                try:
                    strict.spice_value(tok)
                except ValueError as exc:
                    self.assertEqual(str(exc), "'%s' is not a normal positive number: below 2.23e-308, the least a float holds at full precision" % tok)
                else:
                    self.fail("took %s" % tok)
        self.assertEqual(strict.spice_value("2.3e-308"), 2.3e-308)

    def test_a_subnormal_resistor_in_a_flows_netlist(self):
        result, missed, gate_fail, lines = call(self, quiet, run_fake, claimed=True, extra=["R9 x y 4.9e-324"])
        f = fails(lines)
        self.assertEqual(len(f), 1, f)
        self.assertTrue(f[0].startswith("fake on ihp-sg13g2, plate_large: refused: "), f[0])
        self.assertTrue(f[0].endswith("line 3: '4.9e-324' is not a normal positive number: below 2.23e-308, the least a float holds at full precision"), f[0])

    def test_effective_r_never_gives_a_value_not_finite_and_positive(self):
        for res in ([("a", "b", 4.9e-324)], [("a", "m", 4.9e-324), ("m", "b", 1.0)], [("a", "b", 4.9e-324), ("a", "b", 1.0)]):
            with self.subTest(res=res):
                try:
                    r = strict.effective_r(res, "a", "b")
                except strict.Unsolved as exc:
                    self.assertIn("one the solve cannot hold to its tolerance", str(exc))
                else:
                    self.fail("effective_r gave %r" % r)

    def test_a_large_resistance_is_its_figure(self):
        for res, want in (([("a", "b", 1e40)], 1e40), ([("a", "m", 1e40), ("m", "b", 1e40)], 2e40)):
            with self.subTest(res=res):
                r = strict.effective_r(res, "a", "b")
                self.assertTrue(r is not None and abs(r / want - 1) < 1e-12, r)

    def test_a_large_resistance_in_a_flows_netlist_is_the_resistance_line(self):
        result, missed, gate_fail, lines = call(self, quiet, run_fake, claimed=True, r=1e38)
        said = [t for t in fails(lines) if t.startswith("fake on ihp-sg13g2 (b) wire R: ")]
        self.assertEqual(len(said), 1, lines)
        self.assertFalse([t for t in fails(lines) if "no resistor path" in t], lines)

    def test_a_network_the_solve_cannot_hold(self):
        try:
            strict.effective_r([("a", "m", 1e300), ("m", "b", 1e-300)], "a", "b")
        except strict.Unsolved as exc:
            self.assertIn("is one the solve cannot hold to its tolerance (a pivot of", str(exc))
        else:
            self.fail("solved")

    def test_no_path_is_none(self):
        self.assertIsNone(strict.effective_r([("a", "m", 1.0)], "a", "b"))


class Sizes(unittest.TestCase):
    """GX8, E: a netlist's bytes, lines and nodes, each limited by authority.json numbers; past a limit, refused by name
    before the work; a MemoryError is a refusal by name."""

    def write(self, text):
        fd, p = tempfile.mkstemp(prefix="gx_size_")
        os.close(fd)
        self.addCleanup(os.remove, p)
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        return p

    NET = ".subckt pair p n\nC0 p n 1f\n.ends\n"        # 3 lines

    def test_bytes_both_sides(self):
        p = self.write(self.NET)
        size = len(self.NET.encode("utf-8"))
        self.assertEqual(os.path.getsize(p), size)
        call(self, strict.read_rc_netlist, p, "pair", ["p", "n"], max_bytes=size)
        self.assertEqual(refused(self, strict.read_rc_netlist, p, "pair", ["p", "n"], max_bytes=size - 1),
                         "%s is %d bytes, more than the %d the gate reads (authority.json numbers.netlist_max_bytes)" % (p, size, size - 1))

    def test_lines_both_sides(self):
        p = self.write(self.NET)
        call(self, strict.read_rc_netlist, p, "pair", ["p", "n"], max_lines=3)
        self.assertEqual(refused(self, strict.read_rc_netlist, p, "pair", ["p", "n"], max_lines=2),
                         "%s has more than the 2 lines the gate reads (authority.json numbers.netlist_max_lines)" % p)

    def test_nodes_both_sides(self):
        res = [("a", "m", 1.0), ("m", "b", 1.0)]
        self.assertEqual(strict.effective_r(res, "a", "b", max_nodes=3), 2.0)
        try:
            strict.effective_r(res, "a", "b", max_nodes=2)
        except strict.Unsolved as exc:
            self.assertEqual(str(exc), "the resistor network joined to 'a' has 3 nodes, more than the 2 the gate solves (authority.json numbers.netlist_max_nodes)")
        else:
            self.fail("solved past the limit")

    def test_memory_error_is_a_refusal(self):
        p = self.write(self.NET)
        old = strict.io.open

        def no_memory(*a, **k):
            raise MemoryError()
        strict.io.open = no_memory
        try:
            self.assertEqual(refused(self, strict.read_rc_netlist, p, "pair", ["p", "n"]), "%s could not be held in memory" % p)
            self.assertIn("cannot be read as JSON: MemoryError", refused(self, strict.load_json, p))
        finally:
            strict.io.open = old

    def test_the_gate_gives_its_limits(self):
        with Numbers(netlist_max_lines=2):
            result, missed, gate_fail, lines = call(self, quiet, run_fake, claimed=True)
        self.assertTrue([t for t in fails(lines) if t.endswith("has more than the 2 lines the gate reads (authority.json numbers.netlist_max_lines)")], lines)
        with Numbers(netlist_max_bytes=1000):
            result, missed, gate_fail, lines = call(self, quiet, run_fake, claimed=True, extra=["* " + "x" * 1000])
        self.assertTrue([t for t in fails(lines) if "more than the 1000 the gate reads (authority.json numbers.netlist_max_bytes)" in t], lines)
        with Numbers(netlist_max_nodes=2):
            result, missed, gate_fail, lines = call(self, quiet, run_fake, claimed=True)
        self.assertIn("fake on ihp-sg13g2: the resistor network joined to 'a' has 3 nodes, more than the 2 the gate solves "
                      "(authority.json numbers.netlist_max_nodes)", fails(lines))


class AuthorityStrict(unittest.TestCase):
    """GX8, C.1: authority.json is read by the strict reader; its refusal is a FAIL by name."""

    def test_a_number_beyond_a_float_in_the_authority(self):
        tmp = tempfile.mkdtemp(prefix="gx_auth_")
        self.addCleanup(shutil.rmtree, tmp, True)
        skip = shutil.ignore_patterns("__pycache__", "controls", "*.pyc")
        shutil.copytree(GATE, os.path.join(tmp, "calib", "gate"), ignore=skip)
        shutil.copytree(os.path.join(ROOT, "spec"), os.path.join(tmp, "spec"), ignore=skip)
        path = os.path.join(tmp, "calib", "gate", "authority.json")
        with io.open(path, encoding="utf-8") as f:
            text = f.read()
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text.replace("{", '{"zz_big": 1%s, ' % ("0" * 400), 1))
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(tmp, "calib", "gate", "check.py"), "--only", "inputs"],
                           cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        out = p.stdout.decode("utf-8", "replace").replace("\r\n", "\n").rstrip("\n").split("\n")
        self.assertEqual(p.returncode, 1, out)
        self.assertEqual(out[-1], "GATE X: NOT PASSED", out)
        self.assertTrue([l for l in out if l.startswith("FAIL    lines    ") and "authority.json" in l and "is beyond what a float holds" in l], out)


class WX7Breaks(unittest.TestCase):
    """GX8, F: WX7's breaks that no test caught, each now caught here by assertion."""

    def test_not_offered_not_a_list(self):
        for not_offered in (3, "x", None, {"a": 1}):
            with self.subTest(not_offered=not_offered):
                fd, p = tempfile.mkstemp(prefix="gx_offers_")
                os.close(fd)
                self.addCleanup(os.remove, p)
                with open(p, "w") as f:
                    f.write(json.dumps({"offers": [], "not_offered": not_offered}))
                self.assertIn("each a list", refused(self, check.read_offers, p))

    def targets(self):
        return json.loads(json.dumps(TARGETS))

    def test_rests_on_extra_key_and_text(self):
        for why, change in (("an extra key", lambda r: r.__setitem__("spare_within_percent", "a reason")),
                            ("a blank reason", lambda r: r.__setitem__("wire_within_percent", "   ")),
                            ("a number for a reason", lambda r: r.__setitem__("wire_within_percent", 5)),
                            ("a list for a reason", lambda r: r.__setitem__("wire_within_percent", ["a"]))):
            with self.subTest(why=why):
                t = self.targets()
                change(t["pass_lines"]["X"]["rests_on"])
                self.assertIn("rests_on must give a reason, as text, for exactly", refused(self, check.Lines, t, AUTH))

    def test_wire_against_by_kit_shape(self):
        for by_kit in ([], "sky130A", 3, [["sky130A", "field_solve"]]):
            with self.subTest(by_kit=by_kit):
                t = self.targets()
                t["pass_lines"]["X"]["wire_against_by_kit"] = by_kit
                self.assertIn("wire_against_by_kit must be an object of kit to reference", refused(self, check.Lines, t, AUTH))
        t = self.targets()
        t["pass_lines"]["X"]["wire_against_by_kit"] = {"sky130A": ["field_solve"]}
        self.assertIn("pass_lines.X.wire_against_by_kit gives", refused(self, check.Lines, t, AUTH))

    def test_a_figure_missing_on_the_copy_is_named(self):
        """stage's ValueError: a figure the netlist with the changed copies does not give is a Stops by name."""
        result, missed, gate_fail, lines = call(self, quiet, run_fake, no_r_on_copy=True)
        f = fails(lines)
        self.assertEqual(f, ["fake on ihp-sg13g2 control: the control could not go on: the figures of the extraction with the changed copies: "
                             "the netlist of wire_r has no resistor path between 'a' and 'b'"])

    def test_a_file_the_gate_cannot_write_is_named(self):
        """stage's OSError: its words."""
        result, missed, gate_fail, lines = call(self, quiet, run_fake, block_changed=True)
        f = fails(lines)
        self.assertEqual(len(f), 1, f)
        self.assertTrue(f[0].startswith("fake on ihp-sg13g2 control: the control could not go on: the gate's changed copy of the extraction files: "
                                        "a file could not be read or written: "), f[0])

    def test_the_harness_patterns_on_real_output(self):
        """breaks.py's patterns on what unittest itself prints: a failure, an error, both, neither, and a failing subtest."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("gx_breaks_patterns", os.path.join(HERE, "breaks.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        body = {"fail": "        self.assertEqual(1, 2)\n", "error": "        raise KeyError('x')\n", "pass": "        pass\n",
                "subfail": "        for i in (1, 2):\n            with self.subTest(i=i):\n                self.assertEqual(i, 1)\n"}
        for case, kinds, want_failed, want_errored in (
                ("a failure", ("fail", "pass"), ["t0"], []), ("an error", ("error", "pass"), [], ["t0"]),
                ("both", ("fail", "error"), ["t0"], ["t1"]), ("neither", ("pass", "pass"), [], []),
                ("a failing subtest", ("subfail", "pass"), ["t0"], [])):
            with self.subTest(case=case):
                tmp = tempfile.mkdtemp(prefix="gx_pat_")
                self.addCleanup(shutil.rmtree, tmp, True)
                os.makedirs(os.path.join(tmp, "calib", "gate", "tests"))
                for pkg in (("calib", "gate"), ("calib", "gate", "tests")):
                    io.open(os.path.join(tmp, *(pkg + ("__init__.py",))), "w").close()
                with io.open(os.path.join(tmp, "calib", "gate", "tests", "test_pat.py"), "w", encoding="utf-8") as f:
                    f.write("import unittest\n\n\nclass P(unittest.TestCase):\n" + "".join(
                        "    def test_t%d(self):\n%s" % (i, body[k]) for i, k in enumerate(kinds)))
                rc, out, seen, failed, errored, ran = mod.run_tests(tmp)
                self.assertTrue(ran.startswith("Ran 2 tests in "), out)
                self.assertEqual(len(seen), 2, out)
                self.assertEqual([x.rsplit("_", 1)[1] for x in failed], want_failed, out)
                self.assertEqual([x.rsplit("_", 1)[1] for x in errored], want_errored, out)


# ------------------------------------------------------------------ GX9

def fake_proc(entries):
    """A directory laid out as /proc for group_members: entries are (pid, state, process group, session)."""
    d = tempfile.mkdtemp(prefix="gx_proc_")
    os.makedirs(os.path.join(d, "self"))
    os.makedirs(os.path.join(d, "sys"))           # a name that is not a pid
    for pid, state, pgrp, sid in entries:
        os.makedirs(os.path.join(d, str(pid)))
        with open(os.path.join(d, str(pid), "stat"), "w") as f:
            # a command name with a space and a ')' in it, as /proc allows
            f.write("%d (sl ep) x) %s 1 %d %d 0 -1 4194560 0 0\n" % (pid, state, pgrp, sid))
    return d


class Members9(unittest.TestCase):
    """GX9, A.1: a process counts when its process group OR its session is the flow's; a zombie is not counted; one
    in a session of its own (setsid) is not seen. The cases beside group_members' rule:
    101 group 100 session 100 (the flow's own child): counted; 102 group 102 session 100 (left the group by setpgid,
    stayed in the session): counted; 105 group 100 session 7 (the group, another session): counted;
    103 zombie, group and session 100: not counted; 104 group 104 session 104 (setsid): not counted;
    106 group 7 session 7: not counted."""

    def test_by_group_or_session_not_zombies(self):
        d = fake_proc([(101, "S", 100, 100), (102, "S", 102, 100), (103, "Z", 100, 100), (104, "S", 104, 104),
                       (105, "R", 100, 7), (106, "S", 7, 7)])
        self.addCleanup(shutil.rmtree, d, True)
        old, check.PROC = check.PROC, d
        try:
            got = sorted(check.group_members(100))
        finally:
            check.PROC = old
        self.assertEqual(got, [101, 102, 105])

    def ending(self, members_seq, wait=0.3):
        """end_group with group_members giving each list of members_seq in turn (the last one again and again),
        signals recorded and not sent. Returns (count, the FAIL texts, the pids signalled one by one)."""
        seq = list(members_seq)
        sent, groups = [], []

        def members(pgid):
            return list(seq.pop(0) if len(seq) > 1 else seq[0])
        olds = (check.group_members, check.kill_pid, check.kill_group, check.END_WAIT_S)
        check.group_members, check.kill_pid, check.kill_group, check.END_WAIT_S = members, sent.append, groups.append, wait
        del check.LINES[:]
        try:
            n = quiet(check.end_group, 100, "flow.py offers")
        finally:
            check.group_members, check.kill_pid, check.kill_group, check.END_WAIT_S = olds
        lines = list(check.LINES)
        del check.LINES[:]
        return n, fails(lines), sent, groups

    def test_each_is_ended_by_its_own_pid_and_named(self):
        n, f, sent, groups = self.ending([[100, 102], [102], []])
        self.assertEqual(n, 2)
        self.assertEqual(f, ["flow.py offers left 2 processes running in its group, its session or below the gate (pid 100, 102); the gate "
                             "ended them: a flow that leaves a process behind has not passed"])
        self.assertIn(102, sent)            # the one that left the group, signalled by its pid
        self.assertEqual(groups[0], 100)

    def test_the_second_fail_is_reached(self):
        n, f, sent, groups = self.ending([[102]], wait=0.3)
        self.assertEqual(n, 1)
        self.assertEqual(len(f), 2, f)          # by assertion, before f[1] is read (an IndexError is no catch)
        self.assertEqual(f[1], "flow.py offers: 1 process of its group, its session or below the gate still ran 0 s after the gate ended them (pid 102)")

    def test_closing_ends_what_is_recorded(self):
        seen = []
        olds = (check.end_group, list(check.GROUPS))
        check.end_group = lambda pgid, what: seen.append((pgid, what))
        check.GROUPS[:] = [(100, "a.py offers"), (200, "a.py files")]
        try:
            quiet(check.closing)
        finally:
            check.end_group = olds[0]
            check.GROUPS[:] = olds[1]
        self.assertEqual(seen, [(100, "a.py offers"), (200, "a.py files"), (check.BELOW, "a process below the gate")])


LEAVES9 = r'''
import json, os, subprocess, sys, time
mode = sys.argv[3]
if mode == "child_setpgid":
    # a child that leaves the flow's group (a group of its own) and stays in its session
    subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"], process_group=0)
elif mode == "block":
    # the signal tests: a child left sleeping and the flow itself blocked in a sleep; the pids written for the test
    c = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"])
    with open(os.path.join(os.environ["GX_SIG_DIR"], "pids.tmp"), "w") as f:
        f.write("%d %d" % (os.getpid(), c.pid))
    os.rename(os.path.join(os.environ["GX_SIG_DIR"], "pids.tmp"), os.path.join(os.environ["GX_SIG_DIR"], "pids"))
    time.sleep(600)
json.dump({}, open(sys.argv[2], "w"))
'''


def gone(pid):
    """The process is not running: no /proc entry, or a zombie."""
    try:
        with open("/proc/%d/stat" % pid) as f:
            st = f.read()
    except OSError:
        return True
    return st[st.rindex(")") + 2:].split()[0] == "Z"


@unittest.skipUnless(sys.platform.startswith("linux"), "process groups, sessions and signals: run these tests in the image")
class Leftovers9(unittest.TestCase):
    """GX9, A.1 and A.2, with real processes: a child that left the flow's group by setpgid is ended and named; on
    SIGTERM, SIGHUP and SIGINT the gate ends every group it started, prints no verdict and exits 128 + the signal."""

    def test_a_child_that_left_by_setpgid(self):
        tmp = tempfile.mkdtemp(prefix="gx_leaves9_")
        self.addCleanup(shutil.rmtree, tmp, True)
        script = os.path.join(tmp, "leaves.py")
        with open(script, "w") as f:
            f.write(LEAVES9)
        del check.LINES[:]
        try:
            quiet(check.run_part_process, script, ["offers", "out.json", "child_setpgid"], os.path.join(tmp, "work"), "out.json", timeout=60)
            said = None
        except check.FlowError as exc:
            said = str(exc)
        pgid = check.GROUPS[-1][0]
        lines = list(check.LINES)
        del check.LINES[:]
        self.assertEqual(said, "leaves.py offers left processes running after it returned; the gate ended them")
        f = fails(lines)
        self.assertEqual(len(f), 1, f)
        self.assertTrue(f[0].startswith("leaves.py offers left 1 process running in its group, its session or below the gate (pid "), f[0])
        self.assertEqual(check.group_members(pgid), [])

    def signalled(self, sig):
        tmp = tempfile.mkdtemp(prefix="gx_sig_")
        self.addCleanup(shutil.rmtree, tmp, True)
        script = os.path.join(tmp, "flow.py")
        with open(script, "w") as f:
            f.write(LEAVES9.replace('mode = sys.argv[3]', 'mode = "block" if sys.argv[1] == "offers" else "none"'))
        env = dict(os.environ, GX_SIG_DIR=tmp)
        p = subprocess.Popen([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--flow", script,
                              "--passed", os.path.join(GATE, "stubs", "pass_passed.json"),
                              "--ring", os.path.join(GATE, "stubs", "pass_ring.py"), "--seed", "25", "--only", "inputs,extract"],
                             cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
        pids = os.path.join(tmp, "pids")
        t = time.time()
        while not os.path.exists(pids) and time.time() - t < 300 and p.poll() is None:
            time.sleep(0.1)
        if not os.path.exists(pids):
            p.kill()
            self.fail("the flow did not start: %s" % p.communicate()[0].decode("utf-8", "replace")[-2000:])
        flow, child = (int(x) for x in open(pids).read().split())
        os.kill(p.pid, sig)
        out = p.communicate(timeout=120)[0].decode("utf-8", "replace")
        t = time.time()
        while not (gone(flow) and gone(child)) and time.time() - t < 5:
            time.sleep(0.05)
        return p.returncode, out, flow, child

    def check_signal(self, sig):
        rc, out, flow, child = self.signalled(sig)
        self.assertEqual(rc, 128 + sig, out)
        self.assertEqual([l for l in out.splitlines() if l.startswith("GATE X:")], [], out)
        self.assertTrue(gone(flow), "the flow %d still runs after the gate is gone" % flow)
        self.assertTrue(gone(child), "the flow's child %d still runs after the gate is gone" % child)
        self.assertIn("left 2 processes running in its group, its session or below the gate", out)

    def test_sigterm(self):
        self.check_signal(signal.SIGTERM)

    def test_sighup(self):
        self.check_signal(signal.SIGHUP)

    def test_sigint(self):
        self.check_signal(signal.SIGINT)


PLANTED = "#!/bin/sh\ntouch %s/%s\n"


class Programs9(unittest.TestCase):
    """GX9, C: each program the gate starts by name (magic, FasterCap, ngspice) is found once on PATH as an absolute
    path before any flow; a program whose file or a directory above it, as found or as resolved, this user can write
    is a FAIL by name and the gate stops before starting any; every start is by the path found."""

    def test_the_programs_are_these(self):
        self.assertEqual(check.PROGRAMS, ("magic", "FasterCap", "ngspice"))

    @unittest.skipUnless(sys.platform.startswith("linux"), "a symbolic link: run in the image")
    def test_writable_above_as_found_and_as_resolved(self):
        tmp = os.path.realpath(tempfile.mkdtemp(prefix="gx_above_"))
        self.addCleanup(shutil.rmtree, tmp, True)
        os.makedirs(os.path.join(tmp, "found", "bin"))
        os.makedirs(os.path.join(tmp, "real", "bin"))
        target = os.path.join(tmp, "real", "bin", "magic")
        open(target, "w").close()
        link = os.path.join(tmp, "found", "bin", "magic")
        os.symlink(target, link)
        # (what this user may write, the first writable writable_above gives): the file as found, a directory above
        # it as found, the file as resolved, a directory above it as resolved, nothing
        real = check.can_write             # replaced for each case and put back
        try:
            for writable, first in (([link], link), ([os.path.join(tmp, "found")], os.path.join(tmp, "found")),
                                    ([target], target), ([os.path.join(tmp, "real")], os.path.join(tmp, "real")), ([], None)):
                with self.subTest(writable=writable):
                    allowed = {os.path.normpath(w) for w in writable}
                    check.can_write = lambda p, allowed=allowed: os.path.normpath(p) in allowed
                    self.assertEqual(check.writable_above(link), first)
        finally:
            check.can_write = real

    @unittest.skipUnless(sys.platform.startswith("linux") and hasattr(os, "geteuid") and os.geteuid() != 0,
                         "a program planted where this user can write: run in the image, not as root")
    def test_a_planted_program_first_on_path_stops_the_gate(self):
        tmp = tempfile.mkdtemp(prefix="gx_prog_")
        self.addCleanup(shutil.rmtree, tmp, True)
        bin_, marks = os.path.join(tmp, "bin"), os.path.join(tmp, "marks")
        os.makedirs(bin_)
        os.makedirs(marks)
        for name in check.PROGRAMS:
            with open(os.path.join(bin_, name), "w") as f:
                f.write(PLANTED % (marks, name))
            os.chmod(os.path.join(bin_, name), 0o755)
        # FasterCap's file at mode 555: still this user's own, so the file itself is named (GX10: ownership counts)
        os.chmod(os.path.join(bin_, "FasterCap"), 0o555)
        env = dict(os.environ, PATH=bin_ + os.pathsep + os.environ.get("PATH", ""))
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--only", "passed"], cwd=ROOT,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, timeout=600)
        out = p.stdout.decode("utf-8", "replace")
        self.assertEqual(sorted(os.listdir(marks)), [], out)            # none of them ran
        self.assertEqual(p.returncode, 1, out)
        self.assertEqual(out.rstrip("\n").split("\n")[-1], "GATE X: NOT PASSED", out)
        for name, first in (("magic", os.path.join(bin_, "magic")), ("FasterCap", os.path.join(bin_, "FasterCap")), ("ngspice", os.path.join(bin_, "ngspice"))):
            self.assertIn("FAIL    gate     the program '%s' the gate starts was found at %s, and %s is writable by this user"
                          % (name, os.path.join(bin_, name), first), out)
        self.assertNotIn("        magic: ", out)          # no version was asked of any
        self.assertIn("FAIL    gate     PATH entry %s can be written or made by this user (the entry itself)" % bin_, out)

    def test_the_solve_starts_the_path_given(self):
        seen = []

        def run(args, **k):
            seen.append(args[0])
            raise RuntimeError("stopped here")
        old, old_write = check.fieldsolve.subprocess.run, check.fieldsolve.write_input
        check.fieldsolve.subprocess.run = run
        check.fieldsolve.write_input = lambda *a: []
        tmp = tempfile.mkdtemp(prefix="gx_solve9_")
        self.addCleanup(shutil.rmtree, tmp, True)
        try:
            for program in ("/as/found/FasterCap", "FasterCap", None):
                with self.subTest(program=program):
                    try:
                        check.fieldsolve.solve({"halfwidth": 30.0, "layers": []}, [], tmp, 0.01, 5, program)
                    except RuntimeError as exc:
                        said = str(exc)
                    else:
                        self.fail("solve did not stop")
                    if program == "/as/found/FasterCap":
                        self.assertEqual(said, "stopped here")
                    else:
                        self.assertTrue(said.startswith("FasterCap is started only by an absolute path"), said)
        finally:
            check.fieldsolve.subprocess.run = old
            check.fieldsolve.write_input = old_write
        self.assertEqual(seen, ["/as/found/FasterCap"])


class Bounds9(unittest.TestCase):
    """GX9, B and D: the cases WX8's breaks showed missing, each beside the code's rule."""

    def test_normal_min_itself_and_the_float_below(self):
        # strict.spice_value: abs(v) < NORMAL_MIN refused; NORMAL_MIN itself taken; the float just below refused
        self.assertEqual(call(self, strict.spice_value, "2.2250738585072014e-308"), sys.float_info.min)
        for tok in ("2.225073858507201e-308", "-2.225073858507201e-308"):
            with self.subTest(tok=tok):
                with self.assertRaises(ValueError) as cm:
                    strict.spice_value(tok, signed=True)
                self.assertIn("is not a normal number", str(cm.exception))
        self.assertEqual(call(self, strict.spice_value, "-2.2250738585072014e-308", signed=True), -sys.float_info.min)

    def test_signed_values_below_a_floats_range(self):
        # GX9, D: signed or not, a value written with a digit not 0 that float() takes to 0 is refused; 0 is 0
        for tok, signed in (("1e-400", True), ("-1e-400", True), ("1e-330", True), ("1e-324a", True), ("1e-400", False)):
            with self.subTest(tok=tok, signed=signed):
                with self.assertRaises(ValueError) as cm:
                    strict.spice_value(tok, signed=signed)
                self.assertTrue("below a float's range" in str(cm.exception) or "not a positive finite value" in str(cm.exception),
                                str(cm.exception))
        for tok in ("0", "0.0", "-0", "0e5", ".0"):
            with self.subTest(tok=tok):
                self.assertEqual(strict.spice_value(tok, signed=True), 0.0)

    def test_a_resistor_written_the_other_way(self):
        # the neighbour list is built both ways: a and b reached through resistors written b-to-a
        self.assertEqual(strict.effective_r([("m", "a", 1.0), ("b", "m", 1.0)], "a", "b"), 2.0)
        self.assertEqual(strict.effective_r([("a", "m", 1.0), ("b", "m", 1.0)], "a", "b"), 2.0)

    def test_the_pivot_on_both_sides(self):
        # PIVOT_RELATIVE 1e-12 of the largest conductance: a series of 1 and r ohm has a least pivot about 1/r of it
        for r, solved in ((1e6, True), (5e11, True), (2e12, False)):
            with self.subTest(r=r):
                if solved:
                    v = call(self, strict.effective_r, [("a", "m", 1.0), ("m", "b", r)], "a", "b")
                    self.assertLess(abs(v - (1 + r)) / (1 + r), 1e-4 if r > 1e9 else 1e-9)
                else:
                    with self.assertRaises(strict.Unsolved):
                        strict.effective_r([("a", "m", 1.0), ("m", "b", r)], "a", "b")

    def entry(self, v):
        return {"value": v, "why": "a", "measured": "b"}

    def test_a_whole_number_key_written_as_a_float(self):
        # decided (GX9, B): refused; a float key written whole is taken, as a float
        for k, v in (("flow_process_timeout_s", 60.0), ("netlist_max_nodes", 1000.0), ("tool_probe_timeout_s", 2.0)):
            with self.subTest(key=k, value=v):
                a = json.loads(json.dumps(AUTH))
                a["numbers"][k] = self.entry(v)
                self.assertIn("numbers.%s has no 'value' that is a finite whole number written whole (2, not 2.0)" % k,
                              refused(self, check.numbers_of, a))
        a = json.loads(json.dumps(AUTH))
        a["numbers"]["field_solve_halfwidth_um"] = self.entry(30)
        got = check.numbers_of(a)["field_solve_halfwidth_um"]
        self.assertEqual(got, 30.0)
        self.assertIs(type(got), float)

    def test_foreign_modules_as_named_and_as_resolved(self):
        tmp = os.path.realpath(tempfile.mkdtemp(prefix="gx_halves_"))
        self.addCleanup(shutil.rmtree, tmp, True)
        py, out = os.path.join(tmp, "py"), os.path.join(tmp, "out")
        os.makedirs(py)
        os.makedirs(out)
        for f in ("target.py", "plain.py"):
            open(os.path.join(out, f), "w").close()
        open(os.path.join(py, "target2.py"), "w").close()

        def mod(name, f):
            m = types.ModuleType(name)
            m.__file__ = f
            return m
        try:
            os.symlink(os.path.join(out, "target.py"), os.path.join(py, "named.py"))      # Debian's sitecustomize
            os.symlink(os.path.join(py, "target2.py"), os.path.join(out, "resolved.py"))  # a link into Python's dir
        except (OSError, NotImplementedError):
            self.skipTest("no symbolic links here")
        old = check.PYTHON_DIRS
        check.PYTHON_DIRS = (py,)
        try:
            got = check.foreign_modules({"named": mod("named", os.path.join(py, "named.py")),
                                         "resolved": mod("resolved", os.path.join(out, "resolved.py")),
                                         "plain": mod("plain", os.path.join(out, "plain.py"))})
        finally:
            check.PYTHON_DIRS = old
        self.assertEqual(got, [("plain", os.path.join(out, "plain.py"))])

    @unittest.skipUnless(sys.platform.startswith("linux"), "the image's sitecustomize")
    def test_the_images_sitecustomize_link(self):
        m = sys.modules.get("sitecustomize")
        if m is None or not getattr(m, "__file__", None) or not os.path.islink(m.__file__):
            self.skipTest("no sitecustomize that is a link here")
        self.assertNotEqual(os.path.realpath(m.__file__), os.path.abspath(m.__file__))
        self.assertEqual(check.foreign_modules({"sitecustomize": m}), [])


class Harness9(unittest.TestCase):
    """GX9, B: the harness counts three ways: caught by a test's own assertion; only by an error or a test that
    vanished; missed."""
    load = Harness.load
    run_harness = Harness.run_harness
    GOOD = Harness.GOOD

    def test_a_vanished_test_is_not_a_catch(self):
        brk = [("b", "f.txt", "x\n", "y\n")]
        rc, kept, said = self.run_harness(self.GOOD, (1, "test_x (a.B.test_x) ... ok\nRan 1 test\n\nOK", {"a.B.test_x"},
                                                      [], [], "Ran 1 test"), brk)
        self.assertEqual(rc, 1)
        self.assertEqual(said[-2:], ["%-36s NOT CAUGHT: caught only by an error, a vanished test or a failure not a test's own; vanished, not a catch: B.test_y" % "b",
                                     "breaks: 0 of 1 caught by a test's own assertion; 1 only by an error, a vanished test or a failure not a test's own; 0 do not compile; 0 missed"])

    def test_a_missed_break_is_counted(self):
        brk = [("b", "f.txt", "x\n", "y\n")]
        rc, kept, said = self.run_harness(self.GOOD, self.GOOD, brk)
        self.assertEqual(rc, 1)
        self.assertEqual(said[-2:], ["%-36s NOT CAUGHT" % "b",
                                     "breaks: 0 of 1 caught by a test's own assertion; 0 only by an error, a vanished test or a failure not a test's own; 0 do not compile; 1 missed"])


def fake_proc10(entries):
    """A directory laid out as /proc for group_members, with parents: entries are (pid, state, group, session,
    parent)."""
    d = tempfile.mkdtemp(prefix="gx_proc10_")
    os.makedirs(os.path.join(d, "self"))
    for pid, state, pgrp, sid, parent in entries:
        os.makedirs(os.path.join(d, str(pid)))
        with open(os.path.join(d, str(pid), "stat"), "w") as f:
            f.write("%d (a) b) %s %d %d %d 0 -1 4194560 0 0\n" % (pid, state, parent, pgrp, sid))
    return d


BELOW10 = r'''
import json, os, sys
sys.path.insert(0, sys.argv[1])
import check
reaper = check.become_subreaper()
del check.LINES[:]
try:
    check.run_part_process(sys.argv[2], ["offers", "out.json", "escape"], sys.argv[3], "out.json", timeout=60)
    said = None
except check.FlowError as exc:
    said = str(exc)
print(json.dumps({"reaper": reaper, "said": said, "lines": check.LINES, "after": check.group_members(check.GROUPS[-1][0])}))
'''

ESCAPE10 = r'''
import json, os, sys, time
if sys.argv[3] == "escape":
    # a child that leaves the session (setsid), starts a grandchild and ends: the grandchild is an orphan in a
    # session of its own, in neither the flow's group nor its session
    if os.fork() == 0:
        os.setsid()
        if os.fork() == 0:
            time.sleep(600)
            os._exit(0)
        os._exit(0)
    os.wait()
json.dump({}, open(sys.argv[2], "w"))
'''

STATUS10 = r'''
import json, sys
masks = {}
for line in open("/proc/self/status"):
    k, _, v = line.partition(":")
    if k in ("SigBlk", "SigIgn"):
        masks[k] = int(v.strip(), 16)
json.dump(masks, open(sys.argv[2], "w"))
'''


class _Exit(Exception):
    pass


class Members10(unittest.TestCase):
    """GX10, B.2: a process counts when its group or session is the flow's, or when its line of parents reaches the
    gate (below); never the gate itself, never a zombie. The cases beside group_members' rule, the gate being 50:
    201 (group 201, session 201, parent 50: a child of the gate in a session of its own): counted by descent;
    202 (202, 202, parent 201: its child): counted by descent; 203 (zombie, parent 50): not counted;
    204 (204, 204, parent 1): not counted; 205 (group 100, session 7, parent 1): counted by group for 100 only;
    206 and 207 (each the other's parent): not counted, and the walk ends; 50 (the gate): never counted."""

    def members(self, pgid):
        d = fake_proc10([(50, "S", 50, 50, 1), (201, "S", 201, 201, 50), (202, "S", 202, 202, 201), (203, "Z", 203, 203, 50),
                         (204, "S", 204, 204, 1), (205, "R", 100, 7, 1), (206, "S", 206, 206, 207), (207, "S", 207, 207, 206)])
        self.addCleanup(shutil.rmtree, d, True)
        old, check.PROC = check.PROC, d
        try:
            return call(self, check.group_members, pgid, 50)
        finally:
            check.PROC = old

    def test_by_descent(self):
        self.assertEqual(self.members(check.BELOW), [201, 202])
        self.assertEqual(self.members(100), [201, 202, 205])
        self.assertEqual(self.members(50), [201, 202])          # the gate's own id: never the gate itself

    def test_kill_group_never_below_or_zero(self):
        sent = []
        old = os.killpg
        os.killpg = lambda g, s: sent.append((g, s))
        try:
            for g in (check.BELOW, 0, -5, 7):
                check.kill_group(g)
        finally:
            os.killpg = old
        self.assertEqual(sent, [(7, 9)])

    @unittest.skipUnless(sys.platform.startswith("linux"), "a real process: run in the image")
    def test_kill_pid_is_sigkill(self):
        p = subprocess.Popen([sys.executable, "-I", "-c", "import signal, sys, time\nsignal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
                              "print('ready', flush=True)\ntime.sleep(600)"], stdout=subprocess.PIPE)
        self.addCleanup(lambda: p.poll() is None and p.kill())
        self.assertEqual(p.stdout.readline().strip(), b"ready")
        check.kill_pid(p.pid)
        try:
            rc = p.wait(timeout=30)
        except subprocess.TimeoutExpired:
            rc = None
        self.assertEqual(rc, -9)                 # a process that ignores SIGTERM is ended all the same

    @unittest.skipUnless(sys.platform.startswith("linux"), "a session left by setsid: run in the image")
    def test_a_process_that_left_the_session_is_found_below_the_gate(self):
        tmp = tempfile.mkdtemp(prefix="gx_below10_")
        self.addCleanup(shutil.rmtree, tmp, True)
        script, runner = os.path.join(tmp, "escape.py"), os.path.join(tmp, "runner.py")
        with open(script, "w") as f:
            f.write(ESCAPE10)
        with open(runner, "w") as f:
            f.write(BELOW10)
        p = subprocess.run([sys.executable, "-I", "-B", runner, GATE, script, os.path.join(tmp, "work")], cwd=ROOT,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        out = p.stdout.decode("utf-8", "replace")
        self.assertEqual(p.returncode, 0, out)
        got = json.loads(out.strip().split("\n")[-1])
        self.assertTrue(got["reaper"], out)
        self.assertEqual(got["said"], "escape.py offers left processes running after it returned; the gate ended them", out)
        f = [t for m, _, t in got["lines"] if m == "FAIL"]
        self.assertEqual(len(f), 1, f)
        self.assertTrue(f[0].startswith("escape.py offers left 1 process running in its group, its session or below the gate (pid "), f[0])
        self.assertEqual(got["after"], [])


class Signals10(unittest.TestCase):
    """GX10, B.3: the ending signals are blocked from before a flow starts until its group is recorded, unblocked in
    the gate after, and in the flow before it runs; the flow's ending signals and SIGQUIT are its defaults even when
    the gate's are ignored; the handler ends every group and what is below the gate, and exits 128 + the signal."""

    def test_the_handler_ends_every_group_and_what_is_below(self):
        seen = []
        olds = (check.end_group, list(check.GROUPS), os._exit)

        def leave(code):
            raise _Exit(code)
        check.end_group = lambda pgid, what: seen.append((pgid, what))
        check.GROUPS[:] = [(100, "a.py offers"), (200, "a.py files")]
        os._exit = leave
        try:
            with self.assertRaises(_Exit) as cm:
                quiet(check.on_ending_signal, 15, None)
        finally:
            check.end_group, os._exit = olds[0], olds[2]
            check.GROUPS[:] = olds[1]
        self.assertEqual(cm.exception.args, (143,))
        self.assertEqual(seen, [(100, "a.py offers"), (200, "a.py files"), (check.BELOW, "a process below the gate")])

    @unittest.skipUnless(hasattr(signal, "pthread_sigmask"), "signal masks: run in the image")
    def test_the_window_is_closed_and_opened_again(self):
        masks = []
        old = subprocess.Popen

        def popen(*a, **k):
            masks.append(signal.pthread_sigmask(signal.SIG_BLOCK, []))
            raise RuntimeError("stopped here")
        tmp = tempfile.mkdtemp(prefix="gx_window10_")
        self.addCleanup(shutil.rmtree, tmp, True)
        subprocess.Popen = popen
        try:
            with self.assertRaises(RuntimeError):
                check.run_part_process(os.path.join(tmp, "x.py"), ["offers"], os.path.join(tmp, "work"), "out.json", timeout=5)
        finally:
            subprocess.Popen = old
        self.assertEqual(len(masks), 1)
        for s in check.ENDING:
            with self.subTest(signal=s):
                self.assertIn(s, masks[0])                                   # blocked while the flow starts
                self.assertNotIn(s, signal.pthread_sigmask(signal.SIG_BLOCK, []))    # and the gate's own again after

    @unittest.skipUnless(sys.platform.startswith("linux") and hasattr(signal, "SIGQUIT"), "/proc/self/status: run in the image")
    def test_the_flow_starts_with_its_own_signals(self):
        tmp = tempfile.mkdtemp(prefix="gx_status10_")
        self.addCleanup(shutil.rmtree, tmp, True)
        script = os.path.join(tmp, "status.py")
        with open(script, "w") as f:
            f.write(STATUS10)
        old = signal.signal(signal.SIGQUIT, signal.SIG_IGN)          # as the gate gets it under env/run
        try:
            del check.LINES[:]
            out = call(self, quiet, check.run_part_process, script, ["offers", "out.json"], os.path.join(tmp, "work"), "out.json", timeout=60)
        finally:
            signal.signal(signal.SIGQUIT, old)
        with open(out) as f:
            masks = json.load(f)
        for s in check.ENDING + (signal.SIGQUIT,):
            with self.subTest(signal=s):
                self.assertFalse(masks["SigBlk"] & (1 << (s - 1)), "signal %d blocked in the flow" % s)
                self.assertFalse(masks["SigIgn"] & (1 << (s - 1)), "signal %d ignored in the flow" % s)


@unittest.skipUnless(sys.platform.startswith("linux") and hasattr(os, "geteuid") and os.geteuid() != 0,
                     "places this user can and cannot write: run in the image, not as root")
class Programs10(unittest.TestCase):
    """GX10, A: every entry of PATH, the interpreter and the three programs are looked at before the gate starts any
    program, and after it has closed itself; a link is checked where it was found as well as where it points."""

    def tmp(self):
        d = os.path.realpath(tempfile.mkdtemp(prefix="gx_prog10_"))
        self.addCleanup(shutil.rmtree, d, True)
        return d

    def test_find_programs_with_a_link_in_a_place_this_user_can_write(self):
        d = self.tmp()
        os.symlink("/bin/true", os.path.join(d, "FasterCap"))          # a program this user cannot write
        old = dict(check.PROGRAM_PATHS)
        try:
            f = call(self, check.find_programs, d)
            got = dict(check.PROGRAM_PATHS)
        finally:
            check.PROGRAM_PATHS.clear()
            check.PROGRAM_PATHS.update(old)
        self.assertEqual(f, ["the program 'FasterCap' the gate starts was found at %s, and %s is writable by this user: a "
                             "process of the parcel's could have put it there, so the gate does not start it and does not go on"
                             % (os.path.join(d, "FasterCap"), d)])
        self.assertEqual(got, {"FasterCap": os.path.join(d, "FasterCap")})

    def test_fastercap_not_found_is_a_fail_by_name(self):
        d = self.tmp()
        old = dict(check.PROGRAM_PATHS)
        try:
            f = call(self, check.find_programs, d)
        finally:
            check.PROGRAM_PATHS.clear()
            check.PROGRAM_PATHS.update(old)
        self.assertEqual(f, ["the program 'FasterCap' the gate's own field solve starts was not found on PATH, so the gate does not go on"])

    def test_every_entry_of_path(self):
        d = self.tmp()
        link = os.path.join(d, "link")
        os.symlink("/usr/bin", link)
        tail = ", so the gate starts nothing and does not go on"
        made = ("can be written or made by this user (%s): a process of the parcel's could put a program there that a "
                "program the gate starts would find by name" + tail)
        # (the entry, the FAIL it gives): a directory this user can write; one that does not exist and can be made
        # (the first writable above is named); a link in a writable place to a place it cannot write; empty;
        # relative; a place it cannot write
        for entry, want in ((d, "PATH entry %s " % d + made % "the entry itself"),
                            (os.path.join(d, "absent", "bin"), "PATH entry %s " % os.path.join(d, "absent", "bin") + made % d),
                            (link, "PATH entry %s " % link + made % d),
                            ("", "PATH entry '' is not an absolute directory (an empty or relative entry is the working directory, which a process of the parcel's can write)" + tail),
                            ("bin", "PATH entry 'bin' is not an absolute directory (an empty or relative entry is the working directory, which a process of the parcel's can write)" + tail),
                            ("/usr/bin", None)):
            with self.subTest(entry=entry):
                f = call(self, check.path_faults, entry)
                self.assertEqual(f, [want] if want else [])

    def test_the_interpreter(self):
        d = self.tmp()
        py = os.path.join(d, "python3")
        open(py, "w").close()
        old = sys.executable
        sys.executable = py
        try:
            f = call(self, check.path_faults, "/usr/bin")
        finally:
            sys.executable = old
        self.assertEqual(f, ["the interpreter the gate and its flows run on, %s, can be written by this user (%s), so the "
                             "gate starts nothing and does not go on" % (py, py)])

    def test_owned_counts_and_writable_counts(self):
        d = self.tmp()
        os.chmod(d, 0o555)                  # the user's own, not writable by mode: it could make it so
        self.addCleanup(os.chmod, d, 0o755)
        self.assertEqual(check.writable_above(os.path.join(d, "FasterCap")), d)
        # a directory of root's that anyone can write (not this user's own)
        others = [p for p in ("/tmp", "/headless", "/var/tmp") if os.path.isdir(p) and not os.path.islink(p)
                  and os.stat(p).st_uid != os.geteuid() and os.access(p, os.W_OK)]
        self.assertTrue(others, "no directory of another user's that this user can write, to hold the case")
        self.assertEqual(check.writable_above(os.path.join(others[0], "gx_absent_10", "bin")), others[0])

    def test_the_root_is_looked_at(self):
        old = check.can_write
        try:
            for writable, path, first in ((("/",), "/a/b", "/"), ((), "/a/b", None), (("/",), "/", "/")):
                with self.subTest(writable=writable, path=path):
                    check.can_write = lambda p, w=writable: p in w
                    self.assertEqual(check.writable_above(path), first)
        finally:
            check.can_write = old

    def test_the_probes_start_only_what_was_found(self):
        seen = []
        old_run, old = subprocess.run, dict(check.PROGRAM_PATHS)
        subprocess.run = lambda cmd, **k: seen.append(cmd) or subprocess.CompletedProcess(cmd, 0, b"9.9", b"")
        check.PROGRAM_PATHS.clear()
        check.PROGRAM_PATHS["ngspice"] = "/as/found/ngspice"
        try:
            lines = call(self, check.tool_versions)
        finally:
            subprocess.run = old_run
            check.PROGRAM_PATHS.clear()
            check.PROGRAM_PATHS.update(old)
        self.assertEqual([c[0] for c in seen], ["/as/found/ngspice"])       # magic and FasterCap not found: not started
        self.assertEqual(len([l for l in lines if "not found" in l]), 2, lines)

    def gate_with_path(self, first):
        """The gate (--only passed) with first ahead of the PATH it was given; bash and uname planted in the place
        first names (made if absent). Returns (exit, output, the planted programs' marks)."""
        d = self.tmp()
        marks = os.path.join(d, "marks")
        os.makedirs(marks)
        place = os.path.realpath(first) if os.path.islink(first) else first
        os.makedirs(place, exist_ok=True)
        for name in ("bash", "uname", "cut", "env"):
            with open(os.path.join(place, name), "w") as f:
                f.write(PLANTED % (marks, name))
            os.chmod(os.path.join(place, name), 0o755)
        env = dict(os.environ, PATH=first + os.pathsep + os.environ.get("PATH", ""))
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--only", "passed"], cwd=ROOT,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, timeout=600)
        return p.returncode, p.stdout.decode("utf-8", "replace"), sorted(os.listdir(marks))

    def test_a_planted_bash_is_never_started(self):
        # A.3: the first entry of PATH one this user can write; one that is a link to such a place
        d = self.tmp()
        os.makedirs(os.path.join(d, "real"))
        os.symlink(os.path.join(d, "real"), os.path.join(d, "link"))
        for first in (os.path.join(d, "bin"), os.path.join(d, "link")):
            with self.subTest(first=first):
                rc, out, marks = self.gate_with_path(first)
                self.assertEqual(marks, [], out)                  # nothing planted ran
                self.assertEqual(rc, 1, out)
                lines = out.rstrip("\n").split("\n")
                self.assertEqual(lines[-1], "GATE X: NOT PASSED", out)
                self.assertIn("FAIL    gate     PATH entry %s can be written or made by this user" % first, out)
                closed = [i for i, l in enumerate(lines) if "the gate's own process is closed" in l]
                failed = [i for i, l in enumerate(lines) if l.startswith("FAIL    gate     PATH entry")]
                self.assertTrue(closed and failed and closed[0] < failed[0], out)      # closed before it looked
                self.assertNotIn("        magic: ", out)         # no program was started


class Numbers10(unittest.TestCase):
    """GX10, C: the readers' cases WX9's breaks showed missing."""

    def test_a_digit_after_the_first_below_a_floats_range(self):
        for tok, signed in (("0.1e-400", True), ("-0.5e-400", True), ("0.000001e-330", True), ("00.1e-400", True), ("0.1e-400", False)):
            with self.subTest(tok=tok, signed=signed):
                with self.assertRaises(ValueError) as cm:
                    strict.spice_value(tok, signed=signed)
                self.assertTrue("below a float's range" in str(cm.exception) or "not a positive finite value" in str(cm.exception),
                                str(cm.exception))
        for tok in ("0.0e-400", "00", "-0.000"):
            with self.subTest(tok=tok):
                self.assertEqual(call(self, strict.spice_value, tok, signed=True), 0.0)

    def test_a_whole_number_key_written_with_an_exponent(self):
        tmp = tempfile.mkdtemp(prefix="gx_num10_")
        self.addCleanup(shutil.rmtree, tmp, True)
        for text in ("1e3", "2E0", "1.0e3"):
            with self.subTest(text=text):
                p = os.path.join(tmp, "a.json")
                with open(p, "w") as f:
                    f.write('{"a": %s}' % text)
                v = strict.load_json(p)["a"]
                a = json.loads(json.dumps(AUTH))
                a["numbers"]["netlist_max_nodes"] = {"value": v, "why": "a", "measured": "b"}
                self.assertIn("numbers.netlist_max_nodes has no 'value' that is a finite whole number written whole (2, not 2.0)",
                              refused(self, check.numbers_of, a))


class Harness10(unittest.TestCase):
    """GX10, D: a break whose file does not compile is counted apart and its tests are not run; a FAIL raised in the
    code under test, and a FAIL of a test not in the baseline, are no catch; a FAIL raised in a test's file is."""
    load = Harness.load
    run_harness = Harness.run_harness
    GOOD = Harness.GOOD
    LAST = "breaks: %d of 1 caught by a test's own assertion; %d only by an error, a vanished test or a failure not a test's own; %d do not compile; %d missed"
    NOT = "%-36s NOT CAUGHT: caught only by an error, a vanished test or a failure not a test's own" % "b"

    def broken(self, tb_file, test="test_y"):
        out = ("test_x (a.B.test_x) ... ok\n%s (a.B.%s) ... FAIL\n" % (test, test) + "=" * 70 + "\nFAIL: %s (a.B.%s)\n" % (test, test)
               + "-" * 70 + '\nTraceback (most recent call last):\n  File "/t/calib/gate/tests/test_gate.py", line 5, in %s\n'
               '    check.f()\n  File "%s", line 9, in f\n    assert False\nAssertionError\n\nRan 2 tests\n\nFAILED (failures=1)' % (test, tb_file))
        seen = {"a.B.test_x", "a.B.test_y", "a.B.%s" % test}
        return (1, out, seen, ["a.B.%s" % test], [], "Ran 2 tests")

    def test_a_failure_raised_in_a_test_is_a_catch(self):
        rc, kept, said = self.run_harness(self.GOOD, self.broken("/t/calib/gate/tests/test_gate.py"), [("b", "f.txt", "x\n", "y\n")])
        self.assertEqual(rc, 0)
        self.assertEqual(said[-2:], ["%-36s caught by a failure: B.test_y" % "b", self.LAST % (1, 0, 0, 0)])

    def test_a_failure_raised_in_the_code_is_not_a_catch(self):
        rc, kept, said = self.run_harness(self.GOOD, self.broken("/t/calib/gate/check.py"), [("b", "f.txt", "x\n", "y\n")])
        self.assertEqual(rc, 1)
        self.assertEqual(said[-2:], [self.NOT + "; failed in the code under test, not a catch: B.test_y", self.LAST % (0, 1, 0, 0)])

    def test_a_failure_not_in_the_baseline_is_not_a_catch(self):
        rc, kept, said = self.run_harness(self.GOOD, self.broken("/t/calib/gate/tests/test_gate.py", "test_z"), [("b", "f.txt", "x\n", "y\n")])
        self.assertEqual(rc, 1)
        self.assertEqual(said[-2:], [self.NOT + "; failed, not in the baseline, not a catch: B.test_z", self.LAST % (0, 1, 0, 0)])

    def test_a_break_that_does_not_compile(self):
        rc, kept, said = self.run_harness(self.GOOD, self.GOOD, [("b", "f.py", "x = 1\n", "x = (\n")], files={"f.py": "x = 1\n"})
        self.assertEqual(rc, 1)
        self.assertTrue(said[-2].startswith("%-36s NOT RUN: the broken f.py does not compile (SyntaxError: " % "b"), said)
        self.assertEqual(said[-1], self.LAST % (0, 0, 1, 0))
        self.assertNotIn("b.txt", kept)

    def test_the_parse_of_where_a_failure_was_raised(self):
        mod = self.load()
        self.assertEqual(mod.not_own(self.broken("/t/calib/gate/check.py")[1]), {"a.B.test_y"})
        self.assertEqual(mod.not_own(self.broken("/t/calib/gate/tests/test_gate.py")[1]), set())
        self.assertEqual(mod.not_own("FAIL: test_y (a.B.test_y)\nRan 1 test"), set())        # no frame: the test's own


if __name__ == "__main__":
    unittest.main()
