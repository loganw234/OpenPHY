"""Tests of calib/flow.py. The classes marked "in the image" need the tool image (PDK_ROOT, Magic, gdstk) and skip
elsewhere: run them with `python -I env/run -- python3 -I -B calib/tests/run.py`.

Every case is written out. Expected values come from the kits' own files, named where each is typed, or from the
flow's contract (calib/gate/README.md, "What the parcel provides"); none is read from calib/gate/authority.json."""
import importlib.util
import io
import json
import os
import re
import shutil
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


def allowed(text, ports=("a", "b"), cell="cell", sub=SUB):
    net, done, nodes = flow.to_allowed(text, cell, list(ports), set(sub))
    cards = [l for l in net.split("\n") if l and not l.startswith("*")]
    return cards, done, net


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
        cases = [("C1 a sub 1f", "C1 a 0 1f"), ("C2 sub! a 1f", "C2 0 a 1f"), ("R3 sub a 5", "R3 0 a 5"),
                 ("C4 a subx 1f", "C4 a subx 1f"), ("C5 a su 1f", "C5 a su 1f"), ("C6 a SUB 1f", "C6 a SUB 1f")]
        for raw, want in cases:
            cards, _, _ = allowed(raw + "\n")
            self.assertEqual(cards[1:-1], [want], raw)

    def test_letters_after_the_scale_cut(self):
        cases = [("C0 a b 1fF", "C0 a b 1f"), ("C0 a b 2.5pF", "C0 a b 2.5p"), ("R0 a b 3MEGohm", "R0 a b 3MEG"),
                 ("R0 a b 7ohm", "R0 a b 7"), ("C0 a b 1f", "C0 a b 1f"), ("C0 a b 1e-15F", "C0 a b 1e-15F"),
                 ("R0 a b 68.613", "R0 a b 68.613")]
        for raw, want in cases:
            cards, done, _ = allowed(raw + "\n")
            self.assertEqual(cards[1:-1], [want], raw)
            self.assertEqual(done.get("cut the letters after a value's scale suffix", 0), 0 if raw == want else 1, raw)

    def test_value_zero_dropped_and_above_zero_kept(self):
        for v in ("0", "0.0", "0e5", "0f", "0.000p", "-0", "+0.0"):
            cards, done, _ = allowed("C0 a b %s\n" % v)
            self.assertEqual(cards, [".subckt cell a b", ".ends"], v)
            self.assertEqual(done, {"dropped a card of value 0": 1}, v)
        for v in ("1e-30", "0.001f", "1e-300", "5"):
            cards, _, _ = allowed("C0 a b %s\n" % v)
            self.assertEqual(cards[1:-1], ["C0 a b %s" % v], v)

    def test_self_join_dropped(self):
        for raw in ("C0 sub sub! 1f", "C0 sub sub 1f", "R0 a A 5", "C0 a a 1f"):
            cards, done, _ = allowed(raw + "\n")
            self.assertEqual(cards, [".subckt cell a b", ".ends"], raw)
            self.assertEqual(done, {"dropped a card joining a node to itself": 1}, raw)
        cards, _, _ = allowed("R0 a b 5\n")
        self.assertEqual(cards[1:-1], ["R0 a b 5"])

    def test_refused_cards_passed_on(self):
        cases = ["C4 a b -0.5f", "R4 a b -3", "M1 d g s b nmos", "X1 a b sub cellname", "C5 a b 1f m=2", "L1 a b 1n",
                 "+ a continuation", "C6 a b"]
        for raw in cases:
            cards, done, _ = allowed(raw + "\n")
            self.assertEqual(cards[1:-1], [raw], raw)
        for raw in ("C4 a b -0.5f", "R4 a b -3"):
            self.assertNotIn("dropped", " ".join(allowed(raw + "\n")[1]), raw)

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

    def test_comments_kept_printable(self):
        _, _, net = allowed("* NGSPICE file created from wire_r.ext\n* bell\x07here\nC0 a b 1f\n")
        self.assertEqual(net.split("\n")[:2], ["* NGSPICE file created from wire_r.ext", "* bellhere"])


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
        for e, k, r in flow.NOT_OFFERED:
            self.assertTrue(r.isprintable() and 0 < len(r) <= 300, r)
            self.assertIn("no resistor", r)
            self.assertIn("klayout_pex_protobuf", r)


