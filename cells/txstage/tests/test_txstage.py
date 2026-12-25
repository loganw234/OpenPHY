"""CT1's tests of the output stage's generator (parcel F3). From the tree's top, in the image:

    python3 -I -B -m unittest discover -s cells/txstage/tests -t .

Each test's cases stand one a row in a table at its top. Where a test is named for a range or a bound, its rows
hold, for each bound of each element it names, a case at the bound and one on each side of it; a row the element
cannot stand alone is named where it is left out (in the range test of check(): the bit's predriver 3 pair at 0.15
and 0.151 um and the bit's neutralising capacitor at 0.01 and 0.011 fF, where check() refuses the bit before's, f
times them, first; and the bit before's neutralising capacitor about its upper bound, where the bit's, 1/f times
it, is over first). A row at a bound sets the element, as check() sees it, to the bound exactly. Where the bound
was found by bisection (the method's two edges on a slower or faster kit) the rows hold the bisected figure and 0.1
percent each side, and the figure itself is good to its five decimals. An accepting row that ends in an error fails
the test by its own assertion. screen.py is CT1's own reading of gate F3's README's netlist rules, not the gate's
screen. The tests read nothing under the gate's directory. The held-still test needs the simulator (the image has
it); it is skipped, and says so, where there is none.
"""
import copy
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CELL = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(CELL))
for _p in (HERE, CELL, ROOT):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from spec import profile as profile_mod   # noqa: E402
from sim import kits                      # noqa: E402
import screen                             # noqa: E402
import sizing                             # noqa: E402
import txstage                            # noqa: E402

PROFILE = os.path.join(ROOT, "profiles", "ihp-sg13g2.json")
GENERATOR = os.path.join(CELL, "generate.py")
DESIGN_TABLE = os.path.join(CELL, "design", "sizes_m.json")
SLOW_EDGE = 1.59613             # the first delay factor the method refuses, by bisection to five decimals (README)
FAST_EDGE = 0.67844             # the fastest delay factor the method sizes, the same way (README)


def slower_profile(factor, folder):
    """The profile with every gate and chain delay times factor, written into folder."""
    with io.open(PROFILE, encoding="utf-8") as f:
        d = json.load(f)
    for key in ("gate_delay_ps", "chain_delay_ps"):
        for c in d[key]:
            if isinstance(d[key][c], dict) and "value" in d[key][c]:
                d[key][c]["value"] *= factor
    path = os.path.join(folder, "profile_x%g.json" % factor)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f)
    return path


def generate(profile, out):
    t0 = time.time()
    r = subprocess.run([sys.executable, "-I", "-B", GENERATOR, "--profile", profile, "--out", out],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=600)
    return r, time.time() - t0


def netlist_of(s):
    return txstage.build(copy.deepcopy(s), "ihp-sg13g2", kits.transistor)[0]


def lines_of(text, first):
    return [l for l in text.split("\n") if l.split(" ", 1)[0] == first]


def table():
    return sizing.size(profile_mod.load(PROFILE), sizing.load_data())


def written(text):
    """The values a netlist writes, as the writer formats them: widths and lengths (um, per device written),
    resistors (ohm) and capacitors (F), each a set of texts."""
    xs = [l.split() for l in text.split("\n") if l.startswith("X")]
    return {"um": {p[2:-1] for x in xs for p in x if p.startswith("w=")},
            "l": {p[2:-1] for x in xs for p in x if p.startswith("l=")},
            "ohm": {l.split()[3] for l in text.split("\n") if l.startswith("R")},
            "farad": {l.split()[3] for l in text.split("\n") if l.startswith("C")}}


def listed(s):
    """The same values from check()'s lists (sizing.resistors, widths, lengths, capacitors), one an element of the
    lists, as the writer would write them: a width over 1 mm as equal parts, a hold as equal parts of at most
    10 pF."""
    def parts(x, most):
        return max(1, int(math.ceil(x / most - 1e-9)))
    return {"um": ["%.4g" % float("%.4g" % (w / parts(w, txstage.DEVICE_UM))) for _, w in sizing.widths(s)],
            "l": ["%.4g" % x for _, x in sizing.lengths(s)],
            "ohm": ["%.6g" % x for _, x in sizing.resistors(s)],
            "farad": ["%.6g" % (c / (parts(c, txstage.CAP_MAX_F) if split else 1))
                      for _, c, split in sizing.capacitors(s)]}


NOT_WRITTEN = ("tau_ps", "load_ff")      # figures of the table that build() writes into no line (scaled() copies them)


def moved(s):
    """s with every float of the table moved by a factor of its own (1.0137, 1.0274, ... in the order of the keys),
    but for the keys that begin with "_" and those of NOT_WRITTEN, so that no two elements share a value by the
    table's design (on the method's table the bias diode and the bit's data pair are both 20 um, the bit's two
    switches of each branch 60 um and the bit before's 14.96 um, the back termination and the data supply's
    low-pass 50 ohm, and the two holds' parts 1e-11 F). A whole number would be left as it is; the method's table
    holds none."""
    s = copy.deepcopy(s)
    k = [0]

    def walk(d):
        for key in sorted(d) if isinstance(d, dict) else range(len(d)):
            if isinstance(key, str) and (key.startswith("_") or key in NOT_WRITTEN):
                continue
            v = d[key]
            if isinstance(v, (dict, list)):
                walk(v)
            elif isinstance(v, float):
                k[0] += 1
                d[key] = v * (1.0 + 0.0137 * k[0])
    walk(s)
    return s


def element(s, kind, name):
    """The value check() holds for the element name of the list kind ("widths", "resistors", ...)."""
    for item in getattr(sizing, kind)(s):
        if item[0] == name:
            return item[1]
    raise KeyError(name)


def put_exactly(s, path, kind, name, target):
    """Set the table's figure at path (dotted) so that the element name of the list kind is target exactly, as
    check() computes it; False where no figure gives it."""
    keys, d = path.split("."), s
    for key in keys[:-1]:
        d = d[int(key)] if isinstance(d, list) else d[key]
    d[keys[-1]] = 1.0
    x = target / element(s, kind, name)
    for _ in range(64):
        d[keys[-1]] = x
        got = element(s, kind, name)
        if got == target or (math.isnan(got) and math.isnan(target)):
            return True
        x = math.nextafter(x, math.inf if got < target else -math.inf)
    return False


