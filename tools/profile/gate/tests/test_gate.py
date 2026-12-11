"""Tests of parcel A's gate, and the deliberate breaks of the gate that these tests must catch.

    python -I env/run -- python3 -I -B -m unittest discover -s tools/profile/gate/tests -t . -q

They need the image only for the scenarios that read real kit files (the two control copies, the gate's own reader
at the typical and fast corners); they take well under a minute. SPICE is never run here: where a check would call
it, the test puts a stand-in for the chain in its place.

A scenario is a small situation the gate must judge correctly, given a parcel's tool (or a profile) that is wrong in
one way. `scenario(mod)` returns True when the gate, in `mod`, judged it as it must. Each scenario is run twice: on
the gate as it is (it must be judged correctly), and on the gate with one deliberate break written into its text
(it must be judged wrongly, which is the test catching the break).
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
CHECK = os.path.join(GATE, "check.py")
ROOT_OF_TREE = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
for p in (ROOT, GATE):
    if p not in sys.path:
        sys.path.insert(0, p)

with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as f:
    AUTH = json.load(f)
PDK = os.environ.get("PDK_ROOT", "/foss/pdks")
HAVE_IMAGE = os.path.isfile(os.path.join(PDK, "ihp-sg13g2", "COMMIT"))
STUBS = os.path.join(GATE, "stubs")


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
    mod.__source__ = src
    exec(compile(src, CHECK, "exec"), mod.__dict__)
    return mod


OVERRIDE = {}


def module_name(name):
    """The name a file is imported by: libref for the gate's libref.py, sim.chain for sim/chain.py (a path from the root)."""
    return os.path.splitext(name)[0].replace("/", ".")


def load_file(name, mutation=None):
    """Another file of the gate (libref.py, gridpoint.py, toolworker.py) or one it imports from the tree (sim/chain.py, given
    from the root) as a module; with `mutation`, one break written in."""
    if "/" in name:
        path = os.path.join(ROOT, *name.split("/"))
    else:
        path = os.path.join(GATE, name if name.endswith(".py") else name + ".py")
    with io.open(path, encoding="utf-8") as f:
        src = f.read()
    if mutation:
        old, new = mutation
        if src.count(old) != 1:
            raise AssertionError("the break's anchor occurs %d times in %s: %r" % (src.count(old), name, old[:60]))
        src = src.replace(old, new)
    mod = types.ModuleType(module_name(name))
    mod.__file__ = path
    mod.__source__ = src        # the text as loaded, a break written in (a scenario may run it as a process of its own)
    exec(compile(src, path, "exec"), mod.__dict__)
    return mod


def broken_gate(mutation, target="check.py"):
    """(the gate with one break written into `target`, a function that puts everything back)."""
    if target == "check.py":
        return load_check(mutation), (lambda: None)
    stem = module_name(target)
    mod = load_file(target, mutation)
    saved = sys.modules.get(stem)
    sys.modules[stem] = mod
    OVERRIDE[stem] = mod

    def restore():
        OVERRIDE.pop(stem, None)
        if saved is None:
            sys.modules.pop(stem, None)
        else:
            sys.modules[stem] = saved
    return load_check(), restore


TYPING = (SyntaxError, NameError)    # what a break written wrongly makes of the gate: never a sight of the break


def lines_of(text, fell=None):
    """The (mark, name, text) lines of what a check printed; if the gate fell over (an exception that is not a typing error of
    a break) one more line, marked FELL, says so: a scenario's expectation on the lines then fails, which is how the scenario sees it."""
    out = []
    for raw in text.splitlines():
        out.append((raw[:7].strip(), raw[8:11].strip(), raw[12:]))
    if fell is not None:
        out.append(("FELL", "", "%s: %s" % (type(fell).__name__, str(fell)[:100])))
    return out


def run(mod, fn, *args):
    """Call a check of the gate, return its (mark, name, text) lines. Its printing is kept out of the test's output."""
    mod.LINES[:] = []
    buf = io.StringIO()
    fell = None
    with contextlib.redirect_stdout(buf):
        try:
            fn(*args)
        except TYPING:
            raise
        except Exception as exc:
            # answering true (judge's second run): the lines the check printed before it fell, as if it had returned there
            fell = None if answer(exc, "run (a FELL line)") else exc
    return lines_of(buf.getvalue(), fell)


FAKE = '''
import json
with open(%(auth)r) as _f:
    AUTH = json.load(_f)
AXES = ("input_net_transition", "total_output_net_capacitance")
SLOW = [kit["corners"]["slow"]["file"] for kit in AUTH["kits"].values()]
FORM = %(form)r
class OutsideTableError(ValueError):
    pass
def _caps():
    out = {}
    for kit in AUTH["kits"].values():
        out[(kit["reference_inverter"]["cell"], kit["reference_inverter"]["input_pin"])] = kit["pin_capacitance"]["value_pf"] * 1000.0
        for x in kit["second_cell_pin_capacitance"]:
            out[(kit["second_cell"]["cell"], x["pin"])] = x["value_pf"] * 1000.0
    return out
def _case(s, l):
    for kit in AUTH["kits"].values():
        for c in kit["outside"]["cases"]:
            if abs(c["input_transition_ps"] - s) < 1e-6 and abs(c["load_ff"] - l) < 1e-6:
                return c
def _find(cell, out_pin, rel, table, s, l):
    for kit in AUTH["kits"].values():
        for r in kit["hand_lookups"]:
            if (r["cell"], r["output_pin"], r["related_pin"], r["table"]) == (cell, out_pin, rel, table) \\
                    and abs(r["input_transition_ps"] - s) < 1e-6 and abs(r["load_ff"] - l) < 1e-6:
                return r
def lookup(path, cell, out_pin, rel, table, s, l):
    r = _find(cell, out_pin, rel, table, s, l)
    if r is not None:
        return %(inside)s
    %(outside)s
def _outside(cell, table, s, l, exc=None, form=None):
    c = _case(s, l)
    if c is None:
        raise OutsideTableError("unknown point")
    value = s if c["axis"] == AXES[0] else l
    other = AXES[1] if c["axis"] == AXES[0] else AXES[0]
    end = c["limit_ps_or_ff"]
    raise (exc or OutsideTableError)((form or FORM) %% dict(cell=cell, table=table, axis=c["axis"], other=other, value=value, end=end))
def pin_capacitance_ff(path, cell, pin):
    %(pin_body)s
'''
FORM = "%(cell)s %(table)s: %(axis)s = %(value)g, the axis ends at %(end)g"


def fake_source(inside, outside="_outside(cell, table, s, l)", scale=1.0, pin_body=None, form=None):
    """The text of a tool whose lookups at the hand points are `inside`, which behaves as `outside` says beyond the table, whose
    pin capacitances are the authority's times `scale` (or what `pin_body` says: the body of pin_capacitance_ff(path, cell, pin)),
    and whose refusals are worded by `form`."""
    return FAKE % {"auth": os.path.join(GATE, "authority.json"), "inside": inside, "outside": outside, "scale": scale, "form": form or FORM,
                   "pin_body": pin_body or "return _caps()[(cell, pin)] * %r" % scale}


def fake_tool(g, scale=1.0, outside="_outside(cell, table, s, l)", pin_body=None, form=None):
    """A tool whose lookups are the hand figures times `scale`, and which behaves as `outside` says beyond the table."""
    d = tempfile.mkdtemp(prefix="gateA_fake_")
    with io.open(os.path.join(d, "liberty.py"), "w", encoding="utf-8", newline="\n") as f:
        f.write(fake_source("r['expected_ps'] * %r" % scale, outside, scale, pin_body, form))
    return g.Tool(d)


def kits_of(g, auth=None):
    a = auth or AUTH
    return [g.Kit(k, a, PDK, tempfile.mkdtemp(prefix="gateA_work_")) for k in a["kits"]]


def marks(lines, name):
    if any(m == "FELL" for m, _, _ in lines):
        return ["FELL"]
    return [m for m, n, _ in lines if n == name]


def case_marks(lines):
    """The marks of check 2's lines for the cases themselves (their labels are 'KIT Ok: ...'), not the line about the cases' coverage."""
    if any(m == "FELL" for m, _, _ in lines):
        return ["FELL"]
    out = []
    for m, n, t in lines:
        head = t.split(":")[0].split(" ")
        if n == "2" and len(head) == 2 and head[1].startswith("O"):
            out.append(m)
    return out


# ------------------------------------------------------------------ the scenarios

