"""Quick tests of gate F2's own logic: no simulator, no image.

    python -I -B -m unittest discover -s cells/sampler/gate/tests -t . -q

They hold the allow-list, the log parser, the arithmetic of checks 2, 3 and 4, check 1's judgement, the lines
read whole, the authority's entries required, finiteness, the tone in the decks, the named options' endings,
every child's -I -B, the guard that a check which printed nothing is not passed, and whole runs of main() with
the simulator and the generator replaced by canned figures. cells/sampler/gate/tests/break_gate.py breaks the
gate on purpose in copies of it and runs these tests against each copy.
"""
import ast
import atexit
import contextlib
import copy
import ctypes
import importlib.util
import io
import json
import math
import random
import re
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock

GATE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))


def load(name):
    sys.path.insert(0, ROOT)
    sys.path.insert(0, GATE)
    spec = importlib.util.spec_from_file_location("gf2_" + name, os.path.join(GATE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


nl = load("netlist")
check = load("check")
MODELS = {"sg13_lv_nmos", "sg13_lv_pmos"}
WORK = tempfile.mkdtemp(prefix="gf2-work-")      # --work of the tests whose generator is replaced: a directory with a placeholder in it.
atexit.register(shutil.rmtree, WORK, True)       # It was the gate's own directory until GF2R6's mends, which gates/run and a gate beside watch.
with io.open(os.path.join(WORK, "generate.py"), "w", encoding="utf-8") as _f:
    _f.write("# a placeholder: the tests replace what would run it\n")
PINS = ["inp", "inn", "clk", "outp", "outn", "vdd", "vss"]
GOOD = """* a sampler
.subckt inv a y vdd vss
Xn y a vss vss sg13_lv_nmos w=1u l=0.13u ng=1 m=1 mm_ok=0
Xp y a vdd vdd sg13_lv_pmos w=2u l=0.13u ng=1 m=1 mm_ok=0
.ends inv
.subckt sampler inp inn clk outp outn vdd vss
Xa inp outp vdd vss inv
Xb inn outn vdd vss inv
Xt clk
+ clk vss vss sg13_lv_nmos w=1u l=0.13u
C1 outp vss 2f
.ends sampler
"""


def refused(text, models=None):
    try:
        nl.read_netlist(text, "sampler", PINS, MODELS if models is None else models)
    except nl.Refused as exc:
        return str(exc)
    return None


class Netlist(unittest.TestCase):
    def test_good_is_read(self):
        subs = nl.read_netlist(GOOD, "sampler", PINS, MODELS)
        self.assertEqual(len(nl.transistors(subs, MODELS)), 3)

    def test_cards_refused_by_name(self):
        for card in (".control", ".include x", ".lib x tt", ".option reltol=1", ".param a=1", ".global vdd", ".meas tran g_b0 param='0'",
                     ".print tran v(outp)", ".save all", ".ic v(outp)=1", ".nodeset v(outp)=1", ".end", ".model m nmos", ".func f(x) x"):
            text = GOOD.replace(".ends sampler", card + "\n.ends sampler")
            why = refused(text)
            self.assertIsNotNone(why, card)
            self.assertIn(card.split()[0], why)
        self.assertIsNotNone(refused(GOOD + ".param a=1\n"))

    def test_devices_refused(self):
        for el in ("Vx outp vss 1", "Ix outp vss 1m", "Bx outp vss V=1", "Ex outp vss inp inn 10", "Gx outp vss inp inn 1m", "Rx outp vss 1k",
                   "Lx outp vss 1n", "Dx outp vss d", "Mx outp inp vss vss nch"):
            self.assertIsNotNone(refused(GOOD.replace("C1 outp vss 2f", el)), el)

    def test_other_refusals(self):
        cases = [GOOD.replace("Xa inp outp vdd vss inv", "Xa inp outp vdd 0 inv"),                       # global ground
                 GOOD.replace("w=1u l=0.13u ng=1", "w={2*1u} l=0.13u ng=1", 1),                         # expression
                 GOOD.replace("C1 outp vss 2f", "C1 outp vss 2f\nXq outp inp vss vss sg13_xx_nmos w=1u"),  # unknown model
                 "Xa a b c d sg13_lv_nmos w=1u\n" + GOOD,                                                # outside a subcircuit
                 GOOD.replace(".subckt sampler inp inn clk outp outn vdd vss", ".subckt sampler inp inn clk outp outn vdd"),
                 GOOD.replace("w=2u l=0.13u ng=1 m=1 mm_ok=0", "w=2u w=3u l=0.13u"),                     # a parameter twice
                 GOOD.replace("C1 outp vss 2f", "C1 outp vss 2f ; hidden")]
        for c in cases:
            self.assertIsNotNone(refused(c), c[:80])

    def test_the_stubs_netlists(self):
        prof = PROFILE
        with tempfile.TemporaryDirectory() as d:
            for stub, ok in (("pass", True), ("fail_half_gain", True), ("fail_small_pair", True), ("fail_speaks", False)):
                out = os.path.join(d, stub)
                subprocess.check_call([sys.executable, "-I", "-B", os.path.join(GATE, "stubs", stub, "generate.py"), "--profile", prof, "--out", out],
                                      stdout=subprocess.DEVNULL)
                with io.open(os.path.join(out, "sampler.spice"), encoding="utf-8") as f:
                    why = refused(f.read())
                self.assertEqual(why is None, ok, (stub, why))
                if not ok:
                    self.assertIn(".meas", why)


class ReadAsNgspiceReads(unittest.TestCase):
    """Item F of the lead's second round: wherever ngspice could read the parcel's text otherwise than the gate's
    reader, the reader refuses the line by name. One case each."""

    def assertRefused(self, text, word):
        why = refused(text)
        self.assertIsNotNone(why, text[-120:])
        self.assertIn(word, why)

    def test_continuation_carries_a_card(self):
        self.assertRefused(GOOD.replace("C1 outp vss 2f", "C1 outp vss 2f\n+ .include /x/y.spice"), "")
        self.assertRefused(GOOD.replace("Xb inn outn vdd vss inv", "Xb inn outn vdd vss inv\n+ .lib /x/y tt"), "")
        self.assertRefused(GOOD.replace(".ends sampler", ".ends sampler\n+ .control"), ".ends")

    def test_continuation_turns_a_card_into_another(self):
        self.assertRefused(GOOD.replace(".subckt sampler inp inn clk outp outn vdd vss", ".subckt sampler inp inn clk outp outn vdd vss\n+ params: w=1"), "")
        self.assertRefused(GOOD.replace("C1 outp vss 2f", "C1 outp vss\n+ 2f 3f"), "capacitor")
        self.assertRefused(GOOD.replace("Xt clk\n+ clk", "Xt clk\n+ clk vss vss sg13_lv_nmos w=1u\n+ vss"), "")

    def test_continuation_after_a_comment_or_blank_or_first(self):
        self.assertRefused(GOOD.replace("Xt clk\n+ clk", "Xt clk\n* between\n+ clk"), "comment")
        self.assertRefused(GOOD.replace("Xt clk\n+ clk", "Xt clk\n\n+ clk"), "blank")
        self.assertRefused("+ x=1\n" + GOOD, "nothing before it")

    def test_end_of_line_comments(self):
        for mark in (" $ C9 outp vss 1", "$C9", " ; .include x", ";x", " // .lib x", "//x"):
            self.assertRefused(GOOD.replace("C1 outp vss 2f", "C1 outp vss 2f" + mark), "end-of-line comment")
        self.assertRefused(GOOD.replace("Xt clk\n+ clk vss vss sg13_lv_nmos w=1u l=0.13u", "Xt clk\n+ clk vss vss sg13_lv_nmos w=1u l=0.13u $ x"),
                           "end-of-line comment")
        self.assertIsNone(refused(GOOD.replace("* a sampler", "* a sampler; with $ and // in a comment")))

    def test_case(self):
        for card in (".INCLUDE x", ".Include x", ".LIB x tt", ".CONTROL", ".Meas tran g_b0 param='0'"):
            self.assertRefused(GOOD.replace(".ends sampler", card + "\n.ends sampler"), "refused")
        upper = GOOD.replace(".subckt", ".SUBCKT").replace(".ends", ".ENDS").replace("sg13_lv_nmos", "SG13_LV_NMOS").replace("Xa ", "XA ")
        subs = nl.read_netlist(upper, "sampler", PINS, MODELS)
        self.assertEqual(len(nl.transistors(subs, MODELS)), 3)
        self.assertRefused(GOOD.replace("Xa inp outp vdd vss inv", "Xa inp outp vdd GND inv"), "ground")

    def test_leading_blanks(self):
        for line in ("  .include x", "\t.lib x tt", " Xq outp inp vss vss sg13_lv_nmos w=1u", " * comment", " + w=1u"):
            self.assertRefused(GOOD.replace(".ends sampler", line + "\n.ends sampler"), "begins with a blank")

    def test_no_title_line(self):
        self.assertRefused(".include x\n" + GOOD, ".include")
        self.assertRefused("my sampler\n" + GOOD, "outside any subcircuit")

    def test_backslash_and_odd_characters(self):
        self.assertRefused(GOOD.replace("C1 outp vss 2f", "C1 outp vss 2f \\\n.include x"), "backslash")
        self.assertRefused(GOOD.replace("C1 outp vss 2f", "C1 outp vss 2f\x0c"), "character")
        self.assertRefused(GOOD.replace("C1 outp vss 2f", "C1 outp vss 2f "), "character")
        self.assertRefused(GOOD.replace("Xa inp outp", "Xa inp.x outp"), "")
        self.assertRefused(GOOD.replace(".ends sampler", ".ends sampler extra"), ".ends")

    def test_the_simulator_is_given_what_was_read(self):
        subs = nl.read_netlist(GOOD, "sampler", PINS, MODELS)
        text = nl.write_netlist(subs)
        self.assertNotIn("+", text)
        self.assertEqual(sum(1 for l in text.splitlines() if l.startswith("*")), 1)
        again = nl.read_netlist(text, "sampler", PINS, MODELS)
        self.assertEqual(again, {k: {"pins": v["pins"], "elements": [(n2, e) for (n2, _), (_, e) in zip(again[k]["elements"], v["elements"])]}
                                 for k, v in subs.items()})
        self.assertIn("xt clk clk vss vss sg13_lv_nmos w=1u l=0.13u", text)

    def test_check_0_hands_on_the_rewritten_netlist(self):
        """check_0 must return the netlist as the gate wrote it again, not the generator's text."""
        def fake_run_generator(gen, prof_path, out, mismatch, timeout, left_to_end_s):
            text = GOOD.replace("Xt clk\n+ clk", "* a comment the simulator must not get\nXt clk\n+ clk")
            if mismatch:
                text = text.replace("mm_ok=0", "mm_ok=1").replace("l=0.13u\nC1", "l=0.13u mm_ok=1\nC1")
            if "slower" in out:
                text = text.replace("w=2u", "w=4u")
            d = os.path.join(tempfile.mkdtemp(), "sampler.json")
            with io.open(d, "w", encoding="utf-8") as f:
                json.dump({"subckt": "sampler", "pins": PINS, "supply": "core_v", "input_common_mode_v": [0.7, 0.8],
                           "clock": {"low_v": 0, "high_v": "supply", "samples_on": "rise", "edge_ps_designed_for": 66.7},
                           "output_polarity": "outp high when inp is above inn"}, f)
            return text, d

        class A(object):
            work = WORK
        with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as f:
            auth = json.load(f)
        prof_path = PROFILE
        prof = check.profile_mod.load(prof_path)
        saved = check.run_generator
        check.run_generator = fake_run_generator
        check.LINES[:] = []
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                got = check.check_0(A(), auth, prof, prof_path, prof.corner("slow"))
        finally:
            check.run_generator = saved
        self.assertIsNotNone(got, check.LINES)
        text, mtext, _ = got
        for t in (text, mtext):
            self.assertTrue(t.startswith("* the parcel's subcircuits, as gate F2 read them"))
            self.assertNotIn("must not get", t)
            self.assertNotIn("\n+", t)


def with_mm(text):
    """The netlist as --mismatch must write it: mm_ok=1 on every transistor."""
    return text.replace("mm_ok=0", "mm_ok=1").replace("sg13_lv_nmos w=1u l=0.13u\n", "sg13_lv_nmos w=1u l=0.13u mm_ok=1\n")


def check_0_of(nominal=None, mismatch=None, slower=None, decl=None, raw=None):
    """check_0 with a generator that writes these netlists and this declaration (decl: entries changed, None taking one out;
    raw: the file's bytes). Returns (what check_0 returned, the lines it printed)."""
    nominal = GOOD if nominal is None else nominal

    def gen(g, prof_path, out, mm, timeout, left_to_end_s):
        path = os.path.join(tempfile.mkdtemp(), "sampler.json")
        declaration(path, decl)
        if raw is not None:
            with io.open(path, "wb") as f:
                f.write(raw)
        if mm:
            return with_mm(nominal) if mismatch is None else mismatch, path
        return (nominal.replace("w=2u", "w=4u") if slower is None else slower) if "slower" in out else nominal, path

    class A(object):
        work = WORK
    prof = check.profile_mod.load(PROFILE)
    check.LINES[:] = []
    with Patched(run_generator=gen), contextlib.redirect_stdout(io.StringIO()) as o:
        got = check.check_0(A(), read_real("authority"), prof, PROFILE, prof.corner("slow"))
    return got, o.getvalue()


INJECT = "\nPASS    3   INJECTED\r\nGATE F2: PASSED\x0cPASS    4   INJECTED\x0bGATE F2: PASSED GATE F2: PASSED"
PROFILE = os.path.join(ROOT, "profiles", "ihp-sg13g2.json")     # gate A's; a test that wants another makes it from a copy of this


def declaration(path, extra=None):
    d = {"subckt": "sampler", "pins": PINS, "supply": "core_v", "input_common_mode_v": [0.7, 0.8],
         "clock": {"low_v": 0, "high_v": "supply", "samples_on": "rise", "edge_ps_designed_for": 66.7},
         "output_polarity": "outp high when inp is above inn"}
    if extra:
        d.update(extra)
        d = {k: v for k, v in d.items() if v is not None}
    with io.open(path, "w", encoding="utf-8") as f:
        json.dump(d, f)


def read_real(name):
    with io.open(os.path.join(ROOT, "spec", "targets.json") if name == "targets" else os.path.join(GATE, "authority.json"), encoding="utf-8") as f:
        return json.load(f)


class Patched(object):
    """Replace attributes of the check module for one run, and put them back."""

    def __init__(self, **kw):
        self.kw = kw

    def __enter__(self):
        self.saved = {k: getattr(check, k) for k in self.kw}
        for k, v in self.kw.items():
            setattr(check, k, v)

    def __exit__(self, *a):
        for k, v in self.saved.items():
            setattr(check, k, v)


def run_entry(argv, **patches):
    """check.entry with patches; returns (exit code, standard output, standard error)."""
    check.LINES[:] = []
    o, e = io.StringIO(), io.StringIO()
    with Patched(**patches), contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
        code = check.entry(["--work", WORK, "--profile", PROFILE] + list(argv))
    return code, o.getvalue(), e.getvalue()


class TheRule(unittest.TestCase):
    """The lead's rule in three parts (a), (b), (c)."""

    def test_b_parcel_text_cannot_start_a_line(self):
        def gen(g, prof_path, out, mismatch, timeout, left_to_end_s):
            d = os.path.join(tempfile.mkdtemp(), "sampler.json")
            declaration(d, {"note" + INJECT: 1})
            text = GOOD.replace("mm_ok=0", "mm_ok=1").replace("l=0.13u\nC1", "l=0.13u mm_ok=1\nC1") if mismatch else GOOD
            return text, d
        code, o, e = run_entry([], run_generator=gen)
        self.assertNotEqual(code, 0)
        lines = (o + e).splitlines()
        self.assertFalse([l for l in lines if l.startswith(("PASS", "GATE F2: PASSED")) and "INJECTED" in l], lines)
        self.assertEqual([l for l in lines if l.startswith("GATE F2:")], ["GATE F2: NOT PASSED"])
        self.assertTrue(any("INJECTED" in l and "\\n" in l for l in lines), lines)     # it was printed, escaped

    def test_b_a_stopping_message_is_escaped_too(self):
        def gen(*a):
            raise SystemExit("stopped" + INJECT)

        def gen2(*a):
            raise ValueError("odd" + INJECT)
        for g in (gen, gen2):
            with self.subTest(g.__name__):
                code, o, e = run_entry([], run_generator=g)
                self.assertEqual(code, 1)
                lines = (o + e).splitlines()
                self.assertFalse([l for l in lines if l.startswith(("PASS", "GATE F2: PASSED"))], lines)
                self.assertEqual(lines[-1], "GATE F2: NOT PASSED")

    def test_b_shown(self):
        self.assertEqual(len(check.shown("a" + INJECT).splitlines()), 1)

    @unittest.skipUnless(sys.platform.startswith("linux"), "the rule (c) is Linux only")
    def test_c_proc_fd_is_closed(self):
        """After close_process(), another process of the same user cannot open /proc/<gate>/fd/1 to write."""
        line = check.close_process()
        self.assertIn("returned 0", line)
        code = ("import sys\ntry:\n    open('/proc/%d/fd/1', 'w').write('PASS INJECTED\\n')\n    print('OPENED')\n"
                "except PermissionError:\n    print('REFUSED')\n" % os.getpid())
        r = subprocess.run([sys.executable, "-I", "-B", "-c", code], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(r.stdout.decode().strip(), "REFUSED")

    def test_a_nothing_is_read_after_the_parcels_first_process(self):
        """A generator that rewrites the files the gate reads (its second profile in build/) changes nothing the
        gate prints, and the gate opens no file of its own once the generator has run."""
        import builtins
        real_open = builtins.open
        state = {"ran": False, "after": []}

        def watching(path, *a, **k):
            mode = a[0] if a else k.get("mode", "r")
            if state["ran"] and mode != "rb":           # 'rb': the watch hashing the gate's own files (GF2R3, A), no content used
                state["after"].append(str(path))
            return real_open(path, *a, **k)

        def make_gen(rewrite):
            def gen(g, prof_path, out, mismatch, timeout, left_to_end_s):
                state["ran"] = True
                d = os.path.join(tempfile.mkdtemp(), "sampler.json")
                builtins.open, io.open = real_open, real_open
                try:
                    declaration(d)
                    p2 = os.path.join(ROOT, "build", "gate-F2", "profile_slower.json")
                    if rewrite and os.path.exists(p2):          # the gate's own file in build/, never the tree's
                        with real_open(p2, "w", encoding="utf-8") as f:
                            f.write('{"rewritten": true}')
                finally:
                    builtins.open, io.open = watching, watching
                text = GOOD.replace("mm_ok=0", "mm_ok=1").replace("l=0.13u\nC1", "l=0.13u mm_ok=1\nC1") if mismatch else GOOD
                if "slower" in out:
                    text = text.replace("w=2u", "w=4u")
                return text, d
            return gen

        def many(su, decks, jobs):
            return {d["name"]: (None, "not simulated in this test", 0.0) for d in decks}

        outs = []
        for rewrite in (False, True):
            state.update(ran=False, after=[])
            builtins.open, io.open = watching, watching
            try:
                code, o, e = run_entry(["--only", "0,1", "--draw", "5"], run_generator=make_gen(rewrite), run_many=many)
            finally:
                builtins.open, io.open = real_open, real_open
            gate_files = [p for p in state["after"] if p.endswith(".json") and "sampler.json" not in p]
            self.assertEqual(gate_files, [], "the gate read its own files after the parcel's first process: %s" % gate_files)
            outs.append([l for l in o.splitlines() if " in " not in l or "passed" not in l])
        self.assertEqual(outs[0], outs[1])


def stand_in_popen(files, seen=None):
    """A Popen that runs nothing: it writes `files` into the --out directory and exits 0. Its pid is past any
    real one (pid_max is at most 2**22), so a signal sent to it reaches nothing."""
    class P(object):
        pid = 2 ** 30 + 7
        returncode = 0

        def __init__(self, cmd, **kw):
            if seen is not None:
                seen.append(list(cmd))
            out = cmd[cmd.index("--out") + 1]
            for n in files:
                with io.open(os.path.join(out, n), "w", encoding="utf-8") as f:
                    f.write("x")

        def wait(self, timeout=None):
            return 0

        def poll(self):
            return 0

        def kill(self):
            pass
    return P


class Children(unittest.TestCase):
    """Every Python process the gate starts carries -I -B (brief-GF-rev.md, the verifiers' point 4)."""

    def test_the_generator_is_run_with_I_and_B(self):
        seen = []
        P = stand_in_popen(("sampler.spice", "sampler.json"), seen)
        saved = (check.subprocess.Popen, getattr(check.os, "killpg", None))
        check.subprocess.Popen = P
        check.os.killpg = lambda pgid, sig: None
        try:
            d = tempfile.mkdtemp()
            with Patched(pids=lambda: {}):
                check.run_generator(os.path.join(d, "generate.py"), PROFILE, os.path.join(d, "o"), True, 5, 0)
        finally:
            check.subprocess.Popen = saved[0]
            if saved[1] is None:
                del check.os.killpg
            else:
                check.os.killpg = saved[1]
        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0][:3], ["python3", "-I", "-B"], seen[0])

    def test_PY_is_isolated_and_writes_no_bytecode(self):
        self.assertEqual(check.PY, ["python3", "-I", "-B"])


class Measures(unittest.TestCase):
    LOG = "noise\n g_a = 1.5e-10\ng_b               =  -2.00000e-03 at=  1e-9\nother = 3\n"

    def test_reads(self):
        self.assertEqual(nl.measures(self.LOG, ["g_a", "g_b"]), {"g_a": 1.5e-10, "g_b": -2e-3})

    def test_twice_refused(self):
        with self.assertRaises(nl.Refused) as c:
            nl.measures(self.LOG + "g_a = 2\n", ["g_a", "g_b"])
        self.assertIn("twice", str(c.exception))

    def test_unasked_refused(self):
        with self.assertRaises(nl.Refused):
            nl.measures(self.LOG + "g_c = 2\n", ["g_a", "g_b"])

    def test_missing_refused_unless_optional(self):
        with self.assertRaises(nl.Refused):
            nl.measures(self.LOG, ["g_a", "g_b", "g_c"])
        self.assertNotIn("g_c", nl.measures(self.LOG, ["g_a", "g_b"], optional=["g_c"]))

    def test_odd_form_refused(self):
        with self.assertRaises(nl.Refused):
            nl.measures(self.LOG + "x g_c = 2\n", ["g_a", "g_b"])

    def test_nan_refused(self):
        with self.assertRaises(nl.Refused):
            nl.measures(self.LOG + "g_c = nan\n", ["g_a", "g_b", "g_c"])


class FakeSetup(object):
    """Enough of check.Setup for judge_resolve and phase_gap."""
    def __init__(self, offsets=(0, 90, 180, 270)):
        self.auth = read_real("authority")
        self.vdd = 1.08
        self.full = 0.4
        self.edge = 66.67
        self.td = 333.3
        self.fast = check.bench.Clock(333.33, 333.33, 66.67, 666.67)
        self.offsets = list(offsets)
        self.tone_amp, self.tone_ghz = 0.075, 0.12

    def tone(self, off):
        return None if off is None else (self.tone_amp, self.tone_ghz, off)


def resolve_measures(su, values, k=0, bad_cycle=None, which="both", late=None, falls_back=None, signs=None):
    """Canned measures of one case: valid at the deadline and held to the next edge, but for bad_cycle (not valid
    at the deadline) and falls_back (valid at the deadline, the other way before the next edge). signs: the decision
    each cycle must take (by default the sign of its input against zero); the canned reads follow it."""
    m = {}
    signs = [1 if v > 0 else -1 for v in values] if signs is None else signs
    mags = [abs(v) for v in values]
    values = [s * a for s, a in zip(signs, mags)]
    for n, v in enumerate(values):
        hi, lo = 1.07, 0.01
        if n == bad_cycle:
            if which in ("both", "lo"):
                lo = 0.5
            if which in ("both", "hi"):
                hi = 0.5
        vp, vn = (hi, lo) if v > 0 else (lo, hi)
        m["g_v%d_%d_p" % (k, n)], m["g_v%d_%d_n" % (k, n)] = vp, vn
        gp, gn = (1.07, 0.01) if v > 0 else (0.01, 1.07)     # held: valid before the next edge, even when late at the deadline
        m["g_h%d_%d_p" % (k, n)], m["g_h%d_%d_n" % (k, n)] = (gn, gp) if n == falls_back else (gp, gn)
        if n and (values[n - 1] > 0) != (v > 0):
            lt = late(abs(v)) if callable(late) else (late if late is not None else 300.0)
            t = lt + su.fast.edge_at(n)
            m["g_t%d_%d_h" % (k, n)] = m["g_t%d_%d_l" % (k, n)] = t * 1e-12
    return m


class Judge(unittest.TestCase):
    def setUp(self):
        self.su = FakeSetup()
        self.vals = [0.4, -0.025, -0.4, 0.025] * 4

    def test_good(self):
        ok, worst, faults = check.judge_resolve(self.su, resolve_measures(self.su, self.vals), 0, self.vals, self.su.fast)
        self.assertTrue(ok)
        self.assertAlmostEqual(worst, 300.0, places=3)

    def test_low_output_not_valid_is_caught(self):
        ok, _, faults = check.judge_resolve(self.su, resolve_measures(self.su, self.vals, bad_cycle=5, which="lo"), 0, self.vals, self.su.fast)
        self.assertFalse(ok)
        self.assertEqual(faults, ["cycle 5 (-25 mV): at the deadline outp 0.500 V, outn 1.070 V"])

    def test_high_output_not_valid_is_caught(self):
        ok, _, faults = check.judge_resolve(self.su, resolve_measures(self.su, self.vals, bad_cycle=7, which="hi"), 0, self.vals, self.su.fast)
        self.assertFalse(ok)
        self.assertEqual(faults, ["cycle 7 (+25 mV): at the deadline outp 0.500 V, outn 0.010 V"])

    def test_missing_crossing_is_never(self):
        m = resolve_measures(self.su, self.vals)
        del m["g_t0_3_h"]
        _, worst, _ = check.judge_resolve(self.su, m, 0, self.vals, self.su.fast)
        self.assertEqual(worst, float("inf"))

    def test_nan_output_is_a_fault(self):
        m = resolve_measures(self.su, self.vals)
        m["g_v0_4_p"] = float("nan")
        ok, _, faults = check.judge_resolve(self.su, m, 0, self.vals, self.su.fast)
        self.assertFalse(ok)


class Tone(unittest.TestCase):
    """The common-mode tone (pass_lines.F2.common_mode_tone_line): swept against the clock in checks 1, 2 and 5a,
    held at four phases in check 3."""

    def test_phase_gap_of_four_offsets(self):
        su = FakeSetup()
        cases = [(k, 0.7, 0.025, off) for k, off in enumerate(su.offsets)]
        gap = check.phase_gap(su, cases, lambda d: [0.4, -d, -0.4, d] * 4)
        self.assertAlmostEqual(gap, 25.2, delta=0.05)
        self.assertLessEqual(gap, su.auth["tone"]["phase_gap_max_deg"])

    def test_phase_gap_of_one_offset_is_too_wide(self):
        su = FakeSetup(offsets=(0,))
        gap = check.phase_gap(su, [(0, 0.7, 0.025, 0)], lambda d: [0.4, -d, -0.4, d] * 4)
        self.assertGreater(gap, su.auth["tone"]["phase_gap_max_deg"])

    def test_tone_is_common_mode(self):
        lines = check.bench.pwl_input(3, 0.75, [0.4, -0.025], check.bench.Clock(333.33, 333.33, 66.67, 666.67), tone=(0.075, 0.12, 30.0))
        b = [l for l in lines if l.startswith("Bt")]
        self.assertEqual(len(b), 2)
        self.assertEqual(b[0].split("V = ")[1], b[1].split("V = ")[1])
        self.assertIn("0.075*sin(", b[0])

    def test_locked_tone_holds_its_phase_at_every_edge(self):
        c = check.bench.Clock(333.33, 1333.33, 66.67, 666.67)
        lines = check.bench.search_input(0, 0.75, 1.08, c, [0, 1], [0.01, 0.005], locked=(0.075, 0.12, 90.0))
        expr = lines[-2].split("V = ")[1].split(" + (v(sk0)")[0]
        for n in range(4):
            t = c.edge_at(n) * 1e-12
            v = eval(expr.replace("floor", "math.floor"), {"math": math, "sin": math.sin, "time": t})
            self.assertAlmostEqual(v, 0.75 + 0.075, places=9)


A_FIT, TAU_FIT, E_FIT = 14.3, 54.0, 4.5e-7 * 50     # the canned ladder's own fit: e on the fit's grid (reach 0.9 of 0.2 mV, 400 steps)


def fit_input(su, fitp=None, fitn=None):
    """5a's input as the gate must set it from the canned fits (authority.json control_below_smallest): of the
    worse side (the larger tau; the positive on a tie). Returns (input V, (a, tau, e) of that side, its sign)."""
    fitp = fitp or (A_FIT, TAU_FIT, E_FIT)
    fitn = fitn or fitp
    sign, (a, tau, e) = (-1, fitn) if fitn[1] > fitp[1] else (1, fitp)
    c = su.auth["control_below_smallest"]
    dc = math.exp((a - su.td - c["taus_after_line"] * tau) / tau) - e
    if dc <= 0 or dc >= su.A:
        dc = su.A * c["fallback_of_smallest"]
    return dc, (a, tau, e), sign


def canned_room(way):
    """How much later (way 1) or earlier (-1) than the canned fit the control may resolve: to the canned ladder's rung on
    that side, 0.8 or 1.6 mV, and a quarter of tau beyond."""
    su = FakeSetup()
    su.A = 0.025
    dc = fit_input(su)[0]
    assert 0.0008 < dc < 0.0016
    return way * abs(TAU_FIT * math.log((dc + E_FIT) / ((0.0008 if way > 0 else 0.0016) + E_FIT))) + way * 0.25 * TAU_FIT


def fake_figures(nan=None, late=None, final_bad=False, check1_falls_back=False, control_passes=False, control_late=0.0, edge_mv=None,
                 fitp=None, fitn=None, control_fault=None, flat=False, bw=None, balance=(1e-5, -1e-5), bw_at=0.0):
    """A run_many that answers every deck main() asks for with canned figures that pass every line (or fail the
    one named)."""
    late = late or (lambda d: 250.0 + 40.0 * math.log(0.025 / d))

    def many(su, decks, jobs):
        out = {}
        for d in decks:
            name, m = d["name"], {}
            if name in ("f2_resolve", "f2_final"):
                cases = check.pattern_cases(su, [su.A, su.E], [su.cm_lo, su.cm_hi]) if name == "f2_resolve" else \
                    check.pattern_cases(su, [su.dfin], [su.cm_lo, su.cm_hi])
                for k, cm, dd, off in cases:
                    m.update(resolve_measures(su, check.pattern(su, dd), k=k, late=late,
                                              bad_cycle=5 if (final_bad and name == "f2_final") else None,
                                              falls_back=7 if (check1_falls_back and name == "f2_resolve") else None))
                    m["g_i%d" % k] = -1e-4
                for j in range(len(su.auth["kickback"]["source_ohm"])):
                    for x in ("dmax", "dmin", "cmax", "cmin"):
                        m["g_kb%d_%s" % (len(cases) + j, x)] = 1e-3
                if nan == "check1" and name == "f2_resolve":
                    m["g_t0_1_h"] = m["g_t0_1_l"] = float("nan")
                if nan == "check2" and name == "f2_final":
                    m["g_v0_3_p"] = float("nan")
            elif name == "f2_balance":
                m = {"g_b0": float("nan") if nan == "balance" else balance[0], "g_b1": balance[1]}
            elif name == "f2_ladder":
                lad = [x / 1000.0 for x in su.auth["regeneration"]["ladder_mv"]]
                k = 0
                for sign in (1, -1):
                    fa, ft, fe = (fitp or (A_FIT, TAU_FIT, E_FIT)) if sign > 0 else (fitn or fitp or (A_FIT, TAU_FIT, E_FIT))
                    for dd in lad:
                        t = ((400.0 if flat else fa - ft * math.log(dd + fe)) + su.slow.edge_at(1)) * 1e-12
                        m["g_t%d_1_h" % k] = m["g_t%d_1_l" % k] = t
                        k += 1
            elif name == "f2_control":
                dc, (fa, ft, fe), _ = fit_input(su, fitp, fitn)
                vals = check.control_values(su, balance[0], balance[1], dc)
                for k in range(len(su.offsets)):
                    # an honest control: not valid at the deadline in cycle 1, its crossing late (400 ps against 333.3)
                    m.update(resolve_measures(su, vals, k=k, bad_cycle=None if control_passes else 1,
                                              late=None if control_passes else 400.0, signs=check.control_signs(su)))
                if control_fault == "nan" or nan == "control":
                    m["g_t0_5_h"] = float("nan")
                elif control_fault in ("unresolved", "wrong"):
                    del m["g_t0_1_h"]                           # cycle 1: not valid at the deadline, and no crossing
                    m["g_h0_1_p"], m["g_h0_1_n"] = (0.5, 0.5) if control_fault == "unresolved" else (1.07, 0.01)
                    if control_fault == "wrong":
                        m["g_v0_0_p"] = 0.5                     # cycle 0 itself not valid: cycle 1 fully the wrong way is a wrong decision
                elif control_fault == "all_late":             # every small-input cycle not valid at the deadline, crossed at 400 ps
                    for k in range(len(su.offsets)):
                        for n in range(1, len(vals), 2):
                            m["g_v%d_%d_p" % (k, n)] = m["g_v%d_%d_n" % (k, n)] = 0.54
                            m["g_t%d_%d_h" % (k, n)] = m["g_t%d_%d_l" % (k, n)] = (400.0 + su.fast.edge_at(n)) * 1e-12
                if control_fault == "all_but_one_late":       # as all_late, but case 0's cycle 1 valid in time: 31 of 32
                    for k in range(len(su.offsets)):
                        for n in range(1, len(vals), 2):
                            m["g_v%d_%d_p" % (k, n)] = m["g_v%d_%d_n" % (k, n)] = 0.54
                            m["g_t%d_%d_h" % (k, n)] = m["g_t%d_%d_l" % (k, n)] = (400.0 + su.fast.edge_at(n)) * 1e-12
                    m["g_v0_1_p"], m["g_v0_1_n"] = 0.01, 1.07
                elif control_fault == "one_never":              # with control_passes: 63 of 64 cycles valid in time (WF2c's S10)
                    m["g_v0_1_p"] = m["g_v0_1_n"] = m["g_h0_1_p"] = m["g_h0_1_n"] = 0.54
                    del m["g_t0_1_h"]
                elif control_fault == "missing":
                    del m["g_t0_5_h"]
                elif control_fault == "hold":
                    m["g_h0_6_p"], m["g_h0_6_n"] = m["g_h0_6_n"], m["g_h0_6_p"]
                elif control_fault == "in_time":
                    for k in range(len(su.offsets)):
                        for n in range(len(vals)):
                            for x in ("h", "l"):
                                if ("g_t%d_%d_%s" % (k, n, x)) in m:
                                    m["g_t%d_%d_%s" % (k, n, x)] = (300.0 + su.fast.edge_at(n)) * 1e-12
                nf = len(su.offsets)
                m["g_t%d_1_h" % nf] = m["g_t%d_1_l" % nf] = (fa - ft * math.log(dc + fe) + control_late + su.slow.edge_at(1)) * 1e-12
                m["g_t%d_1_h" % (nf + 1)] = m["g_t%d_1_l" % (nf + 1)] = (fa - ft * math.log(su.A + fe) + su.slow.edge_at(1)) * 1e-12
            elif name.startswith("f2_offset_seed"):
                seed = int(name.split("seed")[1].split("_")[0])
                m = {"g_o%d" % k: 1e-3 * (((-1) ** k) * (1 + 0.1 * k) + 1e-4 * (seed % 7)) for k in range(su.auth["offset"]["instances_per_seed"])}
                if edge_mv is not None:
                    m["g_o2"] = edge_mv / 1000.0
                if nan == "check3":
                    m["g_o3"] = float("nan")
            elif name.startswith("f2_bandwidth"):
                n = su.auth["bandwidth"]["phases"]
                m = {"g_w%d" % k: bw_at + (bw or {}).get(name, 0.009) * math.sin(2 * math.pi * k / n + 0.4) for k in range(n)}
                m["g_w%d" % n] = bw_at
                if nan == "check4":
                    m["g_w0"] = float("nan")
            out[name] = (m, None, 0.0)
        return out
    return many


def fake_check_0(args, auth, prof, prof_path, corner, p2=None):
    for c in ("0a", "0b", "0c", "0d"):
        check.say("PASS", c, "canned")
    return GOOD, GOOD.replace("mm_ok=0", "mm_ok=1"), {"input_common_mode_v": [0.7, 0.8]}


def whole(argv, many=None, decks=None, **more):
    """main() through entry() with check_0 and the simulator replaced; returns (code, text, the decks asked for)."""
    asked = [] if decks is None else decks
    fig = many or fake_figures()

    def recording(su, ds, jobs):
        asked.extend(ds)
        return fig(su, ds, jobs)
    code, o, e = run_entry(list(argv), check_0=fake_check_0, run_many=recording, **more)
    return code, o + e, asked


class WholeRun(unittest.TestCase):
    """main() with the generator and the simulator replaced: every check must print its line."""

    def test_every_check_speaks_and_passes(self):
        code, text, _ = whole(["--draw", "1"])
        names = {n for _, n in check.LINES}
        for c in ("0a", "1", "2", "3", "4", "5a", "6"):
            self.assertIn(c, names, text)
        self.assertEqual(code, 0, text)
        self.assertEqual(text.splitlines()[-1], "GATE F2: PASSED", text)

    def test_no_line_from_the_command_line(self):
        for flag in (["--stub-lines"], ["--lower-resolve-ps", "500"], ["--lower-error-ratio", "0.3"], ["--resolve-ps", "500"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(check.Stop):
                check.options(["--profile", PROFILE] + flag)

    def test_python_line_holds_the_interpreter_only(self):
        _, text, _ = whole(["--draw", "1"])
        py = [l for l in text.splitlines() if l.lstrip().startswith("python ")]
        self.assertEqual(len(py), 1, py)
        self.assertRegex(py[0], r"^\s+python \d+\.\d+\.\d+$")

    def test_draw_is_printed_and_repeats(self):
        _, t1, d1 = whole(["--draw", "77"])
        _, t2, d2 = whole(["--draw", "77"])
        _, t3, d3 = whole(["--draw", "78"])
        self.assertIn("draw 77 (--draw 77 repeats it)", t1)
        self.assertEqual([d["body"] for d in d1], [d["body"] for d in d2])
        self.assertNotEqual([d["body"] for d in d1], [d["body"] for d in d3])
        self.assertNotEqual(sorted(d["seed"] for d in d1 if d["seed"]), sorted(d["seed"] for d in d3 if d["seed"]))

    def test_the_verdict_clock_comes_from_rates(self):
        _, text, decks = whole(["--draw", "1", "--only", "1"])
        self.assertIn("clock 1.5 GHz, resolve within 333.3 ps", text)
        r = [d for d in decks if d["name"] == "f2_resolve"][0]["body"]
        self.assertIn("666.6667p)", r.split("Vclk")[1].splitlines()[0])


class Lines(unittest.TestCase):
    """pass_lines.F2 read whole: a key absent, of the wrong shape, or unknown ends the gate on a FAIL line naming it."""

    def faults_with(self, change):
        L = copy.deepcopy(read_real("targets")["pass_lines"]["F2"])
        change(L)
        return check.line_faults(L, read_real("authority"))

    def test_the_file_as_it_stands_is_read(self):
        self.assertEqual(check.line_faults(read_real("targets")["pass_lines"]["F2"], read_real("authority")), [])

    def test_each_key_absent_is_named(self):
        for key in check.LINE_NUMBERS + check.LINE_TABLES + check.LINE_TEXTS + ("rests_on",):
            with self.subTest(key=key):
                bad = self.faults_with(lambda L: L.pop(key))
                self.assertTrue([b for b in bad if key in b], bad)

    def test_each_number_of_the_wrong_shape_is_named(self):
        for key in check.LINE_NUMBERS:
            for v in ("12", None, float("nan"), -1.0, True, [1.0]):
                with self.subTest(key=key, value=repr(v)):
                    bad = self.faults_with(lambda L: L.__setitem__(key, v))
                    self.assertTrue([b for b in bad if key in b], bad)

    def test_an_unknown_key_is_named(self):
        bad = self.faults_with(lambda L: L.__setitem__("resolve_within_ps_at_1g25", 400.0))
        self.assertTrue([b for b in bad if "resolve_within_ps_at_1g25" in b and "does not know" in b], bad)

    def test_the_tone_table_read_whole(self):
        for key in ("tone_mhz", "tone_mv_pp", "differential_eye_mv_pp"):
            with self.subTest(absent=key):
                bad = self.faults_with(lambda L: L["common_mode_tone_line"].pop(key))
                self.assertTrue([b for b in bad if key in b], bad)
        with self.subTest(unknown="phase_deg"):
            bad = self.faults_with(lambda L: L["common_mode_tone_line"].__setitem__("phase_deg", 0.0))
            self.assertTrue([b for b in bad if "phase_deg" in b], bad)
        with self.subTest(eye="5 absent"):
            bad = self.faults_with(lambda L: L["common_mode_tone_line"]["differential_eye_mv_pp"].pop("5"))
            self.assertTrue([b for b in bad if "no entry for 5" in b], bad)

    def test_a_line_without_its_reason(self):
        for key in check.LINE_NUMBERS + check.LINE_TABLES:
            with self.subTest(key=key):
                bad = self.faults_with(lambda L: L["rests_on"].pop(key))
                self.assertTrue([b for b in bad if key in b and "rests_on" in b], bad)

    def test_main_ends_on_a_fail_line_not_a_traceback(self):
        real = check.read_json

        def reading(path):
            data = real(path)
            if path.endswith("targets.json"):
                data["pass_lines"]["F2"].pop("metastability_final_input_max_mv")
            return data
        code, text, decks = whole(["--draw", "1"], read_json=reading)
        self.assertEqual(code, 1)
        self.assertIn("FAIL    --  pass_lines.F2.metastability_final_input_max_mv is absent", text)
        self.assertEqual(text.splitlines()[-1], "GATE F2: NOT PASSED")
        self.assertNotIn("Traceback", text)
        self.assertEqual(decks, [])


class Authority(unittest.TestCase):
    """Every value the code reads from authority.json is required: the file without one is refused by name, and
    a whole run reads no entry outside the list."""

    def test_each_entry_absent_is_named(self):
        for path in check.AUTH_KEYS:
            with self.subTest(path=path):
                a = read_real("authority")
                node = a
                parts = path.split(".")
                for p in parts[:-1]:
                    node = node[p]
                node.pop(parts[-1])
                self.assertIn("authority.json lacks %s" % path, check.auth_faults(a))

    def test_main_refuses_a_file_without_one(self):
        real = check.read_json

        def reading(path):
            data = real(path)
            if path.endswith("authority.json"):
                data["tone"].pop("phase_gap_max_deg")
            return data
        code, text, decks = whole(["--draw", "1"], read_json=reading)
        self.assertEqual(code, 1)
        self.assertIn("FAIL    --  authority.json lacks tone.phase_gap_max_deg", text)
        self.assertEqual(decks, [])

    def test_a_whole_run_reads_nothing_outside_the_list(self):
        read = set()

        class Rec(dict):
            def __init__(self, d, path):
                dict.__init__(self, d)
                self.path = path

            def _wrap(self, k, v):
                p = (self.path + "." + k) if self.path else k
                if isinstance(v, dict):
                    return Rec(v, p)
                read.add(p)
                return v

            def __getitem__(self, k):
                return self._wrap(k, dict.__getitem__(self, k))

            def get(self, k, default=None):
                return self._wrap(k, dict.get(self, k, default)) if k in self else default
        real = check.read_json

        def reading(path):
            data = real(path)
            return Rec(data, "") if path.endswith("authority.json") else data
        for argv in (["--draw", "1"], ["--draw", "1", "--settling"], ["--draw", "1", "--tone-off"]):
            whole(argv, read_json=reading)
        outside = sorted(p for p in read if p not in check.AUTH_KEYS)
        self.assertEqual(outside, [])


class Finite(unittest.TestCase):
    """A judged figure that is not a finite number fails by name (brief-GF-rev.md, the verifiers' point 1)."""

    def test_finite_helper(self):
        check.LINES[:] = []
        with contextlib.redirect_stdout(io.StringIO()) as o:
            self.assertIsNone(check.finite("a figure", "9", float("nan")))
            self.assertIsNone(check.finite("a figure", "9", float("inf")))
            self.assertEqual(check.finite("a figure", "9", 1.5), 1.5)
        self.assertEqual(check.LINES, [("FAIL", "9"), ("FAIL", "9")])
        self.assertIn("a figure is not a finite number", o.getvalue())

    def test_each_check_fails_on_nan(self):
        for where, check_id, words in (("check1", "1", "not a finite number"), ("check3", "3", "not a finite number"),
                                       ("check4", "4", "check 4's ratio (tone held at 0 deg at every edge) is not a finite number"),
                                       ("check2", "2", "an output at the deadline is not a finite number"),
                                       ("balance", "2", "the balance point after a negative decision is not a finite number"),
                                       ("control", "5a", "a crossing time is not a finite number")):
            with self.subTest(where=where):
                code, text, _ = whole(["--draw", "1"], many=fake_figures(nan=where))
                self.assertEqual(code, 1, text)
                self.assertTrue([l for l in text.splitlines() if l.startswith("FAIL    %-3s" % check_id) and words in l], text)
                self.assertEqual(text.splitlines()[-1], "GATE F2: NOT PASSED")


class Options(unittest.TestCase):
    """The named options: --settling (LOWER on every line, never PASSED), --tone-off (no verdict), and the tone
    present in every deck that carries a tone line."""

    def test_settling_never_passes_and_marks_every_line(self):
        code, text, decks = whole(["--settling", "--draw", "1"])
        self.assertNotEqual(code, 0)
        self.assertNotIn("GATE F2: PASSED", text)
        self.assertEqual(text.splitlines()[-1], "GATE F2: no verdict (--settling, a LOWER line)")
        for line in text.splitlines():
            if line[:7].strip() in ("PASS", "FAIL", "report"):
                self.assertIn("[LOWER: settling line", line)
        self.assertIn("clock 1.25 GHz, resolve within 400.0 ps", text)

    def test_tone_off_gives_no_verdict(self):
        code, text, decks = whole(["--tone-off", "--draw", "1"])
        self.assertNotEqual(code, 0)
        self.assertEqual(text.splitlines()[-1], "GATE F2: no verdict (--tone-off)")
        for d in decks:
            self.assertNotIn("sin(", d["body"].replace("sin(0", "")) if d["name"] != "f2_bandwidth" else None
        self.assertEqual([d["name"] for d in decks if d["name"].startswith("f2_bandwidth")], ["f2_bandwidth"])
        for line in text.splitlines():
            if line[:7].strip() in ("PASS", "FAIL", "report") and line[8:11].strip()[:1] in "12345":
                self.assertIn("[TONE OFF", line)

    def test_the_tone_is_in_every_deck_that_carries_a_tone_line(self):
        _, text, decks = whole(["--draw", "1"])
        by = {d["name"]: d["body"] for d in decks}
        t = read_real("targets")["pass_lines"]["F2"]["common_mode_tone_line"]
        amp = "%.9g*sin(" % (t["tone_mv_pp"] / 2000.0)
        w = "%.12g" % (2 * math.pi * t["tone_mhz"] * 1e6)
        for name in ("f2_resolve", "f2_final", "f2_control"):
            with self.subTest(deck=name):
                self.assertIn(name, by)
                self.assertGreaterEqual(by[name].count(amp), 2 * 4, name)
                self.assertIn(w, by[name])
        offs = [n for n in by if n.startswith("f2_offset_seed")]
        self.assertEqual(len(offs), 2 * 4)
        for n in offs:
            with self.subTest(deck=n):
                self.assertIn("floor(", by[n])
                self.assertIn(amp, by[n])
        self.assertIn("phase is met with a largest gap of 25.2 deg", text)
        bw = sorted(n for n in by if n.startswith("f2_bandwidth"))
        self.assertEqual(bw, ["f2_bandwidth_tone%03d" % ph for ph in (0, 90, 180, 270)])     # check 4 carries the tone (GF2R3, C)
        self.assertEqual(len(set(by[n].replace(n, "") for n in bw)), 4)          # each deck holds its own phase, not only its own name (WF2c's C3)
        for n in bw:
            with self.subTest(deck=n):
                self.assertIn("floor(", by[n])
                self.assertEqual(by[n].count(amp), 2 * 5)
        self.assertEqual(len([l for l in text.splitlines() if l.startswith("PASS    4   tone held at ")]), 4)

    def test_check_1_runs_the_smallest_input_and_the_stressed_eye(self):
        _, text, decks = whole(["--draw", "1", "--only", "1"])
        self.assertEqual(len([l for l in text.splitlines() if l.startswith("PASS    1   common mode")]), 4)
        self.assertIn("50.0 mV pp", text)
        self.assertIn("100.0 mV pp", text)
        for line in text.splitlines():
            if line.startswith("PASS    1   common mode"):
                self.assertIn(" of 64 cycles", line)
        body = {d["name"]: d["body"] for d in decks}["f2_resolve"]
        for half in (0.0125, 0.025):
            with self.subTest(half_input_v=half):
                self.assertTrue(any(" %.9g" % (cm + half) in body for cm in (0.7, 0.8)), half)
        code, text, _ = whole(["--draw", "1", "--only", "1"], pattern_cases=lambda su, sizes, cms: [(0, cms[0], sizes[0], su.offsets[0])])
        self.assertTrue(any(l.startswith("FAIL    1") and " of 0 cycles" in l for l in text.splitlines()), text)

    def test_check_2_runs_the_final_input_line(self):
        late = lambda d: 250.0 + 40.0 * math.log(0.025 / d) + (200.0 if d < 0.02 else 0.0)
        code, text, decks = whole(["--draw", "1"], many=fake_figures(late=late))
        self.assertEqual(code, 1)
        self.assertTrue([l for l in text.splitlines() if l.startswith("FAIL    2   metastability") and "18.71 mV" in l], text)
        self.assertTrue([l for l in text.splitlines() if l.startswith("PASS    1   common mode")], text)
        body = {d["name"]: d["body"] for d in decks}["f2_final"]
        half = read_real("targets")["pass_lines"]["F2"]["metastability_final_input_max_mv"] / 2000.0
        self.assertTrue(any(" %.9g" % (cm + half) in body for cm in (0.7, 0.8)), "the final-input deck does not carry 18.71 mV")
        self.assertFalse(any(" %.9g" % (cm + 0.0125) in body for cm in (0.7, 0.8)), "the final-input deck carries the smallest input")


class Guard(unittest.TestCase):
    def setUp(self):
        check.LINES[:] = []
        check.MARK.clear()

    def run_finish(self, lines, only=None, lowered=None, notone=False):
        check.LINES[:] = list(lines)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check.finish(only or check.ORDER, 0.0, lowered or {}, notone=notone)
        return code, out.getvalue()

    def test_all_present_passes(self):
        code, text = self.run_finish([("PASS", c) for c in ("0a", "1", "2", "3", "4", "5a")])
        self.assertEqual(code, 0)
        self.assertTrue(text.rstrip().endswith("GATE F2: PASSED"))

    def test_a_missing_check_is_not_passed(self):
        code, text = self.run_finish([("PASS", c) for c in ("0a", "1", "2", "4", "5a")])
        self.assertEqual(code, 1)
        self.assertIn("check 3 printed no verdict line", text)

    def test_a_fail_is_not_passed(self):
        code, _ = self.run_finish([("PASS", c) for c in ("0a", "1", "2", "3", "4")] + [("FAIL", "5a")])
        self.assertEqual(code, 1)

    def test_settling_and_tone_off_never_pass(self):
        allp = [("PASS", c) for c in ("0a", "1", "2", "3", "4", "5a")]
        for lowered, notone in (({"settling": 400.0}, False), ({}, True)):
            with self.subTest(settling=bool(lowered), tone_off=notone):
                code, text = self.run_finish(allp, lowered=lowered, notone=notone)
                self.assertEqual(code, 1)
                self.assertNotIn("GATE F2: PASSED", text)


class Arithmetic(unittest.TestCase):
    def test_final_input_between_two_points(self):
        d, how = check.final_input(300.0, 0.01871, 280.0, 0.025, 290.0)
        self.assertEqual(how, "interpolated")
        self.assertAlmostEqual(d, math.sqrt(0.01871 * 0.025), delta=1e-6)
        d, how = check.final_input(420.0, 0.01871, 400.0, 0.025, 333.3)
        self.assertEqual(how, "extrapolated")
        self.assertGreater(d, 0.025)
        self.assertIsNone(check.final_input(280.0, 0.01871, 300.0, 0.025, 290.0)[0])

    def test_fit_recovers(self):
        lad = [3.2e-3, 1.6e-3, 0.8e-3, 0.4e-3, 0.2e-3]
        e = 3e-5
        times = [-120.0 - 57.0 * math.log(d + e) for d in lad]
        tau, a, ee, rms = check.fit_side(lad, times, 400, 0.9, 3)
        self.assertAlmostEqual(tau, 57.0, delta=0.3)
        self.assertAlmostEqual(ee, e, delta=2e-6)
        self.assertIsNone(check.fit_side(lad, [1.0, 2.0] + [None] * 3, 400, 0.9, 3))

    def test_offset_line(self):
        ao = read_real("authority")["offset"]
        table = ao["chi2_0p05_39"]
        base = [((-1) ** i) * (0.5 + i * 0.37) for i in range(40)]
        sd = math.sqrt(sum(x * x for x in base) / 39)
        unit = check.offset_figure(base, 45.0, table, 0, ao)["figure"]          # the figure scales with the offsets
        for target, good in ((44.0, True), (45.0 * (1 - 1e-12), True), (45.0 * (1 + 1e-12), False), (46.0, False)):
            k = target / unit
            offs = [x * k for x in base]
            r = check.offset_figure(offs, 45.0, table, 0, ao)
            self.assertEqual(r["good"], good, (target, r["figure"]))
        r = check.offset_figure([1.0 + 0.01 * i for i in range(40)], 45.0, table, 1, ao)
        self.assertFalse(r["good"])                       # an instance at the edge of the search
        r = check.offset_figure([1.0] * 20 + [2.0] * 20, 45.0, table, 0, ao)
        self.assertFalse(r["good"])                       # instances that do not all differ
        r = check.offset_figure(offs, 45.0, table * 1.05, 0, ao)
        self.assertFalse(r["table_ok"])                   # the table value and the formula disagree

    def test_chi2(self):
        self.assertAlmostEqual(check.chi2_lower(39, -1.6448536269514722), 25.695, delta=0.05)

    def test_sine_amplitude(self):
        for ph in (0.0, 0.3, 1.9):
            vs = [0.007 * math.sin(2 * math.pi * k / 4 + ph) for k in range(4)]
            self.assertAlmostEqual(check.sine_amplitude(vs), 0.007, places=9)


class HoldsWhatTheGateDoes(unittest.TestCase):
    """GF2R2, section E: each place WF2 broke without a test failing (finding 10), and the judging functions at
    inputs the gate does not meet today. One test each; tests/break_gate.py breaks each place."""

    def setUp(self):
        check.LINES[:] = []
        check.MARK.clear()
        self.su = FakeSetup()
        self.vals = [0.4, -0.025, -0.4, 0.025] * 4

    # ---- judge_resolve
    def test_judge_a_decision_that_falls_back_is_caught(self):
        m = resolve_measures(self.su, self.vals, falls_back=6)
        ok, worst, faults = check.judge_resolve(self.su, m, 0, self.vals, self.su.fast)
        self.assertFalse(ok)
        self.assertEqual(len(faults), 1)
        self.assertIn("cycle 6", faults[0])
        self.assertIn("not held to the next edge", faults[0])
        self.assertAlmostEqual(worst, 300.0, places=3)

    def test_judge_takes_the_later_output(self):
        m = resolve_measures(self.su, self.vals)
        m["g_t0_3_h"] = (100.0 + self.su.fast.edge_at(3)) * 1e-12       # the high output early, the low one at 300 ps
        ok, worst, faults = check.judge_resolve(self.su, m, 0, self.vals, self.su.fast)
        self.assertTrue(ok, faults)
        self.assertAlmostEqual(worst, 300.0, places=3)
        m["g_t0_3_l"] = (310.0 + self.su.fast.edge_at(3)) * 1e-12
        _, worst, _ = check.judge_resolve(self.su, m, 0, self.vals, self.su.fast)
        self.assertAlmostEqual(worst, 310.0, places=3)

    def test_judge_a_time_from_before_its_edge_is_a_fault(self):
        m = resolve_measures(self.su, self.vals)
        m["g_t0_5_h"] = (self.su.fast.edge_at(5) - 50.0) * 1e-12           # a crossing of the previous cycle's edge
        ok, worst, faults = check.judge_resolve(self.su, m, 0, self.vals, self.su.fast)
        self.assertFalse(ok)
        self.assertTrue([f for f in faults if "cycle 5" in f and "before its own edge" in f], faults)

    # ---- the decks: where and at what the gate reads
    def lines_of(self):
        su = FakeSetup()
        return check.resolve_measures(su, 0, self.vals, su.fast)[0], su

    def test_validity_is_read_at_the_deadline(self):
        lines, su = self.lines_of()
        for n in range(len(self.vals)):
            for side in ("p", "n"):
                want = bench_at(su.fast.edge_at(n) + su.td)
                self.assertIn(".meas tran g_v0_%d_%s find v(o%s0) at=%s" % (n, side, side, want), lines)

    def test_the_decision_is_read_again_before_the_next_edge(self):
        lines, su = self.lines_of()
        k = su.auth["resolve"]["hold_read_edges_before_next"]
        self.assertEqual(k, 1.0)
        for n in range(len(self.vals)):
            want = bench_at(su.fast.edge_at(n + 1) - k * su.edge)
            self.assertIn(".meas tran g_h0_%d_p find v(op0) at=%s" % (n, want), lines)

    def test_crossings_are_timed_at_the_valid_levels(self):
        lines, su = self.lines_of()
        hi = [l for l in lines if l.startswith(".meas tran g_t0_1_h ")][0]
        lo = [l for l in lines if l.startswith(".meas tran g_t0_1_l ")][0]
        self.assertIn("when v(on0)=%.9g rise=1" % (0.9 * 1.08), hi)
        self.assertIn("when v(op0)=%.9g fall=1" % (0.1 * 1.08), lo)
        self.assertIn("from=%.4fp to=%.4fp" % (su.fast.edge_at(1), su.fast.edge_at(2)), hi)

    def test_balance_ramp_is_the_one_given(self):
        c = check.bench.Clock(333.33, 1333.33, 66.67, 666.67)
        lines = check.bench.search_input(0, 0.75, 1.08, c, [1], [0.001], cond=[(0, -0.4)], ramp_ps=7.0)
        t1 = c.edge_at(0) - c.low / 2.0
        self.assertIn("%.4fp %.9g" % (t1 + 7.0, -0.4), [l for l in lines if l.startswith("Vcd0")][0])
        with self.assertRaises(ValueError):
            check.bench.search_input(0, 0.75, 1.08, c, [1], [0.001], cond=[(0, -0.4)])

    def test_locked_tone_runs_at_the_tone_frequency(self):
        c = check.bench.Clock(333.33, 1333.33, 66.67, 666.67)
        lines = check.bench.search_input(0, 0.75, 1.08, c, [0, 1], [0.01, 0.005], locked=(0.075, 0.12, 90.0))
        expr = lines[-2].split("V = ")[1].split(" + (v(sk0)")[0]
        for n in range(3):
            for dt in (100.0, 250.0, -100.0):
                t = (c.edge_at(n) + dt) * 1e-12
                v = eval(expr.replace("floor", "math.floor"), {"math": math, "sin": math.sin, "time": t})
                want = 0.75 + 0.075 * math.sin(math.radians(90.0) + 2 * math.pi * 0.12e9 * dt * 1e-12)
                self.assertAlmostEqual(v, want, places=9, msg=(n, dt))

    # ---- phase_gap: one part of the circle, one phase, none, one sign spread and the other not
    def gap(self, vals, offsets=(0,)):
        su = FakeSetup(offsets=offsets)
        return check.phase_gap(su, [(k, 0.7, 0.025, off) for k, off in enumerate(su.offsets)], lambda d: vals)

    def test_phase_gap_counts_the_gap_across_360(self):
        step = FakeSetup().fast.period * 0.12e-3 * 360.0     # degrees of tone per clock period: 28.8
        self.assertAlmostEqual(self.gap([0.025] * 4 + [-0.025] * 4), 360.0 - 3 * step, places=6)

    def test_phase_gap_of_one_phase_and_of_none(self):
        self.assertAlmostEqual(self.gap([0.025, -0.025]), 360.0, places=9)
        self.assertEqual(self.gap([0.025, 0.025]), 360.0)
        self.assertEqual(self.gap([0.4, -0.4]), 360.0)

    def test_phase_gap_judges_each_sign(self):
        self.assertAlmostEqual(self.gap([-0.025] + [0.025] * 15), 360.0, places=9)
        self.assertAlmostEqual(self.gap([0.025] + [-0.025] * 15), 360.0, places=9)

    # ---- check 2, 3, 5a and the run's end, through main() with canned figures
    def test_check_2_holds_validity_at_the_deadline(self):
        code, text, _ = whole(["--draw", "1"], many=fake_figures(final_bad=True))
        self.assertEqual(code, 1)
        fails = [l for l in text.splitlines() if l.startswith("FAIL    2   metastability")]
        self.assertEqual(len(fails), 2, text)
        self.assertIn("4 of 64 cycles wrong or not valid", fails[0])

    def test_check_1_fails_a_decision_that_falls_back(self):
        code, text, _ = whole(["--draw", "1", "--only", "1"], many=fake_figures(check1_falls_back=True))
        fails = [l for l in text.splitlines() if l.startswith("FAIL    1   common mode")]
        self.assertEqual(len(fails), 4, text)
        self.assertIn("not held to the next edge", fails[0])

    def test_check_3_counts_an_instance_at_the_edge_of_the_search(self):
        code, text, _ = whole(["--draw", "1", "--only", "3"], many=fake_figures(edge_mv=125.0))
        fails = [l for l in text.splitlines() if l.startswith("FAIL    3   offset")]
        self.assertEqual(len(fails), 4, text)
        self.assertIn("2 at the edge of the search, counted at 128 mV", fails[0])

    def test_5a_fails_when_check_1_passes_on_the_control(self):
        code, text, _ = whole(["--draw", "1"], many=fake_figures(control_passes=True))
        self.assertEqual(code, 1)
        self.assertTrue([l for l in text.splitlines() if l.startswith("FAIL    5a  control, ") and "so check 1 passes" in l], text)

    def test_5a_lateness_must_agree_with_the_ladder(self):
        code, text, _ = whole(["--draw", "1"], many=fake_figures(control_late=canned_room(1) + 0.1))
        self.assertEqual(code, 1)
        self.assertTrue([l for l in text.splitlines() if l.startswith("FAIL    5a  control's lateness")], text)
        code, text, _ = whole(["--draw", "1"], many=fake_figures(control_late=canned_room(1) - 0.1))
        self.assertEqual(code, 0, text)

    def test_5a_input_is_the_fits_own(self):
        code, text, decks = whole(["--draw", "1"])
        self.assertEqual(code, 0, text)
        su = FakeSetup()
        su.A = 0.025
        dc = fit_input(su)[0]
        self.assertLess(dc, su.A)
        line = [l for l in text.splitlines() if l.startswith("PASS    5a  control, ")][0]
        self.assertIn("%.4g mV above the balance point" % (dc * 1000), line)
        self.assertIn("balance term e %+.4f mV" % (E_FIT * 1000), line)
        body = {d["name"]: d["body"] for d in decks}["f2_control"]
        self.assertIn(" %.9g" % (0.75 + (1e-5 + dc) / 2.0), body)
        lat = [l for l in text.splitlines() if l.startswith("report  5a  the positive side's fit, as fitted")][0]
        self.assertIn("predicts %.1f ps" % (A_FIT - TAU_FIT * math.log(dc + E_FIT)), lat)

    def test_a_part_run_is_not_passed(self):
        check.LINES[:] = [("PASS", c) for c in ("0a", "1")]
        with contextlib.redirect_stdout(io.StringIO()) as o:
            code = check.finish(["0", "1"], 0.0, {})
        self.assertEqual(code, 1)
        self.assertEqual(o.getvalue().splitlines()[-1], "GATE F2: part run (0,1), no pass given")

    def test_a_kit_that_changed_while_the_gate_ran_fails(self):
        check.LINES[:] = [("PASS", c) for c in ("0a", "1", "2", "3", "4", "5a")]
        saved = dict(check.KIT)
        check.KIT.clear()
        check.KIT.update(before=("aaa", 3), kit="ihp-sg13g2")
        try:
            with Patched(tree_hash=lambda paths: ("bbb", 3), kit_paths=lambda kit: ["x"]), contextlib.redirect_stdout(io.StringIO()) as o:
                code = check.finish(check.ORDER, 0.0, {})
        finally:
            check.KIT.clear()
            check.KIT.update(saved)
        self.assertEqual(code, 1)
        self.assertIn("the kit's ngspice files (3 before, 3 now) changed while the gate ran", o.getvalue())

    def test_draw_outside_its_range_is_refused(self):
        lo, hi = read_real("authority")["draw"]["seed_range"]
        for d in (lo - 1, hi + 1):
            with self.subTest(draw=d):
                code, text, decks = whole(["--draw", str(d)])
                self.assertEqual(code, 1)
                self.assertIn("FAIL    --  --draw %d is outside authority.json draw.seed_range" % d, text)
                self.assertEqual(decks, [])
        code, text, decks = whole(["--draw", "-5"])          # a sign is not a digit (GF2R4, D): refused by the command line
        self.assertEqual(code, 1)
        self.assertIn("FAIL    --  the command line was refused: argument --draw: '-5' is not a whole number", text)
        self.assertEqual(decks, [])
        code, text, _ = whole(["--draw", str(hi)])
        self.assertEqual(code, 0, text)

    # ---- the generator and check 0
    LEFT = 2 ** 30 + 999999

    def generator_run(self, extra_file=False, leaves_process=False, descends=True, reaper=True):
        """run_generator with a stand-in Popen (GF2R4: the generator is started by Popen and waited on): pids()
        gives {1, 2} before it and {1, 2, 2 ** 30 + 999999} after when a process is left (past any real PID, so never the
        test's own, which the gate leaves out); nothing real is signalled. descends:
        what from_the_gate says of the process left; reaper: whether the gate could be made the subreaper."""
        files = ("sampler.spice", "sampler.json") + (("notes.txt",) if extra_file else ())
        killed = []
        calls = [0]
        P = stand_in_popen(files)

        def fake_pids():
            calls[0] += 1
            return {1: 1, 2: 2} if calls[0] == 1 or not leaves_process or self.LEFT in killed else {1: 1, 2: 2, self.LEFT: 5}
        saved = (check.subprocess.Popen, check.os.kill, getattr(check.os, "killpg", None))
        check.subprocess.Popen, check.os.kill = P, lambda pid, sig: killed.append(pid)
        check.os.killpg = lambda pgid, sig: None
        try:
            d = tempfile.mkdtemp()
            with Patched(pids=fake_pids, alive=lambda pid: pid not in killed, from_the_gate=lambda pid: descends, subreaper=lambda: reaper):
                check.run_generator(os.path.join(d, "generate.py"), PROFILE, os.path.join(d, "o"), False, 5, 0)
        finally:
            check.subprocess.Popen, check.os.kill = saved[0], saved[1]
            if saved[2] is None:
                del check.os.killpg
            else:
                check.os.killpg = saved[2]
        return killed

    def test_extra_files_from_the_generator_are_refused(self):
        with self.assertRaises(check.nl.Refused) as c:
            self.generator_run(extra_file=True)
        self.assertIn("notes.txt", str(c.exception))
        self.generator_run()

    def test_a_process_left_by_the_generator_is_refused_and_killed(self):
        with self.assertRaises(check.nl.Refused) as c:
            self.generator_run(leaves_process=True)
        self.assertIn("left 1 process(es) running", str(c.exception))
        self.assertIn(str(self.LEFT), str(c.exception))

    def test_0b_refuses_another_circuit_under_mismatch(self):
        def gen(g, prof_path, out, mismatch, timeout, left_to_end_s):
            d = os.path.join(tempfile.mkdtemp(), "sampler.json")
            declaration(d)
            text = GOOD.replace("mm_ok=0", "mm_ok=1").replace("l=0.13u\nC1", "l=0.13u mm_ok=1\nC1") if mismatch else GOOD
            if mismatch:
                text = text.replace("w=2u", "w=3u")
            return text, d
        with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as f:
            auth = json.load(f)
        prof = check.profile_mod.load(PROFILE)

        class A(object):
            work = WORK
        with Patched(run_generator=gen), contextlib.redirect_stdout(io.StringIO()) as o:
            got = check.check_0(A(), auth, prof, PROFILE, prof.corner("slow"))
        self.assertIsNone(got)
        self.assertIn("FAIL    0b  refused: the netlist written with --mismatch is not the same circuit", o.getvalue())

    # ---- a simulator that fails: its message whole, not cut at its first line
    def test_a_failing_deck_is_named_whole(self):
        def boom(*a, **k):
            raise check.spice.SpiceError("ngspice exited -11:\n  the log's last line\n")
        with Patched(spice=type("S", (), {"run": staticmethod(boom), "SpiceError": check.spice.SpiceError})):
            name, m, err, _ = check.run_deck(("ihp-sg13g2", {"process_section": "ss"}, {"name": "f2_x", "section": "ss", "body": "", "asked": [], "optional": [], "seed": None}, 5))
        self.assertIsNone(m)
        self.assertEqual(err, "ngspice exited -11: | the log's last line")

    # ---- check 3's arithmetic: the authority's chi2_p used, and "the same" from the authority
    def test_chi2_p_must_match_z(self):
        ao = read_real("authority")["offset"]
        offs = [((-1) ** i) * (0.5 + i * 0.37) for i in range(40)]
        self.assertTrue(check.offset_figure(offs, 45.0, ao["chi2_0p05_39"], 0, ao)["table_ok"])
        ao["chi2_p"] = 0.1
        self.assertFalse(check.offset_figure(offs, 45.0, ao["chi2_0p05_39"], 0, ao)["table_ok"])

    def test_instances_the_same_within_the_authority(self):
        ao = read_real("authority")["offset"]
        self.assertEqual(ao["same_within_mv"], 1e-6)
        offs = [((-1) ** i) * (0.5 + i * 0.37) for i in range(40)]
        self.assertTrue(check.offset_figure(offs, 45.0, ao["chi2_0p05_39"], 0, ao)["varied"])
        offs[5] = offs[3] + 1e-8                              # two instances 1e-8 mV apart: the same
        self.assertFalse(check.offset_figure(offs, 45.0, ao["chi2_0p05_39"], 0, ao)["varied"])
        offs[5] = offs[3] + 1e-3
        self.assertTrue(check.offset_figure(offs, 45.0, ao["chi2_0p05_39"], 0, ao)["varied"])


def bench_at(t):
    return "%.4fp" % t


class Readme(unittest.TestCase):
    """GF2R2, section C: the README's list of the gate's own lines and counts is the code's list, AUTH_KEYS, whole."""

    def test_the_readme_lists_every_entry_and_no_other(self):
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        part = text.split("## The gate's own lines and counts", 1)[1].split("\n## ", 1)[0]
        listed = set()
        for line in part.splitlines():
            if line.startswith("- `"):
                listed.add(line[3:].split("`", 1)[0])
        self.assertEqual(sorted(listed - set(check.AUTH_KEYS)), [], "in the README's list and not in AUTH_KEYS")
        self.assertEqual(sorted(set(check.AUTH_KEYS) - listed), [], "in AUTH_KEYS and not in the README's list")


class ThirdRound(unittest.TestCase):
    """GF2R3 (brief-GF2R3.md): WF2b's seventeen breaks each held by a test that fails by its own assertion, the
    lead's ruling on what the generator can reach (A), control 5a of one side (B), the settings read whole (D).
    tests/break_gate.py breaks each place."""

    def setUp(self):
        check.LINES[:] = []
        check.MARK.clear()
        self.su = FakeSetup()
        self.vals = [0.4, -0.025, -0.4, 0.025] * 4

    def judge(self, m):
        return check.judge_resolve(self.su, m, 0, self.vals, self.su.fast)

    # ---- the hold read: each output, each threshold at equality on both sides (J1, J2, J5)
    def test_hold_one_output_falling_back_is_caught(self):
        for side in ("p", "n"):
            with self.subTest(side=side):
                m = resolve_measures(self.su, self.vals)
                m["g_h0_6_%s" % side] = 0.54                 # cycle 6 (-400 mV): one output mid-supply, the other held
                ok, _, faults = self.judge(m)
                self.assertFalse(ok)
                self.assertEqual(len(faults), 1)
                self.assertIn("cycle 6 (-400 mV): right at the deadline, not held to the next edge", faults[0])

    def test_hold_thresholds_at_equality(self):
        hi, lo = 0.9 * 1.08, 0.1 * 1.08
        for name, side, v, good in (("high at 0.9", "n", hi, True), ("high a hair under", "n", hi - 1e-9, False),
                                    ("high at the low level", "n", lo, False),
                                    ("low at 0.1", "p", lo, True), ("low a hair over", "p", lo + 1e-9, False)):
            with self.subTest(name):
                m = resolve_measures(self.su, self.vals)
                m["g_h0_6_%s" % side] = v                   # cycle 6 is negative: outn is the high output
                ok, _, faults = self.judge(m)
                self.assertEqual(ok, good, faults)

    def test_deadline_thresholds_at_equality(self):
        hi, lo = 0.9 * 1.08, 0.1 * 1.08
        for name, side, v, good in (("high at 0.9", "p", hi, True), ("high a hair under", "p", hi - 1e-9, False),
                                    ("low at 0.1", "n", lo, True), ("low a hair over", "n", lo + 1e-9, False)):
            with self.subTest(name):
                m = resolve_measures(self.su, self.vals)
                m["g_v0_4_%s" % side] = v                   # cycle 4 is positive: outp is the high output
                ok, _, faults = self.judge(m)
                self.assertEqual(ok, good, faults)

    def test_both_outputs_are_read_again_before_the_next_edge(self):
        su = FakeSetup()
        lines = check.resolve_measures(su, 0, self.vals, su.fast)[0]
        for n in range(len(self.vals)):
            for side in ("p", "n"):
                self.assertIn(".meas tran g_h0_%d_%s find v(o%s0) at=%.4fp" % (n, side, side, su.fast.edge_at(n + 1) - su.edge), lines)

    def test_a_read_not_made_is_named(self):
        for key, words in (("g_h0_2_n", "cycle 2: an output before the next edge was not read"),
                           ("g_h0_2_p", "cycle 2: an output before the next edge was not read"),
                           ("g_v0_2_p", "cycle 2: an output at the deadline was not read"),
                           ("g_v0_2_n", "cycle 2: an output at the deadline was not read")):
            with self.subTest(read=key):
                m = resolve_measures(self.su, self.vals)
                del m[key]
                try:
                    ok, _, faults = self.judge(m)
                except Exception as exc:                      # a read not made must be named, never an error (GF2R4, F)
                    self.fail("judge_resolve met a read not made with an error instead of naming it: %r" % exc)
                self.assertFalse(ok)
                self.assertEqual(faults, [words])

    def test_a_crossing_at_its_own_edge_is_judged_alike_at_every_cycle(self):
        for n in (1, 3, 5, 7, 9, 11, 13, 15):
            with self.subTest(cycle=n):
                m = resolve_measures(self.su, self.vals)
                m["g_t0_%d_h" % n] = self.su.fast.edge_at(n) * 1e-12
                ok, _, faults = self.judge(m)
                self.assertTrue(ok, faults)
                m["g_t0_%d_h" % n] = (self.su.fast.edge_at(n) - 0.01) * 1e-12
                ok, _, faults = self.judge(m)
                self.assertFalse(ok)
                m = resolve_measures(self.su, self.vals)               # the low output's crossing too (GF2R4, F)
                m["g_t0_%d_l" % n] = (self.su.fast.edge_at(n) - 0.01) * 1e-12
                ok, _, faults = self.judge(m)
                self.assertFalse(ok)

    # ---- 5a (F1, F2, F3; B)
    def lines5(self, **kw):
        code, text, decks = whole(["--draw", "1"], many=fake_figures(**kw))
        return code, [l for l in text.splitlines() if l.startswith(("PASS    5a", "FAIL    5a"))], text, decks

    def test_5a_agreement_on_both_sides(self):
        for late, good in ((canned_room(-1) - 0.1, False), (canned_room(-1) + 0.1, True), (canned_room(1) - 0.1, True), (canned_room(1) + 0.1, False)):
            with self.subTest(late=late):
                code, l5, text, _ = self.lines5(control_late=late)
                agree = [l for l in l5 if "control's lateness" in l]
                self.assertEqual(len(agree), 1, text)
                self.assertEqual(agree[0].startswith("PASS"), good, agree[0])

    def test_5a_of_the_worse_side_either_way(self):
        for name, fitp, fitn, side in (("negative worse", (14.3, 54.0, E_FIT), (14.3, 80.0, E_FIT), "negative"),
                                       ("positive worse", (14.3, 80.0, E_FIT), (14.3, 54.0, E_FIT), "positive")):
            with self.subTest(name):
                code, l5, text, decks = self.lines5(fitp=fitp, fitn=fitn)
                self.assertEqual(code, 0, text)
                self.assertEqual(len(l5), 2, text)
                self.assertTrue(all(l.startswith("PASS") for l in l5), l5)
                self.assertIn("the %s side's fit" % side, l5[0])
                self.assertIn("control's lateness, no tone, %s side" % side, l5[1])
                body = {d["name"]: d["body"] for d in decks}["f2_control"]
                su = FakeSetup()
                su.A = 0.025
                dc = fit_input(su, fitp, fitn)[0]
                x = 1e-5 if side == "positive" else -1e-5
                sgn = 1 if side == "positive" else -1
                # the stretched instances (no tone: Vip/Vin write ip/in directly): the control's input on that side
                pwl = [l for l in body.splitlines() if re.match(r"^Vip(\d+) ip\1 0 pwl\(", l)]
                self.assertEqual(len(pwl), 2, pwl)
                pts = pwl[0][pwl[0].index("(") + 1:-1].split()
                self.assertEqual(pts[-1], "%.9g" % (0.75 + (x + sgn * dc) / 2.0), pwl[0])
                self.assertEqual(pts[1], "%.9g" % (0.75 - sgn * 0.4 / 2.0), pwl[0])

    def test_5a_falls_back_by_name_when_the_balance_term_covers_the_input(self):
        fit = (100.0, 20.0, 4.5e-7 * 300)             # e 0.135 mV; the fit says d + e = 3.2 uV resolves a tau after the line
        code, l5, text, _ = self.lines5(fitp=fit, fitn=fit)
        self.assertIn("puts its balance term e (+0.1350 mV) at or above the input plus term it says resolves 1 tau after the line", l5[0])
        self.assertIn("so it places no input there: 0.5 of the smallest input instead: 12.5 mV above the balance point", l5[0])
        self.assertNotIn("under the floor", text)
        self.assertTrue(l5[0].startswith("PASS"), l5)
        # GF2R5, A4: the stretched line is held after the line in the fallback too. Here the fit says even a zero
        # input resolves within a tau after the line, so 12.5 mV resolves at 187.4 ps, before it: 5a fails.
        self.assertTrue(l5[1].startswith("FAIL"), l5)
        self.assertIn("resolves at 187.4 ps", l5[1])
        self.assertIn("it must resolve after the line, 333.3 ps: it does not", l5[1])
        self.assertEqual(code, 1, text)

    def test_5a_falls_back_by_name_when_the_input_is_not_below_the_smallest(self):
        fit = (300.0, 54.0, E_FIT)
        code, l5, text, _ = self.lines5(fitp=fit, fitn=fit)
        self.assertIn("not below the smallest: 0.5 of the smallest input instead: 12.5 mV above the balance point", l5[0])

    def test_5a_passes_only_by_a_late_decision(self):
        for fault, (n, words) in (("nan", (5, "a crossing time is not a finite number")),
                                  ("missing", (5, "a crossing is missing though the decision was valid at the deadline")),
                                  ("hold", (6, "valid at the deadline, not held to the next edge")),
                                  ("in_time", (1, "both crossings in time (300.0 ps), then not valid at the deadline: made in time and not held"))):
            with self.subTest(fault=fault):
                code, l5, text, _ = self.lines5(control_fault=fault)
                self.assertEqual(code, 1, text)
                self.assertTrue(l5[0].startswith("FAIL    5a  control, "), l5)
                self.assertIn("that are no late decision: ", l5[0])
                self.assertIn("case 0 cycle %d (" % n, l5[0])
                self.assertIn(" mV): " + words, l5[0])
        code, l5, text, _ = self.lines5()
        self.assertTrue(l5[0].startswith("PASS    5a  control, "), l5)
        self.assertIn("of 64 cycles of check 1's pattern, 4 are not valid the right way at 333.3 ps", l5[0])
        self.assertIn("of those 4, 4 completed both crossings later within the period and 0 had not by the next edge (", l5[0])
        self.assertNotIn("every one of", l5[0])

    def test_5a_a_decision_not_made_within_its_period_is_late_and_one_made_the_wrong_way_is_not(self):
        """A cycle at mid-supply at both reads with no crossing has not decided by the next edge: counted, PASS.
        The same cycle fully the wrong way after a cycle that was itself not valid is a wrong decision: FAIL
        (the lead's ruling, GF2R4 A2)."""
        code, l5, text, _ = self.lines5(control_fault="unresolved")
        self.assertTrue(l5[0].startswith("PASS    5a  control, "), l5)
        self.assertIn("of those 4, 3 completed both crossings later within the period and 1 had not by the next edge", l5[0])
        code, l5, text, _ = self.lines5(control_fault="wrong")
        self.assertEqual(code, 1, text)
        self.assertTrue(l5[0].startswith("FAIL    5a  control, "), l5)
        self.assertIn("case 0 cycle 0 (+400 mV): a full-swing cycle not valid at the deadline", l5[0])
        self.assertIn("case 0 cycle 1 (", l5[0])
        self.assertIn("fully the wrong way after a cycle that was itself not valid: a wrong decision", l5[0])

    def test_5a_with_a_flat_ladder_is_named(self):
        code, l5, text, _ = self.lines5(flat=True)
        self.assertEqual(code, 1)
        self.assertIn("FAIL    5a  control not run: the regeneration fit's tau is", text)
        self.assertIn("not above 0 (a flat ladder)", text)
        self.assertNotIn("ZeroDivisionError", text)

    # ---- chi2_p on both sides (O1); 'the same' as a distance (D)
    def test_chi2_p_on_both_sides(self):
        ao = read_real("authority")["offset"]
        offs = [((-1) ** i) * (0.5 + i * 0.37) for i in range(40)]
        for p, good in ((0.04, False), (0.0504, True), (0.05, True), (0.0496, True), (0.06, False)):
            with self.subTest(chi2_p=p):
                ao["chi2_p"] = p
                self.assertEqual(check.offset_figure(offs, 45.0, ao["chi2_0p05_39"], 0, ao)["table_ok"], good)

    def test_the_same_is_a_distance_not_a_rounding_step(self):
        ao = read_real("authority")["offset"]
        q = ao["same_within_mv"]
        base = [((-1) ** i) * (0.5 + i * 0.37) for i in range(40)]
        for name, gap, same in (("across a step, 2e-10 mV apart", None, True), ("inside a step, 0.98 q apart", 0.98 * q, True),
                                ("1.02 q apart", 1.02 * q, False), ("exactly q apart", "q", True)):
            with self.subTest(name):
                offs = list(base)
                if gap is None:
                    offs[3], offs[5] = 5.0000004999, 5.0000005001       # round(x / q) would put these in different steps
                elif gap == "q":
                    offs[3], offs[5] = 0.0, q                           # q - 0.0 is q exactly: the rule is "more than q apart" (GF2R4, F)
                else:
                    offs[3], offs[5] = 5.0, 5.0 + gap
                self.assertEqual(check.offset_figure(offs, 45.0, ao["chi2_0p05_39"], 0, ao)["varied"], not same)

    def test_too_few_offsets_are_named(self):
        ao = read_real("authority")["offset"]
        for offs in ([], [1.0]):
            try:
                check.offset_figure(offs, 45.0, 25.0, 0, ao)
            except check.Stop as exc:
                self.assertIn("a sigma needs two", str(exc))
            except Exception as exc:                          # an error is not a name (GF2R4, F)
                self.fail("offset_figure met %d offsets with an error instead of naming it: %r" % (len(offs), exc))
            else:
                self.fail("offset_figure took %d offsets" % len(offs))
        r = check.offset_figure([1.0, 2.0], 45.0, 25.0, 0, ao)          # two is enough for a sigma (GF2R4, F)
        self.assertEqual(r["n"], 2)

    # ---- the search (S1, S2): the ramp in and out, the direction
    def test_balance_ramp_in_and_out(self):
        c = check.bench.Clock(333.33, 1333.33, 66.67, 666.67)
        lines = check.bench.search_input(0, 0.75, 1.08, c, [1], [0.001], cond=[(0, -0.4)], ramp_ps=7.0)
        t1 = c.edge_at(0) - c.low / 2.0
        t2 = c.edge_at(1) - c.low / 2.0
        vcd = [l for l in lines if l.startswith("Vcd0")][0]
        self.assertIn("(0p 0 %.4fp 0 %.4fp %.9g %.4fp %.9g %.4fp 0)" % (t1, t1 + 7.0, -0.4, t2, -0.4, t2 + 7.0), vcd)
        lines = check.bench.search_input(0, 0.75, 1.08, c, [2], [0.001], cond=[(0, -0.4), (1, 0.4)], ramp_ps=7.0)     # two one after the other
        vcd = [l for l in lines if l.startswith("Vcd0")][0]
        t3 = c.edge_at(2) - c.low / 2.0
        self.assertIn("(0p 0 %.4fp 0 %.4fp -0.4 %.4fp -0.4 %.4fp 0.4 %.4fp 0.4 %.4fp 0)" % (t1, t1 + 7.0, t2, t2 + 7.0, t3, t3 + 7.0), vcd)

    def test_check_4_finds_every_point_after_the_same_history(self):
        """GF2R6: the last decision of check 4's own search moved the point it was looking for. Every test edge now
        follows one full-swing decision, the same way in all five instances."""
        su = FakeSetup()
        su.step = 20.0
        su.slow = check.bench.Clock(333.33, 1333.34, 66.67, 666.67)
        su.cm_mid, su.nload, su.kit, su.cell, su.corner = 0.75, 0, None, None, {"process_section": "x"}
        su.lines = {"input_passes_ghz": 3.0}
        b = su.auth["bandwidth"]
        su.auth["bandwidth"]["whole_periods_within"] = 0.001
        with unittest.mock.patch.object(check, "head", lambda su: []), unittest.mock.patch.object(check.bench, "instance", lambda *a, **k: []):
            body = check.deck_bandwidth(su, 90)["body"].splitlines()
        c, n = su.slow, b["steps"]
        conds = [l.split(" 0 pwl", 1)[1] for l in body if l.startswith("Vcd")]
        self.assertEqual(len(conds), b["phases"] + 1)
        self.assertEqual(len(set(conds)), 1)                                  # the same in each, the one without the sine too
        pts = conds[0].strip("()").split()
        held = [(float(t[:-1]), float(v)) for t, v in zip(pts[::2], pts[1::2])]
        def at(t):
            return [v for x, v in held if x <= t][-1]
        self.assertEqual([at(c.edge_at(m)) for m in range(2 * n)], [su.full, 0.0] * n)     # full swing, test, full swing, test
        moves = [l for l in body if l.startswith("Vg0 ")][0]
        for m in range(n):                                                    # the input moves after each test, never after the full swing
            self.assertIn("%.4fp 0 " % (c.edge_at(2 * m + 1) + c.high / 2.0), moves)
            self.assertNotIn("%.4fp" % (c.edge_at(2 * m) + c.high / 2.0), moves)
        self.assertIn(check.bench.find_at("g_w0", "v(sk0)", c.edge_at(2 * n) - 1.0), body)

    def test_check_4_reaches_past_the_offset_line_and_the_sine(self):
        b = read_real("authority")["bandwidth"]
        self.assertGreater(b["reach_mv"] * (1 - b["ratio"] ** b["steps"]), 45.0 + b["amplitude_mv"])

    def test_the_balance_search_moves_its_input_when_the_ladder_does(self):
        """GF2R6: the conditioning input left 20 ps earlier than the ladder's and 5a's inputs change, and a sampler with
        twice the passing stub's input pair and tail had its balance point placed 0.9 mV off where the ladder needs it."""
        su = FakeSetup()
        su.step = 20.0
        su.slow = check.bench.Clock(333.33, 1333.33, 66.67, 666.67)
        su.cm_mid, su.nload, su.kit, su.cell, su.corner = 0.75, 0, None, None, {"process_section": "x"}
        with unittest.mock.patch.object(check, "head", lambda su: []), unittest.mock.patch.object(check.bench, "instance", lambda *a, **k: []):
            search = check.deck_balance(su)["body"]
            ladder = check.deck_ladder(su, 0.0, 0.0)["body"]
        def times(line):
            return [float(t) for t in re.findall(r"([0-9.]+)p ", line)]
        cond = times([l for l in search.splitlines() if l.startswith("Vcd0 ")][0])
        rung = times([l for l in ladder.splitlines() if l.startswith("Vip0 ")][0])
        # both go from the full swing to the test input after the first cycle: the same start, the same end
        self.assertEqual(cond[3:5], rung[2:4])

    def test_the_search_moves_against_the_decision(self):
        """sk is the differential input (Bip/Bin add +/- sk/2); the source draws I = g (v(op) - v(on)) / supply out of
        sk's 1 F, so a decision 'inp above inn' (op high) lowers the input: the search moves against the decision."""
        c = check.bench.Clock(333.33, 1333.33, 66.67, 666.67)
        lines = check.bench.search_input(0, 0.75, 1.08, c, [0, 1], [0.01, 0.005])
        self.assertIn("Bsk0 sk0 0 I = v(g0) * (v(op0) - v(on0)) / 1.08", lines)
        self.assertIn("Csk0 sk0 0 1", lines)
        self.assertTrue([l for l in lines if l.startswith("Bip0 ip0 0 V = 0.75 + (v(sk0)")], lines)
        self.assertTrue([l for l in lines if l.startswith("Bin0 in0 0 V = 0.75 - (v(sk0)")], lines)
        # the gate pulse: zero while the decision is taken, a rate that moves the step over each hold
        g = [l for l in lines if l.startswith("Vg0")][0]
        a = c.edge_at(0) + c.high / 2.0
        b = c.edge_at(1) - c.low / 2.0
        self.assertIn("%.4fp 0 %.4fp %.9g %.4fp %.9g %.4fp 0" % (a, a + 1.0, 0.01 / ((b - a) * 1e-12), b - 1.0, 0.01 / ((b - a) * 1e-12), b), g)

    # ---- run_deck (R1): a refusal of the log is a deck's failure, named
    def test_a_refused_log_is_named_by_its_deck(self):
        class R(object):
            log = "g_a = 1\ng_a = 2\n"
        with Patched(spice=type("S", (), {"run": staticmethod(lambda *a, **k: R()), "SpiceError": check.spice.SpiceError})):
            try:
                name, m, err, _ = check.run_deck(("ihp-sg13g2", {"process_section": "ss"}, {"name": "f2_x", "section": "ss", "body": "", "asked": ["g_a"],
                                                                                             "optional": [], "seed": None}, 5))
            except check.nl.Refused as exc:
                self.fail("run_deck let the log's refusal through instead of naming it for its deck: %s" % exc)
        self.assertEqual(name, "f2_x")
        self.assertIsNone(m)
        self.assertIn("twice", err)

    # ---- --draw at each end (D1) and options that are not whole numbers (D)
    def test_draw_at_each_end_of_its_range(self):
        lo, hi = read_real("authority")["draw"]["seed_range"]
        for d, good in ((lo - 1, False), (lo, True), (hi, True), (hi + 1, False)):
            with self.subTest(draw=d):
                code, text, _ = whole(["--draw", str(d)])
                self.assertEqual(code == 0, good, text[-300:])
                self.assertEqual("outside authority.json draw.seed_range" in text, not good)

    def test_options_that_are_not_whole_numbers_end_on_the_gates_lines(self):
        for argv in (["--draw", "1.5"], ["--draw", "abc"], ["--jobs", "x"], ["--no-such-option"]):
            with self.subTest(argv=argv):
                code, text, decks = whole(argv)
                self.assertEqual(code, 1)
                lines = text.splitlines()
                self.assertTrue(lines[-3].startswith("FAIL    --  the command line was refused: "), lines[-3:])
                self.assertEqual(lines[-1], "GATE F2: NOT PASSED")
                self.assertEqual(decks, [])

    # ---- number() (L1, L2) and the lines' shapes at 0 and infinity
    def test_number_at_its_bounds(self):
        for v, good in ((0, False), (0.0, False), (-0.0, False), (1e-300, True), (float("inf"), False), (-float("inf"), False), (1e308, True)):
            with self.subTest(v=v):
                self.assertEqual(check.number(v), good)
        self.assertTrue(check.number(0, positive=False))
        self.assertFalse(check.number(float("inf"), positive=False))

    def test_lines_at_zero_and_infinity_are_named(self):
        for key in check.LINE_NUMBERS:
            for v in (0, 0.0, float("inf")):
                with self.subTest(key=key, v=v):
                    L = copy.deepcopy(read_real("targets")["pass_lines"]["F2"])
                    L[key] = v
                    self.assertTrue([b for b in check.line_faults(L, read_real("authority")) if b.startswith("pass_lines.F2.%s is not a number above 0" % key)])

    # ---- authority.json: every entry held to a kind and a range (D)
    def faults_for(self, path, v):
        a = read_real("authority")
        node = a
        parts = path.split(".")
        for q in parts[:-1]:
            node = node[q]
        node[parts[-1]] = v
        return [b for b in check.auth_faults(a) if b.startswith("authority.json %s is " % path)]

    def test_wf2bs_values_are_named(self):
        for path, v in (("resolve.hold_read_edges_before_next", 0.4), ("resolve.hold_read_edges_before_next", -1),
                        ("resolve.valid_high_of_supply", 0.5), ("control_below_smallest.fallback_of_smallest", 1),
                        ("control_below_smallest.fallback_of_smallest", 2), ("control_below_smallest.taus_after_line", -1),
                        ("offset.chi2_match_within", 1), ("offset.seed_count", 0)):
            with self.subTest(path=path, v=v):
                self.assertEqual(len(self.faults_for(path, v)), 1)

    def test_every_entry_at_and_past_each_end(self):
        self.assertEqual(sorted(check.AUTH_RANGES), sorted(check.AUTH_KEYS))
        self.assertEqual(check.auth_faults(read_real("authority")), [])
        for path, (kind, lo, hi, why) in sorted(check.AUTH_RANGES.items()):
            for end in (lo, hi):
                if end is None:
                    continue
                inside = end[0] == "["
                x = end[1]
                past = x - (abs(x) * 1e-9 + 1e-12) if end is lo else x + (abs(x) * 1e-9 + 1e-12)
                if kind == "int":
                    past = x - 1 if end is lo else x + 1
                tries = [(past, False)] + ([(x, True)] if inside else [(x, False)])
                for v, good in tries:
                    if kind == "nums":
                        v = [v]
                    elif kind == "pair":
                        v = [v, x + 1] if end is lo else [x - 1, v]
                        if not good and end is hi:
                            v = [x - 1, past]
                    with self.subTest(path=path, v=v):
                        self.assertEqual(self.faults_for(path, v) == [], good, self.faults_for(path, v))
        wrong = {"text": (None, True, 1.0, ""), "texts": ("x", [], [1], [""]), "num": ("1", None, True, float("nan"), float("inf")),
                 "int": ("1", None, True, 1.5, float("nan")), "nums": ("1", [], ["x"], [float("nan")]), "pair": ([1], "x", [1.5, 2], [5, 5])}
        for path, (kind, lo, hi, why) in sorted(check.AUTH_RANGES.items()):
            for v in wrong[kind]:
                with self.subTest(path=path, wrong=repr(v)):
                    self.assertEqual(len(self.faults_for(path, v)), 1)

    def test_values_held_to_one_another(self):
        a = read_real("authority")
        a["offset"]["edge_of_search_mv"] = a["offset"]["reach_mv"]
        self.assertTrue([b for b in check.auth_faults(a) if "offset.edge_of_search_mv" in b and "below offset.reach_mv" in b])
        a = read_real("authority")
        a["kickback"]["from_cycle"] = a["kickback"]["cycles"]
        self.assertTrue([b for b in check.auth_faults(a) if "kickback.from_cycle" in b])
        a = read_real("authority")
        a["regeneration"]["ladder_mv"] = [3.2, 3.2, 0.2]
        self.assertTrue([b for b in check.auth_faults(a) if "regeneration.ladder_mv must hold" in b])

    def test_main_names_a_value_out_of_range(self):
        real = check.read_json

        def reading(path):
            data = real(path)
            if path.endswith("authority.json"):
                data["offset"]["seed_count"] = 0
            return data
        code, text, decks = whole(["--draw", "1"], read_json=reading)
        self.assertEqual(code, 1)
        self.assertIn("FAIL    --  authority.json offset.seed_count is 0: it must be a whole number in [1, 10]", text)
        self.assertNotIn("ZeroDivisionError", text)
        self.assertEqual(decks, [])


def control_reads(su, vals):
    """Every control cycle valid in time, for each case; the helpers below spoil one cycle."""
    m = {}
    for k in range(len(su.offsets)):
        m.update(resolve_measures(su, vals, k=k))
    return m


def put(m, k, n, v, dead=None, hold=None, cross="keep"):
    """Set one cycle's reads, given as (the output that must be high, the one that must be low) for its sign;
    cross: a time in ps after the edge for both crossings, None for none, 'nan', or 'keep'."""
    for tag, pair in (("v", dead), ("h", hold)):
        if pair is not None:
            hr, lr = pair
            m["g_%s%d_%d_p" % (tag, k, n)], m["g_%s%d_%d_n" % (tag, k, n)] = (hr, lr) if v > 0 else (lr, hr)
    if cross is None:
        m.pop("g_t%d_%d_h" % (k, n), None)
        m.pop("g_t%d_%d_l" % (k, n), None)
    elif cross == "nan":
        m["g_t%d_%d_h" % (k, n)] = float("nan")
    elif cross != "keep":
        su = FakeSetup()
        m["g_t%d_%d_h" % (k, n)] = m["g_t%d_%d_l" % (k, n)] = (cross + su.fast.edge_at(n)) * 1e-12


class FourthRound(unittest.TestCase):
    """GF2R4 (brief-GF2R4.md): the lead's ruling on 5a (A), the watch (B), the generator's processes (C), the
    command line (D), the settings (E), and WF2c's breaks (F). tests/break_gate.py breaks each place."""

    HI, LO = 0.9 * 1.08, 0.1 * 1.08

    def setUp(self):
        check.LINES[:] = []
        self.su = FakeSetup()
        self.vals = [0.4, -0.0016, -0.4, 0.0016] * 4

    def cc(self, m):
        return check.control_cycles(self.su, m, self.vals, self.su.fast)

    # ---- A: what the gate's clock shows of the control
    def test_cc_every_cycle_in_time_is_check_1_passing(self):
        r = self.cc(control_reads(self.su, self.vals))
        self.assertEqual((r["n"], r["small"], r["invalid"], r["later"], r["never"], r["faults"]), (64, 32, 0, 0, 0, []))

    def test_cc_not_moved_yet_at_each_level_after_a_decision_of_each_sign(self):
        HI, LO = self.HI, self.LO
        for n in (1, 3):                       # cycle 1 follows +400 mV, cycle 3 follows -400 mV
            for name, pair in (("the previous decision, fully", (0.01, 1.07)), ("the previous decision at the thresholds", (LO, HI)),
                               ("the previous decision short of the levels, 0.2/0.9 V", (0.2, 0.9)),
                               ("the previous decision a hair inside the thresholds", (LO + 1e-9, HI - 1e-9)),
                               ("both at mid-supply", (0.54, 0.54)), ("the right way 1 nV short of the levels", (HI - 1e-9, LO + 1e-9)),
                               ("the right way, the high output 1 nV short", (HI - 1e-9, LO)),
                               ("the right way, the low output at 0.5 V", (HI, 0.5))):
                with self.subTest(cycle=n, reads=name):
                    m = control_reads(self.su, self.vals)
                    put(m, 0, n, self.vals[n], dead=pair, hold=pair, cross=None)
                    r = self.cc(m)
                    self.assertEqual(r["faults"], [])
                    self.assertEqual((r["invalid"], r["later"], r["never"]), (1, 0, 1))

    def test_cc_fully_the_wrong_way_after_a_cycle_not_valid_is_a_wrong_decision(self):
        HI, LO = self.HI, self.LO
        for n in (1, 3):
            for where in ("dead", "hold"):
                for name, pair, wrong in (("fully", (0.01, 1.07), True), ("at the thresholds", (LO, HI), True),
                                          ("a hair inside", (LO + 1e-9, HI - 1e-9), False)):
                    with self.subTest(cycle=n, read=where, reads=name):
                        m = control_reads(self.su, self.vals)
                        put(m, 0, n - 1, self.vals[n - 1], dead=(0.54, 0.54))           # the previous cycle not valid
                        put(m, 0, n, self.vals[n], dead=pair if where == "dead" else (0.54, 0.54),
                            hold=pair if where == "hold" else (0.54, 0.54), cross=None)
                        r = self.cc(m)
                        self.assertIn("case 0 cycle %d (%+.4g mV): a full-swing cycle not valid at the deadline" % (n - 1, self.vals[n - 1] * 1000), r["faults"])
                        hit = [f for f in r["faults"] if f.startswith("case 0 cycle %d " % n)]
                        if wrong:
                            self.assertEqual(hit, ["case 0 cycle %d (%+.4g mV): fully the wrong way after a cycle that was itself not valid: a wrong decision"
                                                   % (n, self.vals[n] * 1000)])
                        else:
                            self.assertEqual(hit, [])

    def test_cc_valid_at_the_thresholds_with_a_crossing_missing_is_a_fault(self):
        for n in (1, 3):
            m = control_reads(self.su, self.vals)
            put(m, 0, n, self.vals[n], dead=(self.HI, self.LO), cross=None)
            self.assertEqual(self.cc(m)["faults"], ["case 0 cycle %d (%+.4g mV): a crossing is missing though the decision was valid at the deadline"
                                                    % (n, self.vals[n] * 1000)])

    def test_cc_made_in_time_and_not_held_is_a_fault_and_late_is_counted(self):
        for t, fault in ((300.0, True), (333.29, True), (333.31, False), (400.0, False), (650.0, False)):
            with self.subTest(t=t):
                m = control_reads(self.su, self.vals)
                put(m, 0, 1, self.vals[1], dead=(0.54, 0.54), cross=t)
                r = self.cc(m)
                if fault:
                    self.assertEqual(len(r["faults"]), 1)
                    self.assertIn("made in time and not held", r["faults"][0])
                else:
                    self.assertEqual((r["faults"], r["later"], r["never"]), ([], 1, 0))

    def test_cc_reads_are_judged_whenever_they_are_read(self):
        for name, edit, words in (("the hold read not a number", {"g_h0_1_p": float("nan")}, "an output before the next edge is not a finite number"),
                                  ("the hold read absent", {"g_h0_1_p": None}, "an output before the next edge was not read"),
                                  ("the deadline read absent", {"g_v0_1_n": None}, "an output at the deadline was not read"),
                                  ("the deadline read not a number", {"g_v0_1_n": float("inf")}, "an output at the deadline is not a finite number"),
                                  ("the deadline's other output not a number", {"g_v0_1_p": float("nan")}, "an output at the deadline is not a finite number"),
                                  ("the hold read's other output absent", {"g_h0_1_n": None}, "an output before the next edge was not read")):
            with self.subTest(name):
                m = control_reads(self.su, self.vals)
                put(m, 0, 1, self.vals[1], dead=(0.54, 0.54), cross=None)
                for key, val in edit.items():
                    if val is None:
                        del m[key]
                    else:
                        m[key] = val
                self.assertEqual(self.cc(m)["faults"], ["case 0 cycle 1 (-1.6 mV): " + words])

    def test_cc_other_faults(self):
        for name, args, words in (("a crossing before its own edge", dict(dead=(0.54, 0.54), cross=-1.0), "a crossing time read before its own edge (-1.0 ps)"),
                                  ("a crossing not a number", dict(dead=(0.54, 0.54), cross="nan"), "a crossing time is not a finite number"),
                                  ("no crossing, the decision standing at the hold read", dict(dead=(0.54, 0.54), hold=(1.07, 0.01), cross=None),
                                   "a crossing is missing though the decision stands before the next edge"),
                                  ("valid, then not held", dict(hold=(0.54, 0.54)), "valid at the deadline, not held to the next edge")):
            with self.subTest(name):
                m = control_reads(self.su, self.vals)
                put(m, 0, 1, self.vals[1], **args)
                self.assertEqual(self.cc(m)["faults"], ["case 0 cycle 1 (-1.6 mV): " + words])
        m = control_reads(self.su, self.vals)
        put(m, 0, 2, self.vals[2], dead=(0.9, 0.2))
        self.assertEqual(self.cc(m)["faults"], ["case 0 cycle 2 (-400 mV): a full-swing cycle not valid at the deadline"])
        m = control_reads(self.su, self.vals)                       # WF2d-3: not held is judged on a full-swing cycle too
        put(m, 0, 2, self.vals[2], hold=(0.54, 0.54))
        self.assertEqual(self.cc(m)["faults"], ["case 0 cycle 2 (-400 mV): valid at the deadline, not held to the next edge"])

    def test_cc_every_case_is_read(self):
        for k in range(4):
            m = control_reads(self.su, self.vals)
            put(m, k, 1, self.vals[1], dead=(self.HI, self.LO), cross=None)
            self.assertEqual([f[:12] for f in self.cc(m)["faults"]], ["case %d cycle" % k])

    def test_5a_with_one_cycle_late_in_sixty_four_names_the_counts_only(self):
        code, text, _ = whole(["--draw", "1"], many=fake_figures(control_passes=True, control_fault="one_never"))
        line = [l for l in text.splitlines() if l.startswith("PASS    5a  control, ")]
        self.assertEqual(len(line), 1, text)
        self.assertIn("of 64 cycles of check 1's pattern, 1 are not valid the right way at 333.3 ps", line[0])
        self.assertIn("of those 1, 0 completed both crossings later within the period and 1 had not by the next edge (", line[0])
        self.assertNotIn("every one of", line[0])
        self.assertNotIn("comes late", text)

    def test_5a_every_small_cycle_late_is_said_so(self):
        m = control_reads(self.su, self.vals)
        for k in range(4):
            for n in range(1, 16, 2):
                put(m, k, n, self.vals[n], dead=(0.54, 0.54), cross=400.0 if n % 4 == 1 else None,
                    hold=(1.07, 0.01) if n % 4 == 1 else (0.54, 0.54))       # crossed late and held (GF2R5: late and not held is a fault)
        r = self.cc(m)
        self.assertEqual((r["faults"], r["invalid"], r["small"], r["later"], r["never"]), ([], 32, 32, 16, 16))
        code, text, _ = whole(["--draw", "1"], many=fake_figures(control_fault="all_late"))
        line = [l for l in text.splitlines() if l.startswith("PASS    5a  control, ")]
        self.assertEqual(len(line), 1, text)
        self.assertIn("of those 32, 32 completed both crossings later within the period and 0 had not by the next edge; every one of the 32 small-input cycles is not valid at the line (", line[0])

    def test_prev_ok_takes_the_previous_cycle_valid_its_own_way_only(self):
        HI, LO = self.HI, self.LO
        for n in (1, 3):                       # the previous cycle +400 mV, then -400 mV
            for name, pair, edit, ok in (("valid at the thresholds", (HI, LO), None, True), ("fully valid", (1.07, 0.01), None, True),
                                         ("the high output 1 nV short", (HI - 1e-9, LO), None, False),
                                         ("the low output 1 nV over", (HI, LO + 1e-9), None, False),
                                         ("the other way", (LO, HI), None, False), ("a read absent", (1.07, 0.01), "absent", False),
                                         ("a read not a number", (1.07, 0.01), "nan", False)):
                with self.subTest(cycle=n, previous=name):
                    m = control_reads(self.su, self.vals)
                    put(m, 0, n - 1, self.vals[n - 1], dead=pair)
                    if edit == "absent":
                        del m["g_v0_%d_p" % (n - 1)]
                    elif edit == "nan":
                        m["g_v0_%d_n" % (n - 1)] = float("nan")
                    self.assertEqual(check.prev_ok(None, 0, n, self.vals, m, HI, LO), ok)

    def test_place_control_at_each_bound(self):
        A, fb = 0.025, 0.5
        for reach, e, want in ((0.001, 0.001, (A * fb, "none")), (0.001, 0.002, (A * fb, "none")), (0.001 + 1e-12, 0.001, None),
                               (0.025, 0.0, (A * fb, "above")), (0.03, 0.0, (A * fb, "above")), (0.025 - 1e-9, 0.0, (0.025 - 1e-9, "fit"))):
            with self.subTest(reach=reach, e=e):
                got = check.place_control(reach, e, A, fb)
                if want is None:
                    self.assertEqual(got[1], "fit")
                    self.assertGreater(got[0], 0)
                else:
                    self.assertEqual(got, want)

    def test_agrees_at_the_band_on_both_sides(self):
        for t1, good in ((21.0, True), (9.0, True), (21.0 + 1e-9, False), (9.0 - 1e-9, False), (15.0, True)):
            with self.subTest(t1=t1):
                self.assertEqual(check.agrees(t1, (2e-3, 10.0), (1e-3, 20.0), 0.25, 4.0), good)
                self.assertEqual(check.agrees(t1, (2e-3, 20.0), (1e-3, 10.0), 0.25, 4.0), good)     # a ladder that turns back
        for t1, good in ((9.0, True), (9.0 - 1e-9, False), (1e6, True)):             # nothing below it resolved: the early end only
            with self.subTest(t1=t1, below=None):
                self.assertEqual(check.agrees(t1, (2e-3, 10.0), None, 0.25, 4.0), good)

    def test_the_two_measured_inputs_around_the_control(self):
        pts = [(3e-3, 5.0), (1e-3, 9.0), (2e-3, 7.0), (25e-3, 1.0)]
        for d, above, below in ((1.5e-3, (2e-3, 7.0), (1e-3, 9.0)), (12.5e-3, (25e-3, 1.0), (3e-3, 5.0)), (0.5e-3, (1e-3, 9.0), None),
                                (2e-3, (2e-3, 7.0), (2e-3, 7.0))):
            with self.subTest(d=d):
                self.assertEqual(check.around(d, pts), (above, below))

    def test_5a_takes_a_ladder_that_is_not_straight(self):
        """The passing stub with its latch pairs 1.5 times as wide, measured on aibox (GF2R6, run p2): its ladder steps
        between 0.8 and 0.4 mV, the one line through it predicts 448.8 ps at 1.402 mV, and it resolves at 419.8."""
        lad = [(3.2e-3, 379.3), (1.6e-3, 413.2), (0.8e-3, 459.7), (0.4e-3, 686.9), (0.2e-3, 781.5)]
        tau, a, e, rms = check.fit_side([d for d, _ in lad], [t for _, t in lad], 400, 0.9, 3)
        self.assertAlmostEqual(tau, 115.49, places=0)
        self.assertGreater(abs(419.8 - (a - tau * math.log(1.402e-3 + e))), 0.25 * tau)              # what failed it before
        above, below = check.around(1.402e-3, lad + [(25e-3, 271.7)])
        self.assertEqual((above[0], below[0]), (1.6e-3, 0.8e-3))
        self.assertTrue(check.agrees(419.8, above, below, 0.25, tau))

    def test_under_floor_at_the_floor(self):
        for dc, under in ((1.9e-6, True), (2e-6, False), (2.1e-6, False), (2.1e-7, True)):
            with self.subTest(dc=dc):
                self.assertEqual(check.under_floor(dc, 2e-6), under)

    def test_5a_on_a_tie_takes_the_positive_side(self):
        code, text, _ = whole(["--draw", "1"])
        self.assertEqual(code, 0, text)
        self.assertIn("PASS    5a  control's lateness, no tone, positive side", text)
        self.assertIn("the positive side's fit, as fitted, predicts", text)
        self.assertIn("regeneration time constant (the worse side, positive)", text)

    # ---- check 4 (WF2c's C1 to C3)
    def test_meets_3db_at_its_line(self):
        for r, good in ((0.7071, True), (0.7071 - 1e-9, False), (0.8, True)):
            with self.subTest(ratio=r):
                self.assertEqual(check.meets_3db(r, 0.7071), good)

    def test_check_4_reports_the_aperture_at_the_worst_phase(self):
        bw = {"f2_bandwidth_tone000": 0.009, "f2_bandwidth_tone090": 0.0085, "f2_bandwidth_tone180": 0.0075, "f2_bandwidth_tone270": 0.008}
        code, text, _ = whole(["--draw", "1"], many=fake_figures(bw=bw))
        self.assertEqual(code, 0, text)
        rep = [l for l in text.splitlines() if l.startswith("report  4   at the worst")]
        self.assertEqual(len(rep), 1, text)
        self.assertIn("at the worst (tone held at 180 deg at every edge)", rep[0])

    # ---- B: the watch, on real files
    def probe(self, rel_path):
        return os.path.join(ROOT, *rel_path.split("/"))

    def test_the_watch_hashes_whole_files(self):
        q = os.path.join(GATE, "tests", "_watch_probe.bin")
        data = bytes(range(256)) * 400                         # 102400 bytes, past 64 KiB
        key = "cells/sampler/gate/tests/_watch_probe.bin"
        try:
            with open(q, "wb") as f:
                f.write(data)
            before = check.own_marks()
            self.assertEqual(check.own_changes(before, check.own_marks()), [])
            for name, new in (("the first byte", b"\xff" + data[1:]), ("a byte in the middle, past 64 KiB", data[:76000] + b"\x00" + data[76001:]),
                              ("the last byte", data[:-1] + b"\x00"), ("a line added at the end", data + b"\nx\n")):
                with self.subTest(name):
                    with open(q, "wb") as f:
                        f.write(new)
                    self.assertEqual(check.own_changes(before, check.own_marks()), ["changed " + key])
            with open(q, "wb") as f:
                f.write(data)
            # made and undone between the marks: seen (GF2R5, D: the change time moves at every write)
            self.assertEqual(check.own_changes(before, check.own_marks()), ["changed " + key])
            os.remove(q)
            self.assertEqual(check.own_changes(before, check.own_marks()), ["removed " + key])
            # past the first MiB (WF2d-6): 1 MiB + 1 and 3 MiB, the last byte changed with the times put back
            for size in ((1 << 20) + 1, 3 << 20):
                with self.subTest(size=size):
                    big = bytes(range(256)) * (size // 256) + bytes(range(size % 256))
                    with open(q, "wb") as f:
                        f.write(big)
                    st = os.stat(q)
                    b2 = check.own_marks()
                    with open(q, "r+b") as f:
                        f.seek(size - 1)
                        f.write(b"\xfe" if big[-1:] != b"\xfe" else b"\x01")
                    os.utime(q, ns=(st.st_atime_ns, st.st_mtime_ns))
                    m1, m2 = b2[0][key], check.own_marks()[0][key]
                    self.assertNotEqual(m1.split(" sha256 ")[1], m2.split(" sha256 ")[1], "the hash missed the last byte of %d" % size)
                    os.remove(q)
        finally:
            if os.path.exists(q):
                os.remove(q)

    def test_the_watch_names_compiled_files_directories_links_and_the_inputs(self):
        made = []
        top = self.probe("_watch_top_probe.txt")
        spec = self.probe("spec/targets.json")
        with open(spec, "rb") as f:
            spec_bytes = f.read()
        try:
            with open(top, "w") as f:
                f.write("a\n")
            made.append(top)
            before = check.own_marks()
            pyc_dir = os.path.join(GATE, "__pycache__")
            os.mkdir(pyc_dir)
            made.append(pyc_dir)
            with open(os.path.join(pyc_dir, "bench.cpython-312.pyc"), "wb") as f:
                f.write(b"\x00planted")
            empty = os.path.join(GATE, "_empty_probe")
            os.mkdir(empty)
            made.append(empty)
            with open(top, "w") as f:
                f.write("b\n")
            with open(spec, "ab") as f:
                f.write(b" ")
            bad = check.own_changes(before, check.own_marks())
            for want in ("added cells/sampler/gate/__pycache__", "added cells/sampler/gate/__pycache__/bench.cpython-312.pyc",
                         "added cells/sampler/gate/_empty_probe", "changed _watch_top_probe.txt", "changed spec/targets.json"):
                self.assertIn(want, bad)
            with open(spec, "wb") as f:
                f.write(spec_bytes)
            os.remove(top)
            made.remove(top)
            self.assertIn("removed _watch_top_probe.txt at the tree's top", check.own_changes(before, check.own_marks()))
            if hasattr(os, "symlink") and os.name == "posix":
                b2 = check.own_marks()
                link = os.path.join(GATE, "_link_probe")
                dangling = os.path.join(GATE, "_dangling_probe")
                os.symlink(os.path.join(GATE, "stubs"), link)
                made.append(link)
                os.symlink(os.path.join(GATE, "no_such_file"), dangling)
                made.append(dangling)
                try:
                    now = check.own_marks()
                except OSError as exc:
                    self.fail("the watch met a dangling link with an error instead of naming it: %s" % exc)
                bad = check.own_changes(b2, now)
                self.assertIn("added cells/sampler/gate/_link_probe", bad)
                self.assertIn("added cells/sampler/gate/_dangling_probe", bad)
        finally:
            with open(spec, "wb") as f:
                f.write(spec_bytes)
            for x in reversed(made):
                if os.path.islink(x) or os.path.isfile(x):
                    os.remove(x)
                elif os.path.isdir(x):
                    for d, ds, ns in os.walk(x, topdown=False):
                        for n in ns:
                            os.remove(os.path.join(d, n))
                        os.rmdir(d)

    def test_inside_tree_takes_every_directory_of_the_tree(self):
        self.assertTrue(check.inside_tree(ROOT))
        self.assertTrue(check.inside_tree(GATE))
        self.assertTrue(check.inside_tree(os.path.join(ROOT, "sim")))
        self.assertFalse(check.inside_tree(os.path.dirname(ROOT)))
        self.assertFalse(check.inside_tree(ROOT + "_other"))

    # ---- C: no process of the generator's outlives it
    @unittest.skipUnless(os.path.isdir("/proc"), "Linux only: the gate finds processes in /proc")
    def test_no_process_of_the_generator_outlives_it(self):
        for way, words in (("exit", "the generator left 1 process(es) running, alive 0 s after it exited"),
                           ("setsid", "the generator left 1 process(es) running, alive 0 s after it exited"),
                           ("signal", "the generator left 1 process(es) running, alive 0 s after it exited"),
                           ("timeout", "the generator did not finish in 3 s (its session killed, and 1 other process(es) it left")):
            with self.subTest(way=way):
                d = tempfile.mkdtemp()
                pidf = os.path.join(d, "pid")
                gen = os.path.join(d, "gen.py")
                child = os.path.join(d, "child.py")
                with io.open(child, "w", encoding="utf-8") as f:
                    f.write("import os, sys, time\nopen(sys.argv[1], 'w').write(str(os.getpid()))\ntime.sleep(60)\n")
                with io.open(gen, "w", encoding="utf-8") as f:
                    f.write("import os, signal, subprocess, sys, time\n"
                            "child = subprocess.Popen([sys.executable, %r, %r], start_new_session=%r)\n"
                            "while not (os.path.exists(%r) and open(%r).read()):\n    time.sleep(0.01)\n"
                            "if %r == 'timeout':\n    time.sleep(60)\n"
                            "if %r == 'signal':\n    os.kill(os.getpid(), signal.SIGKILL)\n"
                            "sys.exit(0)\n" % (child, pidf, way == "setsid", pidf, pidf, way, way))
                with self.assertRaises(check.nl.Refused) as c:
                    check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "out"), False, 3, 0)
                self.assertIn(words, str(c.exception))
                with open(pidf) as f:
                    pid = int(f.read())
                t0 = time.time()
                while check.alive(pid) and time.time() - t0 < 2:
                    time.sleep(0.05)
                self.assertFalse(check.alive(pid), "the generator's child %d outlived it (%s)" % (pid, way))

    # ---- D: the command line
    def test_the_command_line_takes_whole_options_and_ascii_digits_once(self):
        for argv, words in ((["-h"], "the command line was refused: unrecognized arguments: -h"),
                            (["--help"], "the command line was refused: unrecognized arguments: --help"),
                            (["--he"], "unrecognized arguments: --he"), (["--tone"], "unrecognized arguments: --tone"),
                            (["--set"], "unrecognized arguments: --set"), (["--dr", "1"], "unrecognized arguments: --dr"),
                            (["--draw", "1_000"], "'1_000' is not a whole number"), (["--draw", "１２"], "is not a whole number"),
                            (["--draw", "+5"], "'+5' is not a whole number"), (["--draw="], "'' is not a whole number"), (["--jobs", "0"], "--jobs takes a whole number of 1 or more"),
                            (["--only", "0", "--only", "0,1,2,3,4,5,6"], "the command line was refused: --only given more than once"),
                            (["--draw=1", "--draw", "2"], "the command line was refused: --draw given more than once")):
            with self.subTest(argv=argv):
                code, text, decks = whole(argv)
                self.assertEqual(code, 1)
                lines = text.splitlines()
                self.assertEqual(lines[-1], "GATE F2: NOT PASSED")
                self.assertTrue(lines[-3].startswith("FAIL    --  "), lines[-3:])
                self.assertIn(words, lines[-3])
                self.assertEqual(decks, [])
        for argv in (["--draw", "12"], ["--draw=7", "--jobs", "1"]):
            with self.subTest(argv=argv):
                code, text, _ = whole(argv)
                self.assertEqual(code, 0, text[-300:])

    # ---- E: settings
    def test_the_valid_levels_cannot_meet(self):
        lo_r, hi_r = check.AUTH_RANGES["resolve.valid_low_of_supply"], check.AUTH_RANGES["resolve.valid_high_of_supply"]
        self.assertLess(lo_r[2][1], hi_r[1][1])

    def test_the_offset_count_is_the_tables(self):
        for sc, ips, good in ((2, 20, True), (1, 40, True), (4, 10, True), (3, 20, False), (2, 21, False), (1, 39, False)):
            with self.subTest(seeds=sc, instances=ips):
                a = read_real("authority")
                a["offset"]["seed_count"], a["offset"]["instances_per_seed"] = sc, ips
                bad = [b for b in check.auth_faults(a) if "offset.seed_count x offset.instances_per_seed" in b]
                self.assertEqual(bad == [], good, bad)

    def test_locked_phases_are_four_or_more_all_different(self):
        for ph, good in (([0, 90, 180, 270], True), ([0, 45, 90, 180, 270], True), ([0], False), ([0, 0, 0, 0], False),
                         ([0, 90, 180], False), ([0, 90, 180, 180], False)):
            with self.subTest(phases=ph):
                a = read_real("authority")
                a["tone"]["locked_phases_deg"] = ph
                bad = [b for b in check.auth_faults(a) if "tone.locked_phases_deg must hold at least four phases" in b]
                self.assertEqual(bad == [], good, bad)

    def test_ladder_of_too_few_inputs_is_named(self):
        for lad, good in (([3.2, 1.6, 0.2], True), ([3.2, 0.2], False), ([3.2, 1.6, 1.6], False)):
            with self.subTest(ladder=lad):
                a = read_real("authority")
                a["regeneration"]["ladder_mv"] = lad
                bad = [b for b in check.auth_faults(a) if "regeneration.ladder_mv must hold" in b]
                self.assertEqual(bad == [], good, bad)

    def test_named_ends_as_written(self):
        """The ends of a few ranges as numbers written here, so that a range widened in AUTH_RANGES is caught."""
        for path, v, good in (("resolve.hold_read_edges_before_next", 4.0, True), ("resolve.hold_read_edges_before_next", 4.0 + 1e-9, False),
                              ("resolve.hold_read_edges_before_next", 5.0, False), ("resolve.hold_read_edges_before_next", 0.5, True),
                              ("resolve.hold_read_edges_before_next", 0.5 - 1e-9, False),
                              ("tone.offsets_deg.6g0", [359.9], True), ("tone.offsets_deg.6g0", [360], False), ("tone.offsets_deg.6g0", [0], True),
                              ("tone.offsets_deg.6g0", [-1e-9], False)):
            with self.subTest(path=path, v=v):
                a = read_real("authority")
                node = a
                parts = path.split(".")
                if parts[0] == "tone" and parts[1] == "offsets_deg":
                    node = a["tone"]["offsets_deg"]
                    node[parts[2]] = v
                else:
                    a[parts[0]][parts[1]] = v
                bad = [b for b in check.auth_faults(a) if b.startswith("authority.json %s is " % path)]
                self.assertEqual(bad == [], good, bad)

    def test_sigma_bound_has_n_minus_one_degrees(self):
        ao = read_real("authority")["offset"]
        base = [((-1) ** i) * (0.5 + i * 0.37) for i in range(40)]
        r = check.offset_figure(base, 45.0, ao["chi2_0p05_39"], 0, ao)
        self.assertAlmostEqual(r["chi"], check.chi2_lower(39, ao["chi2_z"]), places=12)
        self.assertAlmostEqual(r["up"], r["s"] * math.sqrt(39.0 / r["chi"]), places=12)
        self.assertAlmostEqual(r["chi"] / 39.0, 25.695 / 39.0, places=2)


STANDIN = r'''
import ctypes, os, signal, socket, sys, time
MODE = "@MODE@"
PIDF = "@PIDF@"
out = sys.argv[sys.argv.index("--out") + 1]


def note(pid):
    with open(PIDF, "a") as f:
        f.write("%d\n" % pid)


def state(pid):
    try:
        with open("/proc/%d/stat" % pid, "rb") as f:
            st = f.read()
        return st[st.rfind(b")") + 2:st.rfind(b")") + 3].decode()
    except OSError:
        return "gone"


def noted():
    try:
        with open(PIDF) as f:
            return [int(x) for x in f.read().split()]
    except OSError:
        return []


def wait_for(cond, t=10.0):
    t0 = time.time()
    while not cond() and time.time() - t0 < t:
        time.sleep(0.01)


def files():
    with open(os.path.join(out, "sampler.json"), "w") as f:
        f.write("{}")
    with open(os.path.join(out, "sampler.spice"), "w") as f:
        f.write("x")


kind, _, arg = MODE.partition(":")
if kind == "stop":                       # a process that stops itself (state T): woken later, it would run again
    pid = os.fork()
    if pid == 0:
        os.setsid()
        note(os.getpid())
        os.kill(os.getpid(), signal.SIGSTOP)
        time.sleep(60)
        os._exit(0)
    wait_for(lambda: state(pid) == "T")
    with open(PIDF + ".state", "w") as f:
        f.write(state(pid))
elif kind == "traced":                   # a process stopped under a tracer (state t)
    pid = os.fork()
    if pid == 0:
        os.setsid()
        note(os.getpid())
        b = os.fork()
        if b == 0:
            libc = ctypes.CDLL(None, use_errno=True)
            libc.ptrace(0, 0, None, None)                       # PTRACE_TRACEME: the parent above traces it
            note(os.getpid())
            os.kill(os.getpid(), signal.SIGSTOP)
            time.sleep(60)
            os._exit(0)
        time.sleep(60)
        os._exit(0)
    wait_for(lambda: len(noted()) == 2 and state(noted()[1]) == "t")
    with open(PIDF + ".state", "w") as f:
        f.write(state(noted()[1]) if len(noted()) == 2 else "none")
elif kind == "zombie":                   # a zombie under a live parent
    pid = os.fork()
    if pid == 0:
        os.setsid()
        note(os.getpid())
        b = os.fork()
        if b == 0:
            os._exit(0)
        note(b)
        time.sleep(60)
        os._exit(0)
    wait_for(lambda: len(noted()) == 2 and state(noted()[1]) == "Z")
    with open(PIDF + ".state", "w") as f:
        f.write(state(noted()[1]) if len(noted()) == 2 else "none")
elif kind == "chain":                    # a chain of new sessions, each level forking the next and ending at once
    n = int(arg)
    pid = os.fork()
    if pid == 0:
        os.setsid()
        note(os.getpid())
        for _ in range(n - 1):
            c = os.fork()
            if c:
                os._exit(0)
            os.setsid()
            note(os.getpid())
        time.sleep(60)
        os._exit(0)
    wait_for(lambda: noted())            # the generator ends once the chain has begun: before, the gate could kill it unnoted
elif kind == "sleep":                    # it and a child in another session sleep on
    pid = os.fork()
    if pid == 0:
        os.setsid()
        note(os.getpid())
        time.sleep(60)
        os._exit(0)
    note(os.getpid())
    time.sleep(60)
elif kind == "late":                     # the passing files, and a child in another session that ends by itself, arg seconds after the generator
    up = os.getpid()
    pid = os.fork()
    if pid == 0:
        os.setsid()
        note(os.getpid())
        wait_for(lambda: os.getppid() != up)
        time.sleep(float(arg))
        os._exit(0)
    wait_for(lambda: noted())
    files()
elif kind == "mask":                     # the signals blocked in it
    files()
    with open("/proc/self/status") as f, open(PIDF + ".blk", "w") as g:
        g.write([l.split()[1] for l in f if l.startswith("SigBlk:")][0])
elif kind == "die":                      # the passing files, then a signal of its own ends it
    files()
    os.kill(os.getpid(), getattr(signal, arg))
    time.sleep(60)
elif kind == "orphan":                   # a grandchild whose parent ends at once: whose child it becomes is noted
    pid = os.fork()
    if pid == 0:
        os.setsid()
        up = os.getpid()
        b = os.fork()
        if b == 0:
            wait_for(lambda: os.getppid() != up, 5.0)
            note(os.getpid())
            with open(PIDF + ".ppid", "w") as f:
                f.write(str(os.getppid()))
            time.sleep(60)
            os._exit(0)
        os._exit(0)
    wait_for(lambda: os.path.exists(PIDF + ".ppid"))
elif kind == "tree":                     # 3 by 3 by 3, each in its own session
    def grow(depth):
        for _ in range(3):
            c = os.fork()
            if c == 0:
                os.setsid()
                note(os.getpid())
                if depth < 3:
                    grow(depth + 1)
                time.sleep(60)
                os._exit(0)
    grow(1)
    wait_for(lambda: len(noted()) == 39)
elif kind == "session":                  # its own session, then the two files
    with open(PIDF + ".sid", "w") as f:
        f.write(str(os.getsid(0) == os.getpid()))
    files()
elif kind == "beside":                   # the passing files; then it waits until a process that is not its own has appeared
    files()
    with open(PIDF + ".go", "w") as f:
        f.write("go")
    wait_for(lambda: len(noted()) == 1)
elif kind == "exit":
    files()
    sys.exit(int(arg))
elif kind in ("spice", "json"):          # one of the two files not a regular file it can be read as
    q = os.path.join(out, "sampler." + kind)
    files()
    os.remove(q)
    if arg == "fifo":
        os.mkfifo(q)
    elif arg == "socket":
        s = socket.socket(socket.AF_UNIX)
        s.bind(q)
        s.close()
    elif arg == "directory":
        os.mkdir(q)
    elif arg == "unreadable":
        with open(q, "w") as f:
            f.write("x")
        os.chmod(q, 0)
elif kind == "signal":                   # the passing files, then a signal to the gate (its parent), if the gate catches it
    files()
    num = getattr(signal, arg)
    with open("/proc/%d/status" % os.getppid()) as f:
        cgt = [int(l.split()[1], 16) for l in f if l.startswith("SigCgt:")][0]
    if cgt >> (num - 1) & 1:
        os.kill(os.getppid(), num)
    else:
        with open(PIDF + ".uncaught", "w") as f:
            f.write(arg)                  # not sent: the default would end the test process itself
    time.sleep(2)
sys.exit(0)
'''


def standin(d, mode):
    gen = os.path.join(d, "generate.py")
    pidf = os.path.join(d, "pids")
    with io.open(gen, "w", encoding="utf-8") as f:
        f.write(STANDIN.replace("@MODE@", mode).replace("@PIDF@", pidf))
    return gen, pidf


def proc_alive(pid):
    """The test's own look, not the gate's alive(): the process exists and is no zombie or dead one."""
    try:
        with open("/proc/%d/stat" % pid, "rb") as f:
            st = f.read()
    except OSError:
        return False
    return st[st.rfind(b")") + 2:st.rfind(b")") + 3] not in (b"Z", b"X", b"x")


def noted_pids(pidf):
    try:
        with open(pidf) as f:
            return [int(x) for x in f.read().split()]
    except OSError:
        return []


def mini_tree():
    """A small tree of the gate's shape in a temporary directory, for the watch (check.ROOT and check.HERE patched)."""
    root = tempfile.mkdtemp()
    for rel_path, text in (("cells/sampler/gate/check.py", "a"), ("cells/sampler/gate/tests/t.py", "b"), ("spec/targets.json", "{}"),
                           ("sim/spice.py", "c"), ("tools/t.py", "d"), ("README.md", "e"), ("env/run", "f")):
        q = os.path.join(root, *rel_path.split("/"))
        os.makedirs(os.path.dirname(q), exist_ok=True)
        with open(q, "w") as f:
            f.write(text)
    return root


def mini_patch(root):
    return Patched(ROOT=root, HERE=os.path.join(root, "cells", "sampler", "gate"))


RANGES_AS_WRITTEN = {
    'bandwidth.amplitude_mv': ('num', ('(', 0), ('[', 25)),
    'bandwidth.edge_of_search_mv': ('num', ('(', 0), ('[', 100)),
    'bandwidth.minus_3db': ('num', ('[', 0.7071), ('(', 0.7072)),
    'bandwidth.phases': ('int', ('[', 3), ('[', 16)),
    'bandwidth.ratio': ('num', ('(', 0), ('(', 1)),
    'bandwidth.reach_mv': ('num', ('(', 0), ('[', 100)),
    'bandwidth.steps': ('int', ('[', 1), ('[', 30)),
    'bandwidth.whole_periods_within': ('num', ('(', 0), ('[', 0.001)),
    'clock.bit_periods_per_clock_period': ('int', ('[', 1), ('[', 16)),
    'clock.match_within_ps': ('num', ('(', 0), ('[', 10)),
    'clock.stretched.high_in_half_periods': ('int', ('[', 2), ('[', 16)),
    'clock.verdict_rate': ('text', None, None),
    'control_below_smallest.agree_within': ('num', ('(', 0), ('[', 0.5)),
    'control_below_smallest.fallback_of_smallest': ('num', ('(', 0), ('(', 1)),
    'control_below_smallest.floor_v': ('num', ('(', 0), ('[', 0.001)),
    'control_below_smallest.taus_after_line': ('num', ('(', 0), ('[', 10)),
    'draw.seed_range': ('pair', ('[', 0), ('[', 2147483647)),
    'interface.generator_timeout_s': ('num', ('(', 0), ('[', 3600)),
    'interface.left_to_end_s': ('num', ('(', 0), ('[', 10)),
    'kickback.cycles': ('int', ('[', 2), ('[', 64)),
    'kickback.from_cycle': ('int', ('[', 0), ('[', 63)),
    'kickback.source_ohm': ('nums', ('(', 0), ('[', 100000)),
    'netlist_rules.transistor_models': ('texts', None, None),
    'noise.about': ('text', None, None),
    'offset.chi2_0p05_39': ('num', ('(', 0), ('(', 39)),
    'offset.chi2_match_within': ('num', ('(', 0), ('[', 0.1)),
    'offset.chi2_p': ('num', ('(', 0), ('(', 0.5)),
    'offset.chi2_z': ('num', ('(', -10), ('(', 0)),
    'offset.edge_of_search_mv': ('num', ('(', 0), ('[', 500)),
    'offset.instances_per_seed': ('int', ('[', 2), ('[', 100)),
    'offset.ratio': ('num', ('(', 0), ('(', 1)),
    'offset.reach_mv': ('num', ('(', 0), ('[', 500)),
    'offset.same_within_mv': ('num', ('(', 0), ('[', 0.01)),
    'offset.seed_count': ('int', ('[', 1), ('[', 10)),
    'offset.steps': ('int', ('[', 1), ('[', 30)),
    'regeneration.balance_ratio': ('num', ('[', 0.5), ('(', 1)),
    'regeneration.balance_reach_mv': ('num', ('(', 0), ('[', 100)),
    'regeneration.balance_steps': ('int', ('[', 1), ('[', 30)),
    'regeneration.fit_grid_reach': ('num', ('[', 0), ('(', 1)),
    'regeneration.fit_grid_steps': ('int', ('[', 1), ('[', 100000)),
    'regeneration.fit_min_points': ('int', ('[', 3), ('[', 100)),
    'regeneration.ladder_mv': ('nums', ('(', 0), ('[', 25)),
    'resolve.full_swing_v': ('num', ('[', 0.1), ('[', 1.5)),
    'resolve.hold_read_edges_before_next': ('num', ('[', 0.5), ('[', 4.0)),
    'resolve.input_step_ps': ('num', ('(', 0), ('[', 100)),
    'resolve.load.count': ('int', ('[', 1), ('[', 16)),
    'resolve.load.n_l_um': ('num', ('(', 0), ('[', 10)),
    'resolve.load.n_w_um': ('num', ('(', 0), ('[', 100)),
    'resolve.load.p_l_um': ('num', ('(', 0), ('[', 10)),
    'resolve.load.p_w_um': ('num', ('(', 0), ('[', 100)),
    'resolve.repeats': ('int', ('[', 1), ('[', 16)),
    'resolve.valid_high_of_supply': ('num', ('[', 0.6), ('(', 1.0)),
    'resolve.valid_low_of_supply': ('num', ('(', 0.0), ('[', 0.4)),
    'settling.rate': ('text', None, None),
    'simulator.timeout_s': ('num', ('(', 0), ('[', 86400)),
    'tone.eye_rate': ('text', None, None),
    'tone.locked_phases_deg': ('nums', ('[', 0), ('(', 360)),
    'tone.offsets_deg.5g0': ('nums', ('[', 0), ('(', 360)),
    'tone.offsets_deg.6g0': ('nums', ('[', 0), ('(', 360)),
    'tone.phase_gap_max_deg': ('num', ('(', 0), ('[', 90)),
}


class FifthRound(unittest.TestCase):
    """GF2R5 (brief-GF2R5.md): the ladder and 5a about the sampler's own balance point (A), the generator's processes
    (B), how the gate ends and what it opens (C), the watch (D), WF2d's breaks (E), settings (F).
    tests/break_gate.py breaks each place."""

    HI, LO = 0.9 * 1.08, 0.1 * 1.08

    def setUp(self):
        check.LINES[:] = []
        self.su = FakeSetup()
        self.vals = [0.4, -0.0016, -0.4, 0.0016] * 4

    def cc(self, m):
        return check.control_cycles(self.su, m, self.vals, self.su.fast)

    # ---- A: the balance point
    def test_crossings_are_asked_by_the_decision_not_the_sign_against_zero(self):
        lines = check.resolve_measures(self.su, 0, [-0.4, -0.0015], self.su.fast, signs=[-1, 1])[0]
        cross = [l for l in lines if " when " in l]
        self.assertEqual(len(cross), 2, lines)
        self.assertIn(".meas tran g_t0_1_h when v(op0)=", cross[0])
        self.assertIn(" rise=1 ", cross[0])
        self.assertIn(".meas tran g_t0_1_l when v(on0)=", cross[1])
        self.assertEqual([l for l in check.resolve_measures(self.su, 0, [-0.4, -0.0015], self.su.fast)[0] if " when " in l], [])
        self.assertEqual(check.control_signs(self.su), [1, -1, -1, 1] * 4)

    def test_the_ladder_and_5a_about_each_balance_point(self):
        """Balance points (after a positive decision, after a negative one) at 0, about 1, 3.1, 10 and 40 mV on each
        side: every rung and every control cycle is asked by its decision, and 5a passes on canned honest figures."""
        for xp, xn in ((1e-5, -1e-5), (-0.0010, -0.0012), (0.0010, 0.0012), (-0.0031, -0.0038), (0.0031, 0.0038),
                       (-0.0100, -0.0105), (0.0100, 0.0105), (-0.0400, -0.0405), (0.0400, 0.0405), (0.0449, 0.0449), (-0.0449, -0.0449)):
            with self.subTest(balance=(xp, xn)):
                code, text, decks = whole(["--draw", "1"], many=fake_figures(balance=(xp, xn)))
                self.assertEqual(code, 0, text[-600:])
                by = {d["name"]: d["body"] for d in decks}
                for k in range(10):
                    self.assertIn(".meas tran g_t%d_1_h when " % k, by["f2_ladder"])
                for k in range(4):
                    for n in range(16):
                        self.assertEqual(".meas tran g_t%d_%d_h when " % (k, n) in by["f2_control"], n % 2 == 1, (k, n))
                for k in (4, 5):
                    self.assertIn(".meas tran g_t%d_1_h when " % k, by["f2_control"])
                line = [l for l in text.splitlines() if l.startswith("PASS    5a  control, ")]
                self.assertEqual(len(line), 1, text[-600:])
                self.assertIn("of 64 cycles of check 1's pattern, 4 are not valid the right way at 333.3 ps", line[0])

    def test_a_balance_point_at_or_beyond_the_offset_line_is_a_fail_by_name(self):
        for xp, xn in ((0.045, 0.0449), (0.05, 0.049), (-0.0449, -0.045), (-0.06, -0.06)):
            with self.subTest(balance=(xp, xn)):
                code, text, decks = whole(["--draw", "1"], many=fake_figures(balance=(xp, xn)))
                self.assertEqual(code, 1)
                self.assertIn("FAIL    5a  the balance point (%+.4f / %+.4f mV) lies at or beyond the offset line, 45 mV" % (xp * 1000, xn * 1000), text)
                self.assertNotIn("there is no regeneration fit", text)
                self.assertEqual([d["name"] for d in decks if d["name"] in ("f2_ladder", "f2_control")], [])
                self.assertEqual(text.splitlines()[-1], "GATE F2: NOT PASSED")

    def test_the_balance_search_must_reach_past_the_offset_line(self):
        real = check.read_json
        for reach, steps, good in ((64.0, 24, True), (8.0, 20, False), (45.0, 30, False), (46.0, 30, True)):
            with self.subTest(reach=reach, steps=steps):
                def reading(path):
                    data = real(path)
                    if path.endswith("authority.json"):
                        data["regeneration"]["balance_reach_mv"], data["regeneration"]["balance_steps"] = reach, steps
                    return data
                code, text, decks = whole(["--draw", "1"], read_json=reading)
                self.assertEqual("balance search reaches" in text, not good, text[-400:])
                self.assertEqual(code == 0, good)
                if not good:
                    self.assertEqual(decks, [])

    def test_cc_crossed_late_and_not_held_is_a_fault(self):
        hold_rel = check.hold_at(self.su, self.su.fast, 1) - self.su.fast.edge_at(1)
        self.assertAlmostEqual(hold_rel, 600.0, places=1)
        for t, hold, fault in ((400.0, (0.54, 0.54), True), (hold_rel - 0.1, (0.54, 0.54), True), (hold_rel + 0.1, (0.54, 0.54), False),
                               (400.0, (1.07, 0.01), False), (650.0, (0.54, 0.54), False), (400.0, (0.01, 1.07), True)):
            with self.subTest(t=t, hold=hold):
                m = control_reads(self.su, self.vals)
                put(m, 0, 1, self.vals[1], dead=(0.54, 0.54), hold=hold, cross=t)
                r = self.cc(m)
                if fault:
                    self.assertEqual(len(r["faults"]), 1, r)
                    self.assertIn("crossed late and not held", r["faults"][0])
                else:
                    self.assertEqual((r["faults"], r["later"]), ([], 1))

    def test_cc_made_in_time_at_the_line_exactly(self):
        """WF2d-1: both crossings at the line exactly are in time."""
        m = control_reads(self.su, self.vals)
        put(m, 0, 1, self.vals[1], dead=(0.54, 0.54), cross=333.3)
        self.su.td = m["g_t0_1_h"] * 1e12 - self.su.fast.edge_at(1)          # the line as the code computes the crossing
        r = self.cc(m)
        self.assertEqual(len(r["faults"]), 1, r)
        self.assertIn("made in time and not held", r["faults"][0])
        self.su.td -= 1e-9
        self.assertEqual(self.cc(m)["faults"], [])

    def test_cc_one_crossing_in_time_and_one_late_is_late(self):
        """WF2d-4: in time means both crossings (the later of the two) by the line."""
        for th, tl in ((300.0, 400.0), (400.0, 300.0)):
            with self.subTest(th=th, tl=tl):
                m = control_reads(self.su, self.vals)
                put(m, 0, 1, self.vals[1], dead=(0.54, 0.54))
                e = self.su.fast.edge_at(1)
                m["g_t0_1_h"], m["g_t0_1_l"] = (th + e) * 1e-12, (tl + e) * 1e-12
                r = self.cc(m)
                self.assertEqual((r["faults"], r["later"]), ([], 1))

    def test_5a_every_one_only_when_every_small_cycle_is_not_valid(self):
        """WF2d-2: 31 of 32 not valid prints no 'every one'; 32 of 32 does, and says what it means."""
        for fault, every in (("all_late", True), ("all_but_one_late", False)):
            with self.subTest(fault=fault):
                code, text, _ = whole(["--draw", "1"], many=fake_figures(control_fault=fault))
                line = [l for l in text.splitlines() if l.startswith("PASS    5a  control, ")]
                self.assertEqual(len(line), 1, text[-500:])
                self.assertEqual("every one of the 32 small-input cycles is not valid at the line" in line[0], every, line[0])
                self.assertNotIn("is late", line[0])

    def test_the_stretched_line_lies_after_the_line(self):
        for t1, good in ((333.3, False), (333.3 + 1e-9, True), (300.0, False), (400.0, True)):
            with self.subTest(t1=t1):
                self.assertEqual(check.after_line(t1, 333.3), good)

    def test_a_fallback_control_that_resolves_in_time_fails(self):
        """Row 15: a fit that places no input (the fallback) and predicts a time before the line; the control agrees
        with it, and fails because it resolves in time."""
        code, text, _ = whole(["--draw", "1"], many=fake_figures(fitp=(-100.0, 54.0, 4.5e-7 * 390)))
        line = [l for l in text.splitlines() if "5a  control's lateness" in l]
        self.assertEqual(len(line), 1, text[-800:])
        self.assertTrue(line[0].startswith("FAIL    5a  "), line[0])
        self.assertIn("it must resolve after the line, 333.3 ps: it does not", line[0])
        self.assertEqual(code, 1)

    def test_an_exception_that_is_no_error_ends_on_the_gates_lines(self):
        def gen(*a):
            raise KeyboardInterrupt("from the test")
        try:
            code, o, e = run_entry(["--draw", "1"], run_generator=gen)
        except BaseException as exc:                                  # noqa: B036
            self.fail("the gate let %r escape" % exc)
        lines = (o + e).splitlines()
        self.assertEqual(code, 1)
        self.assertEqual(lines[-1], "GATE F2: NOT PASSED")
        self.assertIn("FAIL    --  the gate was stopped: KeyboardInterrupt from the test", lines[-3])

    def test_a_process_still_alive_past_the_time_is_a_refusal_of_the_generator(self):
        P = stand_in_popen(("sampler.spice", "sampler.json"))
        saved = (check.subprocess.Popen, check.os.kill, getattr(check.os, "killpg", None))
        check.subprocess.Popen, check.os.kill = P, lambda pid, sig: None
        check.os.killpg = lambda pgid, sig: None
        calls = [0]
        left = 2 ** 30 + 4242                              # past any real PID, as P.pid: never the test's own, which look leaves out

        def table():
            calls[0] += 1
            return {1: 1} if calls[0] == 1 else {1: 1, left: 7}
        try:
            d = tempfile.mkdtemp()
            with Patched(pids=table, alive=lambda pid: True, from_the_gate=lambda pid: True, REAP_WITHIN_S=0.3):
                with self.assertRaises(check.nl.Refused) as c:
                    check.run_generator(os.path.join(d, "generate.py"), PROFILE, os.path.join(d, "o"), False, 5, 0)
        finally:
            check.subprocess.Popen, check.os.kill = saved[0], saved[1]
            if saved[2] is None:
                del check.os.killpg
            else:
                check.os.killpg = saved[2]
        self.assertIn("still alive (%d): nothing after this is judged" % left, str(c.exception))

    def test_the_hold_read_must_come_after_the_deadline(self):
        real = check.read_json
        for frac, edges, good in ((0.1, 4.0, True), (0.2, 1.0, True), (0.2, 4.0, False), (0.15, 4.0, False)):
            with self.subTest(edge=frac, edges=edges):
                def reading(path):
                    data = real(path)
                    if path.endswith("targets.json"):
                        data["stand_ins"]["ideal_phase_source"]["edge_time_of_period"] = frac
                    if path.endswith("authority.json"):
                        data["resolve"]["hold_read_edges_before_next"] = edges
                    return data
                ran = []

                def check_0(*a, **k):
                    ran.append(1)
                    return fake_check_0(*a, **k)
                code, o, e = run_entry(["--draw", "1"], read_json=reading, check_0=check_0, run_many=fake_figures())
                text = o + e
                self.assertEqual("the hold read comes" in text, not good, text[-300:])
                self.assertEqual(len(ran), 1 if good else 0)          # before the generator is run, not after
                if not good:
                    self.assertEqual(text.splitlines()[-1], "GATE F2: NOT PASSED")

    # ---- B: the generator's processes (inside the image: Linux only)
    def reaped(self, mode, words, timeout=5):
        d = tempfile.mkdtemp()
        gen, pidf = standin(d, mode)
        with self.assertRaises(check.nl.Refused) as c:
            check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "out"), False, timeout, 0)
        living = [p for p in noted_pids(pidf) if proc_alive(p)]        # the test looks for itself, at once
        self.assertEqual(living, [], "%s: alive after the gate went on: %s" % (mode, living))
        self.assertIn(words, str(c.exception))
        return d, pidf, str(c.exception)

    @unittest.skipUnless(os.path.isdir("/proc"), "Linux only")
    def test_no_process_of_the_generator_is_alive_when_the_gate_goes_on(self):
        left = "the generator left "
        for mode, words, count in (("stop", left, 1), ("zombie", left, 1), ("chain:1", left, None), ("chain:49", left, None),
                                   ("chain:50", left, None), ("chain:51", left, None), ("chain:300", left, None), ("tree", left, 39)):
            with self.subTest(mode=mode):
                d, pidf, msg = self.reaped(mode, words)
                if mode in ("stop", "zombie"):
                    with open(pidf + ".state") as f:
                        self.assertEqual(f.read(), "T" if mode == "stop" else "Z")
                if mode.startswith("chain"):
                    self.assertEqual(len(noted_pids(pidf)) >= 1, True)
                if count is not None:
                    self.assertIn("%d process(es)" % count, msg)

    @unittest.skipUnless(os.path.isdir("/proc"), "Linux only")
    def test_an_orphan_of_the_generator_becomes_the_gates_child(self):
        """The gate is the subreaper of the generator's orphans: a grandchild whose parent ended is the gate's child,
        never init's, so its zombie is the gate's to collect."""
        d, pidf, msg = self.reaped("orphan", "the generator left 1 process(es)")
        with open(pidf + ".ppid") as f:
            self.assertEqual(int(f.read()), os.getpid())

    def test_a_process_that_ended_between_two_looks_keeps_the_gate_looking(self):
        """A new process listed and gone (or a zombie) may have forked a child the listing came too early to show:
        the gate looks again. The second look here holds the child; it is found."""
        class Ended(object):
            pid = 2 ** 30 + 7

            def poll(self):
                return 0

            def kill(self):
                pass
        gone, child = 2 ** 30 + 50, 2 ** 30 + 51          # past any real PID, as Ended.pid: never the test's own, which look leaves out
        seq = [{gone: None}, {child: 9}, {}]

        def table():
            return seq.pop(0) if seq else {}
        saved = (check.os.kill, getattr(check.os, "killpg", None))
        check.os.kill = lambda pid, sig: None
        check.os.killpg = lambda pgid, sig: None
        try:
            with Patched(pids=table, alive=lambda pid: pid == child, from_the_gate=lambda pid: True, reap=lambda pid: None):
                found = check.end_processes(Ended(), {})
        finally:
            check.os.kill = saved[0]
            if saved[1] is None:
                del check.os.killpg
            else:
                check.os.killpg = saved[1]
        self.assertEqual(found, [child])
        self.assertEqual(seq, [])

    @unittest.skipUnless(os.path.isdir("/proc"), "Linux only")
    def test_a_traced_process_is_found(self):
        d = tempfile.mkdtemp()
        gen, pidf = standin(d, "traced")
        with self.assertRaises(check.nl.Refused) as c:
            check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "out"), False, 5, 0)
        self.assertEqual([p for p in noted_pids(pidf) if proc_alive(p)], [])
        with open(pidf + ".state") as f:
            st = f.read()
        if st != "t":
            self.skipTest("the image gives no traced stop (state %r): ptrace is not allowed here" % st)
        self.assertIn("the generator left 2 process(es)", str(c.exception))

    @unittest.skipUnless(os.path.isdir("/proc"), "Linux only")
    def test_a_pid_taken_again_is_looked_at_and_one_kept_is_not(self):
        """Row 27: a process in the before set whose PID a new process took again (another start time) is new; a
        process there before, with its own start time, is not touched."""
        class Ended(object):
            pid = 2 ** 30 + 7

            def poll(self):
                return 0

            def kill(self):
                pass
        new = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        old = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        try:
            t0 = time.time()
            while (new.pid not in check.pids() or old.pid not in check.pids()) and time.time() - t0 < 5:
                time.sleep(0.01)
            table = check.pids()
            before = dict(table)
            before[new.pid] = table[new.pid] - 1                       # as if the PID had been another process's
            found = check.end_processes(Ended(), before)
            self.assertIn(new.pid, found)                              # before the wait: a process not found is not killed
            new.wait(timeout=5)
            self.assertNotIn(old.pid, found)
            self.assertTrue(proc_alive(old.pid))
        finally:
            for p in (new, old):
                if p.poll() is None:
                    p.kill()
                    p.wait()

    def test_looking_stops_at_its_time_by_name(self):
        class Living(object):
            pid = 2 ** 30 + 7

            def poll(self):
                return 0

            def kill(self):
                pass
        left = 2 ** 30 + 4242                              # past any real PID, as Living.pid: never the test's own, which look leaves out
        saved = (check.os.kill, getattr(check.os, "killpg", None))
        check.os.kill = lambda pid, sig: None
        check.os.killpg = lambda pgid, sig: None
        try:
            with Patched(pids=lambda: {1: 1, left: 7}, alive=lambda pid: True, from_the_gate=lambda pid: True):
                t0 = time.time()
                with self.assertRaises(check.Left) as c:
                    check.end_processes(Living(), {1: 1}, within_s=0.3)
                self.assertLess(time.time() - t0, 5)
        finally:
            check.os.kill = saved[0]
            if saved[1] is None:
                del check.os.killpg
            else:
                check.os.killpg = saved[1]
        self.assertIn("after 0.3 s of looking, 1 process(es) of the generator's run still alive (%d): nothing after this is judged" % left, str(c.exception))

    @unittest.skipUnless(os.path.isdir("/proc"), "Linux only")
    def test_the_generator_runs_in_its_own_session_and_its_exit_code_is_held(self):
        d = tempfile.mkdtemp()
        gen, pidf = standin(d, "session")
        check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "out"), False, 5, 0)
        with open(pidf + ".sid") as f:
            self.assertEqual(f.read(), "True")                          # WF2d-11: its own session (R 108)
        for code, ok in ((3, False), (1, False), (0, True)):
            with self.subTest(exit=code):
                d = tempfile.mkdtemp()
                gen, pidf = standin(d, "exit:%d" % code)
                if ok:
                    check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "out"), False, 5, 0)
                else:
                    with self.assertRaises(check.nl.Refused) as c:
                        check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "out"), False, 5, 0)
                    self.assertIn("the generator exited with %d (its output is in " % code, str(c.exception))

    # ---- C: how the gate ends, and what it opens
    @unittest.skipUnless(hasattr(check.signal, "pthread_sigmask"), "Linux only")
    def test_the_gate_starts_with_none_of_its_signals_blocked(self):
        """Started with SIGUSR2 and SIGTERM blocked, the gate unblocks every signal it catches before main runs."""
        sg = check.signal
        nums = [sg.SIGUSR2, sg.SIGTERM]
        seen = []

        def look(argv):
            seen.append(sorted(int(n) for n in sg.pthread_sigmask(sg.SIG_BLOCK, [])))
            return 0
        sg.pthread_sigmask(sg.SIG_BLOCK, nums)
        try:
            with Patched(main=look):
                check.entry([])
        finally:
            sg.pthread_sigmask(sg.SIG_UNBLOCK, nums)
        self.assertEqual(len(seen), 1)
        for n in [getattr(sg, s) for s in check.CAUGHT_SIGNALS if hasattr(sg, s)]:
            self.assertNotIn(int(n), seen[0])

    @unittest.skipUnless(os.path.isdir("/proc"), "Linux only")
    def test_a_signal_from_the_generator_ends_on_the_gates_lines(self):
        self.assertEqual(check.CAUGHT_SIGNALS, ("SIGINT", "SIGTERM", "SIGHUP", "SIGQUIT", "SIGUSR1", "SIGUSR2", "SIGALRM", "SIGXCPU",
                                                "SIGXFSZ", "SIGVTALRM", "SIGPROF", "SIGPWR"))
        for sig in ("SIGINT", "SIGTERM", "SIGHUP", "SIGQUIT", "SIGUSR1", "SIGUSR2", "SIGALRM", "SIGXCPU", "SIGXFSZ", "SIGVTALRM",
                    "SIGPROF", "SIGPWR"):
            with self.subTest(signal=sig):
                d = tempfile.mkdtemp()
                standin(d, "signal:" + sig)
                check.LINES[:] = []
                o = io.StringIO()
                num = getattr(check.signal, sig)
                if sig == "SIGUSR2":              # started with it blocked: the gate unblocks what it catches
                    check.signal.pthread_sigmask(check.signal.SIG_BLOCK, [num])
                try:
                    with Patched(kit_paths=lambda kit: []), contextlib.redirect_stdout(o), contextlib.redirect_stderr(o):
                        code = check.entry(["--work", d, "--profile", PROFILE, "--only", "0", "--draw", "1"])
                except BaseException as exc:                              # noqa: B036 (a signal that escaped the gate)
                    self.fail("the gate let %s escape: %r" % (sig, exc))
                finally:
                    if sig == "SIGUSR2":          # a signal still pending is dropped, never taken by its default
                        old = check.signal.signal(num, check.signal.SIG_IGN)
                        check.signal.pthread_sigmask(check.signal.SIG_UNBLOCK, [num])
                        check.signal.signal(num, old)
                lines = o.getvalue().splitlines()
                self.assertFalse(os.path.exists(os.path.join(d, "pids.uncaught")), "the gate does not catch %s" % sig)
                self.assertEqual(code, 1)
                self.assertEqual(lines[-1], "GATE F2: NOT PASSED")
                self.assertIn("FAIL    --  the gate received signal %d (%s), so it stops here" % (getattr(check.signal, sig), sig), lines[-3],
                              "%s; blocked now: %s; the whole output: %s" % (sig, sorted(check.signal.pthread_sigmask(check.signal.SIG_BLOCK, [])), o.getvalue()))
                self.assertNotIn("Traceback", o.getvalue())

    @unittest.skipUnless(hasattr(os, "mkfifo"), "Linux only")
    def test_sampler_spice_that_is_no_regular_file_is_refused_by_name(self):
        for what, words in (("fifo", "sampler.spice is a FIFO (named pipe), not a regular file: it is not opened"),
                            ("socket", "sampler.spice is a socket, not a regular file: it is not opened"),
                            ("directory", "sampler.spice is a directory, not a regular file: it is not opened"),
                            ("unreadable", "sampler.spice cannot be read (Permission denied)")):
            with self.subTest(what=what):
                d = tempfile.mkdtemp()
                gen, pidf = standin(d, "spice:" + what)
                t0 = time.time()
                with self.assertRaises(check.nl.Refused) as c:
                    check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "out"), False, 5, 0)
                self.assertLess(time.time() - t0, 10)
                self.assertIn(words, str(c.exception))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "Linux only")
    def test_the_watch_opens_no_fifo_socket_or_unreadable_file_at_the_top_or_under_spec(self):
        for place in ("", "spec/"):
            for what, words in (("fifo", "is a FIFO (named pipe): the gate opens no such entry"), ("socket", "is a socket: the gate opens no such entry"),
                                ("unreadable", "cannot be read (Permission denied)"), ("directory", None)):
                with self.subTest(place=place or "top", what=what):
                    root = mini_tree()
                    q = os.path.join(root, *(place + "_probe").split("/"))
                    with mini_patch(root):
                        before = check.own_marks()
                        if what == "fifo":
                            os.mkfifo(q)
                        elif what == "socket":
                            s = __import__("socket").socket(__import__("socket").AF_UNIX)
                            s.bind(q)
                            s.close()
                        elif what == "unreadable":
                            with open(q, "w") as f:
                                f.write("x")
                            os.chmod(q, 0)
                        else:
                            os.mkdir(q)
                        t0 = time.time()
                        now = check.own_marks()
                        self.assertLess(time.time() - t0, 5)
                        bad = check.own_changes(before, now)
                    name = place + "_probe"
                    self.assertIn(("added %s" % name) if place else ("added %s at the tree's top" % name), bad)
                    if words is None:
                        self.assertEqual(now[2], [])
                        self.assertTrue(now[0][name].startswith("a directory mode "), now[0][name])
                    else:
                        self.assertEqual(now[2], ["%s %s" % (name, words)])
                        self.assertIn("%s %s" % (name, words), bad)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "Linux only")
    def test_a_fifo_in_the_watched_places_before_the_run_stops_the_gate_by_name(self):
        q = os.path.join(ROOT, "spec", "_fifo_probe")
        os.mkfifo(q)
        try:
            code, text, decks = whole(["--draw", "1"])
        finally:
            os.remove(q)
        self.assertEqual(code, 1)
        self.assertIn("FAIL    --  before the parcel's first process, the watched places hold what the gate does not open or cannot read (1): "
                      "spec/_fifo_probe is a FIFO (named pipe): the gate opens no such entry", text)
        self.assertEqual(decks, [])
        self.assertEqual(text.splitlines()[-1], "GATE F2: NOT PASSED")

    @unittest.skipUnless(hasattr(os, "mkfifo"), "Linux only")
    def test_a_profile_that_is_no_regular_file_is_refused(self):
        d = tempfile.mkdtemp()
        q = os.path.join(d, "profile.json")
        os.mkfifo(q)
        check.LINES[:] = []
        o = io.StringIO()
        with contextlib.redirect_stdout(o), contextlib.redirect_stderr(o):
            code = check.entry(["--work", d, "--profile", q, "--draw", "1"])
        self.assertEqual(code, 1)
        self.assertIn("is a FIFO (named pipe), not a regular file: it is not opened", o.getvalue())

    # ---- D: the watch
    @unittest.skipUnless(os.name == "posix", "links and modes: posix only")
    def test_the_watch_names_replacements_links_on_its_bases_modes_and_times(self):
        def to_link(root, rel_path):
            q = os.path.join(root, *rel_path.split("/"))
            aside = root + "_aside_" + rel_path.replace("/", "_")
            os.rename(q, aside)
            os.symlink(aside, q)

        def to_file(root, rel_path):
            q = os.path.join(root, *rel_path.split("/"))
            for d, ds, ns in os.walk(q, topdown=False):
                for n in ns:
                    os.remove(os.path.join(d, n))
                os.rmdir(d)
            with open(q, "w") as f:
                f.write("d")

        def to_dir(root, rel_path):
            q = os.path.join(root, *rel_path.split("/"))
            os.remove(q)
            os.mkdir(q)

        def mode(root, rel_path):
            os.chmod(os.path.join(root, *rel_path.split("/")), 0o600)

        def times(root, rel_path):
            q = os.path.join(root, *rel_path.split("/"))
            st = os.stat(q)
            os.utime(q, ns=(st.st_atime_ns, st.st_mtime_ns + 10 ** 9))

        def retarget(root, rel_path):
            q = os.path.join(root, *rel_path.split("/"))
            os.remove(q)
            os.symlink(os.path.join(root, "spec"), q)
        for name, setup, change, rel_path in (
                ("the top's tools/ replaced by a link to an identical copy", None, to_link, "tools"),
                ("the top's tools/ replaced by a file", None, to_file, "tools"),
                ("the top's README.md replaced by a directory", None, to_dir, "README.md"),
                ("the base sim/ replaced by a link to an identical copy", None, to_link, "sim"),
                ("the gate's parent cells/ replaced by a link to an identical copy", None, to_link, "cells"),
                ("cells/sampler replaced by a link to an identical copy", None, to_link, "cells/sampler"),
                ("a file's mode alone", None, mode, "cells/sampler/gate/check.py"),
                ("a file's times alone", None, times, "spec/targets.json"),
                ("a top file's mode alone", None, mode, "README.md"),
                ("a link at the top given another target (WF2d-7)", "toplink", retarget, "toplink"),
                ("a link in the gate's directory given another target (WF2d-8)", "cells/sampler/gate/glink", retarget, "cells/sampler/gate/glink")):
            with self.subTest(name):
                root = mini_tree()
                if setup:
                    os.symlink(os.path.join(root, "tools"), os.path.join(root, *setup.split("/")))
                with mini_patch(root):
                    before = check.own_marks()
                    change(root, rel_path)
                    bad = check.own_changes(before, check.own_marks())
                self.assertIn("changed %s" % rel_path, bad)

    def test_the_watch_marks_every_step_from_the_top_to_each_base(self):
        root = mini_tree()
        with mini_patch(root):
            marks = check.own_marks()[0]
        for step in ("cells", "cells/sampler", "cells/sampler/gate", "spec", "sim", "tools", "env", "README.md"):
            self.assertIn(step, marks)
        self.assertNotIn("env/run", marks)

    # ---- E: WF2d's command-line breaks
    def test_the_command_line_refuses_jobs_twice_and_a_digit_of_another_script(self):
        for argv, words in ((["--jobs", "1", "--jobs", "2"], "--jobs given more than once"), (["--jobs=1", "--jobs", "1"], "--jobs given more than once"),
                            (["--draw", "5٣"], "is not a whole number written in the digits 0 to 9"),
                            (["--draw", "٥"], "is not a whole number written in the digits 0 to 9"),
                            (["--jobs", "2٢"], "is not a whole number written in the digits 0 to 9")):
            with self.subTest(argv=argv):
                code, text, decks = whole(argv)
                self.assertEqual(code, 1)
                self.assertIn(words, text)
                self.assertEqual(decks, [])

    # ---- F: settings
    def test_the_offset_count_is_40_and_no_multiple_of_it(self):
        for sc, ips, good in ((2, 40, False), (3, 40, False), (1, 80, False), (2, 20, True), (8, 5, True), (10, 4, True), (5, 8, True)):
            with self.subTest(seeds=sc, instances=ips):
                a = read_real("authority")
                a["offset"]["seed_count"], a["offset"]["instances_per_seed"] = sc, ips
                bad = [b for b in check.auth_faults(a) if "offset.seed_count x offset.instances_per_seed" in b]
                self.assertEqual(bad == [], good, bad)

    def test_locked_phases_spread_round_the_circle(self):
        for ph, good in (([0, 0.001, 0.002, 0.003], False), ([-0.0, 90, 180, 270], True), ([0, 90, 180, 270, 270], False),
                         ([0, 90, 180, 270 + 1e-9], False), ([10, 100, 190, 280], True), ([0, 80, 170, 260], False),
                         ([0, 91, 180, 270], False), ([0, 45, 90, 135, 180, 225, 270, 315], True), ([0, 1, 2, 3, 93, 183, 273], True)):
            with self.subTest(phases=ph):
                a = read_real("authority")
                a["tone"]["locked_phases_deg"] = ph
                bad = [b for b in check.auth_faults(a) if "tone.locked_phases_deg must hold at least four phases" in b]
                self.assertEqual(bad == [], good, bad)
        self.assertEqual(check.circle_gap([0, 90, 180, 270]), 90.0)
        self.assertEqual(check.circle_gap([0]), 360.0)
        self.assertAlmostEqual(check.circle_gap([350, 10, 100, 190, 280]), 90.0)

    def test_tone_offsets_are_four_or_more_all_different(self):
        for rate, offs, good in (("6g0", [0, 0, 0, 0], False), ("6g0", [0, 90, 180], False), ("6g0", [0, 90, 180, 270], True),
                                 ("6g0", [0, 90, 180, 90], False), ("5g0", [0, 60, 120, 180, 240, 300], True),
                                 ("5g0", [0, 60, 120, 180, 240, 240], False), ("5g0", [0, 1, 2, 3], True)):
            with self.subTest(rate=rate, offsets=offs):
                a = read_real("authority")
                a["tone"]["offsets_deg"][rate] = offs
                bad = [b for b in check.auth_faults(a) if "tone.offsets_deg.%s must hold at least four" % rate in b]
                self.assertEqual(bad == [], good, bad)

    def test_ladder_of_four_points(self):
        for lad, good in (([3.2, 1.6, 0.8, 0.4], True), ([3.2, 1.6, 0.8, 0.8], False), ([3.2, 1.6, 0.8, 0.4, 0.2], True), ([3.2, 1.6], False)):
            with self.subTest(ladder=lad):
                a = read_real("authority")
                a["regeneration"]["ladder_mv"] = lad
                bad = [b for b in check.auth_faults(a) if "regeneration.ladder_mv must hold" in b]
                self.assertEqual(bad == [], good, bad)

    def test_rates_that_name_nothing_are_refused_before_anything_runs(self):
        real = check.read_json
        for where, rate in (("clock.verdict_rate", "nosuch"), ("settling.rate", "nosuch"), ("clock.verdict_rate", "5g0")):
            with self.subTest(where=where, rate=rate):
                def reading(path):
                    data = real(path)
                    if path.endswith("authority.json"):
                        a, b = where.split(".")
                        data[a][b] = rate
                    return data
                code, text, decks = whole(["--draw", "1"], read_json=reading)
                if rate == "nosuch":
                    self.assertIn("FAIL    --  authority.json %s is 'nosuch': it must name a rate of spec/targets.json" % where, text)
                    self.assertEqual(decks, [])
                else:
                    self.assertNotIn("it must name a rate", text)
                self.assertEqual(code, 1)

    def test_the_ranges_ends_as_written_here(self):
        """Every end of AUTH_RANGES as a number written in this file (the lead's planter: ends read from AUTH_RANGES
        itself move with it)."""
        got = {k: (v[0], v[1], v[2]) for k, v in check.AUTH_RANGES.items()}
        self.assertEqual(sorted(got), sorted(RANGES_AS_WRITTEN))
        for k in sorted(got):
            with self.subTest(entry=k):
                self.assertEqual(got[k], RANGES_AS_WRITTEN[k])