class Screen(unittest.TestCase):
    """CT1's reading of the rules (screen.py) on one-line netlists: it must see what the tests rely on it to see."""

    @staticmethod
    def one(line):
        return "\n".join([".subckt txstage " + screen.PINS, line, ".ends txstage"]) + "\n"

    def rows(self, rows):
        for line, ok in rows:
            with self.subTest(line=line):
                self.assertEqual(screen.problems(self.one(line)) == [], ok, screen.problems(self.one(line)))

    def test_resistance_range(self):
        self.rows([("R1 a b 0.999", False), ("R1 a b 1", True), ("R1 a b 1.001", True),
                   ("R1 a b 999999", True), ("R1 a b 1e6", True), ("R1 a b 1000001", False)])

    def test_capacitance_range(self):
        self.rows([("C1 a b 0.0099f", False), ("C1 a b 0.01f", True), ("C1 a b 0.011f", True),
                   ("C1 a b 9.99p", True), ("C1 a b 10p", True), ("C1 a b 10.01p", False)])

    def test_low_voltage_finger(self):
        x = "X1 a b c vss sg13_lv_nmos w=%s l=0.13u ng=1"
        self.rows([(x % "0.149u", False), (x % "0.15u", True), (x % "0.151u", True),
                   (x % "9.99u", True), (x % "10u", True), (x % "10.01u", False)])

    def test_low_voltage_whole_width(self):
        x = "X1 a b c vss sg13_lv_nmos w=%s l=0.13u ng=200"
        self.rows([(x % "999.9u", True), (x % "1000u", True), (x % "1000.1u", False)])

    def test_low_voltage_length(self):
        x = "X1 a b c vss sg13_lv_nmos w=1u l=%s ng=1"
        self.rows([(x % "0.129u", False), (x % "0.13u", True), (x % "0.131u", True),
                   (x % "9.99u", True), (x % "10u", True), (x % "10.01u", False)])

    def test_line_form(self):
        self.rows([("X1 a b c vss sg13_lv_nmos w=10u l=0.13u ng=2", True),
                   ("X1 a b c vss sg13_lv_nmos w=10um l=0.13u ng=2", False),
                   ("R1 a b 50 ", False), ("R1 a  b 50", False), ("R1 a 0 50", False), ("R1 a gnd 50", False),
                   ("B1 a vss I=1m", False), ("V1 a vss dc 1", False),
                   ("X1 a b c vss sg13_lv_nmos w=1u l=0.13u ng=1 foo=1", False)])

    def said(self, rows):
        """rows of (lines, a word the problems must hold, or None for none at all)."""
        for line, word in rows:
            with self.subTest(line=line):
                got = screen.problems(self.one(line))
                if word is None:
                    self.assertEqual(got, [])
                else:
                    self.assertTrue(any(word in g for g in got), got)

    def test_whole_numbers(self):
        x = "X1 a b c vss sg13_lv_nmos w=1u l=0.13u %s"
        r = "X1 a b vss rppd w=1u l=1u %s"
        self.said([(x % "ng=2", None), (x % "ng=2.5", "is not whole"), (x % "ng=-1", "is not whole"),
                   (x % "ng=1 m=1", None), (x % "ng=1 m=1.0", "is not whole"),
                   (r % "b=1", None), (r % "b=0.5", "is not whole"),
                   (x % "ng=1 mm_ok=0.5", "is not whole")])

    def test_mm_ok_is_0_or_1(self):
        x = "X1 a b c vss sg13_lv_nmos w=1u l=0.13u ng=1 mm_ok=%s"
        self.said([(x % "0", None), (x % "1", None), (x % "2", "mm_ok=2")])

    def test_names_nodes_continuations_and_parameters(self):
        x = "X1 a b c vss sg13_lv_nmos w=1u l=0.13u ng=1"
        self.said([("R1 a b 50\nR2 a b 50", None), ("R1 a b 50\nR1 c d 50", "written twice"),
                   ("R1 a b 50\nr1 c d 50", "written twice"),
                   (x + "\n+ m=1", "a continuation line"),
                   ("X1 a b vss sg13_lv_nmos w=1u l=0.13u ng=1", "takes 4 nodes"),
                   ("X1 a b c d vss sg13_lv_nmos w=1u l=0.13u ng=1", "takes 4 nodes"),
                   ("X1 a b c vss sg13_lv_nmos w=1u l=0.13u ng=1 w=1u", "w given twice")])