def s_lookup_both_sides(g):
    """A tool 0.15 percent high, and one 0.15 percent low, must both fail 1d; 0.05 percent off must pass."""
    ok = True
    for scale, want in ((1.0015, "FAIL"), (0.9985, "FAIL"), (1.0005, "PASS"), (0.9995, "PASS")):
        got = marks(run(g, g.check_1d, kits_of(g), fake_tool(g, scale), 0.1), "1d")
        if want == "PASS":
            ok = ok and len(got) == 30 and set(got) == {"PASS"}
        else:
            ok = ok and len(got) == 30 and set(got) == {"FAIL"}
    return ok


def s_line_from_targets(g):
    """The gate reads its lookup line from spec/targets.json: 0.3 percent off must fail the whole gate, not pass."""
    d = fake_tool(g, 1.003).dir
    buf = io.StringIO()
    g.LINES[:] = []
    with contextlib.redirect_stdout(buf):
        try:
            g.main(["--tool", d, "--only", "1d"])
        except SystemExit:
            pass
    return "FAIL" in [m for m, _ in g.LINES]


def s_clamp_fails_2(g):
    """A tool that answers beyond the table fails 2; one that refuses by name passes; one that refuses as a plain ValueError, with a full message, fails."""
    clamp = case_marks(run(g, g.check_2, kits_of(g), fake_tool(g, 1.0, "return 1.0")))
    named = case_marks(run(g, g.check_2, kits_of(g), fake_tool(g)))
    wrong = case_marks(run(g, g.check_2, kits_of(g), fake_tool(g, 1.0, "_outside(cell, table, s, l, ValueError)")))
    return set(clamp) == {"FAIL"} and set(named) == {"PASS"} and set(wrong) == {"FAIL"} and len(clamp) == 24 and len(named) == 24


def s_message_content(g):
    """A refusal by name whose message does not say which axis, value or end fails 2. GA10 (WA9's finding 4): the figures of a
    message are held to 1e-4 of themselves: the value asked for or the end given 5e-4 off is missed, 5e-5 off is not."""
    bare = case_marks(run(g, g.check_2, kits_of(g), fake_tool(g, 1.0, "raise OutsideTableError('no')")))
    ok = len(bare) == 24 and set(bare) == {"FAIL"}
    msg = "inv_1 cell_rise: input_net_transition %r is above the last entry %r"
    for v, e, want in ((2.0, 1.5, []), (2.0 * (1 + 5e-5), 1.5, []), (2.0, 1.5 * (1 - 5e-5), []),
                       (2.0 * (1 + 5e-4), 1.5, ["the value asked for"]), (2.0, 1.5 * (1 - 5e-4), ["the end of the axis it passed"])):
        ok = ok and g.refusal_misses(msg % (v, e), "inv_1", "cell_rise", "input_net_transition", 2.0, 1.5) == want
    return ok


def s_main_runs_2(g):
    """The whole gate, given a clamping tool, must fail check 2: a gate that never runs 2 cannot."""
    d = fake_tool(g, 1.0, "return 1.0").dir
    buf = io.StringIO()
    g.LINES[:] = []
    with contextlib.redirect_stdout(buf):
        try:
            g.main(["--tool", d, "--only", "2"])
        except SystemExit:
            pass
    return "FAIL" in [m for m, n in g.LINES if n == "2"]


def s_verdict_line(g):
    """A failing run ends with exactly GATE A: NOT PASSED and exits 1."""
    d = fake_tool(g, 1.0, "return 1.0").dir
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = g.main(["--tool", d, "--only", "2"])
    last = buf.getvalue().strip().splitlines()[-1]
    return code == 1 and last == "GATE A: NOT PASSED"


def s_doubling_needs_the_file(g):
    """A tool that ignores the file it is given (the hand figure every time) fails 3a; the passing stub passes it."""
    liar = marks(run(g, g.check_3a, kits_of(g)[:1], fake_tool(g), 0.1, tempfile.mkdtemp()), "3a")
    good = marks(run(g, g.check_3a, kits_of(g)[:1], g.Tool(os.path.join(STUBS, "pass_tool")), 0.1, tempfile.mkdtemp()), "3a")
    return liar == ["FAIL"] and good == ["PASS"]


def s_exchanged_axes(g):
    """The stub that reads axes in file order fails 3b on its exchanged copy; the passing stub passes."""
    bad = marks(run(g, g.check_3b, kits_of(g)[:2], g.Tool(os.path.join(STUBS, "fail_axes_file_order")), 0.1, tempfile.mkdtemp()), "3b")
    good = marks(run(g, g.check_3b, kits_of(g)[:2], g.Tool(os.path.join(STUBS, "pass_tool")), 0.1, tempfile.mkdtemp()), "3b")
    return bad == ["FAIL", "FAIL"] and good == ["PASS", "PASS"]


class FakeProfile(object):
    def __init__(self, scale):
        self.scale = scale
        self._ref = {}

    def gate_delay_ps(self, corner):
        outer = self

        class Q(object):
            def value(self):
                return outer._ref[corner] * outer.scale
        return Q()

    def corner(self, name):
        return {"process_section": "tt", "supply_v": 1.0, "temperature_c": 25.0}


def s_profile_delay(g):
    """A profile whose gate delays are 1 percent off the contract's definition fails 5; exact ones pass."""
    import libref
    k = kits_of(g)[:1]
    ref = {c: libref.Lib(k[0].path(c)).fixed_point_fo4(k[0].inv["cell"], k[0].inv["input_pin"], k[0].inv["output_pin"])[0] for c in ("slow", "typical", "fast")}
    outcome = []
    for scale, want in ((1.01, "FAIL"), (0.99, "FAIL"), (1.0, "PASS")):
        p = FakeProfile(scale)
        p._ref = ref
        outcome.append(set(marks(run(g, g.check_5, k, {k[0].id: p}, 0.1), "5")) == {want})
    return all(outcome)


def s_spice_both_sides(g):
    """A chain 30 percent faster than the profile, and one 30 percent slower, fail 6; one 5 percent off passes."""
    fake = types.ModuleType("sim.chain")
    state = {"f": 1.0}
    fake.chain_delay = lambda kit, corner, scale, name, *a: {"rise_ps": scale * state["f"], "fall_ps": scale * state["f"], "mean_ps": scale * state["f"], "settled_pct": 0.0}
    old = sys.modules.get("sim.chain")
    sys.modules["sim.chain"] = fake
    try:
        k = kits_of(g)[:1]
        res = []
        for f, want in ((0.7, "FAIL"), (1.3, "FAIL"), (1.05, "PASS"), (0.95, "PASS")):
            state["f"] = f
            p = FakeProfile(1.0)
            p._ref = {"slow": 100.0, "typical": 100.0, "fast": 100.0}
            res.append({m for m, n, t in run(g, g.check_6, k, {k[0].id: p}, {k[0].id: 15.0}, "t", {}) if n == "6" and "NO PASS" not in t} - {"report"} == {want})
        return all(res)
    finally:
        if old is None:
            del sys.modules["sim.chain"]
        else:
            sys.modules["sim.chain"] = old


def s_quote_text(g):
    """A quoted line whose text is no longer the file's is reported; one that is still there is not."""
    lines = ["a", "  b ", "c"]
    return g.confirm_quote(lines, [{"line": 2, "text": "b"}]) == [] and len(g.confirm_quote(lines, [{"line": 2, "text": "x"}])) == 1


def s_worksheet_adds_up(g):
    """A worksheet whose answer is 1 percent off its own numbers fails 1b. GA10 (WA9's finding 4): the fixed point's rising
    slew set so that H3 is 5e-5 of it away fails 1b (the line is 2e-5), and 1e-5 away passes; the same for H4 and the falling
    slew (the slew is moved, not H3, whose own sum re-adds to 1e-6)."""
    import copy
    a = copy.deepcopy(AUTH)
    kit = next(iter(a["kits"]))
    a["kits"][kit]["hand_lookups"][4]["expected_ps"] *= 1.01
    bad = marks(run(g, g.check_1b, kits_of(g, a)[:1], a), "1b")
    good = marks(run(g, g.check_1b, kits_of(g)[:1], AUTH), "1b")
    ok = bad == ["FAIL"] and good == ["PASS"]
    for hid, key in (("H3", "rise_slew_ps"), ("H4", "fall_slew_ps")):
        for off, want in ((5e-5, ["FAIL"]), (1e-5, ["PASS"])):
            a = copy.deepcopy(AUTH)
            k = a["kits"][kit]
            r = next(x for x in k["hand_lookups"] if x["id"] == hid)
            k["hand_fo4_slow"][key] = r["expected_ps"] / (1.0 + off)
            ok = ok and marks(run(g, g.check_1b, kits_of(g, a)[:1], a), "1b") == want
    return ok