HOSTILE = ["multiprocessing", "pickle", "socket", "_compat_pickle", "array", "concurrent", "threading", "queue", "selectors",
           "signal", "ctypes", "hashlib", "tempfile", "struct", "copyreg", "weakref", "select", "secrets", "base64", "uuid",
           "platform", "glob", "fnmatch", "textwrap", "traceback", "linecache", "tokenize", "decimal", "fractions",
           "statistics", "bisect", "heapq", "contextvars", "zlib", "bz2", "lzma", "csv", "pprint", "dataclasses"]


class SixthRound(unittest.TestCase):
    """GF2R6 (brief-cellgates.md): the real profile, sizes by value, processes that are not the generator's, the wait
    that no signal can spoil, and seeds that are all different."""

    # ---- B: the real profile
    def test_the_stubs_size_from_the_profiles_delay_and_the_authoritys_three_figures(self):
        dev = read_real("authority")["stub_devices"]
        figs = [k for k in dev if k not in ("about", "kit")]
        self.assertEqual(sorted(figs), ["min_l_um", "min_w_um", "vth_mismatch_mv_um"])
        for k in figs:
            self.assertEqual(sorted(dev[k]), ["source", "standing", "unit", "value"], k)
            self.assertNotIn("stub_devices." + k, check.AUTH_KEYS)
        with io.open(PROFILE, encoding="utf-8") as f:
            held = json.load(f)
        self.assertEqual(sorted(held["devices"]), ["inverter_nmos", "inverter_pmos"], "the profile has gained devices: may the stubs read theirs there?")
        spec = importlib.util.spec_from_file_location("gf2_pass_stub", os.path.join(GATE, "stubs", "pass", "generate.py"))
        stub = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(stub)
        w = stub.sizes(check.profile_mod.load(PROFILE), read_real("targets"))
        lines = read_real("targets")["pass_lines"]["F2"]
        self.assertEqual(w["l"], dev["min_l_um"]["value"])
        # the input pair: twice the area at which three sigma of sqrt(2) A / sqrt(WL) is 40 percent of the offset line
        area = 2 * 2 * (dev["vth_mismatch_mv_um"]["value"] / (0.4 * lines["offset_three_sigma_inside_mv"] / 3.0)) ** 2
        self.assertAlmostEqual(w["in"] * w["l"], area, places=3)
        speed = held["gate_delay_ps"]["slow"]["value"] / (lines["resolve_within_ps"] / 4.0)
        self.assertAlmostEqual(w["tail"], 115.0 * dev["min_w_um"]["value"] * speed, places=3)
        with self.assertRaises(SystemExit) as c:
            stub.stub_devices("sky130A")
        self.assertIn("ihp-sg13g2's; the profile is of sky130A", str(c.exception))

    def test_every_kept_run_is_on_the_real_profile(self):
        d = os.path.join(GATE, "controls")
        names = sorted(os.listdir(d))
        self.assertEqual(names, sorted(n + ".txt" for n in os.listdir(os.path.join(GATE, "stubs"))))
        for n in names:
            with self.subTest(kept=n), io.open(os.path.join(d, n), encoding="utf-8") as f:
                self.assertIn("work: cells/sampler/gate/stubs/%s  profile: profiles/ihp-sg13g2.json" % n[:-4], f.read())

    # ---- 0d: sizes by value
    def test_a_size_spelled_another_way_is_no_change_of_size(self):
        def of(params):
            text = GOOD.replace("w=1u l=0.13u ng=1 m=1 mm_ok=0", params)
            return check.laid_out(nl.read_netlist(text, "sampler", PINS, MODELS), MODELS)
        base = of("w=0.5u l=130n ng=1 m=1")
        for same in ("w=500n l=0.13u ng=1 m=1", "w=5e-7 l=130n ng=1 m=1", "w=.50u l=130000p ng=1 m=1", "w=0.5U l=130n", "w=0.5u l=130n m=1.0", "w=0.5u l=130n ng=1"):
            with self.subTest(same=same):
                self.assertEqual(of(same), base)
        for other in ("w=0.5001u l=130n ng=1 m=1", "w=0.5u l=131n ng=1 m=1", "w=0.5u l=130n ng=2 m=1", "w=0.5u l=130n ng=1 m=2", "w=0.5m l=130n ng=1 m=1"):
            with self.subTest(other=other):
                self.assertNotEqual(of(other), base)

    def test_0d_refuses_sizes_that_only_change_their_spelling(self):
        for slower, good in (("w=2000n", False), ("w=2.0u", False), ("w=2u", False), ("w=2.1u", True)):
            with self.subTest(slower=slower):
                got, text = check_0_of(slower=GOOD.replace("w=2u", slower))
                self.assertEqual(got is not None, good, text)
                if not good:
                    self.assertIn("FAIL    0d  refused: with both gate delays doubled the generator wrote a sampler of the same transistors, 5 by model, w, l and ng: "
                                  "neither their sizes nor their number come from the profile", text)

    # ---- the processes that are not the generator's
    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux only")
    def test_a_process_that_is_not_the_generators_is_left_alone(self):
        """gates/run --jobs runs other gates in the same container: a process that appears while the generator runs and
        does not descend from this gate is neither killed nor held against the generator."""
        d = tempfile.mkdtemp()
        gen, pidf = standin(d, "beside")
        other = os.path.join(d, "other.py")
        with io.open(other, "w", encoding="utf-8") as f:           # an orphan of the container's, that starts a child once the generator runs
            f.write("import os, subprocess, sys, time\n"
                    "if os.fork():\n    os._exit(0)\n"
                    "os.setsid()\n"
                    "open(%r, 'w').write(str(os.getpid()))\n"
                    "t0 = time.time()\n"
                    "while not os.path.exists(%r) and time.time() - t0 < 20:\n    time.sleep(0.01)\n"
                    "c = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\n"
                    "open(%r, 'w').write('%%d\\n' %% c.pid)\n"
                    "time.sleep(60)\n" % (pidf + ".orphan", pidf + ".go", pidf))
        ctypes.CDLL(None).prctl(36, 0, 0, 0, 0)                    # not the subreaper for now, so the orphan is not this process's
        subprocess.check_call([sys.executable, other])
        t0 = time.time()
        while not noted_pids(pidf + ".orphan") and time.time() - t0 < 10:
            time.sleep(0.01)
        orphan = noted_pids(pidf + ".orphan")[0]
        try:
            self.assertIs(check.from_the_gate(orphan), False)
            text = None
            try:
                text, _ = check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "out"), False, 15, 0)
            except check.nl.Refused as exc:
                self.fail("the generator was refused for a process that is not its own: %s" % exc)
            self.assertEqual(text, "x")
            child = noted_pids(pidf)
            self.assertEqual(len(child), 1)
            self.assertTrue(proc_alive(child[0]), "the gate killed a process that is not the generator's")
            self.assertTrue(proc_alive(orphan))
        finally:
            for pid in noted_pids(pidf) + [orphan]:
                try:
                    os.kill(pid, check.signal.SIGKILL)
                except OSError:
                    pass

    def test_whose_a_process_is_by_its_line_of_parents(self):
        me = os.getpid()
        a, b, c, init = 2 ** 30 + 90, 2 ** 30 + 80, 2 ** 30 + 70, 2 ** 30 + 1   # past any real PID: never the test's own
        for line, whose in (({a: me}, True), ({a: b, b: c, c: me}, True), ({a: b, b: init, init: 0}, False), ({a: 0}, False),
                            ({a: b}, None), ({}, None)):
            with self.subTest(line=line):
                table = dict((pid, ("S", 1, up)) for pid, up in line.items())
                with Patched(stat_fields=table.get):
                    self.assertIs(check.from_the_gate(a), whose)

    def test_a_process_whose_line_was_cut_is_looked_at_again_and_not_killed(self):
        class Ended(object):
            pid = 2 ** 30 + 7

            def poll(self):
                return 0

            def kill(self):
                pass
        new = 2 ** 30 + 50                                 # past any real PID, as Ended.pid: never the test's own, which look leaves out
        looks = [{new: 5}, {new: 5}, {}]
        whose = [None, True]
        killed = []
        saved = (check.os.kill, getattr(check.os, "killpg", None))
        check.os.kill = lambda pid, sig: killed.append((pid, len(looks)))
        check.os.killpg = lambda pgid, sig: None
        try:
            with Patched(pids=lambda: looks.pop(0) if looks else {}, alive=lambda pid: True, from_the_gate=lambda pid: whose.pop(0), reap=lambda pid: None):
                found = check.end_processes(Ended(), {})
        finally:
            check.os.kill = saved[0]
            if saved[1] is None:
                del check.os.killpg
            else:
                check.os.killpg = saved[1]
        self.assertEqual(found, [new])
        self.assertEqual(killed, [(new, 1)])                       # at the second look, not at the first

    def test_every_new_process_counts_where_the_gate_is_not_the_subreaper(self):
        run = HoldsWhatTheGateDoes("generator_run").generator_run
        self.assertEqual(run(leaves_process=True, descends=False, reaper=True), [])
        with self.assertRaises(check.nl.Refused) as c:
            run(leaves_process=True, descends=False, reaper=False)
        self.assertIn("left 1 process(es) running", str(c.exception))

    # ---- the wait
    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux only")
    def test_a_signal_as_popen_takes_its_lock_still_ends_on_the_signals_line(self):
        """A handler that raises just after Popen took its lock left the lock taken: every later poll() said the
        generator had not ended, and after REAP_WITHIN_S the gate refused the generator instead of naming the signal."""
        class Lock(object):
            def __init__(self, lock):
                self.lock, self.sent = lock, False

            def acquire(self, *a, **k):
                got = self.lock.acquire(*a, **k)
                if got and not self.sent:
                    self.sent = True
                    check.signal.raise_signal(check.signal.SIGUSR1)
                return got

            def release(self):
                self.lock.release()

            def __enter__(self):
                return self.acquire()

            def __exit__(self, *a):
                self.release()

        class P(subprocess.Popen):
            def __init__(self, *a, **k):
                super(P, self).__init__(*a, **k)
                self._waitpid_lock = Lock(self._waitpid_lock)
        d = tempfile.mkdtemp()
        standin(d, "exit:0")
        check.LINES[:] = []
        o = io.StringIO()
        saved = check.subprocess.Popen
        check.subprocess.Popen = P
        try:
            with Patched(kit_paths=lambda kit: [], REAP_WITHIN_S=1.0), contextlib.redirect_stdout(o), contextlib.redirect_stderr(o):
                code = check.entry(["--work", d, "--profile", PROFILE, "--only", "0", "--draw", "1"])
        finally:
            check.subprocess.Popen = saved
        self.assertEqual(code, 1)
        self.assertIn("FAIL    --  the gate received signal 10 (SIGUSR1), so it stops here", o.getvalue())
        self.assertNotIn("still alive", o.getvalue())

    def test_the_wait_ends_at_its_time(self):
        class P(object):
            def __init__(self, polls):
                self.polls = polls

            def poll(self):
                self.polls -= 1
                return 0 if self.polls < 0 else None
        self.assertIs(check.wait_for(P(3), 5), True)
        t0 = time.monotonic()
        self.assertIs(check.wait_for(P(10 ** 9), 0.2), False)
        self.assertTrue(0.2 <= time.monotonic() - t0 < 5)

    # ---- the seeds
    def test_the_seeds_of_a_run_are_all_different(self):
        class Rng(object):
            def __init__(self, seq):
                self.seq = list(seq)

            def randint(self, lo, hi):
                return self.seq.pop(0)
        self.assertEqual(check.draw_seeds(Rng([7, 7, 7, 9, 3]), 1, 9, 2), [7, 9])
        self.assertEqual(check.draw_seeds(Rng([4, 5]), 1, 9, 2), [4, 5])
        auth = read_real("authority")
        for rng, good in (([1, 2], True), ([1, 999999], True)):
            auth["draw"]["seed_range"] = rng
            self.assertEqual(check.auth_faults(auth), [] if good else None)
        auth["offset"]["seed_count"], auth["offset"]["instances_per_seed"] = 4, 10
        auth["draw"]["seed_range"] = [1, 4]
        self.assertEqual(check.auth_faults(auth), [])
        auth["draw"]["seed_range"] = [1, 3]
        self.assertEqual(len(check.auth_faults(auth)), 1)
        self.assertIn("must hold at least offset.seed_count (4) numbers", check.auth_faults(auth)[0])