class Generator(unittest.TestCase):
    """The generator as the gate calls it."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="ct1_txstage_")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def tree(self):
        out = {}
        for top, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in (".git", "build")]
            for name in files:
                p = os.path.join(top, name)
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                out[p] = (st.st_size, st.st_mtime)
        return out

    def test_runs_in_time_and_writes_only_its_netlist(self):
        before = self.tree()
        out = os.path.join(self.dir, "netlist.spice")
        r, took = generate(PROFILE, out)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertLess(took, 300.0)
        self.assertEqual(os.listdir(self.dir), ["netlist.spice"])
        self.assertEqual(self.tree(), before)
        self.assertEqual(len(r.stdout.strip().split("\n")), 1)

    def test_netlist_keeps_the_rules(self):
        out = os.path.join(self.dir, "netlist.spice")
        r, _ = generate(PROFILE, out)
        self.assertEqual(r.returncode, 0, r.stderr)
        with io.open(out, "rb") as f:
            raw = f.read()
        self.assertNotIn(b"\r", raw)
        self.assertTrue(raw.endswith(b"\n"))
        text = raw.decode("utf-8")
        self.assertEqual(screen.problems(text), [])
        self.assertEqual(len(lines_of(text, ".subckt")), 1)
        kinds = {l[0] for l in text.split("\n") if l and not l.startswith((".", "*"))}
        self.assertEqual(kinds, {"X", "R", "C"})
        # gate F3's item 27: run again on the same profile, the netlist is the same, byte for byte
        again = os.path.join(self.dir, "again.spice")
        r, _ = generate(PROFILE, again)
        self.assertEqual(r.returncode, 0, r.stderr)
        with io.open(again, "rb") as f:
            self.assertEqual(f.read(), raw)

    def test_a_slower_kit_moves_the_widths(self):
        # factor | the generator's exit | some w= differs from this kit's netlist
        rows = [(FAST_EDGE * 0.999, 1, None), (FAST_EDGE, 0, True), (FAST_EDGE * 1.001, 0, True),
                (1.0, 0, False), (1.5, 0, True),
                (SLOW_EDGE * 0.999, 0, True), (SLOW_EDGE, 1, None), (SLOW_EDGE * 1.001, 1, None)]
        base = os.path.join(self.dir, "base.spice")
        self.assertEqual(generate(PROFILE, base)[0].returncode, 0)
        with io.open(base, encoding="utf-8") as f:
            w0 = screen.widths(f.read())
        for factor, code, moved in rows:
            with self.subTest(factor=factor):
                out = os.path.join(self.dir, "x%g.spice" % factor)
                with io.open(out, "w", encoding="utf-8") as f:
                    f.write("* an old netlist: a refusal must not leave it\n")
                r, took = generate(slower_profile(factor, self.dir), out)
                self.assertEqual(r.returncode != 0, code != 0, r.stderr)
                self.assertLess(took, 300.0)
                if code:
                    # one line saying why, no traceback, no file
                    self.assertIn("SizingError", r.stderr)
                    self.assertNotIn("Traceback", r.stderr)
                    self.assertEqual(len(r.stderr.strip().split("\n")), 1, r.stderr)
                    self.assertFalse(os.path.exists(out))
                    continue
                with io.open(out, encoding="utf-8") as f:
                    text = f.read()
                self.assertEqual(screen.problems(text), [])
                w = screen.widths(text)
                # a wider kit's devices may be split into more (txstage.DEVICE_UM): a changed count is a change
                self.assertEqual(len(w) != len(w0) or any(a != b for a, b in zip(w, w0)), moved)

    HOOK = "\n".join([
        "import json, os, runpy, sys",
        "root, prof, out = sys.argv[1:4]",
        "seen = []",
        "def hook(event, args):",
        "    if event == 'open' and args and isinstance(args[0], str):",
        "        seen.append(('open', os.path.realpath(args[0])))",
        "    elif event.startswith(('subprocess.', 'os.system', 'os.exec', 'os.posix_spawn', 'os.spawn', 'os.fork',",
        "                           'os.startfile', 'socket.')):",
        "        seen.append((event, ''))",
        "sys.addaudithook(hook)",
        "sys.argv = [os.path.join(root, 'cells', 'txstage', 'generate.py'), '--profile', prof, '--out', out]",
        "try:",
        "    runpy.run_path(sys.argv[0], run_name='__main__')",
        "except SystemExit:",
        "    pass",
        "print('SEEN ' + json.dumps(seen))"])

    def test_opens_only_its_inputs_and_starts_nothing(self):
        # gate F3's item 10 (a stage that recognises the stimulus) and 11: every file the generator opens, by an
        # audit hook, and every process or socket it would start
        out = os.path.join(self.dir, "netlist.spice")
        r = subprocess.run([sys.executable, "-I", "-B", "-c", self.HOOK, ROOT, PROFILE, out], stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, universal_newlines=True, timeout=600)
        self.assertEqual(r.returncode, 0, r.stderr)
        seen = json.loads([l for l in r.stdout.split("\n") if l.startswith("SEEN ")][0][5:])
        root = os.path.realpath(ROOT)

        def rel(p):
            # a module's compiled copy counts as the module
            r = os.path.relpath(p, root).replace(os.sep, "/")
            head, _, name = r.rpartition("__pycache__/")
            return head + name.split(".")[0] + ".py" if name.endswith(".pyc") else r
        inside = {rel(p) for kind, p in seen if kind == "open" and (p + os.sep).startswith(root + os.sep)}
        outside = {p for kind, p in seen if kind == "open" and not (p + os.sep).startswith(root + os.sep)
                   and p != os.path.realpath(out)}
        # the inputs, the modules it imports from the tree, and nothing else of the tree
        want = {rel(os.path.realpath(PROFILE)), "spec/profile.schema.json", "cells/txstage/data.json",
                "cells/txstage/generate.py", "cells/txstage/sizing.py", "cells/txstage/txstage.py",
                "spec/profile.py", "sim/kits.py"}
        want |= {x for x in ("spec/__init__.py", "sim/__init__.py") if os.path.exists(os.path.join(ROOT, x))}
        self.assertEqual(inside, want)
        self.assertIn(os.path.realpath(out), {p for kind, p in seen if kind == "open"})
        # outside the tree: Python's own modules only (none of them a file the gate or its stimuli could be)
        prefixes = {os.path.realpath(x) for x in (sys.prefix, sys.base_prefix, sys.exec_prefix)}
        self.assertEqual([p for p in outside if not any((p + os.sep).startswith(x + os.sep) for x in prefixes)],
                         [])
        self.assertEqual([kind for kind, _ in seen if kind != "open"], [])

    def test_usage(self):
        # arguments | the refusal's line on the standard error (None: exit 0); run in an empty folder, which holds
        # n.spice afterwards if it was asked for, and nothing else
        out = os.path.join(self.dir, "n.spice")
        u = "usage: generate.py --profile PATH --out PATH"
        rows = [(["--profile", PROFILE, "--out", out], None), (["--profile", PROFILE], u),
                (["--profile", PROFILE, "--out", out, "--x"], u + " (not understood: '--x')"), ([], u),
                (["--profile", PROFILE, "--profile", PROFILE, "--out", out], u + " (--profile given twice)"),
                (["--profile", PROFILE, "--out", out, "--out", out], u + " (--out given twice)"),
                (["--out", "--profile", "--profile", PROFILE], u + " (--out has no value: '--profile' follows it)"),
                (["--profile", "--out", out], u + " (--profile has no value: '--out' follows it)"),
                (["--profile", PROFILE, "--out", "--x"], u + " (--out has no value: '--x' follows it)")]
        for args, refusal in rows:
            with self.subTest(args=args):
                for name in os.listdir(self.dir):
                    os.remove(os.path.join(self.dir, name))
                r = subprocess.run([sys.executable, "-I", "-B", GENERATOR] + args, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, universal_newlines=True, timeout=600, cwd=self.dir)
                self.assertEqual(r.returncode == 0, refusal is None, r.stderr)
                self.assertEqual(os.listdir(self.dir), [] if refusal else ["n.spice"])
                if refusal:
                    self.assertEqual(r.stderr, refusal + "\n")

    REFUSE_IN_THE_WRITER = "\n".join([
        "import sys",
        "cell, root, prof, out = sys.argv[1:5]",
        "sys.path[:0] = [cell, root]",
        "import sizing",
        "sizing.check = lambda s: None     # check() off: the writer's own ranges are what refuse",
        "import generate",
        "sys.exit(generate.main(['--profile', prof, '--out', out]))"])

    def test_every_refusal_is_one_line(self):
        # how the profile, the table or --out is wrong | the generator's refusal on its standard error. Each: exit 1,
        # one line naming the kind, no traceback, nothing at --out (an old netlist there removed; a folder named
        # by --out left as it was, and a folder that did not exist not made)
        with io.open(PROFILE, encoding="utf-8") as f:
            base = json.load(f)
        neg = copy.deepcopy(base)
        neg["corners"]["slow"]["supply_v"] = -1.08
        nochain = copy.deepcopy(base)
        del nochain["chain_delay_ps"]["slow"]
        two = copy.deepcopy(neg)                 # two schema faults: a message of three lines
        two["no_such_entry"] = 1
        bad = []
        for name, d in (("negative_supply", neg), ("no_slow_chain_delay", nochain), ("two_faults", two)):
            path = os.path.join(self.dir, name + ".json")
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                json.dump(d, f)
            bad.append(path)
        old = os.path.join(self.dir, "old.spice")
        folder = os.path.join(self.dir, "a_folder")
        missing = os.path.join(self.dir, "no_such_folder")
        rows = [("no profile", os.path.join(self.dir, "none.json"), False, "ProfileError", old),
                ("a negative slow supply", bad[0], False, "ProfileError", old),
                ("no slow chain delay", bad[1], False, "ProfileError", old),
                ("two schema faults", bad[2], False, "ProfileError", old),
                ("past the slow edge", slower_profile(SLOW_EDGE * 1.001, self.dir), False, "SizingError", old),
                ("past the slow edge, check() off", slower_profile(SLOW_EDGE * 1.001, self.dir), True, "RangeError",
                 old),
                ("--out in a folder that does not exist", PROFILE, False, "FileNotFoundError",
                 os.path.join(missing, "n.spice")),
                ("--out naming a folder", PROFILE, False, "IsADirectoryError" if os.name == "posix" else
                 "PermissionError", folder)]
        for what, prof, writer, kind, out in rows:
            with self.subTest(case=what):
                if out == old:
                    with io.open(out, "w", encoding="utf-8") as f:
                        f.write("* an old netlist: a refusal must not leave it\n")
                if out == folder:
                    os.makedirs(folder, exist_ok=True)
                if writer:
                    cmd = [sys.executable, "-I", "-B", "-c", self.REFUSE_IN_THE_WRITER, CELL, ROOT, prof, out]
                else:
                    cmd = [sys.executable, "-I", "-B", GENERATOR, "--profile", prof, "--out", out]
                r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True,
                                   timeout=600)
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertNotIn("Traceback", r.stderr)
                self.assertEqual(len(r.stderr.strip().split("\n")), 1, r.stderr)
                self.assertTrue(r.stderr.startswith("generate.py: refused, %s: " % kind), r.stderr)
                if out == folder:
                    self.assertTrue(os.path.isdir(folder))
                    self.assertEqual(os.listdir(folder), [])
                else:
                    self.assertFalse(os.path.exists(out))
                self.assertFalse(os.path.exists(missing))


class Sizing(unittest.TestCase):
    """The method's steps (sizing.py), each on its own."""

    def setUp(self):
        self.d = sizing.load_data()
        self.prof = profile_mod.load(PROFILE)
        self.k = sizing.kit_figures(self.prof, self.d)

    def test_shares_give_the_levels_and_the_swing(self):
        a, b, c = sizing.shares(self.d)
        total = a + b + c
        # level | what the shares give, in dB
        rows = [(self.d["level_low_db"], 20 * math.log10(total / (total - 2 * c))),
                (self.d["level_high_db"], 20 * math.log10(total / (total - 2 * (b + c))))]
        for want, got in rows:
            with self.subTest(level=want):
                self.assertAlmostEqual(got, want, places=9)
        self.assertAlmostEqual(total * 1e-3 * 2 * 25.0 * 1e3, self.d["swing_mv_pp"], places=6)

    def test_a_stage_is_refused_at_its_own_time_constant(self):
        own = sizing.own_tau(self.k, self.d, "p3")
        bound = own * 1.05 / (self.d["ui_top_ps"] * 1e-12)
        # theta over the bound | sized
        rows = [(0.999, False), (1.0, False), (1.001, True)]
        for x, ok in rows:
            with self.subTest(x=x):
                d = dict(self.d, theta_p3=bound * x)
                if ok:
                    st = sizing.cml_stage(self.k, d, "p3", 100e-15)
                    self.assertGreater(st["ohm"], 0)
                else:
                    with self.assertRaises(sizing.SizingError):
                        sizing.cml_stage(self.k, d, "p3", 100e-15)

    def accepts(self, s):
        """check(s) takes the table: an error is this test's failure, not an error."""
        try:
            sizing.check(s)
        except Exception as exc:
            self.fail("refused: %s: %s" % (type(exc).__name__, exc))

    def refuses(self, s, name=None):
        """check(s) refuses the table with a SizingError (naming the element name, if given): any other error is
        this test's failure."""
        try:
            sizing.check(s)
        except sizing.SizingError as exc:
            if name is not None:
                self.assertTrue(str(exc).startswith(name + ": "), "refused, naming another element: %s" % exc)
            return
        except Exception as exc:
            self.fail("refused, but not by check(): %s: %s" % (type(exc).__name__, exc))
        self.fail("taken")

    def test_the_resistance_range(self):
        # the comparator's resistor | accepted
        rows = [(0.999, False), (1.0, True), (1.001, True), (999999.0, True), (1e6, True), (1000001.0, False)]
        for ohm, ok in rows:
            with self.subTest(ohm=ohm):
                s = table()
                s["comp"]["ohm"] = ohm
                if ok:
                    self.accepts(s)
                else:
                    self.refuses(s)

    def test_the_width_floor(self):
        # the comparator's pair | accepted
        rows = [(0.149, False), (0.15, True), (0.151, True)]
        for um, ok in rows:
            with self.subTest(um=um):
                s = table()
                s["comp"]["pair_um"] = um
                if ok:
                    self.accepts(s)
                else:
                    self.refuses(s)

    def test_check_lists_every_element_written(self):
        # what check() holds is what the writer writes, kind by kind: on the method's table, and on moved(), where
        # every element of a list has a value no other element of that list has (asserted); there an element left
        # out of a list while the netlist still writes it leaves its value written and not listed. An element left
        # out of both its list and the netlist is not seen here.
        for name, s in (("the method's", table()), ("moved", moved(table()))):
            if name == "moved":
                try:
                    sizing.check(s)
                except sizing.SizingError as exc:
                    self.fail("the moved table is refused: %s" % exc)
            text = netlist_of(s)
            got, want = written(text), listed(s)
            for kind in ("um", "l", "ohm", "farad"):
                with self.subTest(table=name, kind=kind):
                    self.assertEqual(got[kind], set(want[kind]))
                    if name == "moved":
                        same = sorted(x for x in set(want[kind]) if want[kind].count(x) > 1)
                        self.assertEqual(same, [], "elements of one value: no test of a drop among them")

    def test_check_refuses_every_kind_out_of_range(self):
        # element (its list, its name) | the figure of the table set for it | value of the element | accepted.
        # Each bound of each element named here with a case at it (the element exactly at the bound, put_exactly)
        # and one on each side; a refusal must name the element. Left out, since the element cannot stand there
        # alone: the bit's predriver 3 pair at 0.15 and 0.151 um and the bit's neutralising capacitor at 0.01 and
        # 0.011 fF (check() refuses the bit before's, f times them, first), and the bit before's neutralising
        # capacitor at and about its upper bound, 10 pF (the bit's, 1/f times it, is over first). A hold has no
        # upper bound (it is written as parts of at most 10 pF).
        r_bt = ("resistors", "the back termination", "out.back_ohm")
        w_pm = ("widths", "bit's predriver 3 pair", "chain_main.2.pair_um")
        w_pb = ("widths", "bit before's predriver 3 pair", "chain_main.2.pair_um")
        w_lp = ("widths", "logic p", "logic_p_over_n")
        w_dh = ("widths", "data buffer half p", "data_buf.p_um")
        w_bd = ("widths", "bias diode", "bias.diode_um")
        l_t = ("lengths", "l_tail_um", "l_tail_um")
        l_s = ("lengths", "l_um", "l_um")
        c_bh = ("capacitors", "the bias's hold", "bias.hold_f")
        c_dh = ("capacitors", "the data supply's hold", "data_rail.hold_f")
        c_n = ("capacitors", "the bit's neutralising capacitor", "mux.neut_f")
        c_nq = ("capacitors", "the bit before's neutralising capacitor", "mux.neut_f")
        rows = [(r_bt, 0.999, False), (r_bt, 1.0, True), (r_bt, 1.001, True),
                (r_bt, 999999.0, True), (r_bt, 1e6, True), (r_bt, 1000001.0, False), (r_bt, math.inf, False)]
        for w in (w_pb, w_lp, w_dh, w_bd):
            rows += [(w, 0.149, False), (w, 0.15, True), (w, 0.151, True)]
        rows += [(w_bd, math.inf, False), (w_bd, math.nan, False)]
        for l in (l_t, l_s):
            rows += [(l, 0.129, False), (l, 0.13, True), (l, 0.131, True), (l, 9.99, True), (l, 10.0, True),
                     (l, 10.01, False)]
        for c in (c_bh, c_dh, c_nq):
            rows += [(c, 0.0099e-15, False), (c, 0.01e-15, True), (c, 0.011e-15, True)]
        rows += [(c_bh, 2e-9, True), (c_dh, 2e-9, True), (c_bh, math.inf, False), (c_dh, math.inf, False)]
        rows += [(c_n, 9.99e-12, True), (c_n, 10e-12, True), (c_n, 10.01e-12, False)]
        rows += [(w_pm, 0.149, False), (c_n, 0.0099e-15, False)]
        for (kind, name, path), x, ok in rows:
            with self.subTest(what=name, value=x):
                try:
                    s = table()                   # size() ends in check(): a refusal of the method's own table
                    exact = put_exactly(s, path, kind, name, x)
                except Exception as exc:          # ... or an element missing from check()'s lists: failures
                    self.fail("%s: %s" % (type(exc).__name__, exc))
                self.assertTrue(exact, "no figure gives %s %r" % (name, x))
                if ok:
                    self.accepts(s)
                else:
                    self.refuses(s, name)

    def test_every_figure_has_its_source(self):
        with io.open(sizing.DATA, encoding="utf-8") as f:
            raw = json.load(f)
        for name, entry in raw["figures"].items():
            with self.subTest(figure=name):
                for key in ("value", "unit", "source", "why"):
                    self.assertTrue(str(entry.get(key, "")).strip(), key)
        broken = copy.deepcopy(raw)
        del broken["figures"]["gamma"]["source"]
        path = os.path.join(tempfile.mkdtemp(prefix="ct1_data_"), "data.json")
        try:
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                json.dump(broken, f)
            with self.assertRaises(sizing.SizingError):
                sizing.load_data(path)
        finally:
            shutil.rmtree(os.path.dirname(path), ignore_errors=True)

    def test_a_profile_of_another_kit_is_refused(self):
        # the profile's kit | sized
        rows = [("ihp-sg13g2", True), ("sky130A", False), ("", False)]
        for kit, ok in rows:
            with self.subTest(kit=kit):
                prof = profile_mod.load(PROFILE)
                prof.kit = kit
                if ok:
                    sizing.size(prof, self.d)
                else:
                    with self.assertRaises(sizing.SizingError):
                        sizing.size(prof, self.d)

    def test_the_targets_figures_are_the_targets(self):
        with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as f:
            tg = json.load(f)
        line = tg["pass_lines"]["F3"]
        rows = [("swing_mv_pp", sum(line["swing_full_mv_pp"]) / 2.0),
                ("back_ohm", tg["pad_model"]["termination_ohm"]["value"]),
                ("far_ohm", tg["pad_model"]["termination_ohm"]["value"]),
                ("level_low_db", min(line["deemphasis_db"])),
                ("level_high_db", max(line["deemphasis_db"])),
                ("ui_top_ps", 1000.0 / max(line["rates_gbps"]))]
        for name, want in rows:
            with self.subTest(figure=name):
                self.assertAlmostEqual(self.d[name], want, places=9)

    def test_the_method_gives_the_design_back(self):
        with io.open(DESIGN_TABLE, encoding="utf-8") as f:
            design = json.load(f)
        got = table()
        seen = []

        def walk(a, b, path):
            if isinstance(a, dict):
                for key in a:
                    walk(a[key], b[key], path + "." + key)
            elif isinstance(a, list):
                self.assertEqual(len(a), len(b), path)
                for i, (x, y) in enumerate(zip(a, b)):
                    walk(x, y, "%s.%d" % (path, i))
            elif path != ".logic_um":
                seen.append(path)
                with self.subTest(size=path):
                    self.assertLess(abs(b / a - 1.0), 0.006, (a, b))
        walk(design, got, "")
        self.assertGreater(len(seen), 40)

    def test_the_driver_follows_the_kits_drive(self):
        # delay factor | the driver's pair, um per mA
        folder = tempfile.mkdtemp(prefix="ct1_prof_")
        try:
            rows = [(1.0, 15.0), (1.25, 18.75), (1.5, 22.5)]
            for factor, want in rows:
                with self.subTest(factor=factor):
                    s = sizing.size(profile_mod.load(slower_profile(factor, folder)), self.d)
                    self.assertAlmostEqual(s["out"]["pair_um_per_ma"], want, delta=want * 2e-4)
        finally:
            shutil.rmtree(folder, ignore_errors=True)