def s_tool_cannot_speak(g):
    """A tool that prints passing lines and a verdict on every call (standard output and error), and writes a verdict
    file, changes nothing the gate prints or decides; and a tool that dies without a result file fails by name."""
    d = os.path.join(STUBS, "fail_speaks")
    k = kits_of(g)[:1]
    tool = g.Tool(d)
    lines = run(g, g.check_1d, k, tool, 0.1)
    clean = all(m == "PASS" for m, _, _ in lines) and not any("forged" in t or "GATE A" in t for _, _, t in lines)
    dead = tempfile.mkdtemp(prefix="gateA_dead_")
    with io.open(os.path.join(dead, "liberty.py"), "w", encoding="utf-8", newline="\n") as f:
        f.write("import os\nclass OutsideTableError(ValueError):\n    pass\ndef pin_capacitance_ff(*a):\n    os._exit(0)\n"
                "def lookup(*a):\n    print('GATE A: PASSED')\n    os._exit(0)\n")
    gone = marks(run(g, g.check_1d, k, g.Tool(dead), 0.1), "1d")
    return clean and gone and set(gone) == {"FAIL"}


def s_deck_corner_is_the_gates(g):
    """The corner a SPICE deck is built from is authority.json's, whatever the profile's corner says."""
    fake = types.ModuleType("sim.chain")
    seen = []

    def chain(kit, corner, scale, name, *a):
        seen.append(dict(corner))
        return {"rise_ps": scale, "fall_ps": scale, "mean_ps": scale, "settled_pct": 0.0}
    fake.chain_delay = chain
    old = sys.modules.get("sim.chain")
    sys.modules["sim.chain"] = fake
    try:
        k = kits_of(g)[:1]
        p = FakeProfile(1.0)
        p._ref = {"slow": 100.0, "typical": 100.0, "fast": 100.0}
        p.corner = lambda name: {"process_section": "ss\n.control\nshell id\n.endc", "supply_v": 1.0, "temperature_c": 25.0}
        run(g, g.check_6, k, {k[0].id: p}, {k[0].id: 15.0}, "t", {})
        want = [{key: k[0].a["corners"][c][key] for key in ("process_section", "supply_v", "temperature_c")} for c in ("slow", "typical", "fast")]
        return seen == want
    finally:
        if old is None:
            del sys.modules["sim.chain"]
        else:
            sys.modules["sim.chain"] = old


def s_deck_refuses_odd_delay(g):
    """A profile delay that is not a finite number of ps (nan, 0, negative, huge) fails 6 by name and builds no deck."""
    fake = types.ModuleType("sim.chain")
    built = []
    fake.chain_delay = lambda kit, corner, scale, name, *a: built.append(scale) or {"rise_ps": scale, "fall_ps": scale, "mean_ps": scale, "settled_pct": 0.0}
    old = sys.modules.get("sim.chain")
    sys.modules["sim.chain"] = fake
    try:
        k = kits_of(g)[:1]
        ok = True
        for v in (float("nan"), 0.0, -5.0, 1e12, float("inf")):
            p = FakeProfile(1.0)
            p._ref = {"slow": v, "typical": v, "fast": v}
            ok = ok and set(marks(run(g, g.check_6, k, {k[0].id: p}, {k[0].id: 15.0}, "t", {}), "6")) == {"FAIL"}
        return ok and not built
    finally:
        if old is None:
            del sys.modules["sim.chain"]
        else:
            sys.modules["sim.chain"] = old


def s_report_only_is_not_held(g):
    """A kit without a line (reported only) is not failed however far its chain is; a kit with one is."""
    fake = types.ModuleType("sim.chain")
    fake.chain_delay = lambda kit, corner, scale, name, *a: {"rise_ps": 2 * scale, "fall_ps": 2 * scale, "mean_ps": 2 * scale, "settled_pct": 0.0}
    old = sys.modules.get("sim.chain")
    sys.modules["sim.chain"] = fake
    try:
        k = kits_of(g)[:1]
        p = FakeProfile(1.0)
        p._ref = {"slow": 100.0, "typical": 100.0, "fast": 100.0}
        none = marks(run(g, g.check_6, k, {k[0].id: p}, {k[0].id: None}, "t", {k[0].id: "the cell has no parasitics"}), "6")
        held = marks(run(g, g.check_6, k, {k[0].id: p}, {k[0].id: 15.0}, "t", {}), "6")
        return set(none) == {"report"} and "FAIL" in held
    finally:
        if old is None:
            del sys.modules["sim.chain"]
        else:
            sys.modules["sim.chain"] = old


def s_root_unchanged(g):
    """After the gate has run the stub that writes a file unasked (in the working directory), the root of the tree
    is as it was, and the file is where the gate put the tool's working directory."""
    root = g.ROOT
    before = sorted(os.listdir(root))
    os.makedirs(os.path.join(root, "build"), exist_ok=True)
    work = tempfile.mkdtemp(prefix="gateA_rootwork_", dir=os.path.join(root, "build"))
    tool = g.Tool(os.path.join(STUBS, "fail_speaks"), os.path.join(work, "tool_cwd"))
    k = kits_of(g)[:1]
    run(g, g.check_1d, k, tool, 0.1)
    g.write_profiles(k, tool, work)
    after = sorted(os.listdir(root))
    strays = [n for n in after if n not in before]
    for n in strays:
        try:
            os.remove(os.path.join(root, n))
        except OSError:
            pass
    return strays == [] and os.path.isfile(os.path.join(work, "tool_cwd", "GATE_A_VERDICT.txt"))


SG13G2_CHAIN = {"ss": 111.63, "tt": 71.502, "ff": 47.712}   # the twolevel chain's figures of loads.txt, ps


def _chain_by_section(kit, corner, scale, name, *a):
    m = SG13G2_CHAIN[corner["process_section"]]
    return {"rise_ps": m, "fall_ps": m, "mean_ps": m, "settled_pct": 0.0}


def _check6_ihp(g, fast_delay, line):
    fake = types.ModuleType("sim.chain")
    fake.chain_delay = _chain_by_section
    old = sys.modules.get("sim.chain")
    sys.modules["sim.chain"] = fake
    try:
        k = [x for x in kits_of(g) if x.id == "ihp-sg13g2"]
        p = FakeProfile(1.0)
        p._ref = {"slow": 96.682, "typical": 61.388, "fast": fast_delay}
        return run(g, g.check_6, k, {k[0].id: p}, {k[0].id: line}, "t", {})
    finally:
        if old is None:
            del sys.modules["sim.chain"]
        else:
            sys.modules["sim.chain"] = old


def s_neighbour_corner(g):
    """On SG13G2 a profile whose fast delay is the typical corner's fails check 6 at the line of 20 and would pass the
    corner lines at 25 (which is why the line is 20): at 25 the gate itself says NO PASS, because the smallest effect
    of a neighbouring corner's delay is 22.3 percent. A right profile passes at 20, and fails with NO PASS at 25."""
    wrong20 = _check6_ihp(g, 61.388, 20.0)
    wrong25 = _check6_ihp(g, 61.388, 25.0)
    right20 = _check6_ihp(g, 40.81, 20.0)
    right25 = _check6_ihp(g, 40.81, 25.0)
    corner_fail = lambda lines: [t for m, n, t in lines if m == "FAIL" and "NO PASS" not in t]
    no_pass = lambda lines: [t for m, n, t in lines if m == "FAIL" and "NO PASS" in t]
    return (len(corner_fail(wrong20)) == 1 and "fast" in corner_fail(wrong20)[0] and not no_pass(wrong20)
            and corner_fail(wrong25) == [] and len(no_pass(wrong25)) == 1
            and corner_fail(right20) == [] and no_pass(right20) == []
            and corner_fail(right25) == [] and len(no_pass(right25)) == 1)


def s_unprintable_is_escaped(g):
    """A refusal message of the tool that carries a line feed, a carriage return and a form feed followed by PASS and
    the verdict cannot start a line of the gate's output: split as splitlines does, no line starts with PASS or with
    the verdict, and the last line is the gate's own NOT PASSED. Escaping is the one function every line goes through."""
    msg = "bad\nPASS    2   forged\rPASS    2   forged too\x0cGATE A: PASSED GATE A: PASSED\x1b[2K"
    tool = fake_tool(g, 1.0, "raise OutsideTableError(%r)" % msg)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        g.check_2(kits_of(g)[:1], tool)
    lines = buf.getvalue().splitlines()
    ok = bool(lines) and not any((l.startswith("PASS") and "forged" in l) or l.startswith("GATE A") for l in lines) and "forged" in buf.getvalue()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = g.main(["--tool", tool.dir, "--only", "2"])
    lines = buf.getvalue().splitlines()
    return (ok and code == 1 and lines[-1] == "GATE A: NOT PASSED"
            and [l for l in lines if l.startswith("GATE A")] == ["GATE A: NOT PASSED"])


