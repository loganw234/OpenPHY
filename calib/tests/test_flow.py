"""Tests of calib/flow.py. The classes marked "in the image" need the tool image (PDK_ROOT, Magic, gdstk) and skip
elsewhere; Replace.test_good and Version.test_offers_give_the_magic_on_path need a POSIX system and skip elsewhere.
Run them with `python -I env/run -- python3 -I -B calib/tests/run.py`.

Every case is written out, but for the in-image copier's lines (every defaultoverlap line of the kit's extraction
file, its figure times 3), which are the kit file's. Who worked each expected value is said where it is typed: the
first writer PX (round 1) or PX2 (round 2), from flow.py's docstring, the gate's contract (calib/gate/README.md,
"What the parcel provides") and its reader (calib/gate/strict.py), or the kits' own files named there; none is read
from calib/gate/authority.json."""
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CALIB = os.path.dirname(HERE)
ROOT = os.path.dirname(CALIB)
sys.path.insert(0, CALIB)
import flow  # noqa: E402

IN_IMAGE = bool(os.environ.get("PDK_ROOT")) and shutil.which("magic") is not None
SUB = {"sub", "sub!"}
PASSED_ON = "passed on a card the allow-list refuses"


def allowed(text, ports=("a", "b"), cell="cell", sub=SUB):
    net, done, nodes = flow.to_allowed(text, cell, list(ports), set(sub))
    cards = [l for l in net.split("\n") if l and not l.startswith("*")]
    return cards, done, net


_STRICT = []


