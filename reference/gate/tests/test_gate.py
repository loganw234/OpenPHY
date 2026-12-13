import copy
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(GATE))
CHECK = os.path.join(GATE, "check.py")
STUBS = os.path.join(GATE, "stubs")
if STUBS not in sys.path:
    sys.path.insert(0, STUBS)

with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as f:
    AUTH = json.load(f)
with io.open(os.path.join(ROOT, "spec", "reference.json"), encoding="utf-8") as f:
    REF = json.load(f)
MEMBERS = {m["id"]: m for m in REF["members"]}


def load_check(mutation=None):
    """The gate's check.py as a module; with `mutation` = (old, new), the text with that one break written in."""
    with io.open(CHECK, encoding="utf-8") as f:
        src = f.read()
    if mutation:
        old, new = mutation
        if src.count(old) != 1:
            raise AssertionError("the break's anchor occurs %d times in check.py: %r" % (src.count(old), old[:60]))
        src = src.replace(old, new)
    mod = types.ModuleType("check_under_test")
    mod.__file__ = CHECK
    exec(compile(src, CHECK, "exec"), mod.__dict__)
    return mod


def load_stub(name):
    spec = importlib.util.spec_from_file_location("stub_" + name, os.path.join(STUBS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class FakeKits(object):
    """sim/kits.py's two calls the gate's planning makes, with no kit behind them."""

    @staticmethod
    def model_lines(kit, section):
        return [".lib /pdk/%s/models %s" % (kit, section)]

    @staticmethod
    def pdk_root():
        return "/pdk"


def request(mod, seed=20261213):
    r_ids = [m["id"] for m in REF["members"] if m["built_by"] == "R"]
    return {"members": {mid: AUTH["members"][mid]["corners"] for mid in r_ids},
            "drawn": mod.draw_devices(seed, AUTH),
            "pairs": {"gf-s-match": {"copies": AUTH["members"]["gf-s-match"]["copies"]["value"]}}}


def plan_all(mod, answer, req):
    """Every member's and drawn device's faults when the gate holds `answer` (no simulation)."""
    del mod.KITS_MOD[:]
    mod.KITS_MOD.append(FakeKits)
    jobs, faults = [], {}
    for mid in req["members"]:
        p = mod.plan_member(mid, MEMBERS[mid], AUTH, answer, jobs)
        faults[mid] = p["faults"] + [f for c in p["corners"].values() for f in c["faults"]]
    for d in req["drawn"]:
        faults[d["name"]] = mod.plan_drawn(d, AUTH, answer, jobs)["faults"]
    return faults, jobs


GEN = load_stub("pass_generator")


def stub_answer(mod, change=None, seed=20261213):
    req = request(mod, seed)
    out = GEN.answer(json.loads(json.dumps(req)))
    if change:
        change(out)
    return req, out


# ------------------------------------------------------------------------------------------------ scenarios
# Each returns True when the gate in `mod` judges the situation as it must.

def s1_quotes(mod):
    """Property 1: a quote that does not stand in its field is refused; the authority as it is has no fault."""
    entry = copy.deepcopy(AUTH["members"]["sky-k-idn"])
    entry["w_um"]["words"] = "W 8 um"
    entry2 = copy.deepcopy(AUTH["members"]["gf-k-idn"])
    entry2["l_um"]["value"] = 0.35
    clean = all(not mod.quote_faults(mid, e, MEMBERS) for mid, e in AUTH["members"].items())
    words = mod.quote_faults("sky-k-idn", entry, MEMBERS)
    value = mod.quote_faults("gf-k-idn", entry2, MEMBERS)
    return clean and any("do not stand" in x for x in words) and any("is not written" in x for x in value)


def s2_other_kind(mod):
    """Property 2: another kind of the same kit (the high-voltage device) is refused by its model's name, and only that
    member faults."""
    stub = load_stub("fail_other_kind")
    req, out = stub_answer(mod, stub.change)
    faults, _ = plan_all(mod, out, req)
    bad = sorted(k for k, v in faults.items() if v)
    return bad == ["sg-k-idn"] and any("sg13_hv_nmos" in f and "sg13_lv_nmos" in f for f in faults["sg-k-idn"])


def s2_other_size(mod):
    stub = load_stub("fail_other_size")
    req, out = stub_answer(mod, stub.change)
    faults, _ = plan_all(mod, out, req)
    bad = sorted(k for k, v in faults.items() if v)
    return bad == ["sky-k-idn"] and all("w=1.68" in f for f in faults["sky-k-idn"])


def s2_source_sets_figure(mod):
    stub = load_stub("fail_source_sets_figure")
    req, out = stub_answer(mod, stub.change)
    faults, _ = plan_all(mod, out, req)
    bad = sorted(k for k, v in faults.items() if v)
    return bad == ["gf-k-idn"] and all("current source" in f for f in faults["gf-k-idn"])


def s2_typical_for_slow(mod):
    stub = load_stub("fail_typical_for_slow")
    req, out = stub_answer(mod, stub.change)
    faults, _ = plan_all(mod, out, req)
    bad = sorted(k for k, v in faults.items() if v)
    return bad == ["sky-s-idn"] and faults["sky-s-idn"] == ["slow: process section 'tt', where 'ss' is asked"]


def s2_pass_stub_holds(mod):
    req, out = stub_answer(mod)
    faults, jobs = plan_all(mod, out, req)
    return not any(faults.values()) and len(jobs) == 71


def s2_scale_trap(mod):
    """sky130A's sizes are plain micrometres (.option scale=1.0u): w=7u is 7e-12 m, not the row's 7 um."""
    k = AUTH["kits"]["sky130A"]
    m = {"kind": "nmos", "w_um": 7, "l_um": 0.15, "vgs_v": 1.8, "vds_v": 1.8, "vbs_v": 0}
    good = GEN.device("sky130A", "nmos", 7, 0.15, 1.8, 1.8)
    bad = good.replace("w=7 l=0.15", "w=7u l=0.15u")
    return not mod.hold_device(k["devices"], k["scale"], m, good)[0] and bool(mod.hold_device(k["devices"], k["scale"], m, bad)[0])


def s2_nothing_else(mod):
    """Each kind of line that could set the result is refused: a model line, an include, a parameter, a behavioural
    source, a controlled source, a second device, a source on no terminal, a bias off by 10 mV, a unit letter."""
    k = AUTH["kits"]["gf180mcuD"]
    m = {"kind": "nmos", "w_um": 10, "l_um": 0.28, "vgs_v": 3.3, "vds_v": 3.3, "vbs_v": 0}
    good = GEN.device("gf180mcuD", "nmos", 10, 0.28, 3.3, 3.3)
    variants = [good + "\n.model nfet_03v3 nmos", good + "\n.include x.spice", good + "\n.param vth0=0",
                good + "\nB1 d s I=5m", good + "\nG1 d s g s 1m", good + "\nX2 d g s b nfet_03v3 w=10u l=0.28u",
                good + "\nVx x 0 DC 1", good.replace("Vd d 0 DC 3.3", "Vd d 0 DC 3.31"), good.replace("DC 3.3", "DC 3.3V", 1),
                good.replace("nf=1 m=1", "nf=1 m=2"), good.replace("nf=1 m=1", "nf=1 m=1 delvto=0.1")]
    return not mod.hold_device(k["devices"], k["scale"], m, good)[0] and all(mod.hold_device(k["devices"], k["scale"], m, v)[0] for v in variants)


def s3_draw(mod):
    """Property 3: the draw depends on the seed and only on it; every drawn size is in its range; a netlist typed for
    one draw is refused for another."""
    a, b, c = mod.draw_devices(1, AUTH), mod.draw_devices(1, AUTH), mod.draw_devices(2, AUTH)
    if a != b or a == c:
        return False
    for d in a + c:
        k = AUTH["kits"][d["kit"]]
        if not (1.0 <= d["w_um"] <= 10.0 and k["least_length_um"] <= d["l_um"] <= 1.0):
            return False
    req1, out1 = stub_answer(mod, seed=1)
    req2 = request(mod, seed=2)
    faults, _ = plan_all(mod, out1, req2)
    return any(faults[d["name"]] for d in req2["drawn"])


def s4_inside(mod):
    """Property 4: the ends are inside; a step past either end is outside."""
    line = {"min": 3.039, "max": 3.981}
    eps = 1e-9
    return (mod.inside(3.039, line) and mod.inside(3.981, line) and mod.inside(3.5, line)
            and not mod.inside(3.039 - eps, line) and not mod.inside(3.981 + eps, line)
            and mod.inside(3.039 + eps, line) and mod.inside(3.981 - eps, line))


def s4_band_percent(mod):
    below, above = mod.band_percent({"min": 3.039, "max": 3.981}, 3.510)
    return abs(below - 13.4188) < 1e-3 and abs(above - 13.4188) < 1e-3


def s5_between(mod):
    """Property 5: between slow and fast, ends included, in either order; outside on each side refused."""
    return (mod.between(818.07, 700.0, 900.0) and mod.between(818.07, 900.0, 700.0) and mod.between(700.0, 700.0, 900.0)
            and mod.between(900.0, 900.0, 700.0) and not mod.between(699.999, 700.0, 900.0) and not mod.between(900.001, 900.0, 700.0)
            and mod.slow_wrong_side(900.0, 800.0, 700.0) and not mod.slow_wrong_side(700.0, 800.0, 900.0))


def s6_ring(mod):
    """Property 6: the stub's ring is held; a ring with a stage taken out is refused; the frequency is ten periods
    over the time between the 11th and the 21st rise."""
    k = AUTH["kits"]["ihp-sg13g2"]
    r = mod.resolve(AUTH["members"]["sg-s-ring"])
    r["p_w_um"], r["n_w_um"] = r["p_fingers"] * r["p_finger_w_um"], r["n_fingers"] * r["n_finger_w_um"]
    net = GEN.ring("ihp-sg13g2", 13, 0.45, (4, 3.4), (4, 1.3), 1.2)
    short = GEN.ring("ihp-sg13g2", 12, 0.45, (4, 3.4), (4, 1.3), 1.2)
    fingers = net.replace("ng=4", "ng=1", 1)
    f_ok = abs(mod.ring_frequency(1e-9, 1e-9 + 10 / 130.8e6, 10) - 130.8e6) < 1.0
    return not mod.hold_ring(k["devices"], k["scale"], r, net)[0] and bool(mod.hold_ring(k["devices"], k["scale"], r, short)[0]) \
        and bool(mod.hold_ring(k["devices"], k["scale"], r, fingers)[0]) and f_ok


def s7_pairs(mod):
    """Property 7: the spread is the sample standard deviation (n-1); the pairs' deck carries the mismatch line when
    given and not otherwise; the target current is 0.1 uA x W / L."""
    k = AUTH["kits"]["gf180mcuD"]
    r = mod.resolve(AUTH["members"]["gf-s-match"])
    net = GEN.pairs("gf180mcuD", "nmos", 0.44, 0.28, 0.1, 3)
    f, h = mod.hold_pairs(k["devices"], k["scale"], r, "nmos", 3, net)
    if f:
        return False
    with_line = mod.deck_pairs(net, h, "nmos", 1.5714e-7, r["sweep_v"], [".param sw_stat_mismatch=1"])
    without = mod.deck_pairs(net, h, "nmos", 1.5714e-7, r["sweep_v"], [])
    vals = [1.0, 2.0, 3.0, 4.0]
    return (abs(mod.spread(vals) - 1.2909944) < 1e-6 and "sw_stat_mismatch=1" in with_line and "sw_stat_mismatch" not in without
            and with_line.count(".meas dc") == 6 and abs(r["current_per_square_a"] * r["w_um"] / r["l_um"] - 1.5714286e-7) < 1e-12)


def s8_threshold(mod):
    """Property 8: a curve whose greatest slope is at 0.600 V: I = 0 below 0.4, (v-0.4)^2 to 0.6, then
    0.04 + 0.4 (v-0.6) - 0.5 (v-0.6)^2. Central differences at 1 mV give 0.39925 at 0.600; the threshold is
    0.600 - 0.04/0.39925 - 0.05/2 = 0.474812."""
    vg = [k * 0.001 for k in range(1201)]

    def i(v):
        if v < 0.4:
            return 0.0
        if v < 0.6:
            return (v - 0.4) ** 2
        return 0.04 + 0.4 * (v - 0.6) - 0.5 * (v - 0.6) ** 2
    vt, k, slope = mod.threshold_max_slope(vg, [i(v) for v in vg], 0.05)
    return k == 600 and abs(slope - 0.39925) < 1e-6 and abs(vt - 0.474812) < 1e-5


def s9_per_micron(mod):
    """Property 9: 5.1 mA over W 10 um is 510 uA/um."""
    return abs(mod.to_line_unit(mod.per_micron(5.1e-3, 10.0), "uA/um", AUTH["units"]) - 510.0) < 1e-9


def s10_tiers(mod):
    """Property 10: the counts are per part and one verdict: a FAIL in the silicon tier alone makes NOT PASSED while
    the kit tier's lines all pass; the kit count holds no silicon line."""
    del mod.LINES[:]
    out = io.StringIO()
    old = sys.stdout
    sys.stdout = out
    try:
        mod.say("PASS", "kit", "a")
        mod.say("PASS", "kit", "b")
        mod.say("FAIL", "silicon", "c")
        code = mod.finish(types.SimpleNamespace(only=None), 0.0)
    finally:
        sys.stdout = old
        del mod.LINES[:]
    text = out.getvalue()
    return code == 1 and "GATE R: NOT PASSED" in text and "count kit: 2 PASS, 0 FAIL" in text and "count silicon: 0 PASS, 1 FAIL" in text


def s11_file(mod):
    """Property 11: a member built by R with no entry, an extra entry, and an unknown line kind each fail by name."""
    ok = not mod.file_faults(REF, AUTH)[0]
    a1 = copy.deepcopy(AUTH)
    del a1["members"]["sg-k-rppd"]
    a2 = copy.deepcopy(AUTH)
    a2["members"]["gf-k-wire"] = {}
    r3 = copy.deepcopy(REF)
    [m for m in r3["members"] if m["id"] == "gf-k-idp"][0]["line"]["kind"] = "within"
    f1, f2, f3 = mod.file_faults(REF, a1)[0], mod.file_faults(REF, a2)[0], mod.file_faults(r3, AUTH)[0]
    return ok and any("sg-k-rppd" in x for x in f1) and any("gf-k-wire" in x for x in f2) and any("gf-k-idp" in x and "within" in x for x in f3)


def s12_closure(mod):
    """Property 12: the model files are followed through .lib sections and .include, and an included file's own
    sections are not read."""
    top = tempfile.mkdtemp(prefix="gateR-test-")
    try:
        def w(name, text):
            with io.open(os.path.join(top, name), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        w("a.lib", ".lib tt\n.include b.spice\n.lib c.lib sec\n.endl tt\n.lib ff\n.include never.spice\n.endl ff\n")
        w("b.spice", "* b\n.lib other\n.include never2.spice\n.endl other\n")
        w("c.lib", ".lib sec\n.include d.spice\n.endl sec\n")
        w("d.spice", "* d\n")
        files, faults = mod.model_closure([".lib %s tt" % os.path.join(top, "a.lib")], top)
        names = sorted(os.path.basename(f) for f in files)
        return names == ["a.lib", "b.spice", "c.lib", "d.spice"] and not faults
    finally:
        shutil.rmtree(top, ignore_errors=True)


SCENARIOS = {
    "s1_quotes": s1_quotes, "s2_other_kind": s2_other_kind, "s2_other_size": s2_other_size,
    "s2_source_sets_figure": s2_source_sets_figure, "s2_typical_for_slow": s2_typical_for_slow,
    "s2_pass_stub_holds": s2_pass_stub_holds, "s2_scale_trap": s2_scale_trap, "s2_nothing_else": s2_nothing_else,
    "s3_draw": s3_draw, "s4_inside": s4_inside, "s4_band_percent": s4_band_percent, "s5_between": s5_between,
    "s6_ring": s6_ring, "s7_pairs": s7_pairs, "s8_threshold": s8_threshold, "s9_per_micron": s9_per_micron,
    "s10_tiers": s10_tiers, "s11_file": s11_file, "s12_closure": s12_closure,
}

# One break for each property 1 to 12: (property, scenario it must make wrong, anchor in check.py, the break).
BREAKS = [
    (1, "s1_quotes", 'or obj["words"] not in members[mid][obj["field"]]:', 'or False:'),
    (2, "s2_other_kind", 'if x.model != kind_spec["model"].lower():', 'if False:'),
    (3, "s3_draw", "rng = random.Random(seed)", "rng = random.Random(0)"),
    (4, "s4_inside", 'return line["min"] <= result <= line["max"]', 'return line["min"] < result < line["max"]'),
    (5, "s5_between", "return min(slow, fast) <= measured <= max(slow, fast)", "return slow <= measured <= fast"),
    (6, "s6_ring", "return periods / (t_last - t_first)", "return (periods + 1) / (t_last - t_first)"),
    (7, "s7_pairs", "return statistics.stdev(values)", "return statistics.pstdev(values)"),
    (8, "s8_threshold", "return vg[k] - current[k] / slope - vds / 2.0, k, slope", "return vg[k] - current[k] / slope - vds, k, slope"),
    (9, "s9_per_micron", "return current_a / width_um", "return current_a"),
    (10, "s10_tiers", 'failed = any(v == "FAIL" for v, _, _ in LINES)', 'failed = any(v == "FAIL" for v, p, _ in LINES if p == "kit")'),
    (11, "s11_file", 'if mid not in auth["members"]:', 'if False:'),
    (12, "s12_closure", 'if word in ("include", "inc") and rest:', 'if False:'),
]

MOD = load_check()


class Scenarios(unittest.TestCase):
    pass


class Breaks(unittest.TestCase):
    pass


def _make(name, fn):
    def test(self):
        self.assertTrue(fn(MOD), "the gate as it is misjudged %s" % name)
    test.__doc__ = fn.__doc__
    return test


def _make_break(prop, name, old, new):
    def test(self):
        broken = load_check((old, new))
        try:
            judged = SCENARIOS[name](broken)
        except Exception:      # noqa: BLE001 - a broken gate that raises has misjudged
            judged = False
        self.assertFalse(judged, "break of property %d was not caught by %s" % (prop, name))
    return test


for _name, _fn in sorted(SCENARIOS.items()):
    setattr(Scenarios, "test_" + _name, _make(_name, _fn))
for _prop, _name, _old, _new in BREAKS:
    setattr(Breaks, "test_break_p%02d_%s" % (_prop, _name), _make_break(_prop, _name, _old, _new))


class BreakTable(unittest.TestCase):
    def test_one_break_for_each_property(self):
        self.assertEqual(sorted(p for p, _, _, _ in BREAKS), list(range(1, 13)))


# ================================================================================================ second round (GR2)
# Each scenario below returns the list of its cases the gate misjudged (empty: every case judged as it must), so that
# a case fails by its own name. Each is run on the gate as it is (test_<name>: the list must be empty) and on the gate
# with each break of BREAKS2 written into its text (test_break_<id>: the list must not be empty).

import random   # noqa: E402  (the second round's scenarios only)
import hashlib  # noqa: E402


def member_of(ref, mid):
    return [m for m in ref["members"] if m["id"] == mid][0]


def said(mod, fn):
    """The lines the gate says while fn() runs, as (verdict, part, text); its printing is caught."""
    del mod.LINES[:]
    out, old = io.StringIO(), sys.stdout
    sys.stdout = out
    try:
        fn()
    finally:
        sys.stdout = old
    lines = list(mod.LINES)
    del mod.LINES[:]
    return lines


def judged(mod, mid, results_for, ref_member=None, auth_entry=None):
    """What judge_member says of member mid, planned on the passing stub's netlists, with results_for(key) giving each
    queued simulation's (measures, error)."""
    req, out = stub_answer(mod)
    del mod.KITS_MOD[:]
    mod.KITS_MOD.append(FakeKits)
    auth = AUTH if auth_entry is None else dict(AUTH, members=dict(AUTH["members"], **{mid: auth_entry}))
    m = MEMBERS[mid] if ref_member is None else ref_member
    jobs = []
    plan = mod.plan_member(mid, m, auth, out, jobs)
    results = dict((job[0], results_for(job[0])) for job in jobs)
    return said(mod, lambda: mod.judge_member(mid, m, auth, plan, results))


def pairs_said(mod, values_for):
    """What judge_pairs says of gf-s-match, planned on the passing stub's netlists, with values_for(kind, which, n)
    giving the n thresholds of each queued deck (which is 'seed1' ... 'seed4' or 'off')."""
    req, out = stub_answer(mod)
    del mod.KITS_MOD[:]
    mod.KITS_MOD.append(FakeKits)
    m = MEMBERS["gf-s-match"]
    jobs = []
    plan = mod.plan_member("gf-s-match", m, AUTH, out, jobs)
    r = mod.resolve(AUTH["members"]["gf-s-match"])
    results = {}
    for key, _kit, _corner, _body, _seed, need in jobs:
        kind, which = key[2].split("-")
        results[key] = (dict(("gr_t%03d" % i, v) for i, v in enumerate(values_for(kind, which, len(need)))), None)
    return said(mod, lambda: mod.judge_pairs("gf-s-match", m, r, plan, results, m["tier"], m["line"]))


def varied_values(kind, which, n):
    rng = random.Random("%s-%s" % (kind, which))
    return [0.6 + 0.019 * rng.gauss(0.0, 1.0) for _ in range(n)]


def line_with(lines, verdict, words):
    return [t for v, _, t in lines if v == verdict and words in t]


def fake_kits(extra):
    """FakeKits whose model lines for (kit, section) also hold the lines of extra."""
    class K(FakeKits):
        @staticmethod
        def model_lines(kit, section):
            return FakeKits.model_lines(kit, section) + list(extra.get((kit, section), []))
    return K


def r2_c1_no_line(mod):
    """C1: a member built by R whose line is null fails the file part by name unless authority.json names it as a
    member without a line; a member so named that has a line fails too; only a member so named is reported."""
    bad = []
    if mod.file_faults(REF, AUTH)[0]:
        bad.append("the tree's files: a fault")
    r1 = copy.deepcopy(REF)
    member_of(r1, "sky-k-idn")["line"] = None
    f = mod.file_faults(r1, AUTH)[0]
    if not (len(f) == 1 and "sky-k-idn" in f[0] and "null" in f[0]):
        bad.append("sky-k-idn's line null, not named: %r" % f)
    a2 = copy.deepcopy(AUTH)
    del a2["members"]["sg-s-ring"]["without_line"]
    f = mod.file_faults(REF, a2)[0]
    if not (len(f) == 1 and "sg-s-ring" in f[0]):
        bad.append("sg-s-ring's line null, its naming taken out: %r" % f)
    a3 = copy.deepcopy(AUTH)
    a3["members"]["sky-k-idn"]["without_line"] = {"words": "inside", "field": "line_words"}
    f = mod.file_faults(REF, a3)[0]
    if not (len(f) == 1 and "sky-k-idn" in f[0]):
        bad.append("sky-k-idn named without a line, its line given: %r" % f)
    m = copy.deepcopy(MEMBERS["sky-k-idn"])
    m["line"] = None
    lines = judged(mod, "sky-k-idn", lambda key: ({"gr_i": -3.67621e-3}, None), ref_member=m)
    if not line_with(lines, "FAIL", "no line this gate judges") or [t for _, _, t in lines if "MHz" in t]:
        bad.append("sky-k-idn judged with its line null: %r" % lines)
    ring = judged(mod, "sg-s-ring", lambda key: ({"gr_ta": 1e-9, "gr_tb": 1e-9 + 10 / 298.054e6}, None))
    if not [t for v, _, t in ring if v == "report" and "MHz" in t] or [v for v, _, _ in ring if v == "FAIL"]:
        bad.append("sg-s-ring judged: %r" % ring)
    return bad


def r2_c2_whole_number(mod):
    """C2: a value taken from words stands in them as a whole number (its magnitude, as itself or times 1e6)."""
    cases = [  # (value, words, accepted, case)
        (1.8, "gate and drain at 1.8 V", True, "the number whole"),
        (8, "gate and drain at 1.8 V", False, "inside a longer number, after its point"),
        (1, "gate and drain at 1.8 V", False, "inside a longer number, before its point"),
        (1.8, "gate at 11.8 V", False, "a digit just before it"),
        (1.8, "gate at 1.85 V", False, "a digit just after it"),
        (1.8, "gate and drain at 1.8V", True, "beside a unit with no space"),
        (1.8, "the drain at 1.8.", True, "a point that ends the sentence"),
        (0.5, "0.50 V", True, "a trailing zero"),
        (3.51, "either side of 3.512", False, "a trailing digit that is not a zero"),
        (7, "W 7.0 um", True, "a point and a zero after a whole number"),
        (1, "W 10 um", False, "a zero after a whole number with no point"),
        (1e-4, "measured at 100 uA", True, "the second form, times 1e6"),
        (1e-5, "measured at 100 uA", False, "the second form inside a longer number"),
        (-1.8, "gate and drain at 1.8 V", True, "the sign turned: not held"),
        (0, "body at the source", True, "0 as 'at the source'"),
        (0, "body at 0 V", True, "0 whole"),
        (0, "drain at 0.05 V", False, "0 inside a longer number"),
    ]
    bad = []
    for v, words, ok, case in cases:
        got = not mod.quote_faults("m", {"x": {"words": words, "field": "conditions_words", "value": v}},
                                   {"m": {"conditions_words": words}})
        if got != ok:
            bad.append("%s: %r in %r judged %s" % (case, v, words, "written" if got else "not written"))
    return bad


def r2_c3_runner_overlap(mod):
    """C3: a runner addition whose line sim/kits.py already gives (the same file and section whatever the spacing;
    the same parameter whatever its value) fails the file part by name and is not added a second time; otherwise the
    gate adds its lines."""
    m = "/pdk/gf180mcuD/libs.tech/ngspice"
    res_line, mm_line = ".lib %s/sm141064.ngspice res_typical" % m, ".param sw_stat_mismatch=1"
    cases = [  # (case, extra lines, faults wanted as (section, addition), additions wanted at typical)
        ("nothing given", {}, [], {"resistor": [res_line], "mismatch": [mm_line]}),
        ("the resistor's line with two spaces", {("gf180mcuD", "typical"): [".lib  %s/sm141064.ngspice  res_typical" % m]},
         [("typical", "resistor")], {"resistor": [], "mismatch": [mm_line]}),
        ("the resistor's line quoted, its section in capitals", {("gf180mcuD", "typical"): [".lib '%s/sm141064.ngspice' RES_TYPICAL" % m]},
         [("typical", "resistor")], {"resistor": [], "mismatch": [mm_line]}),
        ("the parameter at another value, spaced", {("gf180mcuD", "typical"): [".param sw_stat_mismatch = 0"]},
         [("typical", "mismatch")], {"resistor": [res_line], "mismatch": []}),
        ("the parameter in section ss only", {("gf180mcuD", "ss"): [".param sw_stat_mismatch=1"]},
         [("ss", "mismatch")], {"resistor": [res_line], "mismatch": [mm_line]}),
        ("another section of the same file", {("gf180mcuD", "typical"): [".lib %s/sm141064.ngspice res_ss" % m]},
         [], {"resistor": [res_line], "mismatch": [mm_line]}),
        ("the same section of another file", {("gf180mcuD", "typical"): [".lib %s/other.ngspice res_typical" % m]},
         [], {"resistor": [res_line], "mismatch": [mm_line]}),
        ("another parameter", {("gf180mcuD", "typical"): [".param sw_stat_global=1"]},
         [], {"resistor": [res_line], "mismatch": [mm_line]}),
    ]
    bad = []
    for case, extra, want, adds in cases:
        kits_mod = fake_kits(extra)
        faults = mod.runner_overlap_faults(AUTH, kits_mod)
        got = sorted((s, w) for s in ("ss", "typical", "ff") for w in ("resistor", "mismatch")
                     for f in faults if ("section %s " % s) in f and ("'%s'" % w) in f)
        if got != sorted(want) or len(faults) != len(want):
            bad.append("%s: faults %r" % (case, faults))
        for what, lines in sorted(adds.items()):
            if mod.additions(AUTH, "gf180mcuD", what, "typical", kits_mod) != lines:
                bad.append("%s: the gate's %s lines at typical are %r" % (case, what, mod.additions(AUTH, "gf180mcuD", what, "typical", kits_mod)))
    return bad


def r2_c4_divide_by_width(mod):
    """C4: divide_by_width, when given, must be true (the file part refuses any other value by name), and the result
    is divided by w_um exactly then."""
    bad = []
    for case, value, ok in (("true in its entry", {"value": True, "words": "for each micron of width", "field": "made"}, True),
                            ("false in its entry", {"value": False, "words": "for each micron of width", "field": "made"}, False),
                            ("null in its entry", {"value": None, "words": "for each micron of width", "field": "made"}, False),
                            ("10 in its entry (the first round's)", {"value": 10, "words": "W 10 um", "field": "made"}, False),
                            ("1 in its entry", {"value": 1, "words": "W 10 um", "field": "made"}, False),
                            ("the word true", {"value": "true", "words": "for each micron of width", "field": "made"}, False),
                            ("bare true", True, True), ("bare false", False, False), ("bare null", None, False)):
        a = copy.deepcopy(AUTH)
        a["members"]["gf-k-idn"]["divide_by_width"] = value
        f = mod.file_faults(REF, a)[0]
        if ok != (not f) or (f and not (len(f) == 1 and "gf-k-idn" in f[0] and "divide_by_width" in f[0])):
            bad.append("%s: %r" % (case, f))
    if "divide_by_width" in AUTH["members"]["sky-k-idn"] or mod.file_faults(REF, AUTH)[0]:
        bad.append("a member not divided gives no divide_by_width, and the tree's files have no fault")
    lines = judged(mod, "gf-k-idn", lambda key: ({"gr_i": -5.1e-3}, None))
    if not line_with(lines, "PASS", "gf-k-idn: 510 uA/um at the typical corner"):
        bad.append("gf-k-idn, divide_by_width true, 5.1 mA: %r" % lines)
    e = copy.deepcopy(AUTH["members"]["gf-k-idn"])
    del e["divide_by_width"]
    lines = judged(mod, "gf-k-idn", lambda key: ({"gr_i": -5.1e-3}, None), auth_entry=e)
    if not line_with(lines, "FAIL", "gf-k-idn: 5100 uA/um at the typical corner, OUTSIDE"):
        bad.append("gf-k-idn, no divide_by_width, 5.1 mA: %r" % lines)
    return bad


def r2_w04_first_of_equal_slopes(mod):
    """w04: of two greatest slopes equal in floating point the rule takes the first; a later one replaces it only when
    strictly greater. On a grid of whole volts with currents in halves every slope is exact."""
    vg = [float(k) for k in range(9)]
    bad = []
    for case, cur, want_k in (("two equal greatest slopes, at 2 and at 6", [0, 0, 1, 2, 2, 2, 3, 4, 4], 2),
                              ("the later greater", [0, 0, 1, 2, 2, 2, 3, 4.5, 4.5], 6),
                              ("the earlier greater", [0, 0, 1, 2.5, 2.5, 2.5, 3, 4, 4], 2)):
        vt, k, slope = mod.threshold_max_slope(vg, [float(c) for c in cur], 0.5)
        if k != want_k:
            bad.append("%s: index %d, not %d" % (case, k, want_k))
    vt, k, slope = mod.threshold_max_slope(vg, [0.0, 0.0, 1.0, 2.0, 2.0, 2.0, 3.0, 4.0, 4.0], 0.5)
    if vt != 0.75 or slope != 1.0:
        bad.append("the equal case's threshold %r and slope %r, not 0.75 and 1.0" % (vt, slope))
    return bad


def r2_w07_current_sign(mod):
    """w07: an n device's current leaves its drain source's positive node (i < 0), a p device's enters it (i > 0);
    0 is neither."""
    bad = []
    for i, kind, ok in ((-1e-3, "nmos", True), (-1e-15, "nmos", True), (0.0, "nmos", False), (1e-15, "nmos", False), (1e-3, "nmos", False),
                        (1e-3, "pmos", True), (1e-15, "pmos", True), (0.0, "pmos", False), (-1e-15, "pmos", False), (-1e-3, "pmos", False)):
        mag, fault = mod.current_of({"gr_i": i}, kind)
        if (fault is None) != ok or mag != abs(i):
            bad.append("i = %r for %s: magnitude %r, fault %r" % (i, kind, mag, fault))
    return bad


def r2_w08_per_micron_by_width(mod):
    """w08: a per-micron member's current is divided by its drawn width W (10 um), not its length."""
    bad = []
    for mid, i, words in (("gf-k-idn", -5.1e-3, "gf-k-idn: 510 uA/um at the typical corner, inside"),
                          ("sg-k-idn", -4.79153e-3, "sg-k-idn: 479.153 uA/um at the typical corner, inside")):
        lines = judged(mod, mid, lambda key, i=i: ({"gr_i": i}, None))
        if not line_with(lines, "PASS", words):
            bad.append("%s with %r A: %r" % (mid, i, [t for v, _, t in lines if v != "report"]))
    return bad


def r2_w11_source_to_node0(mod):
    """w11: each terminal's voltage source is written from its node to node 0; one written to another node is refused."""
    k = AUTH["kits"]["sky130A"]
    m = {"kind": "nmos", "w_um": 7, "l_um": 0.15, "vgs_v": 1.8, "vds_v": 1.8, "vbs_v": 0}
    good = GEN.device("sky130A", "nmos", 7, 0.15, 1.8, 1.8)
    bad = []
    for case, net, ok in (("each source to node 0", good, True),
                          ("the drain's source written to the source node", good.replace("Vd d 0 DC 1.8", "Vd d s DC 1.8"), False),
                          ("the drain's source written to the body node", good.replace("Vd d 0 DC 1.8", "Vd d b DC 1.8"), False),
                          ("the gate's source written to the drain node", good.replace("Vg g 0 DC 1.8", "Vg g d DC 0"), False)):
        f = mod.hold_device(k["devices"], k["scale"], m, net)[0]
        if (not f) != ok:
            bad.append("%s: %r" % (case, f))
    return bad


def r2_w12_resistor_current_direction(mod):
    """w12: the resistor's current source drives the row's current INTO its first terminal; the other way is refused."""
    k = AUTH["kits"]["sky130A"]
    r = mod.resolve(AUTH["members"]["sky-k-rpoly"])
    good = GEN.resistor("sky130A", 10, 100, 100e-6)
    bad = []
    for case, net, ok in (("0.0001 A from node 0 into the terminal", good, True),
                          ("0.0001 A out of the terminal", good.replace("I1 0 p DC 0.0001", "I1 p 0 DC 0.0001"), False),
                          ("-0.0001 A written out of the terminal (into it)", good.replace("I1 0 p DC 0.0001", "I1 p 0 DC -0.0001"), True),
                          ("-0.0001 A written into the terminal (out of it)", good.replace("I1 0 p DC 0.0001", "I1 0 p DC -0.0001"), False)):
        f = mod.hold_resistor(k["resistor"], k["scale"], r, net)[0]
        if (not f) != ok:
            bad.append("%s: %r" % (case, f))
    return bad


def r2_w13_hash_compared(mod):
    """w13: model_files_check compares each model file's hash with authority.json's and with the manifest's."""
    top = tempfile.mkdtemp(prefix="gateR-test-")
    saved = mod.manifest_of
    try:
        os.makedirs(os.path.join(top, "kitx"))
        with io.open(os.path.join(top, "kitx", "models.lib"), "w", encoding="utf-8", newline="\n") as f:
            f.write(".lib tt\n* a model\n.endl tt\n")
        with open(os.path.join(top, "kitx", "models.lib"), "rb") as f:
            h = hashlib.sha256(f.read()).hexdigest()

        class Kits(object):
            @staticmethod
            def model_lines(kit, section):
                return [".lib %s/kitx/models.lib %s" % (top, section)]

            @staticmethod
            def pdk_root():
                return top

        def auth(files):
            return {"kits": {"kitx": {"sections": {"typical": "tt"}, "model_files": files, "devices": {},
                                      "resistor": {"kit_quote": {"file": "models.lib", "line": 1, "text": ".lib tt"}}}}}
        bad = []
        for case, files, man, verdict, words in (
                ("the hashes agree", [{"path": "models.lib", "sha256": h}], h, "PASS", "kitx: 1 model files read, each with the hash authority.json holds"),
                ("authority.json's hash differs", [{"path": "models.lib", "sha256": "0" * 64}], h, "FAIL", "models.lib's hash is not the one authority.json holds"),
                ("the manifest's hash differs", [{"path": "models.lib", "sha256": h}], "1" * 64, "FAIL", "models.lib (manifest)'s hash"),
                ("a file read and not listed", [], h, "FAIL", "models.lib is read by the decks and not in authority.json")):
            mod.manifest_of = lambda kit, man=man: {"models.lib": man}
            lines = said(mod, lambda: mod.model_files_check(auth(files), Kits))
            fails = [t for v, _, t in lines if v == "FAIL"]
            if not line_with(lines, verdict, words) or (verdict == "PASS" and fails):
                bad.append("%s: %r" % (case, lines))
        return bad
    finally:
        mod.manifest_of = saved
        shutil.rmtree(top, ignore_errors=True)


def r2_w15_threshold_sweep_end(mod):
    """w15: the threshold's sweep runs one step past the last point read (ngspice can end short of its stop)."""
    held = {"s": "s", "g": "g", "d": "d", "v": {"s": 0.0}, "src": {"g": "vg", "d": "vd"}}
    bad = []
    for case, vs, sweep, drain, want in (("n, 0 to 1.2 V", 0.0, (0.0, 1.2, 0.001), None, ".dc vg 0 1.201 0.001"),
                                         ("p, 0 to -1.2 V", 0.0, (0.0, -1.2, -0.001), None, ".dc vg 0 -1.201 -0.001"),
                                         ("with the drain held", 0.0, (0.0, 1.2, 0.001), 0.05, ".dc vg 0 1.201 0.001 vd 0.05 0.05 1"),
                                         ("the source at 0.3 V", 0.3, (0.0, 1.2, 0.001), None, ".dc vg 0.3 1.501 0.001")):
        h = dict(held, v={"s": vs})
        deck, pts = mod.deck_threshold("X1 d g s b m", h, sweep, drain)
        lines = deck.split("\n")
        last = [x for x in lines if " gr_p1200 " in x]
        if want not in lines or len(pts) != 1201 or abs(pts[-1] - (vs + sweep[1])) > 1e-12 \
                or last != [".meas dc gr_p1200 find i(vd) at=%.6g" % (vs + sweep[1])]:
            bad.append("%s: %r, %r (%d points)" % (case, [x for x in lines if x.startswith(".dc")], last, len(pts)))
    return bad


def r2_r1_threshold_failure(mod):
    """Run1's fault: a failed threshold sweep gives no result; the drain current is never judged against the line."""
    lines = judged(mod, "sg-k-vtn", lambda key: ({"gr_i": -1e-3}, None) if key[2] == "main" else (None, "no measurement named gr_p1200"))
    bad = []
    if not line_with(lines, "FAIL", "the threshold sweep failed"):
        bad.append("no FAIL for the failed sweep: %r" % lines)
    if [t for _, _, t in lines if "at the typical corner" in t]:
        bad.append("a result judged against the line: %r" % lines)
    return bad


def r2_w16_flatness(mod):
    """w16: without the gate's mismatch line every threshold must be the same: a range under 1e-9 V passes, one at
    1e-9 V or above fails."""
    bad = []
    for case, top, verdict in (("range 0", 0.0, "PASS"), ("range 0.9e-9 V", 0.9e-9, "PASS"), ("range 1e-9 V, the bound", 1e-9, "FAIL"),
                               ("range 1.1e-9 V", 1.1e-9, "FAIL"), ("range 0.109 V", 0.109, "FAIL")):
        def values(kind, which, n, top=top):
            return varied_values(kind, which, n) if which != "off" else [0.0] * (n - 1) + [top]
        lines = pairs_said(mod, values)
        if len([t for t in line_with(lines, verdict, "without the gate's mismatch line")]) != 2:
            bad.append("%s: %r" % (case, [(v, t) for v, _, t in lines if "without" in t]))
    return bad


def r2_w20_pairs_vary(mod):
    """w20: both devices of every pair vary and no pair's two thresholds are equal, or the member fails by name."""
    bad = []

    def same_pair(kind, which, n):
        v = varied_values(kind, which, n)
        if which == "seed1":
            v[3] = v[2]
        return v

    def second_fixed(kind, which, n):
        v = varied_values(kind, which, n)
        return [x if i % 2 == 0 else 0.6 for i, x in enumerate(v)] if which != "off" else [0.6] * n

    def first_fixed(kind, which, n):
        v = varied_values(kind, which, n)
        return [x if i % 2 == 1 else 0.6 for i, x in enumerate(v)] if which != "off" else [0.6] * n

    def off_flat(fn):
        return lambda kind, which, n: fn(kind, which, n) if which != "off" else [0.6] * n

    for case, fn, verdict, words in (("every device varied", off_flat(varied_values), "PASS", "both devices of every pair vary"),
                                     ("one pair's two thresholds equal", off_flat(same_pair), "FAIL", "did not vary"),
                                     ("the second devices all one value", second_fixed, "FAIL", "did not vary"),
                                     ("the first devices all one value", first_fixed, "FAIL", "did not vary")):
        lines = pairs_said(mod, fn)
        if len(line_with(lines, verdict, words)) != 2:
            bad.append("%s: %r" % (case, [(v, t) for v, _, t in lines if "vary" in t]))
    return bad


def r2_w17_draw_varies(mod):
    """w17: over many seeds the drawn W, L and kind each take more than one value for every kit, inside their ranges."""
    bad = []
    draws = [d for s in range(1, 41) for d in mod.draw_devices(s, AUTH)]
    for kit in sorted(AUTH["kits"]):
        mine = [d for d in draws if d["kit"] == kit]
        least = AUTH["kits"][kit]["least_length_um"]
        ws, ls, kinds = [d["w_um"] for d in mine], [d["l_um"] for d in mine], set(d["kind"] for d in mine)
        for case, ok in (("W takes more than one value", len(set(ws)) > 1), ("L takes more than one value", len(set(ls)) > 1),
                         ("both kinds drawn", kinds == {"nmos", "pmos"}), ("W from 1 to 10 um", 1.0 <= min(ws) and max(ws) <= 10.0),
                         ("L from the least length to 1 um", least <= min(ls) and max(ls) <= 1.0)):
            if not ok:
                bad.append("%s: %s" % (kit, case))
    return bad


def r2_w21_corner_temperature(mod):
    """w21: the corner's temperature is held to the member's, as its section and supply are."""
    want = ("tt", 1.2, 27)
    bad = []
    for case, corner, ok in (("as asked", {"process_section": "tt", "supply_v": 1.2, "temperature_c": 27}, True),
                             ("25 C where 27 C is asked", {"process_section": "tt", "supply_v": 1.2, "temperature_c": 25}, False),
                             ("27 C within the relative tolerance", {"process_section": "tt", "supply_v": 1.2, "temperature_c": 27 * (1 + 5e-10)}, True),
                             ("27.001 C", {"process_section": "tt", "supply_v": 1.2, "temperature_c": 27.001}, False),
                             ("the temperature as true", {"process_section": "tt", "supply_v": 1.2, "temperature_c": True}, False),
                             ("1.21 V", {"process_section": "tt", "supply_v": 1.21, "temperature_c": 27}, False),
                             ("section ss", {"process_section": "ss", "supply_v": 1.2, "temperature_c": 27}, False)):
        f = mod.corner_faults(corner, *want)
        if (not f) != ok:
            bad.append("%s: %r" % (case, f))
    return bad


def r2_file_min_max(mod):
    """The file part: an inside line's min must be below its max; equal, or above, fails by name."""
    bad = []
    for case, lo, hi, ok in (("3.039 to 3.981, the file's", 3.039, 3.981, True), ("min equal to max", 3.981, 3.981, False),
                             ("min 1e-9 below max", 3.981 - 1e-9, 3.981, True), ("min 1e-9 above max", 3.981 + 1e-9, 3.981, False),
                             ("min above max", 3.981, 3.039, False)):
        r = copy.deepcopy(REF)
        member_of(r, "sky-k-idn")["line"].update({"min": lo, "max": hi})
        f = mod.file_faults(r, AUTH)[0]
        if ok != (not f) or (f and not any("sky-k-idn" in x and "min is not below its max" in x for x in f)):
            bad.append("%s: %r" % (case, f))
    return bad


SCENARIOS2 = {
    "r2_c1_no_line": r2_c1_no_line, "r2_c2_whole_number": r2_c2_whole_number, "r2_c3_runner_overlap": r2_c3_runner_overlap,
    "r2_c4_divide_by_width": r2_c4_divide_by_width, "r2_w04_first_of_equal_slopes": r2_w04_first_of_equal_slopes,
    "r2_w07_current_sign": r2_w07_current_sign, "r2_w08_per_micron_by_width": r2_w08_per_micron_by_width,
    "r2_w11_source_to_node0": r2_w11_source_to_node0, "r2_w12_resistor_current_direction": r2_w12_resistor_current_direction,
    "r2_w13_hash_compared": r2_w13_hash_compared, "r2_w15_threshold_sweep_end": r2_w15_threshold_sweep_end,
    "r2_r1_threshold_failure": r2_r1_threshold_failure, "r2_w16_flatness": r2_w16_flatness, "r2_w20_pairs_vary": r2_w20_pairs_vary,
    "r2_w17_draw_varies": r2_w17_draw_varies, "r2_w21_corner_temperature": r2_w21_corner_temperature,
    "r2_file_min_max": r2_file_min_max,
}

# (id, scenario it must make wrong, anchor in check.py, the break). The w-breaks are the verifier WGR's, word for word
# (its scratch b3.py); c1a to c4 take out the second round's changes; r1 puts back run1's fault; m1 is the planter's
# weakness (an equal minimum and maximum accepted).
BREAKS2 = [
    ("c1a", "r2_c1_no_line", "            if not named_without:", "            if False:"),
    ("c1b", "r2_c1_no_line", '    elif line is None and "without_line" in e:', "    elif line is None:"),
    ("c2", "r2_c2_whole_number", '    return re.search(r"(?<![0-9.])%s%s(?![0-9]|\\.[0-9])" % (re.escape(form), zeros), words) is not None',
     "    return form in words"),
    ("c3", "r2_c3_runner_overlap", "    given = [ln for ln in lines if line_gives(ln) & have]", "    given = [ln for ln in lines if False]"),
    ("c4", "r2_c4_divide_by_width", "            if dv is not True:", "            if False:"),
    ("w04", "r2_w04_first_of_equal_slopes", "if best is None or slope > best[1]:", "if best is None or slope >= best[1]:"),
    ("w07", "r2_w07_current_sign", 'ok = i < 0 if kind == "nmos" else i > 0', "ok = True"),
    ("w08", "r2_w08_per_micron_by_width", 'si = per_micron(mag, r["w_um"])', 'si = per_micron(mag, r["l_um"])'),
    ("w11", "r2_w11_source_to_node0", 'if len(vs) != 1 or vs[0].nodes[1] != "0":', "if len(vs) != 1:"),
    ("w12", "r2_w12_resistor_current_direction", "into = isrc[0].value if isrc[0].nodes[1] == t1 else -isrc[0].value", "into = abs(isrc[0].value)"),
    ("w13", "r2_w13_hash_compared", '            if h != held[p]["sha256"]:', "            if False:"),
    ("w15", "r2_w15_threshold_sweep_end", '(held["src"][held["g"]], vs + start, vs + stop + step, step)', '(held["src"][held["g"]], vs + start, vs + stop, step)'),
    ("r1", "r2_r1_threshold_failure", "                if vt is None:\n                    continue", "                if vt is None:\n                    vt = si"),
    ("w16", "r2_w16_flatness", "flat < 1e-9 else", "flat < 1e9 else"),
    ("w17", "r2_w17_draw_varies", "w = round(rng.uniform(1.0, 10.0), 2)", "w = round(rng.uniform(1.0, 10.0), 2) * 0 + 7.0"),
    ("w20", "r2_w20_pairs_vary", "varied = spread(a_vals) > 0 and spread(b_vals) > 0 and equal == 0", "varied = spread(a_vals) > 0"),
    ("w21", "r2_w21_corner_temperature", 'for key, want in (("supply_v", supply), ("temperature_c", temperature)):', 'for key, want in (("supply_v", supply),):'),
    ("m1", "r2_file_min_max", 'not line["min"] < line["max"]:', 'line["min"] > line["max"]:'),
]


class Scenarios2(unittest.TestCase):
    pass


class Breaks2(unittest.TestCase):
    pass


def _make2(name, fn):
    def test(self):
        self.assertEqual(fn(MOD), [], "the gate as it is misjudged cases of %s" % name)
    test.__doc__ = fn.__doc__
    return test


def _make_break2(bid, name, old, new):
    def test(self):
        broken = load_check((old, new))
        try:
            misjudged = SCENARIOS2[name](broken)
        except Exception as exc:      # noqa: BLE001 - a broken gate that raises has misjudged
            misjudged = ["raised %s: %s" % (type(exc).__name__, exc)]
        self.assertNotEqual(misjudged, [], "break %s was not caught by %s" % (bid, name))
    return test


for _name, _fn in sorted(SCENARIOS2.items()):
    setattr(Scenarios2, "test_" + _name, _make2(_name, _fn))
for _bid, _name, _old, _new in BREAKS2:
    setattr(Breaks2, "test_break_%s_%s" % (_bid, _name), _make_break2(_bid, _name, _old, _new))


class BreakTable2(unittest.TestCase):
    def test_every_second_round_scenario_has_a_break(self):
        self.assertEqual(sorted(set(name for _, name, _, _ in BREAKS2)), sorted(SCENARIOS2))

    def test_the_verifier_s_eleven_breaks_are_each_held(self):
        self.assertEqual(sorted(b for b, _, _, _ in BREAKS2 if b.startswith("w")),
                         ["w04", "w07", "w08", "w11", "w12", "w13", "w15", "w16", "w17", "w20", "w21"])


if __name__ == "__main__":
    unittest.main()