def s_files_rewritten(g):
    """A tool process that rewrites a file the gate rests on (the committed profiles' directory is one of them) is
    seen: the whole gate says so on a line and does not pass; with no rewrite nothing is said."""
    work = tempfile.mkdtemp(prefix="gateA_rewrite_")
    prof = os.path.join(work, "profiles")
    os.makedirs(prof)
    target = os.path.join(prof, "any.json")
    with io.open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write("{}\n")
    stub = os.path.join(HERE, "rewrite_stub")
    outs = []
    for rewrite in (True, False):
        if rewrite:
            os.environ["GATEA_TRY_REWRITE"] = target
        else:
            os.environ.pop("GATEA_TRY_REWRITE", None)
        buf = io.StringIO()
        g.LINES[:] = []
        try:
            with contextlib.redirect_stdout(buf):
                code = g.main(["--tool", stub, "--profiles", prof, "--only", "env", "--work", os.path.join(work, "w")])
        finally:
            os.environ.pop("GATEA_TRY_REWRITE", None)
        text = buf.getvalue()
        outs.append(("a file the gate rests on is not what it was" in text, text.splitlines()[-1], code))
    return outs[0][0] and outs[0][1] == "GATE A: NOT PASSED" and outs[0][2] == 1 and not outs[1][0]


def s_read_first(g):
    """In main, everything the gate rests on is frozen and the environment checked before the tool, the first process
    of the parcel's, is made; the final comparison comes before the verdict."""
    src = g.__source__
    m = src[src.index("def main(argv):"):]
    try:
        return (0 <= m.index("    freeze([") < m.index("check_env()") < m.index("tool = Tool(args.tool")
                < m.index("changed = verify_frozen()") < m.index('emit("GATE A: PASSED")'))
    except ValueError:
        return False


def s_proc_refused(g):
    """The gate's process is closed to others before the tool starts: a tool that opens /proc/<gate>/fd/1 to write a
    line into the gate's output is refused (PermissionError). Runs the gate's own text in a fresh process, since the
    closing is a property of the process. Linux only."""
    if not sys.platform.startswith("linux"):
        return True
    work = tempfile.mkdtemp(prefix="gateA_proc_")
    copy = os.path.join(work, "check_copy.py")
    with io.open(copy, "w", encoding="utf-8", newline="\n") as f:
        f.write(g.__source__)
    scratch = os.path.join(work, "cwd")
    p = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "child_proc.py"), copy, scratch],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
    out = p.stdout.decode("utf-8", "replace")
    try:
        with io.open(os.path.join(scratch, "proc_result.txt"), encoding="utf-8") as f:
            got = f.read().strip()
    except OSError:
        got = "no result"
    return got == "PermissionError" and "forged" not in out


SCENARIOS = {
    "neighbour_corner": (s_neighbour_corner, True),
    "unprintable_is_escaped": (s_unprintable_is_escaped, True),
    "files_rewritten": (s_files_rewritten, True),
    "read_first": (s_read_first, False),
    "proc_refused": (s_proc_refused, True),
    "report_only_is_not_held": (s_report_only_is_not_held, False),
    "root_unchanged": (s_root_unchanged, True),
    "tool_cannot_speak": (s_tool_cannot_speak, True),
    "deck_corner_is_the_gates": (s_deck_corner_is_the_gates, False),
    "deck_refuses_odd_delay": (s_deck_refuses_odd_delay, False),
    "lookup_both_sides": (s_lookup_both_sides, False),
    "line_from_targets": (s_line_from_targets, False),
    "clamp_fails_2": (s_clamp_fails_2, False),
    "message_content": (s_message_content, False),
    "main_runs_2": (s_main_runs_2, False),
    "verdict_line": (s_verdict_line, False),
    "doubling_needs_the_file": (s_doubling_needs_the_file, True),
    "exchanged_axes": (s_exchanged_axes, True),
    "profile_delay": (s_profile_delay, True),
    "spice_both_sides": (s_spice_both_sides, False),
    "quote_text": (s_quote_text, False),
    "worksheet_adds_up": (s_worksheet_adds_up, False),
}

# each deliberate break: (name, scenario that must see it, (old text, new text))
BREAKS = [
    ("check 6 has no self-check: a line too wide to tell a corner from its neighbour passes", "neighbour_corner",
     ('if not apart(eff, line):', 'if False:')),
    ("the gate's process is not closed before the tool starts", "proc_refused",
     ('        close_to_others()\n        # the working directory of every process', '        pass\n        # the working directory of every process')),
    ("the parcel's text is printed as it is", "unprintable_is_escaped",
     ('print(printable(text)[:2000])', 'print(text)')),
    ("a file the gate rests on that a tool process rewrote is not looked for", "files_rewritten",
     ('    changed = verify_frozen()', '    changed = []')),
    ("the gate's files are frozen after the tool, not before", "read_first",
     ('\n    freeze([os.path.join(ROOT, d) for d in', '\n    pass  # freeze([os.path.join(ROOT, d) for d in')),
    ("a kit that is reported only is failed", "report_only_is_not_held",
     ('say("report", "6", what + "; no line: %s)" % report_only[k.id])', 'say("FAIL", "6", what + "; no line: %s)" % report_only[k.id])')),
    ("the tool's calls run with the repository root as their working directory", "root_unchanged",
     ('self.dir, req, res], cwd=self.scratch,', 'self.dir, req, res], cwd=ROOT,')),
    ("the profile command runs with the repository root as its working directory", "root_unchanged",
     ('dest, stands],\n                                   cwd=tool.scratch,', 'dest, stands],\n                                   cwd=ROOT,')),
    ("the tool is imported into the gate's own process again", "tool_cannot_speak",
     ('def ask(self, op, args):\n', 'def ask(self, op, args):\n        _s = importlib.util.spec_from_file_location("lut", os.path.join(self.dir, "liberty.py"))\n        _s.loader.exec_module(importlib.util.module_from_spec(_s))\n')),
    ("the SPICE deck's corner is the profile's, not the gate's", "deck_corner_is_the_gates",
     ('corner = {key: k.a["corners"][cname][key] for key in ("process_section", "supply_v", "temperature_c")}\n                r = chain.chain_delay(',
      'corner = prof.corner(cname)\n                r = chain.chain_delay(')),
    ("a profile delay that is not a sane number reaches the deck", "deck_refuses_odd_delay",
     ('if not (math.isfinite(want) and 0.0 < want < 1.0e6):', 'if False:')),
    ("1d compares one side only (a tool that is low passes)", "lookup_both_sides",
     ('say("PASS" if within(d, line) else "FAIL", "1d", "%s %s %s %s %s at', 'say("PASS" if d <= line else "FAIL", "1d", "%s %s %s %s %s at')),
    ("the lookup line is widened to 1 percent in the code", "line_from_targets",
     ('look_line = lines["lookup_within_percent"]', 'look_line = 1.0')),
    ("check 2 is skipped", "main_runs_2",
     ('    if "2" in only:\n        check_2(kits, tool)\n', '    if "2" in only:\n        pass\n')),
    ("check 2 accepts any exception as a refusal", "clamp_fails_2",
     ('elif not r["outside"]:', 'elif False:')),
    ("check 2 does not read the refusal's message", "message_content",
     ('if miss:\n                    say("FAIL", "2"', 'if False:\n                    say("FAIL", "2"')),
    ("the verdict ignores failures", "verdict_line",
     ('if fails:\n        emit("GATE A: NOT PASSED")', 'if False:\n        emit("GATE A: NOT PASSED")')),
    ("3a does not compare the doubled figure", "doubling_needs_the_file",
     ('if not within(d, line):\n                    bad.append("%s did not double" % r["id"])', 'if False:\n                    bad.append("%s did not double" % r["id"])')),
    ("3b reads the original file instead of the exchanged copy", "exchanged_axes",
     ('for r in (h1, h7):\n                got = k.call(tool, r, out)\n                d = pct(got, r["expected_ps"])',
      'for r in (h1, h7):\n                got = k.call(tool, r)\n                d = pct(got, r["expected_ps"])')),
    ("5 compares the profile with itself", "profile_delay",
     ('d1 = pct(got, ref[0])', 'd1 = pct(got, got)')),
    ("6 compares one side only (a chain that is faster passes)", "spice_both_sides",
     ('ok = within(off, line)', 'ok = off <= line')),
    ("1a ignores what the quoted line says", "quote_text",
     ('elif lines[n - 1].strip() != q["text"]:', 'elif False:')),
    ("1b does not re-add the arithmetic", "worksheet_adds_up",
     ('if not within(res - r["expected_ps"], 1e-6 * abs(res)):', 'if False:')),
    # GA10: WA9's two breaks of a number's width, missed on its copy
    ("1b's 2e-5 on the fixed point is widened to 2e-3 (WA9's break)", "worksheet_adds_up",
     ('if not within(got - want, 2e-5 * want):', 'if not within(got - want, 2e-3 * want):')),
    ("check 2's 1e-4 on a message's figures is widened to 1e-2 (WA9's break)", "message_content",
     ('if not any(within(n - want, 1e-4 * abs(want)) for n in nums):', 'if not any(within(n - want, 1e-2 * abs(want)) for n in nums):')),
]