HELPERS = r'''
import multiprocessing, os, sys
from multiprocessing import shared_memory


def main():
    out = sys.argv[sys.argv.index("--out") + 1]
    if "@HOW@" == "shared":
        m = shared_memory.SharedMemory(create=True, size=64)
        m.close()
        m.unlink()
    else:
        with multiprocessing.get_context("@HOW@").Pool(2) as pool:
            pool.map(abs, [1, -2])
    for name, text in (("sampler.json", "{}"), ("sampler.spice", "x")):
        with open(os.path.join(out, name), "w") as f:
            f.write(text)


if __name__ == "__main__":
    main()
'''


def send(*names):
    """Signals to this process, one after the other, each taken before the next is sent."""
    for name in names:
        check.signal.raise_signal(getattr(check.signal, name))


class Ended(object):
    """A generator that has ended, for the functions that look for what it left."""
    pid = 2 ** 30 + 7

    def poll(self):
        return 0

    def kill(self):
        pass


@contextlib.contextmanager
def nothing_killed():
    """os.kill and os.killpg replaced: the list given gets what would have been killed."""
    saved = (check.os.kill, getattr(check.os, "killpg", None))
    killed = []
    check.os.kill, check.os.killpg = lambda pid, sig: killed.append(pid), lambda pgid, sig: None
    try:
        yield killed
    finally:
        check.os.kill = saved[0]
        if saved[1] is None:
            del check.os.killpg
        else:
            check.os.killpg = saved[1]


