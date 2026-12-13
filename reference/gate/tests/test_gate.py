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


if __name__ == "__main__":
    unittest.main()