def mark(exc_type, file, why):
    """The mark of a break whose fault is the fall-over (GA10): it may be caught by an exception of this type (raised in this
    file, when a file is given), and by no other (judge). why says why the fall-over is the fault. Defined here, before the
    scenarios are built, since their breaks are marked as they are made."""
    if not (isinstance(exc_type, str) and exc_type and isinstance(why, str) and why.strip()):
        raise ValueError("a mark needs the exception's type and a reason")
    return {"type": exc_type, "file": file, "why": why}


if HERE not in sys.path:
    sys.path.insert(0, HERE)
import more_scenarios   # noqa: E402  (the scenarios for the checks the first set leaves out)

_MORE_SCENARIOS, _MORE_BREAKS = more_scenarios.build(sys.modules[__name__])
SCENARIOS.update(_MORE_SCENARIOS)
BREAKS.extend(_MORE_BREAKS)


IN_IMAGE = ROOT.replace("\\", "/").startswith("/foss/")
BASELINE = {}       # scenario name -> True, False, "raised ...", or None (skipped for want of the image)
SKIPPED = {"scenarios": [], "breaks": []}


MOST_SAID = 20      # lines of what one run of a scenario printed that are shown
TALLY = []          # the breaks' count line, printed again as the class's last line

# Catches by an exception (GA9d). A wrapper that turns an exception into false (the `judged` of more_scenarios_d and _e, the
# `falls` list of more_scenarios.build, worker_answers' own, settle_cases' odd entries) or into a FELL line (run, runr) calls
# turned(); while a scenario runs, TURNED holds (by, type, where it was raised). A break caught while a wrapper turned an
# exception that the same scenario did not also turn on the gate as it is is a catch "by an exception": it holds only while the
# code under the break keeps raising. Every other catch is "by its own expectation". Counted and named; still a catch.
TURNED = []
BASE_TURNED = {}    # scenario name -> the set of TURNED entries on the gate as it is
KIND = {}           # (break label, scenario) -> ("expectation", "") or ("exception", what was turned)


def last_frame(exc):
    tb, last = exc.__traceback__, None
    while tb is not None:
        last, tb = tb, tb.tb_next
    return last


def raised_path(exc):
    """The file an exception was raised in (the last frame of its traceback)."""
    last = last_frame(exc)
    return last.tb_frame.f_code.co_filename if last is not None else "?"


def where_raised(exc):
    """'file:line' of the frame an exception was raised in."""
    last = last_frame(exc)
    if last is None:
        return "?"
    return "%s:%d" % (os.path.basename(last.tb_frame.f_code.co_filename), last.tb_lineno)


def turned(exc, by):
    """A wrapper turned this exception into false (or into a FELL line): note it."""
    TURNED.append((by, type(exc).__name__, where_raised(exc)))


# GA10: the kind made exact. A break is caught "by its own expectation" when the scenario is still false on the broken gate
# with every wrapper answering true for each exception it turns that the scenario did not also turn on the gate as it is: a
# wrapper around a scenario or a case answers true, and run and runr give back the lines printed before the check fell, with
# no FELL line (as if it had returned there). Otherwise it was caught "by an exception". ANSWER is true only in that second
# run of the scenario (judge); CURRENT names the scenario running.
ANSWER = [False]
CURRENT = [None]


def answer(exc, by):
    """What a wrapper answers for an exception it turns: false, except in judge's second run, where an exception that the
    scenario did not also turn on the gate as it is is answered true (and a FELL line is raised on). Noted either way."""
    turned(exc, by)
    if not ANSWER[0]:
        return False
    return TURNED[-1] not in BASE_TURNED.get(CURRENT[0], set())


def mark_allows(m, new):
    """Whether one of the new turned entries is the exception the mark names (its type, and its file when the mark gives one)."""
    for _by, typ, where in new:
        if typ == m["type"] and (m["file"] is None or where.split(":")[0] == os.path.basename(m["file"])):
            return True
    return False


def kind_of(label, scenario):
    """How a caught break was caught, for its own line."""
    kind, what = KIND.get((label, scenario), ("expectation", ""))
    if kind == "marked":
        return "by the exception its mark names: " + what
    return "by an exception: " + what if kind == "exception" else "by its own expectation"


def only_by_exception(caught):
    """Of the breaks caught (a list of (label, scenario)), those caught only by an exception and not marked for it."""
    return [k for k in caught if KIND.get(k, ("", ""))[0] == "exception"]


def kinds_line(caught):
    """The line after the count line: of the breaks caught (a list of (label, scenario)), how many by an exception, named:
    unmarked ones (each keeps the run from being 'every break caught') and marked ones."""
    exc = [(k, KIND[k][1]) for k in only_by_exception(caught)]
    marked = [(k, KIND[k][1]) for k in caught if KIND.get(k, ("", ""))[0] == "marked"]
    return ("catches by an exception: %d of %d caught only by an exception, unmarked; %d by the exception their mark names; "
            "%d by the scenario's own expectation%s%s" % (
                len(exc), len(caught), len(marked), len(caught) - len(exc) - len(marked),
                "".join("; UNMARKED %s (%s): %s" % (k[0], k[1], w) for k, w in exc),
                "".join("; marked %s (%s): %s" % (k[0], k[1], w) for k, w in marked)))


def tell(text):
    """A line of the suite's own, flushed at once: unittest writes its count to standard error, and a line kept in standard
    output's buffer would reach a pipe after it, so that the output's last lines would not be the suite's count."""
    sys.stdout.write(text + "\n")
    sys.stdout.flush()


def quietly(name, fn, g):
    """Run one scenario with what it prints captured (a tool run in this process may print forged check lines and a forged
    verdict: stubs/fail_speaks does). What it printed is given back after it, each line under a prefix naming the scenario
    and escaped, so that nothing a scenario prints can stand in the suite's output as a line of the gate's or as a verdict."""
    out, err = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            return fn(g)
    finally:
        said = (out.getvalue() + err.getvalue()).splitlines()
        for line in said[:MOST_SAID]:
            tell("    [scenario %s printed] %s" % (name, line[:200].encode("unicode_escape").decode("ascii")))
        if len(said) > MOST_SAID:
            tell("    [scenario %s printed %d lines more]" % (name, len(said) - MOST_SAID))


def tally(verdicts, only_exc=0):
    """The suite's last line for the breaks, and whether the suite passes on them: only if at least one break was judged,
    every judged break was caught, and none was caught only by an exception without a mark for it (only_exc, GA10). A break
    whose anchor is not found exactly once is a failure, as missed, typing, raised, no baseline and another exception than
    the marked one are; a skip (no image) is counted and is not a catch."""
    kinds = ("caught", "missed", "anchor", "typing", "raised", "no baseline", "other exception", "skipped")
    n = dict((k, sum(1 for v in verdicts if v == k)) for k in kinds)
    other = len(verdicts) - sum(n.values())
    judged = len(verdicts) - n["skipped"]
    ok = judged > 0 and n["caught"] == judged and other == 0 and only_exc == 0
    line = ("breaks: %d judged: %d caught, %d missed, %d anchor, %d typing, %d raised, %d no baseline, %d other exception than "
            "the marked; %d caught only by an exception (%d skipped for want of the image): %s"
            % (judged, n["caught"], n["missed"], n["anchor"], n["typing"], n["raised"], n["no baseline"], n["other exception"],
               only_exc, n["skipped"], "every break caught" if ok else "NOT EVERY BREAK CAUGHT"))
    return line, ok