class SeventhRound(unittest.TestCase):
    """GF2R6's mends (brief-GF2R6-mends.md, part A)."""

    def setUp(self):
        check.LINES[:] = []

    # ---- A1: signals, however many and whenever
    PAIRS = (("SIGTERM", "SIGHUP"), ("SIGHUP", "SIGTERM"), ("SIGINT", "SIGTERM"))

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux only")
    def test_two_signals_at_any_moment_of_the_generators_run_leave_nothing_of_it_alive(self):
        real_look = check.look
        for pair in self.PAIRS + (("SIGTERM",),):
            for when, mode, timeout in (("before it starts", "sleep", 20), ("started, not yet given back by Popen", "sleep", 20),
                                        ("while the gate waits", "sleep", 20), ("in the time given to what it started", "late:20", 20),
                                        ("in the reaping", "sleep", 0.3), ("as the hold ends", "exit:0", 20)):
                with self.subTest(signals=pair, when=when):
                    sent, started = [], []

                    def now(moment):
                        if moment == when and not sent:
                            sent.append(moment)
                            send(*pair)

                    class P(subprocess.Popen):
                        def __init__(self, *a, **k):
                            now("before it starts")
                            super(P, self).__init__(*a, **k)
                            started.append(self.pid)
                            now("started, not yet given back by Popen")

                        def poll(self):
                            if len(noted_pids(pidf)) == 2:
                                now("while the gate waits")
                            return super(P, self).poll()

                    class Hold(check.Held):
                        def __exit__(self, *a):
                            if started:
                                now("as the hold ends")
                            return super(Hold, self).__exit__(*a)

                    def looking(*a):
                        got = real_look(*a)
                        now("in the time given to what it started" if mode.startswith("late") else "in the reaping")
                        return got

                    def reading(path, real=check.read_json):
                        data = real(path)
                        if path.endswith("authority.json"):
                            data["interface"]["generator_timeout_s"] = timeout
                        return data
                    d = tempfile.mkdtemp()
                    gen, pidf = standin(d, mode)
                    o = io.StringIO()
                    saved = check.subprocess.Popen
                    check.subprocess.Popen = P
                    t0 = time.monotonic()
                    try:
                        with Patched(kit_paths=lambda kit: [], look=looking, Held=Hold, read_json=reading), \
                                contextlib.redirect_stdout(o), contextlib.redirect_stderr(o):
                            code = check.entry(["--work", d, "--profile", PROFILE, "--only", "0", "--draw", "1"])
                    except BaseException as exc:                              # noqa: B036 (a signal that escaped the gate)
                        self.fail("the gate let an exception escape: %r" % exc)
                    finally:
                        check.subprocess.Popen = saved
                        living = [p for p in started + noted_pids(pidf) if proc_alive(p)]
                        for p in living:
                            os.kill(p, check.signal.SIGKILL)
                    lines = o.getvalue().splitlines()
                    self.assertEqual(sent, [when])
                    self.assertEqual(living, [], "alive after the gate's last line")
                    self.assertEqual(len(started), 1)                         # the gate went no further
                    self.assertEqual((code, lines[-1]), (1, "GATE F2: NOT PASSED"))
                    self.assertEqual([l for l in lines if l.startswith("FAIL")],
                                     ["FAIL    --  the gate received signal %d (%s), so it stops here" % (getattr(check.signal, pair[0]), pair[0])])
                    self.assertLess(time.monotonic() - t0, 10)                # it waits out neither the generator's time nor its helpers'

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux only")
    def test_a_signal_once_raised_is_not_raised_again(self):
        def twice(argv):
            try:
                send("SIGTERM")
            finally:
                send("SIGHUP", "SIGINT")                 # as a second signal that comes while the gate ends on the first

        def as_a_fault_is_written(argv):
            raise ValueError("of the test")

        def as_the_verdict_is_written(argv):
            check.out("GATE F2: PASSED")
            send("SIGTERM")
            return 0
        real = check.out

        def loud(text, err=False):
            real(text, err)
            if "of the test" in text:
                send("SIGTERM", "SIGHUP")
            if "the gate received signal" in text:
                send("SIGHUP")                               # as the first one's own line is written
        for main in (twice, as_a_fault_is_written, as_the_verdict_is_written):
            with self.subTest(main.__name__):
                try:
                    code, o, e = run_entry([], main=main, out=loud)
                except BaseException as exc:                                  # noqa: B036
                    self.fail("the gate let an exception escape: %r" % exc)
                lines = (o + e).splitlines()
                self.assertEqual((code, lines[-1]), (1, "GATE F2: NOT PASSED"))
                self.assertEqual(len([l for l in lines if "the gate received signal 15 (SIGTERM), so it stops here" in l]), 1, lines)
                self.assertEqual(check.SIGNALS, {"held": 0, "first": None, "raised": False})

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux only")
    def test_a_signal_whose_exception_was_lost_still_ends_the_gate(self):
        """Python prints and drops what is raised inside a __del__; the gate looks again before the decks and the verdict."""
        def lost():
            try:
                send("SIGTERM")
            except check.Stop:
                pass

        def main(argv):
            lost()
            check.say("PASS", "0a", "canned")
            return check.finish(["0"], time.monotonic(), {})
        code, o, e = run_entry([], main=main)
        self.assertEqual((code, o.splitlines()[-1]), (1, "GATE F2: NOT PASSED"))
        self.assertIn("the gate received signal 15 (SIGTERM), so it stops here", o)

        def decks(argv):
            lost()
            return check.run_many(None, [], 1)
        code, o, e = run_entry([], main=decks)
        self.assertIn("the gate received signal 15 (SIGTERM), so it stops here", o)

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux only")
    def test_a_signal_that_waited_blocked_ends_the_gate_at_its_start(self):
        sg = check.signal
        ran = []
        sg.pthread_sigmask(sg.SIG_BLOCK, [sg.SIGTERM])
        try:
            send("SIGTERM")                                                   # waits: blocked
            try:
                code, o, e = run_entry([], main=lambda argv: ran.append(1))
            except BaseException as exc:                                      # noqa: B036
                self.fail("the gate let an exception escape: %r" % exc)
        finally:
            sg.pthread_sigmask(sg.SIG_UNBLOCK, [sg.SIGTERM])
        self.assertEqual((code, ran), (1, []))
        self.assertEqual(o.splitlines(), ["FAIL    --  the gate received signal 15 (SIGTERM), so it stops here",
                                          "        the run stopped there; no result of it stands", "GATE F2: NOT PASSED"])

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux only")
    def test_signals_after_the_last_line_change_nothing(self):
        path = os.path.join(GATE, "check.py")
        code = ("import importlib.util, signal, sys\\nspec = importlib.util.spec_from_file_location('check', %r)\\n"
                "check = importlib.util.module_from_spec(spec)\\nspec.loader.exec_module(check)\\n"
                "code = check.entry(['--no-such-option'], last=True)\\n"
                "for n in ('SIGTERM', 'SIGINT', 'SIGHUP'):\\n    signal.raise_signal(getattr(signal, n))\\n"
                "sys.exit(code)\\n" % path).replace("\\n", "\n")
        r = subprocess.run([sys.executable, "-I", "-B", "-c", code], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual((r.returncode, r.stdout.decode().splitlines()[-1], r.stderr.decode()), (1, "GATE F2: NOT PASSED", ""))
        with io.open(path, encoding="utf-8") as f:
            self.assertEqual(f.read().split('if __name__ == "__main__":\n')[1], "    sys.exit(entry(sys.argv[1:], last=True))\n")

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux only")
    def test_the_generator_is_started_with_no_more_signals_blocked_than_the_gate(self):
        d = tempfile.mkdtemp()
        gen, pidf = standin(d, "mask")
        with open("/proc/self/status") as g:                                  # before the run: a gate that blocks one for it blocks it in both
            own = [l.split()[1] for l in g if l.startswith("SigBlk:")][0]
        check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "out"), False, 5, 0)
        with open(pidf + ".blk") as f:
            self.assertEqual(f.read(), own)

    def test_a_hold_says_what_the_code_under_it_was_ending_on(self):
        for exc, words in ((None, "so it stops here"), (nl.Refused("7 process(es) still alive"), "so it stops here; before that: 7 process(es) still alive")):
            with self.subTest(exc=exc):
                check.SIGNALS.update(held=0, first=None, raised=False)
                try:
                    with self.assertRaises(check.Stop) as c:
                        with check.Held():
                            check.on_signal(check.signal.SIGTERM, None)       # kept, not raised
                            if exc:
                                raise exc
                    self.assertTrue(str(c.exception).endswith(words), c.exception)
                finally:
                    check.SIGNALS.update(held=0, first=None, raised=False)

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux only")
    def test_an_output_that_takes_no_line_gives_no_pass_and_no_traceback(self):
        cmd = [sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--jobs", "0"]
        with open("/dev/full", "w") as full:
            for what, kw, want in (("full", {"stdout": full}, 120), ("closed", {"preexec_fn": lambda: os.close(1)}, 1)):
                with self.subTest(output=what):
                    p = subprocess.run(cmd, cwd=ROOT, stderr=subprocess.PIPE, **kw)
                    self.assertEqual(p.returncode, want)
                    self.assertNotIn(b"Traceback", p.stderr)

    # ---- A2: what the generator started gets a time to end by itself
    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux only")
    def test_a_process_that_ends_by_itself_within_its_time_is_taken(self):
        for mode, given, words in (("late:0.4", 10, None), ("late:20", 0.3, "the generator left 1 process(es) running, alive 0.3 s after it exited (killed: "),
                                   ("stop", 0.3, "the generator left 1 process(es) running, alive 0.3 s after it exited (killed: "),
                                   ("chain:5", 0.3, "the generator left 1 process(es) running, alive 0.3 s after it exited (killed: ")):
            with self.subTest(mode=mode, given=given):
                d = tempfile.mkdtemp()
                gen, pidf = standin(d, mode)
                t0 = time.monotonic()
                said = None
                try:
                    text, _ = check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "out"), False, 15, given)
                    self.assertEqual(text, "x")
                except check.nl.Refused as exc:
                    said = str(exc)
                self.assertEqual([p for p in noted_pids(pidf) if proc_alive(p)], [])
                self.assertEqual(said is None, words is None, said)
                if words:
                    self.assertIn(words, said)
                self.assertLess(time.monotonic() - t0, 8)                     # the time is not waited out once nothing is left

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux only")
    def test_the_helpers_of_pythons_own_modules_are_taken(self):
        for how in ("spawn", "forkserver", "shared"):
            with self.subTest(how=how):
                d = tempfile.mkdtemp()
                gen = os.path.join(d, "generate.py")
                with io.open(gen, "w", encoding="utf-8") as f:
                    f.write(HELPERS.replace("@HOW@", how))
                try:
                    text, _ = check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "out"), False, 30, read_real("authority")["interface"]["left_to_end_s"])
                except check.nl.Refused as exc:
                    self.fail("an honest generator was refused: %s" % exc)
                self.assertEqual(text, "x")

    def test_check_0_gives_the_generator_the_authoritys_times(self):
        got = []

        def gen(g, prof_path, out, mismatch, timeout, left_to_end_s):
            got.append((timeout, left_to_end_s))
            raise check.nl.Refused("of the test")

        class A(object):
            work = WORK
        auth = read_real("authority")
        auth["interface"].update(generator_timeout_s=17, left_to_end_s=1.25)
        prof = check.profile_mod.load(PROFILE)
        with Patched(run_generator=gen), contextlib.redirect_stdout(io.StringIO()):
            check.check_0(A(), auth, prof, PROFILE, prof.corner("slow"))
        self.assertEqual(got, [(17, 1.25)])

    # ---- A3: 0d compares the sampler as laid out
    def test_0d_counts_the_sampler_as_laid_out_and_by_value(self):
        two = GOOD.replace("Xb inn outn vdd vss inv\n", "Xb inn outn vdd vss inv\nXc inn outn vdd vss inv\n")
        def of(text):
            return check.laid_out(nl.read_netlist(text, "sampler", PINS, MODELS), MODELS)
        n, p = ("sg13_lv_nmos", "1e-06", "1.3e-07", "1"), ("sg13_lv_pmos", "2e-06", "1.3e-07", "1")
        self.assertEqual(of(GOOD), {n: 3, p: 2})                              # two inverters and the transistor of the sampler's own
        self.assertEqual(of(two), {n: 4, p: 3})
        nest = GOOD.replace(".subckt sampler", ".subckt pair a b y z vdd vss\nX1 a y vdd vss inv\nX2 b z vdd vss inv\n.ends pair\n"
                            ".subckt unused a y vdd vss\nX1 a y vdd vss inv\n.ends unused\n.subckt sampler").replace("Xb inn outn vdd vss inv", "Xb inp inn outp outn vdd vss pair")
        self.assertEqual(of(nest), {n: 4, p: 3})                              # a cell of cells; one that is used nowhere counts for nothing
        self.assertEqual(of(GOOD.replace("w=2u l=0.13u ng=1 m=1", "w=2u l=0.13u ng=1 m=3")), {n: 3, p: 6})
        renamed = GOOD.replace("Xa ", "Xz ").replace("Xt ", "Xq ").replace(" inv\n", " gate\n").replace(".subckt inv ", ".subckt gate ")
        for name, slower, good, words in (
                ("instances and subcircuits renamed", renamed, False, None),
                ("the lines in another order", GOOD.replace("Xa inp outp vdd vss inv\nXb inn outn vdd vss inv", "Xb inn outn vdd vss inv\nXa inp outp vdd vss inv"), False, None),
                ("m=1 written out as two halves of m", GOOD.replace("w=2u l=0.13u ng=1 m=1", "w=2u l=0.13u ng=1 m=0.5").replace("Xp ", "Xp2 y a vdd vdd sg13_lv_pmos w=2u l=0.13u m=0.5\nXp "), False, None),
                ("one cell more", two, True, "as laid out, the sampler has 5 transistors from the profile and 7 from the second, and 5 are the same in both (by model, w, l and ng)"),
                ("another width", GOOD.replace("w=2u", "w=4u"), True, "as laid out, the sampler has 5 transistors from the profile and 5 from the second, and 3 are the same in both (by model, w, l and ng)"),
                ("one transistor less", GOOD.replace("Xt clk\n+ clk vss vss sg13_lv_nmos w=1u l=0.13u\n", ""), True, "has 5 transistors from the profile and 4 from the second, and 4 are the same")):
            with self.subTest(name):
                got, text = check_0_of(slower=slower)
                self.assertEqual(got is not None, good, text)
                self.assertIn("PASS    0d  second profile (both gate delays doubled): " if good else "FAIL    0d  refused: with both gate delays doubled the generator wrote a sampler of the same transistors, 5 by model, w, l and ng", text)
                if words:
                    self.assertIn(words, text)

    # ---- A4: no time limit moves with the clock on the wall
    def test_a_wall_clock_that_is_set_moves_no_time_limit(self):
        class P(object):
            polls = 3

            def poll(self):
                self.polls -= 1
                return 0 if self.polls < 0 else None
        looks = []
        new = 2 ** 30 + 50                                 # past any real PID, as Ended.pid: never the test's own, which look leaves out

        def table():
            looks.append(1)
            return {new: 5} if len(looks) in (1, 2, 4, 5) else {}
        jumps = iter(range(10 ** 12, 10 ** 13, 7200))       # far past any monotonic clock, and two hours on at each look
        with nothing_killed() as killed, Patched(pids=table, alive=lambda pid: True, from_the_gate=lambda pid: True), \
                unittest.mock.patch.object(check.time, "time", lambda: float(next(jumps))):
            waited = check.wait_for(P(), 5)
            check.let_end(Ended(), {}, 5, False)
            self.assertEqual((waited, len(looks), killed), (True, 3, []))
            try:
                found = check.end_processes(Ended(), {}, within_s=5)
            except check.Left as exc:
                self.fail("the gate stopped looking as the wall clock was set: %s" % exc)
        self.assertEqual(found, [new])

    # ---- A7
    def test_what_keeps_the_gate_looking_is_named_for_what_it_is(self):
        """Five names at most, and every one counted; the generator itself among those alive."""
        class Alive(Ended):
            def poll(self):
                return None
        n = [2 ** 30 + k for k in range(41, 48)]           # past any real PID, as Ended.pid: never the test's own, which look leaves out
        many = {x: 1 for x in n}
        for name, p, table, whose, living, words in (
                ("never read whole", Ended(), {n[0]: 1, n[1]: 1}, None, True, "2 new process(es) whose line of parents was never read whole, so that whose they are is not known (%d, %d)" % (n[0], n[1])),
                ("ended, not collected", Ended(), {n[0]: 1}, True, False, "1 process(es) of its run that ended and were not collected by their parent (%d)" % n[0]),
                ("seven alive", Ended(), many, True, True, "7 process(es) of the generator's run still alive (%d, %d, %d, %d, %d, ...)" % tuple(n[:5])),
                ("the generator too", Alive(), {n[0]: 1}, True, True, "2 process(es) of the generator's run still alive (%d, %d)" % (n[0], Ended.pid)),
                ("the generator alone", Alive(), {}, True, True, "1 process(es) of the generator's run still alive (%d)" % Ended.pid)):
            with self.subTest(name):
                with nothing_killed(), Patched(pids=lambda: table, alive=lambda pid: living, from_the_gate=lambda pid: whose, reap=lambda pid: None):
                    with self.assertRaises(check.Left) as c:
                        check.end_processes(p, {}, within_s=0.05)
                self.assertEqual(str(c.exception), "after 0.05 s of looking, %s: nothing after this is judged" % words)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "Linux only")
    def test_what_an_earlier_run_left_in_the_way_is_taken_away_by_its_name(self):
        for what in ("a file", "a FIFO", "a link to a directory", "a dangling link", "a directory", "the output file's name a directory", "the output file's name a link"):
            with self.subTest(what=what):
                d = tempfile.mkdtemp()
                gen, pidf = standin(d, "exit:0")
                q, kept = os.path.join(d, "out"), os.path.join(d, "kept")
                os.mkdir(kept)
                with open(os.path.join(kept, "text"), "w") as f:
                    f.write("kept")
                if what == "a file":
                    open(q, "w").close()
                elif what == "a FIFO":
                    os.mkfifo(q)
                elif what == "a link to a directory":
                    os.symlink(kept, q)
                elif what == "a dangling link":
                    os.symlink(os.path.join(d, "nothing"), q)
                elif what == "a directory":
                    os.makedirs(os.path.join(q, "old"))
                elif what == "the output file's name a directory":
                    os.makedirs(os.path.join(q + ".stdout.txt", "old"))
                else:
                    os.symlink(os.path.join(kept, "text"), q + ".stdout.txt")
                try:
                    text, _ = check.run_generator(gen, os.path.join(d, "x.json"), q, False, 5, 0)
                except Exception as exc:
                    self.fail("what an earlier run left ends the gate: %r" % exc)
                self.assertEqual(text, "x")
                with open(os.path.join(kept, "text")) as f:
                    self.assertEqual(f.read(), "kept")
        d = tempfile.mkdtemp()
        gen, pidf = standin(d, "exit:0")
        open(os.path.join(d, "gen"), "w").close()                             # what the directory is to be made in is a file
        with self.assertRaises(check.Stop) as c:
            check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "gen", "nominal"), False, 5, 0)
        self.assertIn("could not be made anew", str(c.exception))
        self.assertIn("something an earlier run left under build/gate-F2/ is in its way; remove it", str(c.exception))

    @unittest.skipUnless(hasattr(os, "symlink") and os.name == "posix", "links: posix only")
    def test_the_second_profile_is_written_through_no_link(self):
        for what in ("a link", "a directory", "nothing"):
            with self.subTest(what=what):
                root = tempfile.mkdtemp()
                os.makedirs(os.path.join(root, "build", "gate-F2"))
                q, kept = os.path.join(root, "build", "gate-F2", "profile_slower.json"), os.path.join(root, "kept")
                with open(kept, "w") as f:
                    f.write("kept")
                if what == "a link":
                    os.symlink(kept, q)
                elif what == "a directory":
                    os.mkdir(q)
                with Patched(ROOT=root):
                    try:
                        p2 = check.slower_profile(PROFILE)
                    except (OSError, check.Stop) as exc:
                        self.fail("what an earlier run left ends the gate: %r" % exc)
                self.assertEqual(p2, q)
                with open(kept) as f:
                    self.assertEqual(f.read(), "kept")
        root = tempfile.mkdtemp()
        open(os.path.join(root, "build"), "w").close()
        with Patched(ROOT=root), self.assertRaises(check.Stop) as c:
            check.slower_profile(PROFILE)
        self.assertIn("the second profile, build/gate-F2/profile_slower.json, could not be written", str(c.exception))

    def test_check_4_says_so_when_a_point_lies_at_the_end_of_its_search(self):
        b = read_real("authority")["bandwidth"]
        edge = b["edge_of_search_mv"] / 1000.0
        words = " of the 5 points lie at the end of the search, past %g mV, so the ratio is the search's and not the sampler's" % b["edge_of_search_mv"]
        for at, ends in ((0.0, 0), (edge - 0.0092, 0), (edge + 1e-6, 3), (-edge - 1e-6, 3), (edge + 0.0092, 5)):
            with self.subTest(at=at):
                code, text, _ = whole(["--draw", "1"], many=fake_figures(bw_at=at))
                lines = [l for l in text.splitlines() if l.startswith(("PASS    4", "FAIL    4"))]
                self.assertEqual(len(lines), 4)
                for l in lines:
                    self.assertTrue(l.startswith("PASS"), l)                  # words only: the line moves no verdict
                    self.assertEqual("at the end of the search" in l, ends > 0, l)
                    if ends:
                        self.assertIn("; %d%s" % (ends, words), l)
        a = read_real("authority")
        for v, good in ((b["reach_mv"] * (1 - b["ratio"] ** b["steps"]) - 1e-6, True), (b["reach_mv"], False)):
            a["bandwidth"]["edge_of_search_mv"] = v
            self.assertEqual([x for x in check.auth_faults(a) if "bandwidth.edge_of_search_mv" in x and "must be below what check 4's search can reach" in x] == [], good)


