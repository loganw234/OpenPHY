"""Scenarios and deliberate breaks for the checks that the first set of tests leaves out (found by tests/uncovered.py).

`build(h)` takes the test module `h` (test_gate) and returns (scenarios, breaks) in the form test_gate.py uses:
    scenarios: name -> (function(gate_module) -> True when the gate judged as it must, needs the image)
    breaks:    (label, scenario name, (old text, new text) [, file the break is written into, default check.py])
Every break must make its scenario answer False (or make the gate fall over, which the test counts the same).
SPICE is never run here: where a check would call it, a stand-in takes its place, and the part that needs a simulator
is named in the README as untested.
"""
import contextlib
import copy
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import types

import more_scenarios_b
import more_scenarios_c
import more_scenarios_d
import more_scenarios_e
import more_scenarios_f
import more_scenarios_g


def slurp(path, mode="r"):
    with open(path, mode) as f:
        return f.read()


def build(h):
    S, B = {}, []

    def scenario(name, needs_image=False):
        def deco(fn):
            S[name] = (fn, needs_image)
            return fn
        return deco

    def brk(label, scenario_name, old, new, target="check.py", falls=None):
        """falls: the mark of a break whose fault is the fall-over itself (GA10), (exception type, file or None, reason); such a
        break may be caught by that exception (raised in that file), and by no other (test_gate.judge)."""
        if falls is None:
            B.append((label, scenario_name, (old, new), target))
        else:
            B.append((label, scenario_name, (old, new), target, h.mark(*falls)))

    # ------------------------------------------------------------------ helpers
    @contextlib.contextmanager
    def patched(obj, **attrs):
        saved = {k: getattr(obj, k) for k in attrs}
        for k, v in attrs.items():
            setattr(obj, k, v)
        try:
            yield
        finally:
            for k, v in saved.items():
                setattr(obj, k, v)

    def runr(g, fn, *args):
        """(what the check returned, its lines)."""
        g.LINES[:] = []
        buf = io.StringIO()
        ret, fell = None, None
        with contextlib.redirect_stdout(buf):
            try:
                ret = fn(*args)
            except h.TYPING:
                raise
            except Exception as exc:
                # answering true (judge's second run): what was printed before it fell, and no FELL line
                fell = None if h.answer(exc, "runr (a FELL line)") else exc
        return ret, h.lines_of(buf.getvalue(), fell)

    def has(lines, name, mark, sub):
        return any(m == mark and n == name and sub in t for m, n, t in lines)

    def good_profile(kit_id):
        from spec import profile as pm
        return pm.load(os.path.join(h.STUBS, "profiles", kit_id + ".json"))

    def with_data(prof, mutate):
        from spec import profile as pm
        d = copy.deepcopy(prof.data)
        mutate(d)
        return pm.Profile(d, prof.path)

    def mini_liberty(d):
        """A tool directory whose liberty.py has the three names and answers nothing useful; the directory is returned."""
        with io.open(os.path.join(d, "liberty.py"), "w", encoding="utf-8", newline="\n") as f:
            f.write("class OutsideTableError(ValueError):\n    pass\n"
                    "def lookup(*a):\n    return 1.0\n"
                    "def pin_capacitance_ff(*a):\n    return 1.0\n")
        return d

    def profile_tool(g, mode):
        """A tool whose write_profile.py behaves as `mode` says: good, none, exit3, garbage, noisy."""
        d = mini_liberty(tempfile.mkdtemp(prefix="gateA_wp_"))
        prof_dir = os.path.join(h.STUBS, "profiles")
        body = {
            "good": "import shutil\nshutil.copy(%r + '/' + kit + '.json', out)\n" % prof_dir,
            "none": "pass\n",
            "exit3": "import shutil\nshutil.copy(%r + '/' + kit + '.json', out)\nsys.exit(3)\n" % prof_dir,
            "garbage": "open(out, 'w').write('{}')\n",
            "noisy": "print(('caf' + chr(233) + ' ') * 100)\nsys.exit(1)\n",
        }[mode]
        with io.open(os.path.join(d, "write_profile.py"), "w", encoding="utf-8", newline="\n") as f:
            f.write("import sys\nkit, out = sys.argv[1:3]\n" + body)
        return g.Tool(d)

    # ------------------------------------------------------------------ check env
    class Done(object):
        def __init__(self, code, text):
            self.returncode = code
            self.stdout = text.encode("utf-8")

    @scenario("env_judgement")
    def s_env(g):
        """check_env passes on the pinned answer and says how it ended otherwise: not on the exit code alone, not on the last line alone."""
        def run_with(done):
            with patched(g.subprocess, run=lambda *a, **k: done):
                return runr(g, g.check_env)[1]
        good = run_with(Done(0, "tool   ngspice  ngspice-45.2 x\nENVIRONMENT: as pinned\n"))
        code = run_with(Done(1, "ENVIRONMENT: as pinned\n"))
        word = run_with(Done(0, "ENVIRONMENT: drifted\n"))
        empty = run_with(Done(0, ""))
        return (has(good, "env", "PASS", "ngspice-45") and has(code, "env", "FAIL", "ended") and has(word, "env", "FAIL", "drifted")
                and has(empty, "env", "FAIL", "ended ''") and len(good) == len(code) == len(word) == len(empty) == 1)

    brk("check_env passes on the last line alone", "env_judgement",
        'if p.returncode == 0 and last == "ENVIRONMENT: as pinned":', 'if last == "ENVIRONMENT: as pinned":')
    brk("check_env passes on the exit code alone", "env_judgement",
        'if p.returncode == 0 and last == "ENVIRONMENT: as pinned":', 'if p.returncode == 0:')

    # ------------------------------------------------------------------ the profile: 4a, write_profiles
    @scenario("profile_is_written_and_loaded")
    def s_written(g):
        """A tool that writes a good profile passes 4a; one that exits non-zero (even with a file), writes nothing, writes a file the
        loader refuses, leaves a stale file, or does not finish is named; what a failing command prints is cut and made ASCII."""
        from spec import profile as pm
        kits = h.kits_of(g)
        ids = [k.id for k in kits]
        work = tempfile.mkdtemp(prefix="gateA_w_")
        out = g.write_profiles(kits, profile_tool(g, "good"), work)
        ret, lines = runr(g, g.check_4a, kits, out, pm)
        ok = all(out[i][0] and out[i][1] == "" for i in ids) and h.marks(lines, "4a") == ["PASS"] * 3 and sorted(ret) == sorted(ids)
        out = g.write_profiles(kits, profile_tool(g, "none"), tempfile.mkdtemp(prefix="gateA_w_"))
        ret, lines = runr(g, g.check_4a, kits, out, pm)
        ok = ok and all(out[i][0] is None and "exited 0" in out[i][1] for i in ids) and ret == {} and has(lines, "4a", "FAIL", "no profile written")
        out = g.write_profiles(kits, profile_tool(g, "exit3"), tempfile.mkdtemp(prefix="gateA_w_"))
        ok = ok and all(out[i][0] is None and "exited 3" in out[i][1] for i in ids)
        out = g.write_profiles(kits, profile_tool(g, "garbage"), tempfile.mkdtemp(prefix="gateA_w_"))
        ret, lines = runr(g, g.check_4a, kits, out, pm)
        ok = ok and ret == {} and h.marks(lines, "4a") == ["FAIL"] * 3 and has(lines, "4a", "FAIL", "does not load it")
        stale = tempfile.mkdtemp(prefix="gateA_w_")
        for i in ids:
            with open(os.path.join(stale, i + ".profile.json"), "w") as f:
                f.write(slurp(os.path.join(h.STUBS, "profiles", i + ".json")))
        out = g.write_profiles(kits, profile_tool(g, "none"), stale)
        ok = ok and all(out[i][0] is None for i in ids)
        out = g.write_profiles(kits[:1], profile_tool(g, "noisy"), tempfile.mkdtemp(prefix="gateA_w_"))
        msg = out[ids[0]][1]
        ok = ok and out[ids[0]][0] is None and "?" in msg and all(ord(c) < 128 for c in msg) and len(msg) < 260
        real = subprocess.run

        def slow(cmd, *a, **k):
            if "--profile" in str(cmd):
                raise subprocess.TimeoutExpired(cmd, 900)
            return real(cmd, *a, **k)
        tool = profile_tool(g, "good")
        with patched(subprocess, run=slow):
            out = g.write_profiles(kits[:1], tool, tempfile.mkdtemp(prefix="gateA_w_"))
        ok = ok and out[ids[0]] == (None, "the command did not finish in 900 s")
        return ok

    brk("an exit code that is not 0 is let through when a file was written", "profile_is_written_and_loaded",
        'if p.returncode != 0 or not os.path.isfile(dest):', 'if not os.path.isfile(dest):')
    brk("a command that wrote no file is let through when it exited 0", "profile_is_written_and_loaded",
        'if p.returncode != 0 or not os.path.isfile(dest):', 'if p.returncode != 0:')
    brk("a stale file of an earlier run is taken for this run's", "profile_is_written_and_loaded",
        'if os.path.exists(dest):\n            os.remove(dest)', 'if False:\n            os.remove(dest)')
    brk("a command that does not finish is let through", "profile_is_written_and_loaded",
        'out[k.id] = (None, "the command did not finish in %g s" % LIMITS["profile_command_s"])', 'out[k.id] = (dest, "")')
    brk("the command's output is shown with its non-ASCII characters", "profile_is_written_and_loaded",
        're.sub(r"[^ -~]", "?", " | ".join(text.strip().splitlines()[-3:]))[:200]', '" | ".join(text.strip().splitlines()[-3:])')
    brk("4a does not name a missing profile", "profile_is_written_and_loaded",
        'say("FAIL", "4a", "%s: no profile written: %s" % (k.id, msg))', 'say("PASS", "4a", "%s: no profile written: %s" % (k.id, msg))')
    brk("4a lets through a profile that spec/profile.py refuses", "profile_is_written_and_loaded",
        'say("FAIL", "4a", "%s: spec/profile.py does not load it', 'say("PASS", "4a", "%s: spec/profile.py does not load it')

    # ------------------------------------------------------------------ 4b
    @scenario("profile_contract")
    def s_contract(g):
        """Each field of the contract that 4b reads is judged: the kit, each corner's three values, core_v, the files and their hashes
        against the manifest, a file not in the manifest, the reference inverter, input_cap_ff (value, unit, corner), the three gate delays,
        and the three chain delays (round 6)."""
        kits = h.kits_of(g)
        good = {k.id: good_profile(k.id) for k in kits}
        if h.marks(h.run(g, g.check_4b, kits, good, 0.1), "4b") != ["PASS"] * 3:
            return False
        k = kits[0]
        base = good[k.id]
        lef_file = k.a["lef"]["file"]

        def slow_file(d):
            return [f for f in d["files"] if "slow" in f["path"]][0]
        cases = [
            ("kit is", lambda d: d.update(kit="other")),
            ("no corner 'fast'", lambda d: d["corners"].pop("fast")),
            ("corner slow process_section is", lambda d: d["corners"]["slow"].update(process_section="tt")),
            ("corner slow supply_v is", lambda d: d["corners"]["slow"].update(supply_v=1.0)),
            ("corner slow temperature_c is", lambda d: d["corners"]["slow"].update(temperature_c=0.0)),
            ("core_v is", lambda d: d["supplies"]["core_v"].update(value=1.0)),
            ("core_v:", lambda d: d["supplies"].pop("core_v")),
            ("files does not list", lambda d: d["files"].remove(slow_file(d))),
            ("is not the manifest's", lambda d: d["files"].append({"path": lef_file, "sha256": "0" * 64, "role": "lef"})),
            ("is not in env/manifests", lambda d: d["files"].append({"path": "libs.ref/nope.lib", "sha256": "1" * 64, "role": "x"})),
            ("reference_inverter is not", lambda d: d["reference_inverter"].update(cell="other_cell")),
            ("reference_inverter is not", lambda d: d["reference_inverter"].update(library="other_lib")),
            ("reference_inverter is not", lambda d: d.pop("reference_inverter")),
            ("input_cap_ff is not", lambda d: d["reference_inverter"]["input_cap_ff"].update(value=d["reference_inverter"]["input_cap_ff"]["value"] * 1.05)),
            ("input_cap_ff is not", lambda d: d["reference_inverter"]["input_cap_ff"].update(unit="pF")),
            ("input_cap_ff is not", lambda d: d["reference_inverter"]["input_cap_ff"].update(corner="typical")),
            ("input_cap_ff is not", lambda d: (d["reference_inverter"]["input_cap_ff"].pop("value"), d["reference_inverter"]["input_cap_ff"].update(range=[1, 2]))),
            ("input_cap_ff is not", lambda d: d["reference_inverter"].pop("input_cap_ff")),
            ("no gate_delay_ps for 'slow'", lambda d: d["gate_delay_ps"].pop("slow")),
            ("gate_delay_ps.slow is not one value in ps", lambda d: d["gate_delay_ps"]["slow"].update(unit="ns")),
            ("gate_delay_ps.slow is not one value in ps", lambda d: d["gate_delay_ps"]["slow"].update(corner="typical")),
            ("gate_delay_ps.slow is not one value in ps", lambda d: (d["gate_delay_ps"]["slow"].pop("value"), d["gate_delay_ps"]["slow"].update(range=[1, 2]))),
            ("no chain_delay_ps for 'slow'", lambda d: d.pop("chain_delay_ps")),
            ("no chain_delay_ps for 'fast'", lambda d: d["chain_delay_ps"].pop("fast")),
            ("chain_delay_ps.typical is not one value in ps", lambda d: d["chain_delay_ps"]["typical"].update(unit="ns")),
            ("chain_delay_ps.typical is not one value in ps", lambda d: d["chain_delay_ps"]["typical"].update(corner="slow")),
            ("chain_delay_ps.typical is not one value in ps", lambda d: (d["chain_delay_ps"]["typical"].pop("value"), d["chain_delay_ps"]["typical"].update(range=[1, 2]))),
        ]
        ok = True
        for sub, mutate in cases:
            lines = h.run(g, g.check_4b, [k], {k.id: with_data(base, mutate)}, 0.1)
            ok = ok and has(lines, "4b", "FAIL", sub) and h.marks(lines, "4b") == ["FAIL"]
        lines = h.run(g, g.check_4b, [k], {}, 0.1)
        return ok and has(lines, "4b", "FAIL", "no loaded profile")

    for old, new, label in (
            ('if d["kit"] != k.id:', 'if False:', "4b does not read the kit"),
            ('if got is None:\n                bad.append("no corner', 'if False:\n                bad.append("no corner', "4b does not look for a missing corner"),
            ('("process_section", "supply_v", "temperature_c"):\n                if got[key]', '("supply_v", "temperature_c"):\n                if got[key]', "4b does not compare a corner's process section"),
            ('("process_section", "supply_v", "temperature_c"):\n                if got[key]', '("process_section", "temperature_c"):\n                if got[key]', "4b does not compare a corner's supply"),
            ('("process_section", "supply_v", "temperature_c"):\n                if got[key]', '("process_section", "supply_v"):\n                if got[key]', "4b does not compare a corner's temperature"),
            ('if not within(core - k.a["corners"]["typical"]["supply_v"], 1e-9):', 'if False:', "4b does not compare core_v"),
            ('bad.append("core_v: %s" % str(exc)[:80])', 'pass', "4b does not name a missing core_v"),
            ('if listed.get(c["file"]) != c["sha256"]:', 'if False:', "4b does not look for a corner's file in files"),
            ('if p in man and man[p] != h:', 'if False:', "4b does not hold a listed hash to the manifest's"),
            ('if p not in man:', 'if False:', "4b lets a file that is not in the manifest through"),
            ('if not ref or ref.get("cell") != k.inv["cell"] or ref.get("library")', 'if not ref or ref.get("library")', "4b does not read the reference inverter's cell"),
            ('if not ref or ref.get("cell") != k.inv["cell"] or ref.get("library") != k.a["library"]:', 'if not ref or ref.get("cell") != k.inv["cell"]:', "4b does not read the reference inverter's library"),
            ('if not ref or ref.get("cell")', 'if ref.get("cell")', "4b does not look for a missing reference inverter"),
            (' or not finite(cap["value"]) or not within(pct(cap["value"], want), line)', '', "4b does not compare the input capacitance"),
            (' or cap.get("unit") != "fF"', '', "4b does not read the input capacitance's unit"),
            (' or cap.get("corner") != "slow"', '', "4b does not read the input capacitance's corner"),
            ('if not cap or "value" not in cap or', 'if not cap or', "4b does not look for an input capacitance with no value"),
            ('if not cap or "value"', 'if "value"', "4b does not look for a missing input capacitance"),
            ('if q is None:\n                bad.append("no gate_delay_ps', 'if False:\n                bad.append("no gate_delay_ps', "4b does not look for a missing gate delay"),
            ('elif "value" not in q or q.get("unit")', 'elif q.get("unit")', "4b does not look for a gate delay with no value"),
            (' or q.get("unit") != "ps"', '', "4b does not read a gate delay's unit"),
            (' or q.get("corner", cname) != cname', '', "4b does not read a gate delay's corner"),
            ('if prof is None:\n            say("FAIL", "4b"', 'if False:\n            say("FAIL", "4b"', "4b does not name a missing profile"),
            ('if cq is None:\n                bad.append("no chain_delay_ps', 'if False:\n                bad.append("no chain_delay_ps', "4b does not look for a missing chain delay"),
            ('cq = chain.get(cname) if isinstance(chain, dict) else None', 'cq = chain.get(cname, {"value": 1, "unit": "ps"}) if isinstance(chain, dict) else {"value": 1, "unit": "ps"}', "4b takes a profile without chain delays"),
            ('elif "value" not in cq or cq.get("unit")', 'elif cq.get("unit")', "4b does not look for a chain delay with no value"),
            (' or cq.get("unit") != "ps"', '', "4b does not read a chain delay's unit"),
            (' or cq.get("corner", cname) != cname', '', "4b does not read a chain delay's corner"),
            ('if bad:\n            say("FAIL", "4b"', 'if False:\n            say("FAIL", "4b"', "4b ignores what it found"),
    ):
        brk(label, "profile_contract", old, new)

    # ------------------------------------------------------------------ 4c
    @scenario("committed_profile_compared")
    def s_committed(g):
        """4c: a committed profile that is what the tool writes now passes; one byte different, none committed, or no profile written, fail by name."""
        kits = h.kits_of(g)[:1]
        k = kits[0]
        src = os.path.join(h.STUBS, "profiles", k.id + ".json")
        raw = slurp(src, "rb")
        d = tempfile.mkdtemp(prefix="gateA_4c_")
        com = os.path.join(d, "committed")
        os.makedirs(com)
        with open(os.path.join(com, k.id + ".json"), "wb") as f:
            f.write(raw)
        same = os.path.join(d, "same.json")
        with open(same, "wb") as f:
            f.write(raw)
        other = os.path.join(d, "other.json")
        with open(other, "wb") as f:
            f.write(raw + b" ")
        a = h.run(g, g.check_4c, kits, {k.id: (same, "")}, com)
        b = h.run(g, g.check_4c, kits, {k.id: (other, "")}, com)
        c = h.run(g, g.check_4c, kits, {k.id: (same, "")}, os.path.join(d, "none_here"))
        e = h.run(g, g.check_4c, kits, {k.id: (None, "x")}, com)
        return (h.marks(a, "4c") == ["PASS"] and h.marks(b, "4c") == ["FAIL"] and has(b, "4c", "FAIL", "is NOT")
                and has(c, "4c", "FAIL", "no committed profile") and has(e, "4c", "FAIL", "wrote no profile"))

    brk("4c does not compare the bytes", "committed_profile_compared", 'same = f1.read() == f2.read()', 'same = True')
    brk("4c does not look for a missing committed profile", "committed_profile_compared",
        'if not os.path.isfile(want):\n            say("FAIL", "4c"', 'if False:\n            say("FAIL", "4c"')
    brk("4c does not look for a profile the tool did not write", "committed_profile_compared",
        'elif dest is None:\n            say("FAIL", "4c"', 'elif False:\n            say("FAIL", "4c"')
    brk("4c says PASS to a profile that differs", "committed_profile_compared",
        'say("PASS" if same else "FAIL", "4c"', 'say("PASS", "4c"')

    # ------------------------------------------------------------------ 5
    class Raiser(object):
        def gate_delay_ps(self, corner):
            raise RuntimeError("no delay at %s" % corner)

    @scenario("hand_comparison_and_errors_in_5", True)
    def s_five(g):
        """5 holds the slow corner to the hand's figure as well as to the gate's reader, names a missing profile, and names a profile that raises."""
        import libref
        a = copy.deepcopy(h.AUTH)
        kit0 = next(iter(a["kits"]))
        a["kits"][kit0]["hand_fo4_slow"]["delay_ps"] *= 1.01
        k = h.kits_of(g, a)[:1]
        k0 = h.kits_of(g)[:1]
        ref = {c: libref.Lib(k[0].path(c)).fixed_point_fo4(k[0].inv["cell"], k[0].inv["input_pin"], k[0].inv["output_pin"])[0] for c in ("slow", "typical", "fast")}
        p = h.FakeProfile(1.0)
        p._ref = ref
        drift = h.run(g, g.check_5, k, {k[0].id: p}, 0.1)
        fine = h.run(g, g.check_5, k0, {k0[0].id: p}, 0.1)
        none = h.run(g, g.check_5, k0, {}, 0.1)
        raised = h.run(g, g.check_5, k0, {k0[0].id: Raiser()}, 0.1)
        return (h.marks(drift, "5") == ["FAIL", "PASS", "PASS"] and has(drift, "5", "FAIL", "the hand's")
                and h.marks(fine, "5") == ["PASS"] * 3 and has(fine, "5", "PASS", "the hand's")
                and h.marks(none, "5") == ["FAIL"] * 3 and has(none, "5", "FAIL", "no loaded profile")
                and h.marks(raised, "5") == ["FAIL"] * 3 and has(raised, "5", "FAIL", "no delay at slow"))

    brk("5 does not hold the slow corner to the hand's figure", "hand_comparison_and_errors_in_5", 'ok = ok and within(d2, line)', 'ok = ok')
    brk("5 does not name a missing profile", "hand_comparison_and_errors_in_5",
        'say("FAIL", "5", "%s %s: there is no loaded profile" % (k.id, cname))', 'pass')
    brk("5 does not name a profile that raises", "hand_comparison_and_errors_in_5",
        'say("FAIL", "5", "%s %s: %s" % (k.id, cname, str(exc)[:120]))', 'pass')
    brk("5 reads the hand's figure at every corner", "hand_comparison_and_errors_in_5", 'if cname == "slow":', 'if True:')

    # ------------------------------------------------------------------ 7
    @scenario("reports_never_judge")
    def s_seven(g):
        """7 only reports: with good, missing, raising and altered profiles it never says PASS or FAIL, and it shows the altered figure."""
        kits = h.kits_of(g)
        good = {k.id: good_profile(k.id) for k in kits}
        lines = h.run(g, g.check_7, kits, good)
        ok = len(lines) == 6 and {m for m, _, _ in lines} == {"report"} and not has(lines, "7", "report", "none ps")
        lines = h.run(g, g.check_7, kits, {})
        ok = ok and {m for m, _, _ in lines} == {"report"} and has(lines, "7", "report", "tool none ps")
        lines = h.run(g, g.check_7, kits[:1], {kits[0].id: Raiser()})
        ok = ok and {m for m, _, _ in lines} == {"report"} and has(lines, "7", "report", "tool none ps")

        def double_width(d):
            for m in d["metals"]:
                if "min_width_um" in m:
                    m["min_width_um"]["value"] *= 2.0
        lines = h.run(g, g.check_7, kits[:1], {kits[0].id: with_data(good[kits[0].id], double_width)})
        return ok and has(lines, "7", "report", "+100.00%") and {m for m, _, _ in lines} == {"report"}

    brk("7 passes or fails the T6 comparison", "reports_never_judge", 'say("report", "7", "%s T6 against the tool', 'say("PASS", "7", "%s T6 against the tool')
    brk("7 passes or fails the metal comparison", "reports_never_judge", 'say("report", "7", "%s metal %s against', 'say("FAIL", "7", "%s metal %s against')
    brk("7 falls over on a profile with no delay", "reports_never_judge", 'except Exception:\n                got = None', 'except ZeroDivisionError:\n                got = None')
    brk("7 falls over on a profile with no metal", "reports_never_judge",
        'except Exception as exc:\n                parts.append("%s: %s" % (field, str(exc)[:60]))',
        'except ZeroDivisionError as exc:\n                parts.append("%s: %s" % (field, str(exc)[:60]))',
        falls=("AttributeError", "check.py", "the fault is the fall-over: check 7 reports, it does not judge, so a profile with no "
               "metal must be a part named in its report line, and without the guard the missing metal is raised out of the gate"))
    brk("7 shows the metal difference as zero", "reports_never_judge", 'lef[field]["line"], want, pct(got, want)))', 'lef[field]["line"], want, 0.0))')

    # ------------------------------------------------------------------ 6, the parts that do not simulate
    ONLY_RAISE = "GA10, read: the break's only effect is this raise, there is no answer it could give instead: "

    def fake_spice(fn):
        fake = types.ModuleType("sim.chain")
        fake.chain_delay = fn
        return fake

    @scenario("spice_errors_and_resolution", True)
    def s_spice_errors(g):
        """6 names a chain that raises and a missing profile; the neighbour-corner reading works on what chains it has, and
        check_6_resolving says nothing for a kit with a chain missing or with no line."""
        def boom(kit, corner, scale, name, *a):
            raise RuntimeError("boom\nPASS    6   forged")
        old = sys.modules.get("sim.chain")
        sys.modules["sim.chain"] = fake_spice(boom)
        try:
            k = h.kits_of(g)[:1]
            p = h.FakeProfile(1.0)
            p._ref = {"slow": 100.0, "typical": 100.0, "fast": 100.0}
            lines = h.run(g, g.check_6, k, {k[0].id: p}, {k[0].id: 15.0}, "t", {})
            ok = h.marks(lines, "6") == ["FAIL"] * 3 and all("\n" not in t for _, _, t in lines) and has(lines, "6", "FAIL", "boom")
            lines = h.run(g, g.check_6, k, {}, {k[0].id: 15.0}, "t", {})
            ok = ok and h.marks(lines, "6") == ["FAIL"] * 3 and has(lines, "6", "FAIL", "no loaded profile")
        finally:
            if old is None:
                sys.modules.pop("sim.chain", None)
            else:
                sys.modules["sim.chain"] = old
        kit = h.kits_of(g)[0]
        part = {"slow": 100.0, "typical": 60.0}
        eff = g.neighbour_effect(kit, part)
        ok = ok and eff is not None and eff[1] in part and g.neighbour_effect(kit, {}) is None
        quiet_a = h.run(g, g.check_6_resolving, kit, part, 15.0)
        quiet_b = h.run(g, g.check_6_resolving, kit, {"slow": 1.0, "typical": 1.0, "fast": 1.0}, None)
        loud = h.run(g, g.check_6_resolving, kit, {"slow": 100.0, "typical": 60.0, "fast": 40.0}, 15.0)
        return ok and quiet_a == [] and quiet_b == [] and len(loud) >= 1

    brk("6 does not name a chain that raises", "spice_errors_and_resolution",
        'say("FAIL", "6", "%s %s: %s" % (k.id, cname, str(exc).replace("\\n", " ")[:200]))', 'pass')
    brk("6 does not name a missing profile", "spice_errors_and_resolution",
        'say("FAIL", "6", "%s %s: there is no loaded profile" % (k.id, cname))', 'pass')
    brk("the neighbour reading falls over on a missing chain", "spice_errors_and_resolution",
        'if spice_corner not in chains:\n            continue', 'if False:\n            continue',
        falls=("KeyError", "check.py", "the fault is the fall-over: neighbour_effect must work on the chains it has, and without the "
               "guard it looks up the missing corner's chain"))
    brk("the neighbour reading is made for a kit with a chain missing", "spice_errors_and_resolution",
        'if line is None or len(chains) < 3:', 'if line is None:')
    brk("the neighbour reading is made for a kit with no line", "spice_errors_and_resolution",
        'if line is None or len(chains) < 3:', 'if len(chains) < 3:',
        falls=("TypeError", "check.py", ONLY_RAISE + "with no line the report's '%g' of the line meets None"))

    # ------------------------------------------------------------------ main
    @scenario("main_runs_what_is_named")
    def s_main(g):
        """main runs each check named in --only and no other (6 is the chain and the grid-point part); a part run gives no PASSED verdict
        (exit 1); the full run with nothing wrong gives exactly GATE A: PASSED (exit 0); an unknown name stops the gate; what each kit's SPICE
        is held to is the targets file's (the chain at spice_within_percent for a kit not named, the grid points for one named so, nothing
        for a report-only kit), and the chain_delay_ps line is the targets file's; a profile written for a check that needs one is loaded
        for it when 4a is not named."""
        tool = os.path.join(h.STUBS, "pass_tool")
        rec = []
        spice_seen = {}
        loaded_seen = {}
        grid_seen = {}
        chain_line_seen = []
        names = list(g.ORDER)

        def mk(name):
            def f(*a, **k):
                rec.append(name)
                if name == "4a":
                    return {}
                if name == "6":
                    spice_seen.update(a[2])
                    chain_line_seen.append(a[5] if len(a) > 5 else k.get("chain_line"))
                if name == "5":
                    loaded_seen.update(a[1])
            return f
        attrs = {("check_" + n): mk(n) for n in names}

        def grid(kits, against, line, tag, *a, **kw):
            rec.append("6grid")
            grid_seen.update(against=dict(against), line=line)
        attrs["check_6_grid"] = grid
        real_read = g.read_json

        def read_json(path):
            d = real_read(path)
            if path.endswith("targets.json"):
                d = copy.deepcopy(d)
                d["pass_lines"]["A"]["spice_against_by_kit"] = {"ihp-sg13g2": "grid_points"}   # a kit at the grid points, whatever the tree's file has
                d["pass_lines"]["A"]["spice_report_only"] = ["gf180mcuD"]                        # and a kit with none
                d["pass_lines"]["A"]["spice_within_percent"] = 15.0
                d["pass_lines"]["A"]["chain_within_percent"] = 1.0
            return d
        attrs["read_json"] = read_json
        attrs["write_profiles"] = lambda kits, tool_, work: {k.id: (os.path.join(h.STUBS, "profiles", k.id + ".json"), "") for k in kits}

        def go(only):
            del rec[:]
            g.LINES[:] = []
            work = tempfile.mkdtemp(prefix="gateA_main_")
            buf = io.StringIO()
            argv = ["--tool", tool, "--work", work] + (["--only", only] if only else [])
            with contextlib.redirect_stdout(buf):
                code = g.main(argv)
            return code, buf.getvalue().strip().splitlines()[-1], list(rec)
        bad = []
        with patched(g, **attrs):
            for n in names:
                code, last, ran = go(n)
                want_ran = [n, "6grid"] if n == "6" else [n]
                if not (ran == want_ran and code == 1 and last == "GATE A: part run (%s), no verdict given" % n):
                    bad.append("part run %s: ran %s, exit %s, last line %r" % (n, ran, code, last))
            loaded_seen.clear()
            go("5")
            ids = sorted(k["id"] for k in json.loads(slurp(os.path.join(h.ROOT, "env", "kits.json")))["kits"])
            if sorted(loaded_seen) != ids:
                bad.append("5 was given the profiles of %s, not of %s" % (sorted(loaded_seen), ids))
            code, last, ran = go(None)
            if not (ran == [x for n in names for x in ([n, "6grid"] if n == "6" else [n])] and code == 0 and last == "GATE A: PASSED"):
                bad.append("full run: ran %s, exit %s, last line %r" % (ran, code, last))
            want = {kid: (None if kid in ("gf180mcuD", "ihp-sg13g2") else 15.0) for kid in h.AUTH["kits"]}
            if not (spice_seen == want and "sky130A" in want):
                bad.append("SPICE lines %s, wanted %s" % (spice_seen, want))
            against = {kid: {"gf180mcuD": None, "ihp-sg13g2": "grid_points"}.get(kid, "chain") for kid in h.AUTH["kits"]}
            if grid_seen != {"against": against, "line": 15.0}:
                bad.append("the grid part was given %s, wanted %s at 15" % (grid_seen, against))
            if not chain_line_seen or set(chain_line_seen) != {1.0}:
                bad.append("6 was given the chain_delay line %s, wanted 1.0" % chain_line_seen)
            try:
                go("nonsense")
                bad.append("an unknown check name did not stop the gate")
            except SystemExit as exc:
                if "no check named 'nonsense'" not in str(exc):
                    bad.append("the unknown name was answered with %r" % str(exc))
        if bad:
            raise AssertionError("; ".join(bad))
        return True

    for label, old, new in (
            ("check env is not run", '    if "env" in only:\n        check_env()\n', '    if "env" in only:\n        pass\n'),
            ("1a is not run", '        check_1a(kits, auth, cache)', '        pass'),
            ("1b is not run", '        check_1b(kits, auth)\n', '        pass\n'),
            ("1c is not run", '        check_1c(kits, look_line)', '        pass'),
            ("1d is not run", '        check_1d(kits, tool, look_line)', '        pass'),
            ("3a is not run", '        check_3a(kits, tool, look_line, args.work)', '        pass'),
            ("3b is not run", '        check_3b(kits, tool, look_line, args.work)', '        pass'),
            ("4a is not run", 'loaded = check_4a(kits, written, profile_mod) if "4a" in only else {}', 'loaded = {}'),
            ("4b is not run", '        check_4b(kits, loaded, look_line)', '        pass'),
            ("4c is not run", '        check_4c(kits, written, os.path.abspath(args.profiles))', '        pass'),
            ("5 is not run", '        check_5(kits, loaded, look_line)', '        pass'),
            ("6 is not run", '        check_6(kits, loaded, spice_lines, os.path.basename(os.path.abspath(args.work)), why, chain_line)', '        pass'),
            ("the grid-point part of 6 is not run", '        check_6_grid(kits, against, spice_line, os.path.basename(os.path.abspath(args.work)), rules=rules)', '        pass'),
            ("the grid-point part is held to a line of the code's", 'check_6_grid(kits, against, spice_line,', 'check_6_grid(kits, against, 20.0,'),
            ("6 is not given the chain_delay line", 'why, chain_line)', 'why, None)'),
            ("the chain_delay line is the code's", 'chain_line = lines["chain_within_percent"]', 'chain_line = 5.0'),
            ("a kit named nowhere is held at the grid points", 'by_kit.get(k, "chain")) for k in kit_ids}', 'by_kit.get(k, "grid_points")) for k in kit_ids}'),
            ("a kit at the grid points also has its chain held", 'spice_lines = {k: (spice_line if against[k] == "chain" else None) for k in kit_ids}',
             'spice_lines = {k: (None if against[k] is None else spice_line) for k in kit_ids}'),
            ("7 is not run", '        check_7(kits, loaded)\n', '        pass\n'),
            ("a part run gives a verdict", '    if only != ORDER:', '    if False:'),
            ("an unknown check name does not stop the gate", '        if c not in ORDER:', '        if False:'),
            ("a kit's own comparison is not read", '(None if k in report_only else by_kit.get(k, "chain"))', '(None if k in report_only else "chain")'),
            ("a report-only kit gets a SPICE line", '(None if k in report_only else by_kit', '(by_kit'),
            ("a profile the tool wrote is not loaded when 4a is not named", 'loaded[k.id] = profile_mod.load(written[k.id][0])', 'pass'),
    ):
        brk(label, "main_runs_what_is_named", old, new)
    brk("the SPICE line is not the targets file's", "main_runs_what_is_named",
        'spice_line = lines["spice_within_percent"]', 'spice_line = 20.0')

    more_scenarios_b.build(h, S, B, scenario, brk, patched, runr, has, good_profile, with_data, mini_liberty)
    more_scenarios_c.build(h, S, B, scenario, brk, patched, runr, has, mini_liberty)
    more_scenarios_d.build(h, S, B, scenario, brk, patched, runr, has)
    more_scenarios_e.build(h, S, B, scenario, brk, patched, runr, has)
    more_scenarios_f.build(h, S, B, scenario, brk, patched, runr, has)
    more_scenarios_g.build(h, S, B, scenario, brk, patched, runr, has)

    # A scenario judges: its own failed expectation (AssertionError) is "does not hold", never an exception that the harness would have
    # to count. These scenarios also judge that the gate does not fall over (a break that makes it fall over, on the very thing the
    # scenario asks, is seen as a failure to hold). A typing error of a break (SyntaxError, NameError) is never turned into a verdict.
    falls = {"spice_errors_and_resolution", "worksheet_arithmetic", "own_reader_is_loud", "tool_answers_are_distrusted",
             "start_and_stop_are_escaped", "outside_cases_are_guarded", "pass_lines_are_read_whole"}

    def judging(fn, falling):
        def wrapped(g):
            try:
                return fn(g)
            except h.TYPING:
                raise
            except AssertionError as exc:
                # the scenario's own assert is its expectation; an AssertionError raised in the gate's code is not
                if not os.path.abspath(h.raised_path(exc)).startswith(h.HERE + os.sep):
                    return h.answer(exc, "judging (AssertionError)")
                return False
            except Exception as exc:
                if falling:
                    return h.answer(exc, "judging (falls)")
                raise
        wrapped.__doc__ = fn.__doc__
        return wrapped
    for name in list(S):
        fn, needs_image = S[name]
        S[name] = (judging(fn, name in falls), needs_image)
    return S, B