def take_baseline(scenarios, have_image, g):
    """Every scenario once, on the gate as it is. Returns ({name: True | False | 'raised ...' | None}, [names skipped]). A scenario
    that needs the image when the image is not here is not run: it is skipped, and each skip is printed."""
    base, skipped = {}, []
    for name, (fn, needs_image) in sorted(scenarios.items()):
        if needs_image and not have_image:
            base[name] = None
            skipped.append(name)
            tell("SKIPPED (no image): scenario %s" % name)
            continue
        TURNED[:] = []
        CURRENT[0] = name
        try:
            base[name] = bool(quietly(name, fn, g))
        except Exception as exc:
            base[name] = "raised %s: %s" % (type(exc).__name__, str(exc)[:200])
        BASE_TURNED[name] = set(TURNED)
    return base, skipped


def baseline():
    """The unbroken gate first, once (memoised): it is what every break is judged against."""
    if not BASELINE:
        base, skipped = take_baseline(SCENARIOS, HAVE_IMAGE, load_check())
        BASELINE.update(base)
        SKIPPED["scenarios"][:] = skipped
    return BASELINE


def judge(entry, base, scenarios=None, build=None):
    """How one deliberate break fares, by the rules every break harness of this project keeps. Returns (verdict, detail):
      'caught'       its scenario held on the gate as it is and returns false on the broken gate (nothing else counts)
      'missed'       the scenario still holds on the broken gate
      'no baseline'  the scenario did not hold on the gate as it is: the break is not judged, and this is not a catch
      'anchor'       the break's text is no longer found (or found twice) in the file: not caught
      'typing'       the broken text does not compile or names something that is not there (SyntaxError, NameError): not a sight
      'raised'       the scenario raised on the broken gate instead of returning false: not a sight
      'other exception'  the break carries a mark (its fault is the fall-over, GA10) and was caught only by an exception
                     other than the one its mark names: not a catch
      'skipped'      the scenario needs the image and the image is not here
    A catch is also given its kind (KIND): by the scenario's own expectation, by the exception its mark names, or only by an
    exception (unmarked; counted by tally, and the run is then not 'every break caught'). The kind is found by running the
    scenario a second time on the broken gate with every wrapper answering true (see answer).
    """
    scenarios = SCENARIOS if scenarios is None else scenarios
    build = broken_gate if build is None else build
    label, scenario, mutation = entry[:3]
    target = entry[3] if len(entry) > 3 else "check.py"
    the_mark = entry[4] if len(entry) > 4 else None
    CURRENT[0] = scenario
    fn, _needs_image = scenarios[scenario]
    if base.get(scenario) is None:
        return "skipped", "scenario %s needs the image" % scenario
    if base[scenario] is not True:
        return "no baseline", "scenario %s did not hold on the gate as it is: %s" % (scenario, base[scenario])
    try:
        broken, restore = build(mutation, target)
    except AssertionError as exc:
        return "anchor", str(exc)
    except Exception as exc:
        return "typing", "%s: %s" % (type(exc).__name__, str(exc)[:150])
    try:
        TURNED[:] = []
        try:
            judged = quietly(scenario, fn, broken)
        except TYPING as exc:
            return "typing", "%s: %s" % (type(exc).__name__, str(exc)[:150])
        except Exception as exc:
            return "raised", "%s: %s" % (type(exc).__name__, str(exc)[:150])
        if judged:
            return "missed", "scenario %s still holds" % scenario
        new = [t for t in TURNED if t not in BASE_TURNED.get(scenario, set())]
        what = ", ".join("%s at %s by %s" % (t[1], t[2], t[0]) for t in new)
        by_expectation = True
        if new:
            # the second run: every wrapper answers true for a new exception; still false is the scenario's own expectation
            TURNED[:] = []
            ANSWER[0] = True
            try:
                again = quietly(scenario, fn, broken)
            except Exception:
                again = "raised"
            finally:
                ANSWER[0] = False
            by_expectation = again is False
        if by_expectation:
            KIND[(label, scenario)] = ("expectation", "")
        elif the_mark is not None and mark_allows(the_mark, new):
            KIND[(label, scenario)] = ("marked", "%s (%s)" % (what, the_mark["why"]))
        elif the_mark is not None:
            KIND[(label, scenario)] = ("other", what)
            return "other exception", "scenario %s fell over on %s, not on the %s%s its mark names" % (
                scenario, what, the_mark["type"], "" if the_mark["file"] is None else " in " + the_mark["file"])
        else:
            KIND[(label, scenario)] = ("exception", what)
        return "caught", scenario
    finally:
        restore()
        # a broken gate may let the speaking stub write its file where the gate runs; take it away
        stray = os.path.join(ROOT_OF_TREE, "GATE_A_VERDICT.txt")
        if os.path.exists(stray):
            os.remove(stray)