def gate_strict():
    """The gate's reader, calib/gate/strict.py, loaded once by its path (pure Python: no image needed), so that its
    Refused is one class wherever it is raised and looked for."""
    if not _STRICT:
        spec = importlib.util.spec_from_file_location("px_gate_strict", os.path.join(CALIB, "gate", "strict.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _STRICT.append(m)
    return _STRICT[0]


# Cards the flow passes on as the extractor wrote them, for the gate to refuse by name, each one a row (PX2, from
# flow.py's docstring; what ngspice makes of each is said beside it, from ngspice's scale letters and the verifier
# WPX's runs of ngspice in the image):
PASSED_ON_CASES = [
    "C4 a b -0.5f",            # a sign: negative
    "R4 a b -3",               # a sign: negative
    "R4 a a -3",               # a negative card joining a node to itself: not dropped, for the gate to refuse
    "R5 a x$1 -3",             # a negative card: its node is not renamed
    "C5 sub! b -2f",           # a negative card: its substrate is not written 0
    "C5 a b +1f",              # a sign: plus
    "C0 a b 1mil",             # mils: ngspice reads 1mil as 25.4e-6, not 1e-3
    "R0 a b 2MIL",             # mils, upper case
    "C0 a b 1Mil",             # mils, mixed case
    "C0 a b 3milF",            # mils with a letter after (ngspice ignores the F)
    "R0 a b 0",                # an R written as zero: ngspice takes it as a short (1e-12 ohm), so it is not dropped
    "R0 a b 0.000k",           # the same, with a scale
    "M1 d g s b nmos",         # a device
    "X1 a b sub cellname",     # an instance
    "C5 a b 1f m=2",           # five fields
    "L1 a b 1n",               # an inductor
    "+ a continuation",        # a continuation line
    "C6 a b",                  # three fields
    "C7 a b 1.5.2",            # no plain number
]


class Allowed(unittest.TestCase):
    """to_allowed: what the flow does between the extractor's SPICE and the netlist, card by card."""

    def test_head_and_end(self):
        cards, _, _ = allowed(".subckt wire_r a b\nR0 b a 68.613\n.ends\n", cell="wire_r")
        self.assertEqual(cards, [".subckt wire_r a b", "R0 b a 68.613", ".ends"])

    def test_ports_are_the_labels_in_their_order(self):
        cards, _, _ = allowed("C0 top bot 1f\n", ports=("top", "bot"), cell="plate_large")
        self.assertEqual(cards[0], ".subckt plate_large top bot")
        cards, _, _ = allowed("C0 top bot 1f\n", ports=("bot", "top"), cell="plate_large")
        self.assertEqual(cards[0], ".subckt plate_large bot top")
        cards, _, _ = allowed("C0 w sub 1f\n", ports=("w",), cell="wire_c")
        self.assertEqual(cards, [".subckt wire_c w", "C0 w 0 1f", ".ends"])

    def test_dot_cards_dropped_each(self):
        for card in (".option scale=10n", ".subckt x a b", ".ends x", ".ends", ".end", ".include foo.spice", ".param p=1",
                     ".OPTION scale=1u"):
            cards, done, _ = allowed(card + "\nC0 a b 1f\n")
            self.assertEqual(cards, [".subckt cell a b", "C0 a b 1f", ".ends"], card)
            self.assertEqual(done, {"dropped the card %s" % card.split()[0].lower(): 1}, card)

    def test_semicolon_comment_cut(self):
        cases = [("C0 top sub 95.4543f ; **FLOATING", "C0 top 0 95.4543f"),
                 ("C0 a b 1f;x", "C0 a b 1f"),
                 ("C0 a b 1f ;", "C0 a b 1f")]
        for raw, want in cases:
            cards, done, _ = allowed(raw + "\n", ports=("top",) if "top" in raw else ("a", "b"))
            self.assertEqual(cards[1:-1], [want], raw)
            self.assertEqual(done.get("cut a ';' comment"), 1, raw)
        cards, _, _ = allowed("; a line that is all comment\nC0 a b 1f\n")
        self.assertEqual(cards[1:-1], ["C0 a b 1f"])

    def test_substrate_is_node_0(self):
        # the substrate's names, compared with their case folded as the gate's reader and ngspice fold node names
        # (PX2; round 1 had C6's SUB kept, case-sensitively)
        cases = [("C1 a sub 1f", "C1 a 0 1f"), ("C2 sub! a 1f", "C2 0 a 1f"), ("R3 sub a 5", "R3 0 a 5"),
                 ("C4 a subx 1f", "C4 a subx 1f"), ("C5 a su 1f", "C5 a su 1f"), ("C6 a SUB 1f", "C6 a 0 1f"),
                 ("C7 a SUB! 1f", "C7 a 0 1f"), ("C8 a Sub 1f", "C8 a 0 1f")]
        for raw, want in cases:
            cards, _, _ = allowed(raw + "\n")
            self.assertEqual(cards[1:-1], [want], raw)
        for raw, want in (("C0 a vsubs 1f", "C0 a 0 1f"), ("C1 a VSUBS 1f", "C1 a 0 1f"), ("C2 a sub 1f", "C2 a sub 1f")):
            cards, _, _ = allowed(raw + "\n", sub={"VSUBS"})
            self.assertEqual(cards[1:-1], [want], raw)

    def test_letters_after_the_scale_cut(self):
        cases = [("C0 a b 1fF", "C0 a b 1f"), ("C0 a b 2.5pF", "C0 a b 2.5p"), ("R0 a b 3MEGohm", "R0 a b 3MEG"),
                 ("R0 a b 7ohm", "R0 a b 7"), ("C0 a b 1f", "C0 a b 1f"), ("C0 a b 1e-15F", "C0 a b 1e-15F"),
                 ("R0 a b 68.613", "R0 a b 68.613"), ("C0 a b 1q", "C0 a b 1"), ("C0 a b 1megF", "C0 a b 1meg")]
        for raw, want in cases:
            cards, done, _ = allowed(raw + "\n")
            self.assertEqual(cards[1:-1], [want], raw)
            self.assertEqual(done.get("cut the letters after a value's scale suffix", 0), 0 if raw == want else 1, raw)

    def test_zero_values(self):
        # a C card written as zero (no digit but 0 before the exponent) is dropped: ngspice takes it as no capacitor
        for v in ("0", "0.0", "0e5", "0f", "0.000p", "-0", "+0.0", "00.00e3", "0e-400"):
            cards, done, _ = allowed("C0 a b %s\n" % v)
            self.assertEqual(cards, [".subckt cell a b", ".ends"], v)
            self.assertEqual(done, {"dropped a C card written as zero": 1}, v)
        # an R card written as zero is passed on: ngspice takes it as a short, and dropping it would open its net
        for v in ("0", "0.0", "0.000k"):
            cards, done, _ = allowed("R0 a b %s\n" % v)
            self.assertEqual(cards[1:-1], ["R0 a b %s" % v], v)
            self.assertEqual(done, {PASSED_ON: 1}, v)
        # written with a digit not 0, so not zero, whatever float() makes of it: kept as written (1e-400 and 1e-320,
        # below a float's normal range, the gate's reader refuses: GateReader below); the bound is the first digit
        # not 0 of the number before its exponent (PX2, from is_zero's docstring)
        for v in ("1e-30", "0.001f", "1e-300", "5", "1e-320", "1e-400", "0.0001e-400"):
            cards, done, _ = allowed("C0 a b %s\n" % v)
            self.assertEqual(cards[1:-1], ["C0 a b %s" % v], v)
            self.assertEqual(done, {}, v)

    def test_self_join_dropped(self):
        for raw in ("C0 sub sub! 1f", "C0 sub sub 1f", "R0 a A 5", "C0 a a 1f", "C0 SUB sub! 1f", "C0 x$1 X$1 1f"):
            cards, done, _ = allowed(raw + "\n")
            self.assertEqual(cards, [".subckt cell a b", ".ends"], raw)
            self.assertEqual(done.get("dropped a card joining a node to itself"), 1, raw)
        cards, _, _ = allowed("R0 a b 5\n")
        self.assertEqual(cards[1:-1], ["R0 a b 5"])
        cards, done, _ = allowed("R4 a a -3\n")           # negative: passed on, for the gate to refuse
        self.assertEqual((cards[1:-1], done), (["R4 a a -3"], {PASSED_ON: 1}))

    def test_refused_cards_passed_on(self):
        for raw in PASSED_ON_CASES:
            cards, done, _ = allowed(raw + "\n")
            self.assertEqual(cards[1:-1], [raw], raw)
            self.assertEqual(done, {PASSED_ON: 1}, raw)

    def test_node_name_not_plain_renamed(self):
        cards, done, net = allowed("C0 \\$2 sub! 8.48971f\nC1 \\$2 a 1f\n")
        self.assertEqual(cards[1:-1], ["C0 pxn1 0 8.48971f", "C1 pxn1 a 1f"])
        self.assertIn("* calib/flow.py: node \\$2 is written pxn1", net)
        cards, _, _ = allowed("C0 \\$2 pxn1 1f\n")
        self.assertEqual(cards[1:-1], ["C0 pxn2 pxn1 1f"])
        for plain in ("a_66204_5863#", "x.t1", "n[0]", "a/b", "a:b", "a-b", "a|b", "a<b>", "c\\[0\\]", "a\\b"):
            cards, _, _ = allowed("C0 %s b 1f\n" % plain)
            self.assertEqual(cards[1:-1], ["C0 %s b 1f" % plain], plain)
        for odd in ("a$b", "$", "{a}", "a=b", "a'b", "a\"b", "a(b)", "a,b"):
            cards, _, _ = allowed("C0 %s b 1f\n" % odd)
            self.assertEqual(cards[1:-1], ["C0 pxn1 b 1f"], odd)

    def test_new_name_avoids_names_in_any_case(self):
        # the names a new pxn<k> must avoid are folded to lower case, as the gate's reader folds names: a name in
        # use in upper or mixed case is avoided (PX2, for the lead's L1)
        for used in ("PXN1", "Pxn1", "pXn1"):
            cards, done, net = allowed("C0 a$b %s 1f\nC1 a$b x 2f\nC2 %s y 3f\n" % (used, used))
            self.assertEqual(cards[1:-1], ["C0 pxn2 %s 1f" % used, "C1 pxn2 x 2f", "C2 %s y 3f" % used], used)
            self.assertIn("* calib/flow.py: node a$b is written pxn2", net, used)
        # two spellings of one name that is not plain, in two cases: one node, as ngspice reads them
        cards, _, net = allowed("C0 pxn1 a 1f\nC1 Q$1 b 1f\nC2 q$1 a 1f\n")
        self.assertEqual(cards[1:-1], ["C0 pxn1 a 1f", "C1 pxn2 b 1f", "C2 pxn2 a 1f"])
        self.assertIn("* calib/flow.py: node Q$1, q$1 is written pxn2", net)

    def test_comments_kept_printable(self):
        _, _, net = allowed("* NGSPICE file created from wire_r.ext\n* bell\x07here\nC0 a b 1f\n")
        self.assertEqual(net.split("\n")[:2], ["* NGSPICE file created from wire_r.ext", "* bellhere"])


class GateReader(unittest.TestCase):
    """What the gate's reader (calib/gate/strict.py, read_rc_netlist) makes of the flow's netlist: every card the
    flow passes on is refused; the cards it shapes are read as written out here (PX2)."""

    def read(self, text):
        net, _, _ = flow.to_allowed(text, "cell", ["a", "b"], set(SUB))
        d = tempfile.mkdtemp(prefix="pxtest-gate-")
        try:
            path = os.path.join(d, "n.spice")
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(net)
            return gate_strict().read_rc_netlist(path, "cell", ["a", "b"])
        finally:
            shutil.rmtree(d)

    def test_passed_on_refused(self):
        strict = gate_strict()
        for raw in PASSED_ON_CASES + ["C0 a b 1e-400", "C0 a b 1e-320"]:
            try:
                self.read(raw + "\nC9 a b 1f\n")
                got = None
            except Exception as exc:
                got = exc
            self.assertIsInstance(got, strict.Refused, raw)

    def test_shaped_read(self):
        cases = [("C0 a b 1fF", {("a", "b"): 1e-15}, []), ("C1 a SUB! 2f", {("0", "a"): 2e-15}, []),
                 ("R0 a b 3MEGohm", {}, [("a", "b", 3e6)]), ("C0 a$b b 1f", {("b", "pxn1"): 1e-15}, [])]
        for raw, caps, res in cases:
            got = self.read(raw + "\n")
            self.assertEqual((got["C"], got["R"]), (caps, res), raw)


class Refusals(unittest.TestCase):
    """The commands refuse what the flow does not do: exit 2, a message, no file written. Each case is classed by
    what it holds: an extractor the flow does not take, a kit it does not take, a kit and an extractor given in each
    other's place, or a command it does not know (PX2, for the lead's L2)."""

    def run_main(self, args):
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err):
                code = flow.main(args)
        except Exception as exc:          # anything but exit 2 is a failure of this test, not an error
            code = exc
        return code, err.getvalue()

    def test_each(self):
        d = tempfile.mkdtemp(prefix="pxtest-refuse-")
        try:
            out = os.path.join(d, "out")
            gds = os.path.join(d, "none.gds")
            cases = [  # (the class of the case, args, words of the message)
                ("extractor", ["extract", "fastercap", "sky130A", gds, "c", out], "does not extract with fastercap on sky130A"),
                ("extractor", ["extract", "fastercap", "ihp-sg13g2", gds, "c", out], "does not extract with fastercap on ihp-sg13g2"),
                ("kit", ["extract", "magic", "gf180mcuD", gds, "c", out], "does not extract with magic on gf180mcuD"),
                ("kit", ["extract", "kpex", "gf180mcuD", gds, "c", out], "does not extract with kpex on gf180mcuD"),
                ("extractor", ["files", "fastercap", "sky130A", out], "does not extract with fastercap on sky130A"),
                ("kit", ["files", "magic", "gf180mcuD", out], "does not extract with magic on gf180mcuD"),
                ("swapped", ["extract", "sky130A", "magic", gds, "c", out], "does not extract with sky130A on magic"),
                ("command", ["bogus"], "usage:"),
                ("command", ["offers"], "usage:"),
                ("command", ["extract", "magic", "ihp-sg13g2", gds, "c"], "usage:"),
                ("command", ["files", "magic", "ihp-sg13g2"], "usage:"),
            ]
            for kind, args, words in cases:
                code, msg = self.run_main(args)
                self.assertEqual(code, 2, (kind, args))
                self.assertIn(words, msg, (kind, args))
                self.assertFalse(os.path.exists(out), (kind, args))
        finally:
            shutil.rmtree(d)


class Timeout(unittest.TestCase):
    """A program that does not end within the flow's time is stopped, and the flow ends by FlowFault (exit 2)."""

    def test_stopped(self):
        d = tempfile.mkdtemp(prefix="pxtest-time-")
        saved = flow.TIMEOUT_S
        sleeper = [sys.executable, "-c", "import time; time.sleep(30)"]
        try:
            flow.TIMEOUT_S = 1
            for call in (lambda: flow.run_program(sleeper, d), lambda: flow.last_line_out(sleeper, 1)):
                try:
                    call()
                    got = None
                except Exception as exc:          # a TimeoutExpired here is a failure of this test, not an error
                    got = exc
                self.assertIsInstance(got, flow.FlowFault)
                self.assertIn("within 1 s", str(got))
        finally:
            flow.TIMEOUT_S = saved
            shutil.rmtree(d)


class Replace(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="pxtest-")
        self.copy = os.path.join(self.d, "x", "k.tech")
        os.makedirs(os.path.dirname(self.copy))
        io.open(self.copy, "w").write("x\n")

    def tearDown(self):
        shutil.rmtree(self.d)

    def write(self, data):
        p = os.path.join(self.d, "r.json")
        with io.open(p, "w") as f:
            json.dump(data, f)
        return p

    def test_none_is_empty(self):
        self.assertEqual(flow.read_replace(None), {})

    @unittest.skipUnless(os.name == "posix", "the image's paths")
    def test_good(self):
        self.assertEqual(flow.read_replace(self.write({"replace": {"/pdk/a//k.tech": self.copy}})), {"/pdk/a/k.tech": self.copy})

    def test_refused_each(self):
        for data in ({"replacement": {"/pdk/k.tech": self.copy}}, {"replace": {}, "x": 1}, {"replace": ["/pdk/k.tech"]},
                     {"replace": {"/pdk/k.tech": os.path.join(self.d, "nothing.tech")}},
                     {"replace": {"/pdk/other.tech": self.copy}}, [1]):
            with self.assertRaises(flow.FlowFault, msg=repr(data)):
                flow.read_replace(self.write(data))


class Offers(unittest.TestCase):
    def test_pairs(self):
        pairs = [(e, k) for e, k in flow.OFFERED] + [(e, k) for e, k, _ in flow.NOT_OFFERED]
        self.assertEqual(sorted(pairs), [("kpex", "ihp-sg13g2"), ("kpex", "sky130A"), ("magic", "ihp-sg13g2"), ("magic", "sky130A")])
        self.assertIn(("magic", "ihp-sg13g2"), flow.OFFERED)         # the pair the gate must find offered
        self.assertEqual(flow.OFFERED, [("magic", "ihp-sg13g2"), ("magic", "sky130A")])

    def test_reasons(self):
        # the gate's check (calib/gate/check.py) takes a reason of 1 to 300 printable characters; the words are the
        # flow's own (the gate judges nothing of a reason)
        for e, k, r in flow.NOT_OFFERED:
            self.assertTrue(r.isprintable() and 0 < len(r) <= 300, r)
            self.assertIn("no resistor", r)
            self.assertIn("klayout_pex_protobuf", r)
            self.assertNotRegex(r, r"[0-9]+\.[0-9]+\.[0-9]+", "a typed version in the reason")


@unittest.skipUnless(os.name == "posix", "a program on PATH written as a shell script")
class Version(unittest.TestCase):
    """The version the flow gives is the one the Magic on PATH gives: a stand-in `magic` that prints 9.9.999 for
    --version is put first on PATH (PX2, for finding 7)."""

    def test_offers_give_the_magic_on_path(self):
        d = tempfile.mkdtemp(prefix="pxtest-ver-")
        saved = os.environ.get("PATH", "")
        try:
            fake = os.path.join(d, "magic")
            with io.open(fake, "w", encoding="utf-8", newline="\n") as f:
                f.write("#!/bin/sh\necho 'a line before'\necho 9.9.999\n")
            os.chmod(fake, os.stat(fake).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
            os.environ["PATH"] = d + os.pathsep + saved
            try:
                got = [o["version"] for o in flow.offers()["offers"]]
            except Exception as exc:
                got = exc
            self.assertEqual(got, ["magic 9.9.999"] * 2)
        finally:
            os.environ["PATH"] = saved
            shutil.rmtree(d)


@unittest.skipUnless(IN_IMAGE, "needs the tool image")
class InImage(unittest.TestCase):
    """The flow run as the gate runs it (a separate process, `python3 -I -B`, in a fresh directory), on structures
    drawn here (the gate's layout is not read)."""

    @classmethod
    def setUpClass(cls):
        import gdstk
        cls.d = tempfile.mkdtemp(prefix="pxtest-img-")
        lib = gdstk.Library(name="pxtest", unit=1e-6, precision=1e-9)
        # SG13G2's GDS layers, from its Magic GDS-input rules (ihp-sg13g2-cifin: 'calma MET1 8 0', 'calma MET1TXT 8 25',
        # 'calma MET1PIN 8 2', 'calma MET2 10 0', 'calma MET2TXT 10 25')
        for name, side in (("plate_a", 50.0), ("plate_b", 25.0)):
            c = lib.new_cell(name)
            c.add(gdstk.rectangle((-5, -5), (side + 5, side + 5), layer=8, datatype=0))
            c.add(gdstk.Label("bot", (-2.5, -2.5), layer=8, texttype=25))
            c.add(gdstk.rectangle((0, 0), (side, side), layer=10, datatype=0))
            c.add(gdstk.Label("top", (side / 2, side / 2), layer=10, texttype=25))
        c = lib.new_cell("wire")
        c.add(gdstk.rectangle((0, 0), (100, 0.5), layer=8, datatype=0))
        c.add(gdstk.rectangle((0, 0), (0.5, 0.5), layer=8, datatype=2))
        c.add(gdstk.rectangle((99.5, 0), (100, 0.5), layer=8, datatype=2))
        c.add(gdstk.Label("a", (0.25, 0.25), layer=8, texttype=2))
        c.add(gdstk.Label("b", (99.75, 0.25), layer=8, texttype=2))
        c = lib.new_cell("nolabel")
        c.add(gdstk.rectangle((0, 0), (10, 10), layer=8, datatype=0))
        cls.gds = os.path.join(cls.d, "t.gds")
        lib.write_gds(cls.gds)
        # sky130A's met1, from its Magic GDS-input rules (the same layers calib/compare.py checks: 'calma MET1 68 20',
        # 'calma MET1TXT 68 5'): a plate with one text label
        lib = gdstk.Library(name="pxtest_sky", unit=1e-6, precision=1e-9)
        c = lib.new_cell("sky_plate")
        c.add(gdstk.rectangle((0, 0), (20, 20), layer=68, datatype=20))
        c.add(gdstk.Label("w", (10, 10), layer=68, texttype=5))
        cls.gds_sky = os.path.join(cls.d, "sky.gds")
        lib.write_gds(cls.gds_sky)
        cls.extract_file = os.path.join(os.environ["PDK_ROOT"], "ihp-sg13g2", "libs.tech", "magic", "ihp-sg13g2-extract.tech")
        # a copy of the kit's extraction file with every defaultoverlap figure times 3 (the test's own scaler)
        cls.copy = os.path.join(cls.d, "copy", "ihp-sg13g2-extract.tech")
        os.makedirs(os.path.dirname(cls.copy))
        out, cls.scaled = [], 0
        for line in io.open(cls.extract_file, encoding="utf-8", errors="surrogateescape").read().split("\n"):
            w = line.split()
            if w and w[0] == "defaultoverlap":
                num = [t for t in w[1:] if re.match(r"^[0-9]*\.?[0-9]+(?:e[-+]?[0-9]+)?$", t, re.I)][0]
                line = line.replace(num, repr(float(num) * 3.0), 1)
                cls.scaled += 1
            out.append(line)
        io.open(cls.copy, "w", encoding="utf-8", errors="surrogateescape", newline="\n").write("\n".join(out))
        cls.rj = os.path.join(cls.d, "replace.json")
        json.dump({"replace": {cls.extract_file: cls.copy}}, io.open(cls.rj, "w"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d)

    def run_flow(self, *args, wd=None, env=None):
        wd = wd or tempfile.mkdtemp(dir=self.d)
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(CALIB, "flow.py")] + list(args), cwd=wd,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600,
                           env=dict(os.environ, **(env or {})))
        return p.returncode, p.stdout.decode("utf-8", "replace"), wd

    def extract(self, cell, replace=None, wd=None, env=None, kit="ihp-sg13g2", gds=None, ext="magic"):
        args = ["extract", ext, kit, gds or self.gds, cell, "out.spice"] + ([replace] if replace else [])
        code, log, wd = self.run_flow(*args, wd=wd, env=env)
        self.assertEqual(code, 0, log[-2000:])
        return os.path.join(wd, "out.spice"), log, wd

    def per_area(self, replace=None):
        st = gate_strict()
        c = []
        for cell in ("plate_a", "plate_b"):
            path, _, _ = self.extract(cell, replace)
            c.append(st.read_rc_netlist(path, cell, ["top", "bot"])["C"][("bot", "top")])
        s1, s2 = 50.0, 25.0
        return (c[0] * s2 - c[1] * s1) / (s1 * s1 * s2 - s2 * s2 * s1) * 1e18

    @staticmethod
    def cards(path):
        return [l for l in io.open(path, encoding="utf-8").read().split("\n") if l and not l.startswith("*")]

    def test_extraction_files(self):
        pdk = os.environ["PDK_ROOT"]
        self.assertEqual(flow.extraction_files("magic", "ihp-sg13g2"), [os.path.join(pdk, "ihp-sg13g2", "libs.tech", "magic", "ihp-sg13g2-extract.tech")])
        self.assertEqual(flow.extraction_files("magic", "sky130A"), [os.path.join(pdk, "sky130A", "libs.tech", "magic", "sky130A.tech")])
        for kit in ("ihp-sg13g2", "sky130A"):
            files = flow.extraction_files("kpex", kit)
            self.assertEqual(len(files), 1)
            self.assertIn("klayout_pex_protobuf", files[0])
            self.assertTrue(files[0].endswith(".json"))

    def test_offers_command(self):
        code, log, wd = self.run_flow("offers", "o.json")
        self.assertEqual(code, 0, log)
        data = json.load(io.open(os.path.join(wd, "o.json")))
        self.assertEqual(sorted(data), ["not_offered", "offers"])
        self.assertEqual([(o["extractor"], o["kit"]) for o in data["offers"]], flow.OFFERED)
        self.assertEqual([o["version"] for o in data["offers"]], [flow.magic_version()] * 2)
        self.assertRegex(flow.magic_version(), r"^magic [0-9]+\.[0-9]+\.[0-9]+$")

    def test_first_line_names_the_extracting_magic(self):
        # Magic's banner, 'Magic <major.minor> revision <n>', read here by the test's own pattern from the log
        path, log, _ = self.extract("plate_b")
        m = re.search(r"^Magic ([0-9]+)\.([0-9]+) revision ([0-9]+) ", log, re.M)
        self.assertIsNotNone(m, log[-2000:])
        first = io.open(path, encoding="utf-8").read().split("\n")[0]
        self.assertTrue(first.startswith("* calib/flow.py: magic %s.%s.%s on ihp-sg13g2, cell plate_b; read " % m.groups()), first)

    def test_version_held_against_the_extracting_magic(self):
        # a `magic` first on PATH that gives another version for --version and runs the image's Magic otherwise:
        # the version would not be the extracting Magic's, so the flow refuses (PX2, for finding 7)
        real = shutil.which("magic")
        bin_dir = tempfile.mkdtemp(dir=self.d)
        fake = os.path.join(bin_dir, "magic")
        with io.open(fake, "w", encoding="utf-8", newline="\n") as f:
            f.write('#!/bin/sh\nif [ "$1" = "--version" ]; then echo 0.0.1; exit 0; fi\nexec %s "$@"\n' % real)
        os.chmod(fake, os.stat(fake).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        code, log, wd = self.run_flow("extract", "magic", "ihp-sg13g2", self.gds, "plate_b", "out.spice",
                                      env={"PATH": bin_dir + os.pathsep + os.environ.get("PATH", "")})
        self.assertEqual(code, 2, log[-2000:])
        self.assertIn("`magic --version` gives magic 0.0.1", log)
        self.assertFalse(os.path.exists(os.path.join(wd, "out.spice")))

    def test_plate_per_area_against_the_itf(self):
        # SG13G2's ITF (sg13g2_typ.itf): Metal1 0.420 thick in ox1 of 0.960, er 4.1: 8.8541878 x 4.1 / 0.54 aF/um^2
        # (PX). The band, 2 %, is the test's own (the gate's is 10 %): Magic gave 0.995 of it in round 1
        hand = 8.8541878128 * 4.1 / (0.960 - 0.420)
        a = self.per_area()
        self.assertLess(abs(a / hand - 1), 0.02, "%.3f against %.3f" % (a, hand))

    def test_plate_moves_with_the_handed_copy(self):
        # every defaultoverlap figure times 3: the plate per area times 3, within the test's own 1 % (PX)
        self.assertGreater(self.scaled, 0)
        a0, a3 = self.per_area(), self.per_area(self.rj)
        self.assertLess(abs(a3 / a0 - 3.0), 0.03, "%.4f" % (a3 / a0))

    def test_log_names_the_copy(self):
        _, log, _ = self.extract("plate_b", self.rj)
        self.assertIn("Magic reads ihp-sg13g2-extract.tech as %s" % self.copy, log)
        _, log, _ = self.extract("plate_b")
        self.assertIn("Magic reads ihp-sg13g2-extract.tech as %s" % self.extract_file, log)

    def test_planted_include_not_read(self):
        # a file of an included name in the output's directory, where Magic looks first for an include when it runs
        # there: the x3 copy as ihp-sg13g2-extract.tech; the netlist is the same as with none (PX2, for finding 1)
        clean, _, _ = self.extract("plate_b")
        wd = tempfile.mkdtemp(dir=self.d)
        planted = os.path.join(wd, "ihp-sg13g2-extract.tech")
        shutil.copyfile(self.copy, planted)
        before = flow.sha256(planted)
        path, _, _ = self.extract("plate_b", wd=wd)
        self.assertEqual(self.cards(path), self.cards(clean))
        self.assertEqual(flow.sha256(planted), before)

    def test_magic_files_kept_beside_the_output(self):
        _, _, wd = self.extract("plate_b")
        self.assertEqual(sorted(os.listdir(wd)), ["out.spice", "plate_b.ext", "plate_b.magic.spice", "run.tcl"])

    def test_wire_resistance(self):
        # SG13G2's ITF: Metal1 RPSQ 0.110 ohm/sq; from the centre of pin a to that of pin b, 99.5 um at 0.5 um: 199
        # squares (PX); the band, 1 %, is the test's own
        path, _, _ = self.extract("wire")
        net = gate_strict().read_rc_netlist(path, "wire", ["a", "b"])
        r = gate_strict().effective_r(net["R"], "a", "b")
        self.assertIsNotNone(r)
        self.assertLess(abs(r / (0.110 * 199) - 1), 0.01, "%.3f" % r)

    def test_netlist_passes_the_gate_reader(self):
        path, _, _ = self.extract("plate_a")
        net = gate_strict().read_rc_netlist(path, "plate_a", ["top", "bot"])
        self.assertIn(("bot", "top"), net["C"])
        self.assertIn(("0", "bot"), net["C"])
        self.assertLessEqual(set(net["C"]), {("0", "bot"), ("0", "top"), ("bot", "top")})

    def test_sky130a_substrate_is_node_0(self):
        # Magic on sky130A: its substrate, VSUBS, read from Magic's own .ext, is written as node 0 (PX2, for 13o)
        path, _, _ = self.extract("sky_plate", kit="sky130A", gds=self.gds_sky)
        net = gate_strict().read_rc_netlist(path, "sky_plate", ["w"])
        self.assertIn(("0", "w"), net["C"])
        self.assertEqual([c for c in self.cards(path) if "vsubs" in c.lower()], [])

    def test_kpex_writes_no_resistor(self):
        # KLayout-PEX's 2.5D engine on the wire with two pins: no R card, one or more C cards: the reason the flow
        # gives for not offering it (PX2, for 13o)
        path, _, _ = self.extract("wire", ext="kpex")
        cards = self.cards(path)
        self.assertEqual([c for c in cards if c[0] in "Rr"], [])
        self.assertTrue([c for c in cards if c[0] in "Cc"], cards)

    def test_unread_replacement_refused(self):
        kit_file = os.path.join(os.environ["PDK_ROOT"], "ihp-sg13g2", "libs.tech", "magic", "ihp-sg13g2.magicrc")
        copy = os.path.join(self.d, "copy2", "ihp-sg13g2.magicrc")
        os.makedirs(os.path.dirname(copy), exist_ok=True)
        shutil.copyfile(kit_file, copy)
        rj = os.path.join(self.d, "replace2.json")
        json.dump({"replace": {kit_file: copy}}, io.open(rj, "w"))
        code, log, wd = self.run_flow("extract", "magic", "ihp-sg13g2", self.gds, "plate_b", "out.spice", rj)
        self.assertEqual(code, 2, log)
        self.assertIn("which Magic does not read", log)
        self.assertFalse(os.path.exists(os.path.join(wd, "out.spice")))

    def test_no_label_refused(self):
        code, log, _ = self.run_flow("extract", "magic", "ihp-sg13g2", self.gds, "nolabel", "out.spice")
        self.assertEqual(code, 2, log)
        self.assertIn("has no label", log)

    def test_not_extracted_pairs_refused(self):
        for args in (("extract", "magic", "gf180mcuD", self.gds, "plate_b", "out.spice"),
                     ("extract", "fastercap", "sky130A", self.gds, "plate_b", "out.spice"),
                     ("files", "magic", "gf180mcuD", "f.json"), ("files", "fastercap", "sky130A", "f.json"), ("bogus",)):
            code, log, wd = self.run_flow(*args)
            self.assertEqual(code, 2, args)
            self.assertEqual(os.listdir(wd), [], args)

    def test_labels(self):
        self.assertEqual(flow.labels_of(self.gds, "plate_a"), ["bot", "top"])
        self.assertEqual(flow.labels_of(self.gds, "wire"), ["a", "b"])
        with self.assertRaises(flow.FlowFault):
            flow.labels_of(self.gds, "absent")

    def test_nothing_left_behind(self):
        # an ordinary run, its temporary directory a private one: no link in the output's directory and no
        # pxflow- directory left (a flow that is killed does leave one: calib/README.md)
        tmp = tempfile.mkdtemp(dir=self.d)
        _, _, wd = self.extract("plate_b", self.rj, env={"TMPDIR": tmp})
        for top, dirs, files in os.walk(wd):
            for n in dirs + files:
                self.assertFalse(os.path.islink(os.path.join(top, n)), os.path.join(top, n))
        self.assertEqual([n for n in os.listdir(tmp) if n.startswith("pxflow-")], [])


if __name__ == "__main__":
    unittest.main()