@unittest.skipUnless(IN_IMAGE, "needs the tool image")
class InImage(unittest.TestCase):
    """The flow run as the gate runs it, on structures drawn here (the gate's layout is not read)."""

    @classmethod
    def setUpClass(cls):
        import gdstk
        cls.d = tempfile.mkdtemp(prefix="pxtest-img-")
        cls.tmp_before = set(n for n in os.listdir(tempfile.gettempdir()) if n.startswith("pxflow-"))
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

    def run_flow(self, *args):
        wd = tempfile.mkdtemp(dir=self.d)
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(CALIB, "flow.py")] + list(args), cwd=wd,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        return p.returncode, p.stdout.decode("utf-8", "replace"), wd

    def extract(self, cell, replace=None):
        args = ["extract", "magic", "ihp-sg13g2", self.gds, cell, "out.spice"] + ([replace] if replace else [])
        code, log, wd = self.run_flow(*args)
        self.assertEqual(code, 0, log[-2000:])
        return os.path.join(wd, "out.spice"), log, wd

    def strict(self):
        spec = importlib.util.spec_from_file_location("px_gate_strict", os.path.join(CALIB, "gate", "strict.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def per_area(self, replace=None):
        st = self.strict()
        c = []
        for cell in ("plate_a", "plate_b"):
            path, _, _ = self.extract(cell, replace)
            c.append(st.read_rc_netlist(path, cell, ["top", "bot"])["C"][("bot", "top")])
        s1, s2 = 50.0, 25.0
        return (c[0] * s2 - c[1] * s1) / (s1 * s1 * s2 - s2 * s2 * s1) * 1e18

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
        self.assertTrue(flow.magic_version().startswith("magic 8.3."))

    def test_plate_per_area_against_the_itf(self):
        # SG13G2's ITF (sg13g2_typ.itf): Metal1 0.420 thick in ox1 of 0.960, er 4.1: 8.8541878 x 4.1 / 0.54 aF/um^2
        hand = 8.8541878128 * 4.1 / (0.960 - 0.420)
        a = self.per_area()
        self.assertLess(abs(a / hand - 1), 0.02, "%.3f against %.3f" % (a, hand))

    def test_plate_moves_with_the_handed_copy(self):
        self.assertGreater(self.scaled, 0)
        a0, a3 = self.per_area(), self.per_area(self.rj)
        self.assertLess(abs(a3 / a0 - 3.0), 0.03, "%.4f" % (a3 / a0))

    def test_log_names_the_copy(self):
        _, log, _ = self.extract("plate_b", self.rj)
        self.assertIn("Magic reads ihp-sg13g2-extract.tech as %s" % self.copy, log)
        _, log, _ = self.extract("plate_b")
        self.assertIn("Magic reads ihp-sg13g2-extract.tech as %s" % self.extract_file, log)

    def test_wire_resistance(self):
        # SG13G2's ITF: Metal1 RPSQ 0.110 ohm/sq; from the centre of pin a to that of pin b, 99.5 um at 0.5 um: 199 squares
        path, _, _ = self.extract("wire")
        net = self.strict().read_rc_netlist(path, "wire", ["a", "b"])
        r = self.strict().effective_r(net["R"], "a", "b")
        self.assertIsNotNone(r)
        self.assertLess(abs(r / (0.110 * 199) - 1), 0.01, "%.3f" % r)

    def test_netlist_passes_the_gate_reader(self):
        path, _, _ = self.extract("plate_a")
        net = self.strict().read_rc_netlist(path, "plate_a", ["top", "bot"])
        self.assertIn(("bot", "top"), net["C"])
        self.assertIn(("0", "bot"), net["C"])
        self.assertLessEqual(set(net["C"]), {("0", "bot"), ("0", "top"), ("bot", "top")})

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
        for args in (("extract", "magic", "gf180mcuD", self.gds, "plate_b", "out.spice"), ("files", "magic", "gf180mcuD", "f.json"),
                     ("files", "fastercap", "sky130A", "f.json"), ("bogus",)):
            code, log, _ = self.run_flow(*args)
            self.assertEqual(code, 2, args)

    def test_labels(self):
        self.assertEqual(flow.labels_of(self.gds, "plate_a"), ["bot", "top"])
        self.assertEqual(flow.labels_of(self.gds, "wire"), ["a", "b"])
        with self.assertRaises(flow.FlowFault):
            flow.labels_of(self.gds, "absent")

    def test_nothing_left_behind(self):
        _, _, wd = self.extract("plate_b", self.rj)
        for top, dirs, files in os.walk(wd):
            for n in dirs + files:
                self.assertFalse(os.path.islink(os.path.join(top, n)), os.path.join(top, n))
        after = set(n for n in os.listdir(tempfile.gettempdir()) if n.startswith("pxflow-"))
        self.assertEqual(after - self.tmp_before, set())


if __name__ == "__main__":
    unittest.main()