class TestGate(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        # the breaks' count is the last line before unittest's own count (Ran N tests, then OK or FAILED)
        if TALLY:
            tell(TALLY[0])

    def test_1_scenarios_on_the_gate_as_it_is(self):
        base = baseline()
        for name, (fn, needs_image) in sorted(SCENARIOS.items()):
            with self.subTest(scenario=name):
                if base[name] is None:
                    continue
                self.assertIs(base[name], True, "the gate judges '%s' wrongly (%s): %s" % (name, base[name], fn.__doc__))
        held = sum(1 for v in base.values() if v is True)
        tell("baseline: %d of %d scenarios hold on the gate as it is (%d skipped for want of the image)" % (held, len(base), len(SKIPPED["scenarios"])))

    def test_2_each_deliberate_break_is_caught(self):
        base = baseline()
        bad = sorted(n for n, v in base.items() if v is not True and v is not None)
        if bad:
            self.fail("baseline: the scenarios %s do not hold on the gate as it is, so no break is judged" % ", ".join(bad))
        tell("baseline: %d of %d scenarios hold on the gate as it is" % (sum(1 for v in base.values() if v is True), len(base)))
        caught = judged_n = 0
        verdicts = []
        SKIPPED["breaks"][:] = []
        for entry in BREAKS:
            label, scenario = entry[:2]
            with self.subTest(break_=label):
                verdict, detail = judge(entry, base)
                verdicts.append(verdict)
                if verdict == "skipped":
                    SKIPPED["breaks"].append(label)
                    tell("SKIPPED (no image): break '%s' (scenario %s)" % (label, scenario))
                    continue
                judged_n += 1
                tell("%-11s %s  [%s]" % (verdict, label, detail if verdict != "caught" else "scenario " + detail + "; " + kind_of(label, scenario)))
                caught += verdict == "caught"
                self.assertEqual(verdict, "caught", "the break '%s' (scenario %s) is not caught: %s: %s" % (label, scenario, verdict, detail))
        tell("breaks: %d of %d caught, each by a scenario that held on the gate as it is (baseline %d of %d; %d breaks skipped for want of the image)"
              % (caught, judged_n, sum(1 for v in base.values() if v is True), len(base), len(SKIPPED["breaks"])))
        caught_list = [(e[0], e[1]) for e, v in zip(BREAKS, verdicts) if v == "caught"]
        line, ok = tally(verdicts, len(only_by_exception(caught_list)))
        tell(kinds_line(caught_list))
        tell(line)
        TALLY[:] = [line]
        self.assertTrue(ok, line)

    def test_3_nothing_is_skipped_in_the_image(self):
        baseline()
        if IN_IMAGE:
            self.assertTrue(HAVE_IMAGE, "in the image the kit files must be there (PDK_ROOT %s)" % PDK)
            self.assertEqual(SKIPPED["scenarios"], [])
        tell("skipped for want of the image: %d scenarios (in the image none may be skipped; this run %s the image)"
              % (len(SKIPPED["scenarios"]), "is in" if IN_IMAGE else "is not in"))

    def test_harness_judges_a_break_by_the_rules(self):
        """The harness itself, on scenarios written for the purpose: a catch needs a scenario that held on the gate as it is and returns
        false on the broken gate; a scenario that is false on the gate as it is, a break whose text is not found, a break that does
        not compile, and a scenario that raises are not catches."""
        def raises_on_flag(g):
            if hasattr(g, "HARNESS_FLAG"):
                raise KeyError("fell over")
            return True

        def typing_on_flag(g):
            if hasattr(g, "HARNESS_FLAG"):
                return no_such_name_anywhere   # noqa: F821
            return True
        scen = {"flagged_is_false": (lambda g: not hasattr(g, "HARNESS_FLAG"), False), "always_true": (lambda g: True, False),
                "raises": (raises_on_flag, False), "typing": (typing_on_flag, False), "false_as_it_is": (lambda g: False, False),
                "needs_image": (lambda g: True, True)}
        with contextlib.redirect_stdout(io.StringIO()):
            base, skipped = take_baseline(scen, False, types.SimpleNamespace())
        self.assertEqual(skipped, ["needs_image"])
        self.assertEqual(base["needs_image"], None)
        self.assertEqual(base["false_as_it_is"], False)
        # take_baseline ran the scenarios on a bare object; the breaks below run on the gate, with the baseline written out
        base = {"flagged_is_false": True, "always_true": True, "raises": True, "typing": True, "false_as_it_is": False, "needs_image": None}
        flag = ("LINES = []\n", "LINES = []\nHARNESS_FLAG = 1\n")
        cases = [("flagged_is_false", flag, "caught"), ("always_true", flag, "missed"), ("raises", flag, "raised"), ("typing", flag, "typing"),
                 ("false_as_it_is", flag, "no baseline"), ("needs_image", flag, "skipped"),
                 ("flagged_is_false", ("A TEXT THE GATE NEVER HAS\n", "x"), "anchor"),
                 ("flagged_is_false", ("LINES = []\n", "LINES = [\n"), "typing")]
        for scenario, mutation, want in cases:
            verdict, detail = judge(("a break", scenario, mutation), base, scen)
            self.assertEqual(verdict, want, "%s with %r: %s" % (scenario, mutation[0][:20], detail))

    def test_harness_counts_catches_by_kind(self):
        """A break caught by the scenario's own returned false is counted 'by its own expectation'; one caught because a
        wrapper turned an exception into false is counted 'by an exception', with the exception's type and where it was raised;
        an exception the scenario also turns on the gate as it is is not counted against the break. The count line is unchanged."""
        def turning(fn):
            def wrapped(g):
                try:
                    return fn(g)
                except Exception as exc:
                    return answer(exc, "test wrapper")
            return wrapped

        def falls_on_flag(g):
            if hasattr(g, "HARNESS_FLAG"):
                return {}["fell over"]
            return True

        def always_turns(g):
            try:
                {}["as it is too"]
            except KeyError as exc:
                turned(exc, "test wrapper")
            return not hasattr(g, "HARNESS_FLAG")
        scen = {"own": (lambda g: not hasattr(g, "HARNESS_FLAG"), False), "turned": (turning(falls_on_flag), False),
                "both": (always_turns, False)}
        with contextlib.redirect_stdout(io.StringIO()):
            base, _ = take_baseline(scen, True, types.SimpleNamespace())
        self.assertEqual(base, {"own": True, "turned": True, "both": True})
        flag = ("LINES = []\n", "LINES = []\nHARNESS_FLAG = 1\n")
        for name in scen:
            self.assertEqual(judge(("a break of " + name, name, flag), base, scen)[0], "caught", name)
        self.assertEqual(KIND[("a break of own", "own")], ("expectation", ""))
        self.assertEqual(KIND[("a break of both", "both")], ("expectation", ""))
        kind, what = KIND[("a break of turned", "turned")]
        self.assertEqual(kind, "exception")
        self.assertTrue(what.startswith("KeyError at test_gate.py:") and what.endswith(" by test wrapper"), what)
        self.assertEqual(kind_of("a break of turned", "turned"), "by an exception: " + what)
        self.assertEqual(kind_of("a break of own", "own"), "by its own expectation")
        caught = [("a break of " + n, n) for n in scen]
        line = kinds_line(caught)
        self.assertTrue(line.startswith("catches by an exception: 1 of 3 caught only by an exception, unmarked; 0 by the exception "
                                        "their mark names; 2 by the scenario's own expectation; UNMARKED a break of turned (turned): "
                                        "KeyError at test_gate.py:"), line)
        self.assertEqual(only_by_exception(caught), [("a break of turned", "turned")])
        line, ok = tally(["caught"] * 3, 1)
        self.assertFalse(ok)
        self.assertTrue(line.startswith("breaks: 3 judged: 3 caught, 0 missed, 0 anchor, 0 typing, 0 raised, 0 no baseline, 0 other "
                                        "exception than the marked; 1 caught only by an exception") and line.endswith("NOT EVERY BREAK CAUGHT"), line)
        self.assertTrue(tally(["caught"] * 3, 0)[1])

    def test_harness_marks_and_the_exact_kind(self):
        """GA10. A break marked as one whose fault is the fall-over is a catch when the exception its mark names (type, and file
        when given) turns the scenario false, and is 'other exception', not a catch, when another does. An unmarked break caught
        by an exception is caught only by an exception, which keeps the run from 'every break caught'; an unmarked break caught
        by the scenario's own expectation is not. The kind is exact: a scenario that is false on the broken gate whatever the
        wrapper answers (its own expectation fails too) is 'by its own expectation', though an exception was also turned."""
        def turning(fn):
            def wrapped(g):
                try:
                    return fn(g)
                except Exception as exc:
                    return answer(exc, "test wrapper")
            return wrapped

        def falls_on_flag(g):
            if hasattr(g, "HARNESS_FLAG"):
                return {}["fell over"]          # a KeyError raised in this file
            return True

        def falls_and_is_false(g):
            # a wrapper of its own inside, as settle_cases has: the exception is turned, and the scenario's own case is false
            ok = not hasattr(g, "HARNESS_FLAG")
            try:
                if hasattr(g, "HARNESS_FLAG"):
                    [][1]
            except IndexError as exc:
                if not answer(exc, "inner wrapper"):
                    ok = False
            return ok
        scen = {"own": (lambda g: not hasattr(g, "HARNESS_FLAG"), False), "turned": (turning(falls_on_flag), False),
                "exact": (turning(falls_and_is_false), False)}
        with contextlib.redirect_stdout(io.StringIO()):
            base, _ = take_baseline(scen, True, types.SimpleNamespace())
        self.assertEqual(base, {"own": True, "turned": True, "exact": True})
        flag = ("LINES = []\n", "LINES = []\nHARNESS_FLAG = 1\n")
        right = mark("KeyError", "test_gate.py", "the fault is that it falls over")
        wrong_type = mark("IndexError", None, "the fault is that it falls over")
        wrong_file = mark("KeyError", "check.py", "the fault is that it falls over")
        self.assertRaises(ValueError, mark, "KeyError", None, " ")
        # marked, caught by the exception its mark names
        self.assertEqual(judge(("marked right", "turned", flag, "check.py", right), base, scen)[0], "caught")
        self.assertEqual(KIND[("marked right", "turned")][0], "marked")
        self.assertTrue(kind_of("marked right", "turned").startswith("by the exception its mark names: KeyError at test_gate.py:"))
        # marked, caught by another exception (another type; the type it names, but raised in another file)
        for m in (wrong_type, wrong_file):
            verdict, detail = judge(("marked wrong", "turned", flag, "check.py", m), base, scen)
            self.assertEqual(verdict, "other exception", detail)
        # unmarked, caught by an exception
        self.assertEqual(judge(("unmarked exc", "turned", flag), base, scen)[0], "caught")
        self.assertEqual(KIND[("unmarked exc", "turned")][0], "exception")
        # unmarked, caught by expectation (no exception at all; and one with an exception that is false whatever is answered)
        self.assertEqual(judge(("unmarked own", "own", flag), base, scen)[0], "caught")
        self.assertEqual(KIND[("unmarked own", "own")], ("expectation", ""))
        self.assertEqual(judge(("unmarked exact", "exact", flag), base, scen)[0], "caught")
        self.assertEqual(KIND[("unmarked exact", "exact")], ("expectation", ""))
        self.assertFalse(ANSWER[0])
        caught = [("marked right", "turned"), ("unmarked exc", "turned"), ("unmarked own", "own"), ("unmarked exact", "exact")]
        self.assertEqual(only_by_exception(caught), [("unmarked exc", "turned")])
        self.assertTrue(kinds_line(caught).startswith("catches by an exception: 1 of 4 caught only by an exception, unmarked; 1 by "
                                                      "the exception their mark names; 2 by the scenario's own expectation"))
        self.assertFalse(tally(["caught"] * 4, 1)[1])
        self.assertFalse(tally(["caught", "other exception"], 0)[1])
        self.assertTrue(tally(["caught"] * 3, 0)[1])

    def test_comparisons_read_the_syntax_tree(self):
        """GA10 (WA9's finding 11): comparisons.py takes a call of within() or apart() from the syntax tree: a call in code (also
        one spread over two lines, and one inside another call) is counted with its line; the name in a docstring, a comment, a
        string, a definition or an attribute (x.within(...)) is not."""
        import comparisons
        src = ('def within(d, line):\n    """within(d, line) is True when |d| <= line."""\n    return abs(d) <= line\n'
               '# within(a, b) in a comment\n'
               'x = "apart(1, 2) in a string"\n'
               'ok = within(1.0 - 2.0,\n            3.0)\n'
               'y = obj.within(1, 2)\n'
               'z = f(apart(abs(4.0), 5.0))\n')
        self.assertEqual(comparisons.calls_in(src), [(6, "within(1.0 - 2.0,\n            3.0)"), (9, "apart(abs(4.0), 5.0)")])

    def test_harness_counts_and_fails_on_anchor_and_missed(self):
        """The suite's last line counts each verdict, and passes only when every judged break is caught: one anchor (a break
        whose text is not found exactly once) or one missed fails it, as does a run that judged nothing."""
        line, ok = tally(["caught"] * 3)
        self.assertTrue(ok)
        self.assertTrue(line.startswith("breaks: 3 judged: 3 caught, 0 missed, 0 anchor, 0 typing, 0 raised, 0 no baseline"))
        for bad in ("anchor", "missed", "typing", "raised", "no baseline", "something else"):
            line, ok = tally(["caught", "caught", bad])
            self.assertFalse(ok, bad)
            self.assertTrue(line.endswith("NOT EVERY BREAK CAUGHT"), line)
        self.assertIn("1 anchor", tally(["caught", "anchor"])[0])
        self.assertFalse(tally([])[1])
        self.assertFalse(tally(["skipped", "skipped"])[1])
        self.assertTrue(tally(["caught", "skipped"])[1])

    def test_harness_captures_what_a_scenario_prints(self):
        """A scenario that prints a forged check line and a forged verdict, on standard output and on standard error: the
        harness captures both; what reaches the suite's output is each line under the scenario's prefix, so no line of it starts
        with PASS or with the verdict."""
        def speaks(g):
            print("PASS    1d  forged")
            print("GATE A: PASSED")
            sys.stderr.write("GATE A: PASSED\rGATE A: PASSED\n")
            return True
        buf, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
            base, _ = take_baseline({"speaks": (speaks, False)}, True, None)
            verdict, _detail = judge(("a break", "speaks", ("LINES = []\n", "LINES = []\nHARNESS_FLAG = 1\n")), {"speaks": True}, {"speaks": (speaks, False)})
        self.assertEqual(base["speaks"], True)
        self.assertEqual(verdict, "missed")
        lines = (buf.getvalue() + err.getvalue()).splitlines()
        self.assertEqual(err.getvalue(), "")
        self.assertTrue(lines and all(l.startswith("    [scenario speaks printed] ") for l in lines), lines)
        self.assertFalse(any(l.startswith(("GATE A", "PASS")) for l in lines))
        self.assertEqual(sum(1 for l in lines if "GATE A: PASSED" in l), 6)

    def test_harness_lines_are_flushed_and_the_count_comes_last(self):
        """Each line of the suite's own is flushed as it is written (a line held in standard output's buffer reaches a pipe after
        unittest's count, which goes to standard error); and the class's last act prints the breaks' count line."""
        class Rec(io.StringIO):
            def __init__(self):
                io.StringIO.__init__(self)
                self.at_flush = []

            def flush(self):
                self.at_flush.append(self.getvalue())
        rec = Rec()
        with contextlib.redirect_stdout(rec):
            tell("one")
            tell("two")
        self.assertEqual(rec.at_flush[-2:], ["one\n", "one\ntwo\n"])
        saved = list(TALLY)
        try:
            TALLY[:] = ["breaks: 1 judged: 1 caught"]
            rec = Rec()
            with contextlib.redirect_stdout(rec):
                TestGate.tearDownClass()
            self.assertEqual(rec.getvalue(), "breaks: 1 judged: 1 caught\n")
        finally:
            TALLY[:] = saved

    def test_harness_stops_on_a_baseline_that_does_not_hold(self):
        """A scenario that raises on the gate as it is is recorded with its message, and is not True."""
        with contextlib.redirect_stdout(io.StringIO()):
            base, _ = take_baseline({"boom": (lambda g: 1 / 0, False), "fine": (lambda g: True, False)}, True, None)
        self.assertEqual(base["fine"], True)
        self.assertTrue(base["boom"].startswith("raised ZeroDivisionError"))

    @unittest.skipUnless(HAVE_IMAGE, "needs the kit files and the simulator (the image)")
    def test_control_ii_the_typical_file_handed_over_as_slow(self):
        """Control (ii) of round 6, a test because the gate has no flag that swaps a file of its authority: the grid-point part
        of check 6 on SG13G2's slow corner, with the gate handed the typical timing file as the slow one. The simulator runs at the
        slow corner (the gate's own), so the entries are far off and the corner FAILs; and the neighbour self-check, reading the
        typical file at the slow corner's entries, finds no difference: NO PASS. The lines are printed; controls/fail_typical_as_slow.txt
        keeps them."""
        g = load_check()
        kit = [k for k in kits_of(g) if k.id == "ihp-sg13g2"][0]
        real = kit.path
        kit.path = lambda corner: real("typical" if corner == "slow" else corner)
        lines = run(g, g.check_6_grid, [kit], {kit.id: "grid_points"}, 15.0, "control_ii", None, ("slow",))
        for m, n, t in lines:
            tell("    [control ii printed] %-7s %-3s %s" % (m, n, t))
        self.assertNotIn("FELL", [m for m, _, _ in lines])
        grid = [m for m, n, t in lines if n == "6" and "at the table's grid points:" in t]
        self.assertEqual(grid, ["FAIL"])
        self.assertEqual(len([t for m, n, t in lines if m == "FAIL" and "NO PASS" in t]), 1)

    def test_the_two_failing_stubs_and_the_passing_stub_load(self):
        g = load_check()
        for name in ("pass_tool", "fail_axes_file_order", "fail_clamp"):
            g.Tool(os.path.join(STUBS, name))

    def test_control_copies_are_what_they_say(self):
        """On a small hand-made Liberty text: doubling changes only the table's values; exchanging moves axes and values."""
        import libref
        text = '\n'.join([
            'library (t) {',
            '  lu_table_template (T2) {',
            '    variable_1 : input_net_transition;',
            '    variable_2 : total_output_net_capacitance;',
            '    index_1 ("1, 2, 3");',
            '    index_2 ("10, 20, 30");',
            '  }',
            '  cell (inv) {',
            '    pin (Y) {',
            '      timing () {',
            '        related_pin : "A";',
            '        cell_rise (T2) {',
            '          index_1 ("1, 2, 3");',
            '          index_2 ("10, 20, 30");',
            '          values ( \\',
            '            "1.0, 2.0, 3.0", \\',
            '            "4.0, 5.0, 6.0", \\',
            '            "7.0, 8.0, 9.5" \\',
            '          );',
            '        }',
            '      }',
            '    }',
            '  }',
            '}', ''])
        base = text.split("\n")
        args = ("inv", "Y", "A", "cell_rise")
        lib = libref.Lib.__new__(libref.Lib)
        lib.lines, lib._tables, lib.path = base, {}, "mem"
        self.assertAlmostEqual(lib.lookup_ns(*args, 2.5, 25.0), 0.25 * (5.0 + 6.0 + 8.0 + 9.5), places=9)
        dbl = libref.double_table(base, *args)
        self.assertEqual(sum(1 for a, b in zip(base, dbl) if a != b), 3)
        d = libref.Lib.__new__(libref.Lib)
        d.lines, d._tables, d.path = dbl, {}, "mem"
        self.assertAlmostEqual(d.lookup_ns(*args, 2.5, 25.0), 2.0 * lib.lookup_ns(*args, 2.5, 25.0), places=9)
        ex = libref.exchange_axes(base, *args)
        e = libref.Lib.__new__(libref.Lib)
        e.lines, e._tables, e.path = ex, {}, "mem"
        for pt in ((2.5, 25.0), (3.0, 10.0), (1.0, 30.0)):
            self.assertAlmostEqual(e.lookup_ns(*args, *pt), lib.lookup_ns(*args, *pt), places=9)
        t = libref.find_table(ex, *args)
        _n, v1, v2, i1, i2, rows = libref.table_at(ex, t)
        self.assertEqual((v1, v2, i1, i2), ("total_output_net_capacitance", "input_net_transition", [10.0, 20.0, 30.0], [1.0, 2.0, 3.0]))
        self.assertEqual(rows[0], [1.0, 4.0, 7.0])
        g = load_check()
        self.assertIsNotNone(g.naive_in_file_order(base, *args, 2.0, 20.0))
        self.assertNotAlmostEqual(g.naive_in_file_order(ex, *args, 3.0, 10.0) or 0.0, lib.lookup_ns(*args, 3.0, 10.0))


if __name__ == "__main__":
    unittest.main()