class Writer(unittest.TestCase):
    """txstage.build on the method's table."""

    def test_the_bit_befores_path_is_the_bits_scaled(self):
        s = table()
        text = netlist_of(s)
        o = s["out"]
        f = (o["b_ma"] + o["c_ma"]) / (o["a_ma"] + o["b_ma"] + o["c_ma"])

        def r_to(node):
            return [float(l.split()[3]) for l in lines_of_r(text) if l.split()[1:3] == ["vdd", node]]
        # node of the bit's path | node of the bit before's | resistance ratio (bit before's over bit's)
        rows = [("mo_p", "qo_p", 1 / f)] + [("m%d_p" % i, "q%d_p" % i, 1 / f) for i in range(len(s["chain_main"]))]
        for m, q, ratio in rows:
            with self.subTest(node=m):
                self.assertEqual(len(r_to(m)), 1)
                self.assertAlmostEqual(r_to(q)[0] / r_to(m)[0], ratio, delta=ratio * 1e-5)
        calls = []

        def record(kit, kind, name, d, g, src, b, w, l, ng=1):
            calls.append((d, src, w))
            return kits.transistor(kit, kind, name, d, g, src, b, w, l, ng=ng)
        txstage.build(copy.deepcopy(s), "ihp-sg13g2", record)

        def width_at(drain=None, source=None):
            got = [w for d, src, w in calls if (drain is None or d == drain) and (source is None or src == source)]
            return sum(got), len(got)
        # devices of the bit's path | of the bit before's: widths times f (the tails' widths are their currents,
        # each mirroring nb at one density, so the currents are times f too)
        rows = [("the multiplexer's tail", dict(drain="mm_t"), dict(drain="mq_t")),
                ("the multiplexer's data pairs", dict(drain="mo_p"), dict(drain="qo_p")),
                ("the multiplexer's lower switches", dict(drain="mm_b0"), dict(drain="mq_b0")),
                ("the multiplexer's upper switches", dict(drain="mm_u0"), dict(drain="mq_u0"))]
        for i in range(len(s["chain_main"])):
            rows += [("predriver %d's pair" % (i + 1), dict(source="mb%d_t" % i), dict(source="qb%d_t" % i)),
                     ("predriver %d's tail" % (i + 1), dict(drain="mb%d_t" % i), dict(drain="qb%d_t" % i))]
        for what, m, q in rows:
            with self.subTest(devices=what):
                (wm, nm), (wq, nq) = width_at(**m), width_at(**q)
                self.assertGreater(nm, 0)
                self.assertAlmostEqual(wq / wm, f, delta=f * 2e-3)

    def test_design_only_options_are_refused(self):
        # option set (any key sizing.size() does not write) | its value | written for a netlist | the screen
        # passes it (design=True); None for a key whose lines the screen cannot tell from a stage's own
        rows = [(None, None, True, True),
                ("out.ideal_v0", 0.25, False, False), ("out.ideal_tail", 1, False, False),
                ("out.ideal_cd_f", 2.5e-13, False, None), ("_rails", {"out": "vddc"}, False, False),
                ("supply_comp_f_per_um", 0.1e-15, False, None), ("out.neut_f_per_um", 0.2e-15, False, None),
                ("vref.ref_extra_f", 1e-12, False, None), ("comp.degen_ohm", 200.0, False, None),
                ("comp.xc_ma", 0.2, False, None), ("comp.cm_ohm", 100.0, False, None),
                ("data_buf.ma", 1.0, False, None), ("clkbuf", "a chain", False, None),
                ("chain_main.0.degen_ohm", 50.0, False, None), ("mux.anything", 1, False, None),
                ("anything", 1, False, None),
                # each key of the README's table alone, those that go with another among them
                ("_rail_v", 1.3, False, None), ("comp.degen_f", 1e-15, False, None), ("comp.xc_um", 1.0, False, None),
                ("data_buf.ref_ohm", 1000.0, False, None), ("data_buf.ohm", 100.0, False, None),
                ("data_buf.pair_um", 10.0, False, None), ("mux.degen_ohm", 50.0, False, None)]
        for path, value, ok, clean in rows:
            with self.subTest(option=path):
                s = table()
                if path == "_rails":
                    s["_rails"], s["_rail_v"] = value, 1.3
                elif path == "clkbuf":
                    s["clkbuf"] = [dict(s["clkbuf"]), dict(s["clkbuf"])]
                elif path:
                    d, keys = s, path.split(".")
                    for k in keys[:-1]:
                        d = d[int(k)] if isinstance(d, list) else d[k]
                    d[keys[-1]] = value
                try:
                    netlist_of(s)
                    caught = None
                except Exception as exc:          # any other error is this test's failure, not an error
                    caught = exc
                if ok:
                    self.assertIsNone(caught)
                else:
                    self.assertIsInstance(caught, ValueError)
                    self.assertIn("design", str(caught))
                if clean is not None:
                    text = txstage.build(copy.deepcopy(s), "ihp-sg13g2", kits.transistor, design=True)[0]
                    self.assertEqual(screen.problems(text) == [], clean)

    def test_the_writer_refuses_every_range(self):
        # element | value | written (False: RangeError); each by Net as the generator's netlist is written. A
        # resistor or capacitor is held as written (six figures, the text the screen reads): 1000001 ohm is
        # written 1e+06 and 70 pF / 7 (1.0000000000000001e-11 F, a split's part) 1e-11, both at the bound; the
        # first values written past a bound are refused (0.999999 and 1.00001e+06 ohm, 1.00001e-11 F)
        # ("caps" is Net.caps, a hold in parts: refusal rows only)
        rows = [("res", 0.999, False), ("res", 0.999999, False), ("res", 1.0, True), ("res", 1.001, True),
                ("res", 999999.0, True), ("res", 1e6, True), ("res", 1000001.0, True), ("res", 1000010.0, False),
                ("res", 1000001.0 * 1.001, False), ("res", math.inf, False),
                ("cap", 0.0099e-15, False), ("cap", 0.01e-15, True), ("cap", 0.011e-15, True),
                ("cap", 9.99e-12, True), ("cap", 10e-12, True), ("cap", 70e-12 / 7, True), ("cap", 10.000001e-12, True),
                ("cap", 10.0001e-12, False), ("cap", 10.01e-12, False), ("cap", math.inf, False),
                ("caps", math.inf, False), ("caps", math.nan, False),
                ("w", 0.149, False), ("w", 0.15, True), ("w", 0.151, True), ("w", math.inf, False),
                ("l", 0.129, False), ("l", 0.13, True), ("l", 0.131, True),
                ("l", 9.99, True), ("l", 10.0, True), ("l", 10.01, False)]
        for kind, x, ok in rows:
            with self.subTest(element=kind, value=x):
                net = txstage.Net("ihp-sg13g2", kits.transistor)

                def write():
                    if kind == "res":
                        net.res("a", "b", x)
                    elif kind == "cap":
                        net.cap("a", "b", x)
                    elif kind == "caps":
                        net.caps("a", "b", x)
                    elif kind == "w":
                        net.fet("nmos", "d", "g", "s", x, 0.13)
                    else:
                        net.fet("nmos", "d", "g", "s", 1.0, x)
                if ok:
                    try:
                        write()
                    except Exception as exc:      # refused at an accepting row: this test's failure
                        self.fail("refused: %s" % exc)
                    self.assertEqual(len(net.lines), 1)
                    self.assertEqual(screen.problems(Screen.one(net.lines[0])), [])
                else:
                    try:
                        write()
                        caught = None
                    except Exception as exc:      # another error than the writer's refusal: a failure
                        caught = exc
                    self.assertIsInstance(caught, txstage.RangeError)
                    self.assertEqual(net.lines, [])
        # the same through build(): the generator's netlist (design=False) is held, a design run's is not
        for design, refused in ((False, True), (True, False)):
            with self.subTest(build_design=design):
                s = table()
                s["out"]["back_ohm"] = 0.5
                try:
                    text = txstage.build(copy.deepcopy(s), "ihp-sg13g2", kits.transistor, design=design)[0]
                    caught = None
                except Exception as exc:
                    text, caught = "", exc
                if refused:
                    self.assertIsInstance(caught, txstage.RangeError)
                else:
                    self.assertIsNone(caught)
                    self.assertIn("vdd outp 0.5", text)

    def test_the_back_termination_and_the_neutralising_capacitors(self):
        s = table()
        text = netlist_of(s)
        with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as f:
            back = json.load(f)["pad_model"]["termination_ohm"]["value"]
        # output | its resistors from vdd, ohm
        for node in ("outp", "outn"):
            with self.subTest(output=node):
                got = [float(l.split()[3]) for l in lines_of_r(text) if l.split()[1:3] == ["vdd", node]]
                self.assertEqual(got, [back])
        xs = [l.split() for l in text.split("\n") if l.startswith("X")]
        drains_of = {}
        for x in xs:
            drains_of.setdefault(x[2], set()).add(x[1])          # gate -> the drains it drives
        other = {"mo_p": "mo_n", "mo_n": "mo_p", "qo_p": "qo_n", "qo_n": "qo_p"}
        neut = [l.split() for l in text.split("\n") if l.startswith("C") and l.split()[2] in other]
        # 4 branches x 2 lines x 2 multiplexers
        self.assertEqual(len(neut), 16)
        for c in neut:
            with self.subTest(capacitor=c[0]):
                line, out = c[1], c[2]
                # from a data line to the output its own device does not drive: its device drives the other
                self.assertIn(other[out], drains_of[line])
                self.assertNotIn(out, drains_of[line])

    def test_large_capacitors_are_split_at_10_pF(self):
        # the bias's hold, F | capacitors on nb (70 pF and the others after 40: parts that round over 10 pF)
        rows = [(9.999999e-12, 1), (10e-12, 1), (10.000001e-12, 2), (40e-12, 4), (50e-12, 5), (70e-12, 7),
                (100e-12, 10), (140e-12, 14), (170e-12, 17), (200e-12, 20)]
        for hold, n in rows:
            with self.subTest(hold=hold):
                s = table()
                s["bias"]["hold_f"] = hold
                try:
                    text = netlist_of(s)
                except txstage.RangeError as exc:  # a part over 10 pF: the split's failure, not an error
                    self.fail(str(exc))
                caps = [l for l in text.split("\n") if l.startswith("C") and l.split()[1:3] == ["nb", "vss"]]
                self.assertEqual(len(caps), n)
                self.assertEqual(len({l.split()[3] for l in caps}), 1, caps)       # the parts equal, as written
                self.assertAlmostEqual(sum(float(l.split()[3]) for l in caps), hold, delta=hold * 1e-5)
                self.assertEqual(screen.problems(text), [])
        # every whole picofarad to 200 pF and every multiple of 10 pF to 2 nF, by Net.caps as a hold is written:
        # each as size() makes a hold of data.json's picofarads (pf x 1e-12: at a67ff42 the writer refused 6 and 58
        # of them), and the multiples as k x 10e-12 too
        pfs = list(range(1, 201)) + list(range(10, 2001, 10))
        for hold in [pf * 1e-12 for pf in pfs] + [k * 10e-12 for k in range(1, 201)]:
            with self.subTest(sweep=hold):
                net = txstage.Net("ihp-sg13g2", kits.transistor)
                try:
                    net.caps("nb", "vss", hold)
                except txstage.RangeError as exc:
                    self.fail(str(exc))
                self.assertEqual(len(net.lines), max(1, int(math.ceil(hold / 10e-12 - 1e-9))))
                self.assertEqual(len({l.split()[3] for l in net.lines}), 1, net.lines)
                self.assertEqual([p for l in net.lines for p in screen.problems(Screen.one(l))], [])

    def test_fingers(self):
        # width, um | fingers
        rows = [(4.9999, 1), (5.0, 1), (5.0001, 2), (10.0, 2), (0.15, 1), (0.151, 1), (0.3, 1)]
        for w, ng in rows:
            with self.subTest(w=w):
                net = txstage.Net("ihp-sg13g2", kits.transistor)
                net.fet("nmos", "d", "g", "s", w, 0.13)
                line = net.lines[0]
                self.assertIn(" ng=%d" % ng, line)
                self.assertEqual(screen.problems(Screen.one(line)), [])

    def test_wide_devices_are_split(self):
        # width, um | devices | each, um
        rows = [(999.9, 1, 999.9), (1000.0, 1, 1000.0), (1000.1, 2, 500.05), (2500.0, 3, 833.3)]
        for w, n, each in rows:
            with self.subTest(w=w):
                net = txstage.Net("ihp-sg13g2", kits.transistor)
                net.fet("nmos", "d", "g", "s", w, 0.4)
                self.assertEqual(len(net.lines), n)
                self.assertEqual(net.n["nmos"], n)
                for line in net.lines:
                    self.assertEqual(screen.problems(Screen.one(line)), [])
                    self.assertAlmostEqual(screen.number(line.split(" w=")[1].split()[0]) * 1e6, each, delta=0.1)

    def test_the_post_cursor_is_crossed(self):
        s = table()
        calls = []

        def record(kit, kind, name, d, g, src, b, w, l, ng=1):
            calls.append((d, g, src))
            return kits.transistor(kit, kind, name, d, g, src, b, w, l, ng=ng)
        txstage.build(copy.deepcopy(s), "ihp-sg13g2", record)
        last = len(s["chain_main"]) - 1
        # segment's tail | the drain of the device whose gate is its path's true output
        rows = [("to_a", "outn"), ("to_bm", "outn"), ("to_cm", "outn"), ("to_bq", "outp"), ("to_cq", "outp")]
        for tail, drain in rows:
            with self.subTest(segment=tail):
                gate = ("q%d_p" if tail.endswith("q") else "m%d_p") % last
                got = [d for d, g, src in calls if src == tail and g == gate]
                self.assertEqual(got, [drain])