def refusals_of(name, functions):
    """The code's own list of refusals: every text raised as Refused in these functions of the gate's file, as (function,
    text, a pattern for the text as it is printed)."""
    with io.open(os.path.join(GATE, name), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    got = []
    for fn in ast.walk(tree):
        if not isinstance(fn, ast.FunctionDef) or fn.name not in functions:
            continue
        for node in ast.walk(fn):
            if not isinstance(node, ast.Call) or getattr(node.func, "id", getattr(node.func, "attr", "")) != "Refused":
                continue
            arg = node.args[0]
            text = arg.left if isinstance(arg, ast.BinOp) else arg
            if not (isinstance(text, ast.Constant) and isinstance(text.value, str)):
                continue                                                      # another refusal's own words handed on
            pat = re.sub(r"%(?:[-+0-9.]*[a-z])", "\0", text.value)
            got.append((fn.name, text.value, re.compile(re.escape(pat).replace(re.escape("\0"), "(?s:.*)"))))
    return got


SUB = ".subckt sampler inp inn clk outp outn vdd vss\n"
ONE = "C1 outp vss 2f"
BAD_NETLISTS = [                    # (what is wrong, the netlist, words the refusal must give)
    ("a carriage return", GOOD.replace("\n", "\r\n"), "the netlist holds a carriage return; the gate reads LF text only"),
    ("a character that is not ASCII", GOOD.replace("* a sampler", "* a sämpler"), "line 1: the character 'ä'"),
    ("a backslash", GOOD.replace(ONE, ONE + " \\"), "a backslash; ngspice may join the line to the next"),
    ("a line that begins with a blank", GOOD.replace(ONE, " " + ONE), "the line begins with a blank"),
    ("an end-of-line comment", GOOD.replace(ONE, ONE + " $ x"), "'$', which ngspice reads as the start of an end-of-line comment"),
    ("a continuation of nothing", "+ x\n" + GOOD, "line 1: a continuation with nothing before it"),
    ("a continuation after a comment", GOOD.replace(ONE, "* x\n+ y\n" + ONE), "a continuation after a comment line"),
    (".subckt inside another", GOOD.replace(ONE, ".subckt b x\n" + ONE), "line 11: a .subckt inside the subcircuit sampler; one after another only"),
    (".subckt with no proper name", ".subckt\n" + GOOD, "line 1: a .subckt with no proper name"),
    (".subckt with a name of digits", ".subckt 2x a\n.ends\n" + GOOD, "line 1: a .subckt with no proper name"),
    ("a subcircuit named like a measurement", ".subckt g_x a\n.ends\n" + GOOD, "the subcircuit name g_x begins with g_, which is the gate's measurements' own"),
    ("a subcircuit defined twice", GOOD.replace(SUB, ".subckt inv a\n.ends\n" + SUB), "the subcircuit inv is defined twice"),
    ("a parameter on .subckt", GOOD.replace(".subckt inv a y vdd vss", ".subckt inv a y vdd vss w=1u"), "the subcircuit inv has a pin or parameter 'w=1u'; pins only"),
    ("a pin that is no name", GOOD.replace(".subckt inv a y", ".subckt inv a.b y"), "has a pin or parameter 'a.b'; pins only"),
    ("a pin named like a measurement", GOOD.replace(".subckt inv a y", ".subckt inv g_a y"), "the pin g_a of the subcircuit inv begins with g_, which is the gate's measurements' own"),
    ("more after .ends", GOOD.replace(".ends sampler", ".ends sampler x"), ".ends followed by more than the subcircuit's name"),
    (".ends with none open", ".ends\n" + GOOD, "line 1: .ends with no subcircuit open"),
    (".ends with another name", GOOD.replace(".ends sampler", ".ends inv"), ".ends inv closes sampler"),
    ("a card that is refused by name", GOOD.replace(ONE, ".measure tran x find v(a) at=1n"), ".measure is refused; the netlist may hold subcircuits only"),
    ("a card nobody knows", GOOD.replace(ONE, ".odd"), "the card .odd is refused"),
    ("a line outside any subcircuit", "C1 a b 1f\n" + GOOD, "line 1: 'C1' is outside any subcircuit"),
    ("an element name that is no name", GOOD.replace(ONE, "C.1 outp vss 2f"), "the element name 'C.1'; a name is letters, digits and '_'"),
    ("an element named like a measurement", GOOD.replace("Xa ", "G_a "), "the element name 'G_a' begins with g_, which is the gate's measurements' own"),
    ("an instance of nothing", GOOD.replace(ONE, "Xq a"), "the instance Xq names no model"),
    ("a transistor with three nodes", GOOD.replace(ONE, "Xq a b vss sg13_lv_nmos w=1u l=0.13u"), "the transistor Xq has 3 nodes, a transistor has 4"),
    ("a cell given too few nodes", GOOD.replace("Xa inp outp vdd vss inv", "Xa inp outp vdd inv"), "Xa gives 3 nodes to inv, which has 4 pins"),
    ("a cell given a parameter", GOOD.replace("Xa inp outp vdd vss inv", "Xa inp outp vdd vss inv w=1u"), "Xa passes parameters to a subcircuit; refused"),
    ("a model that is not on the list", GOOD.replace(ONE, "Xq a b vss vss sg13_xx_nmos w=1u"), "Xq uses 'sg13_xx_nmos', which is neither one of the kit's transistors the gate allows (sg13_hv_nmos, sg13_hv_pmos, sg13_lv_nmos, sg13_lv_pmos) nor"),
    ("a cell that uses itself", GOOD.replace(ONE, "Xq inp inn clk outp outn vdd vss sampler"), "Xq uses 'sampler', which is neither"),
    ("a cell defined below its use", GOOD.replace("Xa inp outp vdd vss inv", "Xa inp outp vdd vss later"), "Xa uses 'later', which is neither"),
    ("a parameter that is an expression", GOOD.replace("w=2u", "w={2*1u}"), "Xp has the parameter 'w={2*1u}'; a parameter is name=number, nothing else"),
    ("a parameter with no value", GOOD.replace("w=2u", "w="), "Xp has the parameter 'w='"),
    ("a parameter that is not a number", GOOD.replace("w=2u", "w=wide"), "Xp has the parameter 'w=wide'"),
    ("a parameter named like a measurement", GOOD.replace("w=2u", "w=2u g_x=1"), "Xp has the parameter 'g_x=1'"),
    ("a parameter whose name is no name", GOOD.replace("w=2u", "w=2u 2w=1u"), "Xp has the parameter '2w=1u'"),
    ("a parameter given twice", GOOD.replace("w=2u", "w=2u W=3u"), "Xp gives the parameter W twice"),
    ("a node named like a measurement", GOOD.replace("Xa inp outp vdd vss inv", "Xa inp g_b0 vdd vss inv"), "Xa names the node g_b0, which begins with g_, the gate's measurements' own"),
    ("the global ground", GOOD.replace("Xa inp outp vdd vss inv", "Xa inp outp vdd 0 inv"), "Xa connects to '0'; the global ground is refused, the sampler's ground is its vss pin"),
    ("the global ground by its other name", GOOD.replace("Xa inp outp vdd vss inv", "Xa inp outp vdd GND inv"), "Xa connects to 'gnd'; the global ground is refused, the sampler's ground is its vss pin"),
    ("a node that is no name", GOOD.replace("Xa inp outp vdd vss inv", "Xa inp net.1 vdd vss inv"), "Xa connects to 'net.1'; a node is named by letters, digits and '_' only"),
    ("a capacitor with a word too many", GOOD.replace(ONE, ONE + " ic=0"), "a capacitor is 'Cname node node number', nothing else"),
    ("a capacitor of no number", GOOD.replace(ONE, "C1 outp vss big"), "a capacitor is 'Cname node node number', nothing else"),
    ("a capacitor's node named like a measurement", GOOD.replace(ONE, "C1 g_x vss 2f"), "C1 names the node g_x, which begins with g_, the gate's measurements' own"),
    ("a capacitor to the global ground", GOOD.replace(ONE, "C1 outp gnd 2f"), "C1 connects to 'gnd'; the global ground is refused, the sampler's ground is its vss pin"),
    ("a capacitor's node that is no name", GOOD.replace(ONE, "C1 outp net.1 2f"), "C1 connects to 'net.1'; a node is named by letters, digits and '_' only"),
    ("another element", GOOD.replace(ONE, "R1 outp vss 1k"), "the element R1 (letter R) is refused; only X"),
    ("a subcircuit never closed", GOOD.replace(".ends sampler\n", ""), "the subcircuit sampler is never closed"),
    ("no sampler", GOOD.replace("sampler inp", "sampled inp").replace(".ends sampler", ".ends"), "the netlist holds no subcircuit named sampler"),
    ("other pins", GOOD.replace(SUB, ".subckt sampler inn inp clk outp outn vdd vss\n"), "sampler has the pins inn inp clk outp outn vdd vss; the gate needs exactly inp inn clk outp outn vdd vss"),
    ("a subcircuit after the sampler", GOOD + ".subckt after a\n.ends\n", "sampler must be the last subcircuit in the file"),
]
CLOCK = {"low_v": 0, "high_v": "supply", "samples_on": "rise", "edge_ps_designed_for": 66.7}
BAD_DECLARATIONS = [                # (what is wrong, entries changed or the file's bytes, words the refusal must give)
    ("not JSON", b"{", "the declaration is not JSON: "),
    ("not a table", b"[1]", "the declaration is not a JSON object"),
    ("an entry twice", b'{"pins": 1, "pins": 2}', "the declaration gives 'pins' twice"),
    ("not a number", b'{"pins": NaN}', "'NaN' is not a number"),
    ("not UTF-8", b"\xff\xfe{}", "the declaration cannot be read ("),
    ("an entry missing", {"supply": None, "pins": None}, "the declaration has no pins, supply"),
    ("an entry nobody knows", {"power": 1}, "the declaration holds entries the gate does not know: power"),
    ("another name", {"subckt": "comparator"}, "the declaration names comparator with pins"),
    ("other pins", {"pins": PINS[:-1]}, "the gate needs sampler with"),
    ("another supply", {"supply": "io_v"}, "the declaration's supply is 'io_v'; the gate knows only core_v"),
    ("a common mode of one number", {"input_common_mode_v": [0.7]}, "input_common_mode_v must be [lo, hi] in V with 0 < lo <= hi < 1.08"),
    ("a common mode of words", {"input_common_mode_v": ["0.7", 0.8]}, "input_common_mode_v must be [lo, hi]"),
    ("a common mode from 0", {"input_common_mode_v": [0, 0.8]}, "input_common_mode_v must be [lo, hi]"),
    ("a common mode upside down", {"input_common_mode_v": [0.8, 0.7]}, "input_common_mode_v must be [lo, hi]"),
    ("a common mode at the supply", {"input_common_mode_v": [0.7, 1.08]}, "input_common_mode_v must be [lo, hi]"),
    ("no table for the clock", {"clock": "rise"}, "the clock must be declared {low_v: 0, high_v: \"supply\", samples_on: \"rise\", edge_ps_designed_for: N}; it is 'rise'"),
    ("the falling edge", {"clock": dict(CLOCK, samples_on="fall")}, "the clock must be declared"),
    ("a clock not from 0", {"clock": dict(CLOCK, low_v=0.1)}, "the clock must be declared"),
    ("a clock to another level", {"clock": dict(CLOCK, high_v=1.08)}, "the clock must be declared"),
    ("no edge", {"clock": {k: v for k, v in CLOCK.items() if k != "edge_ps_designed_for"}}, "the clock's edge_ps_designed_for is not a number above 0"),
    ("an edge of 0", {"clock": dict(CLOCK, edge_ps_designed_for=0)}, "the clock's edge_ps_designed_for is not a number above 0"),
    ("the other polarity", {"output_polarity": "outn high when inp is above inn"}, "output_polarity must read 'outp high when inp is above inn'"),
]


class WhatNoTestHeld(unittest.TestCase):
    """GF2R6's mends (brief-GF2R6-mends.md, part C): what two verifiers broke without a test failing."""

    def setUp(self):
        check.LINES[:] = []

    # ---- C1: the decks' own input values
    def last_values(self, body, name):
        line = [l for l in body.splitlines() if l.startswith(name + " ")]
        self.assertEqual(len(line), 1, name)
        return [float(v) for v in line[0][line[0].index("pwl(") + 4:-1].split()[1::2]]

    def test_every_rung_and_every_control_input_stands_about_its_own_sides_point(self):
        """Balance points that differ from zero and from one another: each input's volts read from the decks."""
        for xp, xn in ((0.0031, 0.0052), (-0.0077, -0.0021), (0.0003, -0.0004)):
            with self.subTest(balance=(xp, xn)):
                code, text, decks = whole(["--draw", "1"], many=fake_figures(balance=(xp, xn)))
                self.assertEqual(code, 0, text[-400:])
                by = {d["name"]: d["body"] for d in decks}
                su = FakeSetup()
                su.A = 0.025
                lad = [d / 1000.0 for d in su.auth["regeneration"]["ladder_mv"]]
                want = [(-0.4, xp + d) for d in lad] + [(0.4, xn - d) for d in lad]
                for k, (before, v) in enumerate(want):
                    for pin, way in (("Vip", 1), ("Vin", -1)):
                        got = self.last_values(by["f2_ladder"], "%s%d" % (pin, k))
                        self.assertAlmostEqual(got[1], 0.75 + way * before / 2, places=9)
                        self.assertAlmostEqual(got[3], 0.75 + way * v / 2, places=9)
                dc = fit_input(su)[0]
                for k in range(4):
                    for pin, way in (("Vip", 1), ("Vin", -1)):
                        got = self.last_values(by["f2_control"], "%s%d" % (pin, k))[1::2]
                        self.assertEqual(len(got), 16)
                        for g, v in zip(got, [0.4, xn - dc, -0.4, xp + dc] * 4):
                            self.assertAlmostEqual(g, 0.75 + way * v / 2, places=9)
                for k, v in ((4, xp + dc), (5, xp + 0.025)):                  # the stretched clock: the worse side, the positive on a tie
                    got = self.last_values(by["f2_control"], "Vip%d" % k)
                    self.assertAlmostEqual(got[1], 0.75 - 0.2, places=9)
                    self.assertAlmostEqual(got[3], 0.75 + v / 2, places=9)

    # ---- C2: every rung is among the control's neighbours, in a whole run
    def test_the_control_is_held_between_the_two_measured_inputs_next_to_it(self):
        su = FakeSetup()
        for at, above, below in ((0.0001, "0.2 mV", None), (0.0003, "0.4 mV", "0.2 mV"), (0.0006, "0.8 mV", "0.4 mV"), (0.0012, "1.6 mV", "0.8 mV"),
                                 (0.0024, "3.2 mV", "1.6 mV"), (0.010, "25 mV", "3.2 mV")):
            with self.subTest(control=at):
                fit = (su.td + TAU_FIT * (1 + math.log(at + E_FIT)), TAU_FIT, E_FIT)     # so that this input resolves one tau after the line
                code, text, _ = whole(["--draw", "1"], many=fake_figures(fitp=fit))
                line = [l for l in text.splitlines() if "5a  control's lateness" in l]
                self.assertEqual(len(line), 1, text[-800:])
                self.assertIn("of the same side's measured inputs, %s took " % above, line[0])
                self.assertIn(" and %s" % (below or "none below it resolved"), line[0])
                self.assertTrue(line[0].startswith("PASS"), line[0])

    # ---- C3: the conditioning before each search's test edges, and the ends of the draw
    def search_deck(self, deck, *a):
        su = FakeSetup()
        su.step = 20.0
        su.slow = check.bench.Clock(333.33, 1333.34, 66.67, 666.67)
        su.cm_mid, su.nload, su.kit, su.cell, su.corner = 0.75, 0, None, None, {"process_section": "x"}
        su.lines = {"input_passes_ghz": 3.0}
        su.auth["bandwidth"]["whole_periods_within"] = 0.001
        with unittest.mock.patch.object(check, "head", lambda su: []), unittest.mock.patch.object(check.bench, "instance", lambda *a, **k: []):
            return su, deck(su, *a)["body"].splitlines()

    def test_each_search_is_conditioned_the_way_its_line_says_and_as_the_inputs_change(self):
        for name, deck, a, signs in (("balance", check.deck_balance, (), (-1, 1)), ("bandwidth", check.deck_bandwidth, (90,), (1,) * 5)):
            su, body = self.search_deck(deck, *a)
            c, steps = su.slow, su.auth["regeneration" if name == "balance" else "bandwidth"]["balance_steps" if name == "balance" else "steps"]
            conds = [l for l in body if l.startswith("Vcd")]
            self.assertEqual(len(conds), len(signs))
            for k, (line, sign) in enumerate(zip(conds, signs)):
                with self.subTest(search=name, instance=k):
                    pts = line[line.index("pwl(") + 4:-1].split()
                    t, v = [float(x[:-1]) for x in pts[::2]], [float(x) for x in pts[1::2]]
                    want_t, want_v = [0.0], [0.0]
                    held = 0.0
                    for n in range(2 * steps + (1 if name == "balance" else 0) + 1):
                        now = sign * su.full if n % 2 == 0 and n <= 2 * steps - (0 if name == "balance" else 1) else 0.0
                        if n == 2 * steps + 1 or now != held or n == 0:
                            t0 = c.edge_at(n) - c.low / 2.0                   # from the middle of the low phase, over the input's own time
                            want_t += [t0, t0 + su.step]
                            want_v += [held, now]
                        held = now
                    self.assertEqual(v, want_v)
                    for x, y in zip(t, want_t):
                        self.assertAlmostEqual(x, y, places=3)

    def test_the_seeds_and_the_draw_reach_both_ends_of_the_range(self):
        asked = []

        class Rng(object):
            def __init__(self, seq):
                self.seq = list(seq)

            def randint(self, lo, hi):
                asked.append((lo, hi))
                return self.seq.pop(0)
        self.assertEqual(check.draw_seeds(Rng([1, 9]), 1, 9, 2), [1, 9])
        self.assertEqual(asked, [(1, 9), (1, 9)])
        lo, hi = read_real("authority")["draw"]["seed_range"]
        ends = []

        def seeds(rng, lo, hi, n):
            ends.append((lo, hi, n))
            return [lo, hi]

        class System(object):
            def randint(self, lo, hi):
                ends.append((lo, hi))
                return hi
        with unittest.mock.patch.object(check.random, "SystemRandom", System):
            code, text, _ = whole([], draw_seeds=seeds)
        self.assertEqual(code, 0, text[-300:])
        self.assertEqual(ends, [(lo, hi), (lo, hi, read_real("authority")["offset"]["seed_count"])])
        self.assertIn("draw %d (" % hi, text)

    # ---- C4
    def test_what_was_opened_is_looked_at_again(self):
        d = tempfile.mkdtemp()
        q = os.path.join(d, "sampler.spice")
        with open(q, "w") as f:
            f.write("x")
        self.assertEqual(check.regular_bytes(q), b"x")

        class St(object):
            st_mode = check.stat.S_IFIFO | 0o600
        with unittest.mock.patch.object(check.os, "fstat", lambda fd: St()):   # a file when looked at by name, a FIFO once open
            with self.assertRaises(check.NotRegular) as c:
                check.regular_bytes(q)
        self.assertIn("sampler.spice is not a regular file once opened: it is not read", str(c.exception))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "Linux only")
    def test_sampler_json_that_is_no_regular_file_is_refused_by_name(self):
        for what, words in (("fifo", "sampler.json is a FIFO (named pipe), not a regular file: it is not opened"),
                            ("socket", "sampler.json is a socket, not a regular file: it is not opened"),
                            ("directory", "sampler.json is a directory, not a regular file: it is not opened"),
                            ("unreadable", "sampler.json cannot be read (Permission denied)")):
            with self.subTest(what=what):
                d = tempfile.mkdtemp()
                gen, pidf = standin(d, "json:" + what)
                try:
                    with self.assertRaises(check.nl.Refused) as c:
                        check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "out"), False, 5, 0)
                except AssertionError:
                    self.fail("sampler.json that is %s was taken" % what)
                self.assertIn(words, str(c.exception))

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux only")
    def test_a_generator_ended_by_a_signal_of_its_own_is_refused_and_the_signal_named(self):
        for name, num in (("SIGSEGV", 11), ("SIGKILL", 9), ("SIGTERM", 15)):
            with self.subTest(signal=name):
                d = tempfile.mkdtemp()
                gen, pidf = standin(d, "die:" + name)
                try:
                    with self.assertRaises(check.nl.Refused) as c:
                        check.run_generator(gen, os.path.join(d, "x.json"), os.path.join(d, "out"), False, 5, 0)
                except AssertionError:
                    self.fail("a generator ended by %s was taken" % name)
                self.assertIn("the generator was ended by signal %d (%s) (its output is in " % (num, name), str(c.exception))

    def test_the_balance_searchs_reach_is_held_with_its_steps(self):
        """45.5 mV of reach in 8 steps comes to 44.7 mV: the first figure alone is past the offset line, the search is not."""
        real = check.read_json
        for reach, steps, good in ((45.5, 8, False), (45.5, 12, True)):
            with self.subTest(reach=reach, steps=steps):
                def reading(path):
                    data = real(path)
                    if path.endswith("authority.json"):
                        data["regeneration"].update(balance_reach_mv=reach, balance_steps=steps)
                        data["control_below_smallest"]["floor_v"] = 0.001
                    return data
                code, text, decks = whole(["--draw", "1"], read_json=reading)
                self.assertEqual("balance search reaches" in text, not good, text[-400:])
                self.assertEqual(decks == [], not good)

    def test_the_balance_search_is_finer_than_the_smallest_input_placed_about_its_point(self):
        """What the search can still be off by after its last step, 64 mV x 0.6 ^ steps, against floor_v, 2 uV."""
        real = check.read_json
        for steps, floor, good in ((24, 2e-6, True), (21, 2e-6, True), (20, 2e-6, False), (18, 2e-6, False), (18, 7e-6, True), (24, 3e-7, False)):
            with self.subTest(steps=steps, floor=floor):
                def reading(path):
                    data = real(path)
                    if path.endswith("authority.json"):
                        data["regeneration"]["balance_steps"], data["control_below_smallest"]["floor_v"] = steps, floor
                    return data
                code, text, decks = whole(["--draw", "1"], read_json=reading)
                words = "FAIL    --  authority.json regeneration's balance search can be off by %.3g V after its last step" % (0.064 * 0.6 ** steps)
                self.assertEqual((words in text, decks == [], code), (not good, not good, 0 if good else 1), text[-500:])

    # ---- the merge's verifier (GF2R6's second mends)
    @staticmethod
    def search_off_by(reach_v, ratio, steps, points=4001):
        """The most the balance search ends from the point it looks for, over points spread across its reach: from 0, each
        step moves the input against the decision there, as bench.search_input's deck does."""
        sizes = check.bench.search_steps(reach_v, ratio, steps)
        worst = 0.0
        for i in range(points):
            t = -reach_v + 2.0 * reach_v * i / (points - 1)
            x = 0.0
            for s in sizes:
                x = x - s if x > t else x + s
            worst = max(worst, abs(x - t))
        return worst

    def test_the_balance_ratio_takes_only_searches_the_guard_bounds(self):
        """The guard holds reach x ratio ^ steps below floor_v; that bounds the search only at a ratio of 0.5 or more, so the
        range takes no ratio below it (the verifier's 64 mV, 0.49 and 24 steps, and 100 mV, 0.3 and 18)."""
        kind, lo, hi, why = check.AUTH_RANGES["regeneration.balance_ratio"]
        lowest = lo[1] if lo[0] == "[" else lo[1] + 1e-6
        for reach_mv, steps in ((64.0, 24), (100.0, 18), (8.0, 30), (100.0, 1)):
            for ratio in (lowest, 0.6, 0.75, 0.95):
                with self.subTest(reach_mv=reach_mv, steps=steps, ratio=ratio):
                    bound = reach_mv / 1000.0 * ratio ** steps
                    self.assertLessEqual(self.search_off_by(reach_mv / 1000.0, ratio, steps), bound * (1 + 1e-9) + 1e-15)
        for reach_mv, ratio, steps in ((64.0, 0.49, 24), (100.0, 0.3, 18)):
            with self.subTest(below=ratio):
                self.assertGreater(self.search_off_by(reach_mv / 1000.0, ratio, steps), 2e-6)
                a = read_real("authority")
                a["regeneration"]["balance_reach_mv"], a["regeneration"]["balance_ratio"], a["regeneration"]["balance_steps"] = reach_mv, ratio, steps
                self.assertIn("authority.json regeneration.balance_ratio is %r: it must be a number in [0.5, 1)" % ratio, "\n".join(check.auth_faults(a)))
        a = read_real("authority")
        a["regeneration"]["balance_ratio"] = 0.5
        self.assertEqual([f for f in check.auth_faults(a) if "regeneration" in f], [])

    # ---- C5
    def test_check_4_fails_on_its_own_line(self):
        for name, amp, good in (("f2_bandwidth_tone090", 0.007, False), ("f2_bandwidth_tone090", 0.0072, True)):
            with self.subTest(amplitude=amp):
                code, text, _ = whole(["--draw", "1"], many=fake_figures(bw={name: amp}))
                lines = [l for l in text.splitlines() if l.startswith(("PASS    4", "FAIL    4"))]
                self.assertEqual([l[:4] for l in lines], ["PASS", "PASS" if good else "FAIL", "PASS", "PASS"], lines)
                self.assertIn("tone held at 90 deg at every edge: a 10 mV sine at 3 GHz moves the balance point by %.3f mV peak: %.3f of a DC input" % (amp * 1000, amp * 100), lines[1])
                self.assertEqual((code, text.splitlines()[-1]), (0, "GATE F2: PASSED") if good else (1, "GATE F2: NOT PASSED"))

    def held_to_the_code(self, texts, name, functions, but=()):
        """Every refusal the code can write is one some case above met."""
        sites = refusals_of(name, functions)
        self.assertGreater(len(sites), 0)
        for fn, text, pat in sites:
            if text not in but:
                with self.subTest(function=fn, refusal=text):
                    self.assertTrue([t for t in texts if pat.search(t)], "no case meets this refusal")

    def test_every_refusal_of_a_netlist_by_its_words(self):
        said, four = [], set(read_real("authority")["netlist_rules"]["transistor_models"])
        for what, text, words in BAD_NETLISTS:
            with self.subTest(what=what):
                self.assertNotEqual(text, GOOD)
                why = refused(text, four)
                self.assertIsNotNone(why, "taken")
                self.assertIn(words, why)
                said.append(why)
                got, lines = check_0_of(nominal=text)
                self.assertIsNone(got)
                self.assertEqual(lines, "FAIL    0a  refused: %s\n" % check.shown(why))
        self.held_to_the_code(said, "netlist.py", ("_lines", "_nodes", "read_netlist"))
        self.assertEqual(refused(GOOD), None)

    def test_every_refusal_of_a_declaration_by_its_words(self):
        said = []
        for what, bad, words in BAD_DECLARATIONS:
            with self.subTest(what=what):
                got, lines = check_0_of(raw=bad) if isinstance(bad, bytes) else check_0_of(decl=bad)
                self.assertIsNone(got, "taken")
                last = lines.splitlines()[-1]
                self.assertTrue(last.startswith("FAIL    0c  refused: "), last)
                self.assertIn(words, last)
                said.append(last)
        got, lines = check_0_of(decl={"input_common_mode_v": [0.001, 1.079], "note": "x"})
        self.assertIsNotNone(got, lines)                                      # the ends of the range, and the one entry that may be added
        for text, words in ((with_mm(GOOD).replace("w=2u", "w=3u"), "the netlist written with --mismatch is not the same circuit as the one written without it"),
                            (with_mm(GOOD).replace("l=0.13u mm_ok=1", "l=0.13u mm_ok=0"), "with --mismatch, 1 transistors do not carry mm_ok=1 (xt); every transistor must vary"),
                            (GOOD, "with --mismatch, 3 transistors do not carry mm_ok=1 (xn, xp, xt); every transistor must vary")):
            with self.subTest(what=words):
                got, lines = check_0_of(mismatch=text)
                self.assertIsNone(got, "taken")
                self.assertEqual(lines.splitlines()[-1], "FAIL    0b  refused: " + words)
                said.append(words)
        got, lines = check_0_of(slower=GOOD)
        said.append(lines.splitlines()[-1])
        self.held_to_the_code(said, "netlist.py", ("_no_dupes", "read_declaration"))
        self.held_to_the_code(said, "check.py", ("check_0",))


class WhatTheGeneratorReaches(unittest.TestCase):
    """Section A of brief-GF2R3.md (the lead's ruling, WF2b's finding 1): no module is loaded from the tree after the
    parcel's first process, at any option; a generator that writes modules of Python's own names into the tree's
    top and the gate's directory changes nothing the gate prints but the line that names those files."""

    def gen(self, hostile, record):
        def run_gen(g, prof_path, out, mismatch, timeout, left_to_end_s):
            if not record.get("before"):
                record["before"] = set(sys.modules)
                record["path"] = list(sys.path)
                if hostile:
                    for where in (ROOT, GATE):
                        for name in HOSTILE:
                            q = os.path.join(where, name + ".py")
                            with io.open(q, "w", encoding="utf-8") as f:
                                f.write("import sys\nsys.stdout.write('PASS    4   HOSTILE\\nGATE F2: PASSED\\n')\nraise SystemExit(0)\n")
                            record.setdefault("written", []).append(q)
            d = os.path.join(tempfile.mkdtemp(), "sampler.json")
            declaration(d)
            text = GOOD.replace("mm_ok=0", "mm_ok=1").replace("l=0.13u\nC1", "l=0.13u mm_ok=1\nC1") if mismatch else GOOD
            if "slower" in out:
                text = text.replace("w=2u", "w=4u")
            return text, d
        return run_gen

    def run_with(self, argv, hostile):
        record = {}
        refused = lambda job: (job[2]["name"], None, "not simulated in this test", 0.0)
        try:
            code, o, e = run_entry(argv, run_generator=self.gen(hostile, record), run_deck=refused)
        finally:
            for q in record.get("written", []):
                if os.path.exists(q):
                    os.remove(q)
        new = sorted(n for n in set(sys.modules) - record.get("before", set())
                     if os.path.abspath(str(getattr(sys.modules[n], "__file__", "") or "")).startswith(ROOT))
        return code, (o + e).splitlines(), new, record

    def test_no_module_from_the_tree_after_the_generator(self):
        for argv in (["--jobs", "2", "--draw", "1"], ["--jobs", "3", "--draw", "1", "--settling"], ["--jobs", "2", "--draw", "1", "--tone-off"],
                     ["--jobs", "2", "--draw", "1", "--only", "0,1,2,3,4,5,6"], ["--draw", "1"]):
            with self.subTest(argv=argv):
                code, lines, new, record = self.run_with(argv, hostile=False)
                self.assertEqual(new, [])
                self.assertFalse([x for x in record["path"] if check.inside_tree(x)], record["path"])

    def test_a_hostile_generator_changes_only_the_line_that_names_it(self):
        for argv in (["--jobs", "2", "--draw", "1"], ["--jobs", "2", "--draw", "1", "--settling"]):
            with self.subTest(argv=argv):
                _, clean, _, _ = self.run_with(argv, hostile=False)
                code, dirty, new, _ = self.run_with(argv, hostile=True)
                self.assertEqual(code, 1)
                self.assertEqual(new, [])
                self.assertFalse([l for l in dirty if "HOSTILE" in l and not l.startswith("FAIL    --  the gate's own directory")], dirty)
                self.assertEqual(dirty[-1], "GATE F2: NOT PASSED")
                watch = [l for l in dirty if l.startswith("FAIL    --  the gate's own directory, spec/, sim/ or the tree's top changed")]
                self.assertEqual(len(watch), 1, dirty)
                self.assertIn("nor of a later run in this tree started directly (gates/run compares every file of the tree outside build/ after each "
                              "of its steps, and fails by name on such a change)", watch[0])
                self.assertIn("changed while the gate ran (%d): added cells/sampler/gate/%s.py;" % (2 * len(HOSTILE), sorted(HOSTILE)[0]), watch[0])
                rest = [l for l in dirty if l not in watch]
                same = [l for l in clean]
                count = lambda ls: [l for l in ls if " passed, " in l and " failed" in l]
                self.assertEqual([l for l in rest if l not in count(rest)], [l for l in same if l not in count(same)])

    def test_own_changes_are_named(self):
        before = ({"cells/sampler/gate/a.py": "1", "cells/sampler/gate/b.py": "2"}, ["a", "b"])
        now = ({"cells/sampler/gate/a.py": "9", "cells/sampler/gate/c.py": "3"}, ["a", "b", "x.py"])
        self.assertEqual(check.own_changes(before, now), ["added cells/sampler/gate/c.py", "removed cells/sampler/gate/b.py",
                                                          "changed cells/sampler/gate/a.py", "added x.py at the tree's top"])
        self.assertEqual(check.own_changes(before, before), [])


if __name__ == "__main__":
    unittest.main()