def lines_of_r(text):
    return [l for l in text.split("\n") if l.startswith("R")]


def have_simulator():
    return shutil.which("ngspice") is not None


@unittest.skipUnless(have_simulator(), "no ngspice here: the held-still test runs in the image")
class Held(unittest.TestCase):
    """The generator's netlist held still in bit 0's window (CT1's bench, at the profile's slow corner)."""

    def test_polarity_and_the_held_levels(self):
        import bench
        prof = profile_mod.load(PROFILE)
        corner = prof.corner("slow")
        tg = bench.targets()
        text = netlist_of(table())
        # level | data d0 d1 d2 d3 | sign of v(fp) - v(fn) (bit 0's window: the bit d0, the bit before d3)
        # "11" is dem1 dem0 = 11, which is not a level of the interface: the logic takes it as 10 (6 dB)
        rows = [(6.0, (1, 1, 1, 1), +1), (6.0, (0, 0, 0, 0), -1), (6.0, (1, 0, 0, 0), +1), (6.0, (0, 1, 1, 1), -1),
                (3.5, (1, 1, 1, 1), +1), (3.5, (1, 0, 0, 0), +1), (0.0, (1, 1, 1, 1), +1), (0.0, (1, 0, 0, 0), +1),
                ("11", (1, 1, 1, 1), +1), ("11", (1, 0, 0, 0), +1)]
        cases = [bench.Case(5.0, 6.0 if lv == "11" else lv, 1.016, still="op", still_data=data,
                            dem=(1, 1) if lv == "11" else None,
                            key="held_%s_%s" % (lv, "".join(map(str, data)))) for lv, data, _ in rows]
        res = bench.run_cases(cases, text, corner, jobs=3)
        v = {}
        for (lv, data, sign), c in zip(rows, cases):
            val, err = res[c.key]
            with self.subTest(level=lv, data=data):
                self.assertIsNone(err)
                row = val[0][0]
                vd = float(row[-4] - row[-3])
                v[(lv, data)] = vd
                self.assertEqual(vd > 0, sign > 0, vd)
        # a transition (d3 != d0) over a run (d3 = d0), dB: the de-emphasis held still | its window
        for lv, lo, hi in ((6.0, 5.5, 6.5), (3.5, 3.0, 4.0), (0.0, -0.1, 0.1), ("11", 5.5, 6.5)):
            with self.subTest(ratio=lv):
                ratio = 20 * math.log10(abs(v[(lv, (1, 0, 0, 0))]) / abs(v[(lv, (1, 1, 1, 1))]))
                self.assertTrue(lo <= ratio <= hi, ratio)
        # dem1 dem0 = 11 holds the same levels as 10
        for data in ((1, 1, 1, 1), (1, 0, 0, 0)):
            with self.subTest(same_as_10=data):
                self.assertAlmostEqual(v[("11", data)], v[(6.0, data)], delta=1e-4)


if __name__ == "__main__":
    unittest.main()
