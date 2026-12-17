"""Tests of calib/flow.py. The one class marked "in the image", InImage, needs the tool image and skips elsewhere
(IN_IMAGE: PDK_ROOT set and a `magic` on PATH; its set-up imports gdstk); Replace.test_good and
Version.test_offers_give_the_magic_on_path need a POSIX system and skip elsewhere.
Run them with `python -I env/run -- python3 -I -B calib/tests/run.py`.

Every case is written out, but for the in-image copier's lines (every defaultoverlap line of the kit's extraction
file, its figure times 3), which are the kit file's, and for what InImage takes from the image itself: the two
versions it makes from the image's Magic (its revision one digit short, a digit after it), the offers and the
version it expects, read from flow.OFFERED and flow.magic_version(), the banner's version read from the log, the kit
files' paths under PDK_ROOT, and what a case compares with the image's own run (a clean extraction's cards, a
file's sha256 before, the plate per area before the copy). Where an expected value is typed, a comment
names the writer whose commit typed it (PX: round 1, commit bac8302; PX2: round 2; PX3: round 3; PX4: round 4; PX5:
round 5; PX6: round 6) and what it was worked from: flow.py's docstring, the gate's contract (calib/gate/README.md,
"What the parcel provides") and its reader (calib/gate/strict.py), the kits' own files named there, or a run of a
verifier's or of the writer's own named beside it; none is read from calib/gate/authority.json.

A test that waits for a refusal takes it only as the refusal (FlowFault, exit 2 with no traceback, or the gate's
Refused) with its words (but Replace.test_refused_each, GateReader.test_passed_on_refused and InImage.test_labels's
cell not held, which take the exception alone), and lets every other exception through as an error of the test: a
crash of the code is never counted as the test's own failure. A test that runs the flow as a program raises Crashed
(an error, not a failure) when the program's output holds a Python traceback. The two exceptions a test names and
turns into its own failure are Timeout.test_stopped's subprocess.TimeoutExpired and
Replace.test_refused_not_json_or_a_key_twice's ValueError, the cases those tests hold."""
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
DROPPED_SELF = "dropped a card joining a node to itself"
RENAMED = "wrote a node name the allow-list does not take as a plain name as a new one"
# The label check's two refusals, each as the flow prints it, its one line (typed by PX5, round 5, from extract()):
# the first for a label that is the substrate's name, 0 or gnd (%s: the labels named, then the kit), the second for a
# label that is no node of the cards the flow shapes (%s: the labels named). The labels named are "the label 'a' is"
# for one label and "each of the labels 'a', 'b' is" for more, in sorted order (flow.the_labels()).
GROUND = ("flow.py: %s the substrate's name on %s or 0, the node this flow writes the substrate as, or gnd, which "
          "ngspice reads as its ground: its net and the substrate would be one node")
NO_NODE = "flow.py: %s no node of the extractor's cards as this flow shapes them: its port would hold no card"
# The cells of InImage's labels.gds, each with its labels in the order drawn, one a square (InImage.setUpClass): the
# first three PX4's (round 4), the next eight PX5's (round 5), the last three PX6's (round 6). Which test takes each:
# zeronet test_label_spelled_as_node_0_refused; gnd_lower and gnd_upper test_label_gnd_refused; subbb, zero_blank,
# gnd_bang and zero_bang test_label_no_node_refused; vsubs_kpex test_label_no_node_refused_kpex; sub_after,
# two_refused, two_no_node, three_refused and three_no_node test_label_refusal_names_each_label; fold_x
# test_labels_folding_to_one_name_taken.
LABEL_CELLS = [
    ("zeronet", ("0", "x")),                # 0, the node the flow writes the substrate as
    ("gnd_lower", ("gnd", "x")),            # ngspice's ground
    ("gnd_upper", ("GND", "x")),            # the same in upper case
    ("subbb", ("sub!!", "x")),              # SG13G2's substrate name sub! with one more '!'
    ("zero_blank", ("0 ", "x")),            # 0 with a blank after it
    ("gnd_bang", ("gnd!", "x")),            # a global label of Magic's (a '!' at its end)
    ("zero_bang", ("0!", "x")),             # 0 as a global label of Magic's
    ("vsubs_kpex", ("VSUBS", "x")),         # for KLayout-PEX on SG13G2
    ("sub_after", ("sub", "a")),            # the refused label sorts after the other
    ("two_refused", ("sub", "0", "a")),     # two refused by the first refusal, beside a third that sorts between
    ("two_no_node", ("gnd!", "0!", "x")),   # two refused by the second refusal, beside x
    ("three_refused", ("sub", "0", "gnd", "a")),      # three refused by the first refusal, `a` sorting between
    ("three_no_node", ("gnd!", "0!", "sub!!", "x")),  # three refused by the second refusal, beside x
    ("fold_x", ("x", "X")),                 # two labels that fold to one name, each on a net of its own
]


class Crashed(Exception):
    """The flow, run as a program, ended in a Python traceback: an error of the test, never its failure."""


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


def ngspice_ground():
    """calib/tests/ngspice_ground.py, loaded by its path (PX5)."""
    spec = importlib.util.spec_from_file_location("px_ngspice_ground", os.path.join(HERE, "ngspice_ground.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def stand_in(bin_dir, name, script):
    """A program `name` in bin_dir, written as a shell script, for a PATH that finds it first."""
    path = os.path.join(bin_dir, name)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("#!/bin/sh\n" + script)
    os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path


# Cards the flow passes on as the extractor wrote them, for the gate to refuse by name, each one a row (PX typed
# eight in round 1: -0.5f, R4 a b -3, the device, the instance, five fields, the inductor, the continuation, three
# fields; PX2 the other eleven and the comments, from flow.py's docstring); beside each, what it is, and beside the
# first mils card, the mils with a letter after and the first R written as zero, what ngspice makes of it (from
# ngspice's scale letters and the verifier WPX's runs of ngspice in the image). R0 a b 0.0, which the flow also
# passes on (test_zero_values), is not among them (GateReader tries it beside them):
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
        # typed by PX (round 1) from to_allowed's docstring: the extractor's .subckt and .ends dropped, one of each
        # written around the card, which is kept as written
        cards, _, _ = allowed(".subckt wire_r a b\nR0 b a 68.613\n.ends\n", cell="wire_r")
        self.assertEqual(cards, [".subckt wire_r a b", "R0 b a 68.613", ".ends"])

    def test_ports_are_the_labels_in_their_order(self):
        # typed by PX (round 1) from to_allowed's docstring: the ports are the labels in the order given; `sub` is 0
        cards, _, _ = allowed("C0 top bot 1f\n", ports=("top", "bot"), cell="plate_large")
        self.assertEqual(cards[0], ".subckt plate_large top bot")
        cards, _, _ = allowed("C0 top bot 1f\n", ports=("bot", "top"), cell="plate_large")
        self.assertEqual(cards[0], ".subckt plate_large bot top")
        cards, _, _ = allowed("C0 w sub 1f\n", ports=("w",), cell="wire_c")
        self.assertEqual(cards, [".subckt wire_c w", "C0 w 0 1f", ".ends"])

    def test_dot_cards_dropped_each(self):
        # typed by PX (round 1) from to_allowed's docstring: every dot-card dropped, counted by its first word in
        # lower case
        for card in (".option scale=10n", ".subckt x a b", ".ends x", ".ends", ".end", ".include foo.spice", ".param p=1",
                     ".OPTION scale=1u"):
            cards, done, _ = allowed(card + "\nC0 a b 1f\n")
            self.assertEqual(cards, [".subckt cell a b", "C0 a b 1f", ".ends"], card)
            self.assertEqual(done, {"dropped the card %s" % card.split()[0].lower(): 1}, card)

    def test_semicolon_comment_cut(self):
        # typed by PX (round 1) from to_allowed's docstring (';' starts a comment for ngspice); the first case is
        # Magic's own '; **FLOATING'
        cases = [("C0 top sub 95.4543f ; **FLOATING", "C0 top 0 95.4543f"),
                 ("C0 a b 1f;x", "C0 a b 1f"),
                 ("C0 a b 1f ;", "C0 a b 1f")]
        for raw, want in cases:
            cards, done, _ = allowed(raw + "\n", ports=("top",) if "top" in raw else ("a", "b"))
            self.assertEqual(cards[1:-1], [want], raw)
            self.assertEqual(done.get("cut a ';' comment"), 1, raw)
        cards, _, _ = allowed("; a line that is all comment\nC0 a b 1f\n")
        self.assertEqual(cards[1:-1], ["C0 a b 1f"])

    def test_line_stripped_before_it_is_judged(self):
        # every line is stripped of blanks at both ends first (flow.py's docstring, calib/README.md's card table):
        # a card with blanks before it is shaped as one with none, a comment with blanks before it kept as a comment
        # (PX3, for the verifier WPX2's finding 17: the gate's refusal of a leading blank is never met)
        cards, done, net = allowed("   C0 a sub 1f\t\n\t* a comment\n  R1 a b 5  \n")
        self.assertEqual(cards[1:-1], ["C0 a 0 1f", "R1 a b 5"])
        self.assertEqual(net.split("\n")[0], "* a comment")
        self.assertEqual(done, {})

    def test_substrate_is_node_0(self):
        # the substrate's names, compared with their case folded as the gate's reader and ngspice fold node names
        # (the first six, R3 among them, by PX, round 1, C6's SUB then kept; C6's 0, C7, C8 and VSUBS's three by PX2)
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
        # typed by PX (round 1; 1q and 1megF by PX2) from to_allowed's docstring: the letters after a value's
        # number or its scale suffix are cut (`7ohm`, `1q`: no scale), a count of 1 when they were; `1mi` (PX3) is
        # the edge of in_mils: 'm' with one letter after, not 'mil', so milli with its letter cut (what ngspice makes
        # of 1mi is not run here)
        cases = [("C0 a b 1fF", "C0 a b 1f"), ("C0 a b 2.5pF", "C0 a b 2.5p"), ("R0 a b 3MEGohm", "R0 a b 3MEG"),
                 ("R0 a b 7ohm", "R0 a b 7"), ("C0 a b 1f", "C0 a b 1f"), ("C0 a b 1e-15F", "C0 a b 1e-15F"),
                 ("R0 a b 68.613", "R0 a b 68.613"), ("C0 a b 1q", "C0 a b 1"), ("C0 a b 1megF", "C0 a b 1meg"),
                 ("C0 a b 1mi", "C0 a b 1m")]
        for raw, want in cases:
            cards, done, _ = allowed(raw + "\n")
            self.assertEqual(cards[1:-1], [want], raw)
            self.assertEqual(done.get("cut the letters after a value's scale suffix", 0), 0 if raw == want else 1, raw)

    def test_zero_values(self):
        # a C card written as zero (no digit but 0 before the exponent) is dropped: ngspice takes it as no capacitor
        # (the 9 spellings: the first seven typed by PX in round 1, 00.00e3 and 0e-400 by PX2, from is_zero's
        # docstring)
        for v in ("0", "0.0", "0e5", "0f", "0.000p", "-0", "+0.0", "00.00e3", "0e-400"):
            cards, done, _ = allowed("C0 a b %s\n" % v)
            self.assertEqual(cards, [".subckt cell a b", ".ends"], v)
            self.assertEqual(done, {"dropped a C card written as zero": 1}, v)
        # an R card written as zero is passed on: ngspice takes it as a short, and dropping it would open its net
        # (the 3 spellings typed by PX2 from to_allowed's docstring)
        for v in ("0", "0.0", "0.000k"):
            cards, done, _ = allowed("R0 a b %s\n" % v)
            self.assertEqual(cards[1:-1], ["R0 a b %s" % v], v)
            self.assertEqual(done, {PASSED_ON: 1}, v)
        # written with a digit not 0, so not zero, whatever float() makes of it: kept as written (1e-320, 1e-400 and
        # 0.0001e-400 are below a float's normal range; GateReader below holds the gate's reader refusing 1e-400 and
        # 1e-320, and tries no 0.0001e-400); the bound is the first digit not 0 of the number before its exponent
        # (1e-30, 0.001f, 1e-300 and 5 typed by PX in round 1; the other three and the bound by PX2, from is_zero's
        # docstring)
        for v in ("1e-30", "0.001f", "1e-300", "5", "1e-320", "1e-400", "0.0001e-400"):
            cards, done, _ = allowed("C0 a b %s\n" % v)
            self.assertEqual(cards[1:-1], ["C0 a b %s" % v], v)
            self.assertEqual(done, {}, v)

    def test_self_join_dropped(self):
        # each card joins a node to itself once shaped (names folded, the substrate 0): dropped, and nothing else
        # done but, for x$1, the one rename (the first four typed by PX in round 1, SUB sub! and x$1 X$1 by PX2,
        # from to_allowed's docstring; each whole `done` restored by PX3, for the verifier WPX2's finding 16)
        cases = [("C0 sub sub! 1f", {DROPPED_SELF: 1}), ("C0 sub sub 1f", {DROPPED_SELF: 1}),
                 ("R0 a A 5", {DROPPED_SELF: 1}), ("C0 a a 1f", {DROPPED_SELF: 1}), ("C0 SUB sub! 1f", {DROPPED_SELF: 1}),
                 ("C0 x$1 X$1 1f", {RENAMED: 1, DROPPED_SELF: 1})]
        for raw, want in cases:
            cards, done, _ = allowed(raw + "\n")
            self.assertEqual(cards, [".subckt cell a b", ".ends"], raw)
            self.assertEqual(done, want, raw)
        cards, done, _ = allowed("R0 a b 5\n")            # PX (round 1); its whole `done` PX3
        self.assertEqual((cards[1:-1], done), (["R0 a b 5"], {}))
        cards, done, _ = allowed("R4 a a -3\n")           # negative: passed on, for the gate to refuse (PX2)
        self.assertEqual((cards[1:-1], done), (["R4 a a -3"], {PASSED_ON: 1}))

    def test_refused_cards_passed_on(self):
        # PX (round 1), with eight of the cards (named above PASSED_ON_CASES); the named list, the other eleven and
        # the whole `done` PX2 (round 2): each of PASSED_ON_CASES unchanged, `done` one passed-on card
        for raw in PASSED_ON_CASES:
            cards, done, _ = allowed(raw + "\n")
            self.assertEqual(cards[1:-1], [raw], raw)
            self.assertEqual(done, {PASSED_ON: 1}, raw)

    def test_element_names_as_written(self):
        # two cards of one name are both written, as the extractor wrote them (flow.py's docstring; PX3, for the
        # verifier WPX2's finding 17); GateReader.test_passed_on_refused holds that the gate refuses two cards of one
        # name (its own pair, two named C9)
        cards, done, _ = allowed("C0 a b 1f\nC0 a b 2f\n")
        self.assertEqual((cards[1:-1], done), (["C0 a b 1f", "C0 a b 2f"], {}))

    def test_node_name_not_plain_renamed(self):
        # typed by PX (round 1) from PLAIN (flow.py), the allow-list's plain name: ten names that hold, between them,
        # each of the 12 characters PLAIN takes beyond letters and digits (_ . [ ] # \ / : < > | -; some two to a
        # name), then names with a character it does not take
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
        # two spellings of one name that is not plain, in two cases: one node, as ngspice reads them (PX2)
        cards, _, net = allowed("C0 pxn1 a 1f\nC1 Q$1 b 1f\nC2 q$1 a 1f\n")
        self.assertEqual(cards[1:-1], ["C0 pxn1 a 1f", "C1 pxn2 b 1f", "C2 pxn2 a 1f"])
        self.assertIn("* calib/flow.py: node Q$1, q$1 is written pxn2", net)

    def test_comments_kept_printable(self):
        # typed by PX (round 1) from to_allowed's docstring: a comment kept with its unprintable character (BEL) out
        _, _, net = allowed("* NGSPICE file created from wire_r.ext\n* bell\x07here\nC0 a b 1f\n")
        self.assertEqual(net.split("\n")[:2], ["* NGSPICE file created from wire_r.ext", "* bellhere"])


class GateReader(unittest.TestCase):
    """What the gate's reader (calib/gate/strict.py, read_rc_netlist) makes of the flow's netlist: every card the
    flow passes on in these tests is refused (PASSED_ON_CASES and test_zero_values' R0 a b 0.0), and so are two values
    the flow keeps as written below a float's normal range and two cards of one name; the cards it shapes are read
    as written out here (PX2; R0 a b 0.0 and the two cards of one name PX3)."""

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
        # each card of PASSED_ON_CASES, then R0 a b 0.0 (passed on in test_zero_values; PX3), then the two values
        # below a float's normal range (PX2), then two cards of one name (PX3): the gate's Refused for each; any other
        # exception is an error of this test
        strict = gate_strict()
        for raw in PASSED_ON_CASES + ["R0 a b 0.0", "C0 a b 1e-400", "C0 a b 1e-320", "C9 a b 2f"]:
            with self.assertRaises(strict.Refused, msg=raw):
                self.read(raw + "\nC9 a b 1f\n")

    def test_shaped_read(self):
        cases = [("C0 a b 1fF", {("a", "b"): 1e-15}, []), ("C1 a SUB! 2f", {("0", "a"): 2e-15}, []),
                 ("R0 a b 3MEGohm", {}, [("a", "b", 3e6)]), ("C0 a$b b 1f", {("b", "pxn1"): 1e-15}, [])]
        for raw, caps, res in cases:
            got = self.read(raw + "\n")
            self.assertEqual((got["C"], got["R"]), (caps, res), raw)


class Refusals(unittest.TestCase):
    """The commands refuse what the flow does not do: exit 2, a message, no file written. Each case is classed by
    what it holds: an extractor the flow does not take, a kit it does not take, a kit and an extractor given in each
    other's place, a command it does not know or a known command with one argument too few or too many, a cell name
    or a GDS path holding a character Tcl acts on, or a GDS that is not a file (PX2, for the lead's L2, with the
    three commands one argument short; PX3 the three one argument over, the Tcl characters and the GDS not a
    file)."""

    def run_main(self, args):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):          # an exception out of main() is an error of the test
            code = flow.main(args)
        return code, err.getvalue()

    def test_each(self):
        d = tempfile.mkdtemp(prefix="pxtest-refuse-")
        try:
            out = os.path.join(d, "out")
            gds = os.path.join(d, "none.gds")
            tcl = "holds a character Tcl acts on"
            cases = [  # (the class of the case, args, words of the message)
                ("extractor", ["extract", "fastercap", "sky130A", gds, "c", out], "does not extract with fastercap on sky130A"),
                ("extractor", ["extract", "fastercap", "ihp-sg13g2", gds, "c", out], "does not extract with fastercap on ihp-sg13g2"),
                ("kit", ["extract", "magic", "gf180mcuD", gds, "c", out], "does not extract with magic on gf180mcuD"),
                ("kit", ["extract", "kpex", "gf180mcuD", gds, "c", out], "does not extract with kpex on gf180mcuD"),
                ("extractor", ["files", "fastercap", "sky130A", out], "does not extract with fastercap on sky130A"),
                ("kit", ["files", "magic", "gf180mcuD", out], "does not extract with magic on gf180mcuD"),
                ("swapped", ["extract", "sky130A", "magic", gds, "c", out], "does not extract with sky130A on magic"),
                ("command", ["bogus"], "usage:"),
                ("command one short", ["offers"], "usage:"),
                ("command one short", ["extract", "magic", "ihp-sg13g2", gds, "c"], "usage:"),
                ("command one short", ["files", "magic", "ihp-sg13g2"], "usage:"),
                ("command one over", ["offers", out, "x"], "usage:"),
                ("command one over", ["files", "magic", "ihp-sg13g2", out, "x"], "usage:"),
                ("command one over", ["extract", "magic", "ihp-sg13g2", gds, "c", out, "r.json", "x"], "usage:"),
                ("Tcl in the cell", ["extract", "magic", "ihp-sg13g2", gds, "c[puts PXINJECTED]", out], tcl),
                ("Tcl in the cell", ["extract", "magic", "ihp-sg13g2", gds, "a b", out], tcl),
                ("Tcl in the cell", ["extract", "magic", "sky130A", gds, "x$y", out], tcl),
                ("Tcl in the cell", ["extract", "magic", "ihp-sg13g2", gds, "{c}", out], tcl),
                ("Tcl in the cell", ["extract", "magic", "ihp-sg13g2", gds, "c;d", out], tcl),
                ("Tcl in the cell", ["extract", "magic", "ihp-sg13g2", gds, 'c"d', out], tcl),
                ("Tcl in the cell", ["extract", "magic", "ihp-sg13g2", gds, "-c", out], tcl),
                ("Tcl in the path", ["extract", "magic", "ihp-sg13g2", os.path.join(d, "a b", "x.gds"), "c", out], tcl),
                ("Tcl in the path", ["extract", "magic", "ihp-sg13g2", os.path.join(d, "a[b].gds"), "c", out], tcl),
                ("no GDS", ["extract", "kpex", "ihp-sg13g2", gds, "c", out], "is not a file"),
            ]
            if os.name == "posix":     # elsewhere every absolute path holds ':' or '\', and Magic's case is the Tcl one
                cases.append(("no GDS", ["extract", "magic", "ihp-sg13g2", gds, "c", out], "is not a file"))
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
        # typed by PX2 (round 2) from run_program() and last_line_out(): each stopped at 1 s, its message 'within 1 s';
        # the two except lines PX3 (round 3)
        d = tempfile.mkdtemp(prefix="pxtest-time-")
        saved = flow.TIMEOUT_S
        sleeper = [sys.executable, "-c", "import time; time.sleep(30)"]
        try:
            flow.TIMEOUT_S = 1
            for call in (lambda: flow.run_program(sleeper, d), lambda: flow.last_line_out(sleeper, 1)):
                try:
                    call()
                    got = None
                except subprocess.TimeoutExpired as exc:   # the case this test holds: never let it escape the flow
                    self.fail("a TimeoutExpired escaped the flow: %s" % exc)
                except flow.FlowFault as exc:              # the refusal; any other exception is an error of this test
                    got = exc
                self.assertIsInstance(got, flow.FlowFault)
                self.assertIn("within 1 s", str(got))
        finally:
            flow.TIMEOUT_S = saved
            shutil.rmtree(d)


class Programs(unittest.TestCase):
    """program(), run_program(), last_line_out() and magic_files() refusing, on cases made here: one for program(),
    one for run_program(), two for last_line_out() (no line at exit 0, a line at exit 3) and three for magic_files()
    (the main file missing, an included file missing, PDK_ROOT not a directory) (PX3, for the verifier WPX2's finding
    20; each case and its words worked from the function's own lines)."""

    def test_program_not_on_path(self):
        with self.assertRaises(flow.FlowFault) as cm:
            flow.program("pxtest-no-such-program")
        self.assertIn("the program 'pxtest-no-such-program' is not on PATH", str(cm.exception))

    def test_program_exit_not_0(self):
        d = tempfile.mkdtemp(prefix="pxtest-prog-")
        try:
            with self.assertRaises(flow.FlowFault) as cm:
                flow.run_program([sys.executable, "-c", "import sys; sys.exit(3)"], d)
            self.assertIn("exited 3", str(cm.exception))
        finally:
            shutil.rmtree(d)

    def test_no_version_line(self):
        for code, words in (("pass", "gave no version (exit 0)"), ("print('8.3.706'); import sys; sys.exit(3)", "gave no version (exit 3)")):
            with self.assertRaises(flow.FlowFault, msg=code) as cm:
                flow.last_line_out([sys.executable, "-c", code], 60)
            self.assertIn(words, str(cm.exception), code)

    def test_kit_file_missing(self):
        d = tempfile.mkdtemp(prefix="pxtest-pdk-")
        saved = os.environ.get("PDK_ROOT")
        try:
            magic = os.path.join(d, "ihp-sg13g2", "libs.tech", "magic")
            os.makedirs(magic)
            os.environ["PDK_ROOT"] = d
            with self.assertRaises(flow.FlowFault) as cm:
                flow.magic_files("ihp-sg13g2")
            self.assertIn("ihp-sg13g2.tech is not in the kit", str(cm.exception))
            with io.open(os.path.join(magic, "ihp-sg13g2.tech"), "w", encoding="utf-8") as f:
                f.write("tech\ninclude pxtest-missing\nend\n")
            with self.assertRaises(flow.FlowFault) as cm:
                flow.magic_files("ihp-sg13g2")
            self.assertIn("pxtest-missing.tech is not in the kit", str(cm.exception))
            os.environ["PDK_ROOT"] = os.path.join(d, "nothing")
            with self.assertRaises(flow.FlowFault) as cm:
                flow.magic_files("ihp-sg13g2")
            self.assertIn("PDK_ROOT is not set to a directory", str(cm.exception))
        finally:
            if saved is None:
                os.environ.pop("PDK_ROOT", None)
            else:
                os.environ["PDK_ROOT"] = saved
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

    def write_bytes(self, data):
        p = os.path.join(self.d, "r.json")
        with open(p, "wb") as f:
            f.write(data)
        return p

    def test_none_is_empty(self):
        # typed by PX (round 1) from read_replace(): no file is no replacement
        self.assertEqual(flow.read_replace(None), {})

    @unittest.skipUnless(os.name == "posix", "the image's paths")
    def test_good(self):
        # typed by PX (round 1) from read_replace(): a key compared after os.path.normpath, the copy's absolute path
        self.assertEqual(flow.read_replace(self.write({"replace": {"/pdk/a//k.tech": self.copy}})), {"/pdk/a/k.tech": self.copy})

    def test_refused_each(self):
        # typed by PX (round 1) from read_replace(): six shapes, each refused by FlowFault
        for data in ({"replacement": {"/pdk/k.tech": self.copy}}, {"replace": {}, "x": 1}, {"replace": ["/pdk/k.tech"]},
                     {"replace": {"/pdk/k.tech": os.path.join(self.d, "nothing.tech")}},
                     {"replace": {"/pdk/other.tech": self.copy}}, [1]):
            with self.assertRaises(flow.FlowFault, msg=repr(data)):
                flow.read_replace(self.write(data))

    def test_refused_not_json_or_a_key_twice(self):
        # a key given twice (json.load alone keeps the last), a file cut short, a byte that is not UTF-8, and no
        # file: each FlowFault with its words (PX3, for the verifier WPX2's finding 17). A ValueError out of
        # read_replace (json's own) is this test's failure, as the case it holds; any other exception an error
        k, c = json.dumps("/pdk/k.tech"), json.dumps(self.copy)
        cases = [(('{"replace": {%s: %s, %s: %s}}' % (k, c, k, c)).encode("utf-8"), "gives the key '/pdk/k.tech' twice"),
                 (b'{"replace": ', "is not JSON"),
                 (b'{"replace": {"\xff": "x"}}', "is not JSON")]
        for data, words in cases:
            try:
                with self.assertRaises(flow.FlowFault, msg=data) as cm:
                    flow.read_replace(self.write_bytes(data))
            except ValueError as exc:
                self.fail("%r: read_replace ended in %s, not a refusal: %s" % (data, type(exc).__name__, exc))
            self.assertIn(words, str(cm.exception), data)
        with self.assertRaises(flow.FlowFault) as cm:
            flow.read_replace(os.path.join(self.d, "absent.json"))
        self.assertIn("cannot be read", str(cm.exception))


class Offers(unittest.TestCase):
    def test_pairs(self):
        # typed by PX (round 1) from flow.py's OFFERED and NOT_OFFERED and calib/README.md's table of pairs
        pairs = [(e, k) for e, k in flow.OFFERED] + [(e, k) for e, k, _ in flow.NOT_OFFERED]
        self.assertEqual(sorted(pairs), [("kpex", "ihp-sg13g2"), ("kpex", "sky130A"), ("magic", "ihp-sg13g2"), ("magic", "sky130A")])
        self.assertIn(("magic", "ihp-sg13g2"), flow.OFFERED)         # the pair the gate must find offered
        self.assertEqual(flow.OFFERED, [("magic", "ihp-sg13g2"), ("magic", "sky130A")])

    def test_reasons(self):
        # typed by PX (round 1) and PX2 (round 2): the gate's check (calib/gate/check.py) takes a reason of 1 to 300
        # printable characters; the words are the flow's own (the gate judges nothing of a reason). The one text is
        # 271 characters: no case at 0 or 300
        for e, k, r in flow.NOT_OFFERED:
            self.assertTrue(r.isprintable() and 0 < len(r) <= 300, r)
            self.assertIn("no resistor", r)
            self.assertIn("klayout_pex_protobuf", r)
            self.assertNotRegex(r, r"[0-9]+\.[0-9]+\.[0-9]+", "a typed version in the reason")


@unittest.skipUnless(os.name == "posix", "a program on PATH written as a shell script")
class Version(unittest.TestCase):
    """The version the flow gives is the one the Magic on PATH gives: a stand-in `magic` that prints 9.9.999 as its
    last line (whatever its arguments, among them the --version flow.magic_version() gives it) is put first on
    PATH (PX2, for finding 7)."""

    def test_offers_give_the_magic_on_path(self):
        d = tempfile.mkdtemp(prefix="pxtest-ver-")
        saved = os.environ.get("PATH", "")
        try:
            stand_in(d, "magic", "echo 'a line before'\necho 9.9.999\n")
            os.environ["PATH"] = d + os.pathsep + saved
            got = [o["version"] for o in flow.offers()["offers"]]      # an exception here is an error of the test
            self.assertEqual(got, ["magic 9.9.999"] * 2)
        finally:
            os.environ["PATH"] = saved
            shutil.rmtree(d)


@unittest.skipUnless(IN_IMAGE, "needs the tool image")
class InImage(unittest.TestCase):
    """The flow on structures drawn here (the gate's layout is not read). Every test but test_extraction_files,
    test_labels and test_ngspice_ground_names runs it as a program (a separate process, `python3 -I -B`, in a fresh
    working directory, stdin closed), as the gate does, but not in a session of its own as the gate starts it; the
    first two call it in this process, and test_ngspice_ground_names runs ngspice alone, not the flow (PX5). Some
    expected values are also got by calling the flow's functions in this process: magic_version() (the
    set-up, test_offers_command), OFFERED (test_offers_command) and sha256() (test_planted_include_not_read); and
    test_kpex_wire_one_net_no_r_card_refused calls run_kpex() in this process, beside its run of the flow as a
    program (PX5). A program's output that holds a Python traceback raises Crashed, an error of the test."""

    @classmethod
    def setUpClass(cls):
        import gdstk
        cls.d = tempfile.mkdtemp(prefix="pxtest-img-")
        lib = gdstk.Library(name="pxtest", unit=1e-6, precision=1e-9)
        # SG13G2's GDS layers and the shapes drawn below (PX, round 1), from calib/compare.py's KITS table (layer and
        # datatype, and the line of the kit's Magic GDS-input rules that compare.check_layers() looks for: 'calma MET1
        # 8 0', 'calma MET1TXT 8 25', 'calma MET1PIN 8 2', 'calma MET2 10 0', 'calma MET2TXT 10 25'; KitLayers in
        # test_compare.py holds that each line stands in the kit's Magic files); this test does not open them itself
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
        # a net labelled as the substrate (`sub`) beside one labelled x (PX3, for the verifier WPX2's finding 14, the
        # shapes as its probe r4 drew them)
        c = lib.new_cell("subnet")
        c.add(gdstk.rectangle((0, 0), (20, 20), layer=8, datatype=0))
        c.add(gdstk.Label("sub", (10, 10), layer=8, texttype=25))
        c.add(gdstk.rectangle((40, 0), (60, 20), layer=8, datatype=0))
        c.add(gdstk.Label("x", (50, 10), layer=8, texttype=25))
        cls.gds = os.path.join(cls.d, "t.gds")
        lib.write_gds(cls.gds)
        # a cell whose name Tcl would run, in a GDS of its own, so that no other test's Magic reads it (PX3, for the
        # verifier WPX2's finding 10)
        lib = gdstk.Library(name="pxtest_tcl", unit=1e-6, precision=1e-9)
        c = lib.new_cell("c[puts PXINJECTED]")
        c.add(gdstk.rectangle((0, 0), (20, 20), layer=8, datatype=0))
        c.add(gdstk.Label("y", (10, 10), layer=8, texttype=25))
        cls.gds_tcl = os.path.join(cls.d, "tcl.gds")
        lib.write_gds(cls.gds_tcl)
        # the label check's cells (LABEL_CELLS), in a GDS of their own so that the GDS the other tests read is as it
        # was: each label on a square of Metal1 of its own, 20 um a side, the squares 40 um apart, the label at the
        # square's centre on Metal1's text purpose; the first three cells' shapes are subnet's (PX4; the next eight
        # cells PX5, the last three PX6)
        lib = gdstk.Library(name="pxtest_labels", unit=1e-6, precision=1e-9)
        for name, texts in LABEL_CELLS:
            c = lib.new_cell(name)
            for i, text in enumerate(texts):
                c.add(gdstk.rectangle((40 * i, 0), (40 * i + 20, 20), layer=8, datatype=0))
                c.add(gdstk.Label(text, (40 * i + 10, 10), layer=8, texttype=25))
        cls.gds_labels = os.path.join(cls.d, "labels.gds")
        lib.write_gds(cls.gds_labels)
        # sky130A's met1 (PX2), from calib/compare.py's KITS table ('calma MET1 68 20', 'calma MET1TXT 68 5', held the
        # same way): a plate with one text label
        lib = gdstk.Library(name="pxtest_sky", unit=1e-6, precision=1e-9)
        c = lib.new_cell("sky_plate")
        c.add(gdstk.rectangle((0, 0), (20, 20), layer=68, datatype=20))
        c.add(gdstk.Label("w", (10, 10), layer=68, texttype=5))
        cls.gds_sky = os.path.join(cls.d, "sky.gds")
        lib.write_gds(cls.gds_sky)
        # the label check's cell on sky130A (PX5), drawn as LABEL_CELLS' on sky130A's met1, in a GDS of its own:
        # `vsubs_bang`, a net labelled `VSUBS!` beside one labelled x
        lib = gdstk.Library(name="pxtest_sky_labels", unit=1e-6, precision=1e-9)
        c = lib.new_cell("vsubs_bang")
        for i, text in enumerate(("VSUBS!", "x")):
            c.add(gdstk.rectangle((40 * i, 0), (40 * i + 20, 20), layer=68, datatype=20))
            c.add(gdstk.Label(text, (40 * i + 10, 10), layer=68, texttype=5))
        cls.gds_sky_labels = os.path.join(cls.d, "sky_labels.gds")
        lib.write_gds(cls.gds_sky_labels)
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
        cls.real_magic = shutil.which("magic")
        cls.real_version = flow.magic_version()[len("magic "):]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d)

    def run_flow(self, *args, wd=None, env=None):
        wd = wd or tempfile.mkdtemp(dir=self.d)
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(CALIB, "flow.py")] + list(args), cwd=wd,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600,
                           env=dict(os.environ, **(env or {})))
        log = p.stdout.decode("utf-8", "replace")
        if "Traceback (most recent call last)" in log:
            raise Crashed("flow.py %s ended in a traceback, exit %d:\n%s" % (" ".join(args), p.returncode, log[-2000:]))
        return p.returncode, log, wd

    def refused(self, args, words, wd=None, env=None):
        """The flow as a program on args: exit 2, the words in its output, no out.spice. Returns (log, wd)."""
        code, log, wd = self.run_flow(*args, wd=wd, env=env)
        self.assertEqual(code, 2, log[-2000:])
        self.assertIn(words, log)
        self.assertFalse(os.path.exists(os.path.join(wd, "out.spice")))
        return log, wd

    def extract(self, cell, replace=None, wd=None, env=None, kit="ihp-sg13g2", gds=None, ext="magic"):
        args = ["extract", ext, kit, gds or self.gds, cell, "out.spice"] + ([replace] if replace else [])
        code, log, wd = self.run_flow(*args, wd=wd, env=env)
        self.assertEqual(code, 0, log[-2000:])
        return os.path.join(wd, "out.spice"), log, wd

    def path_with(self, script):
        """An env whose PATH finds first a stand-in `magic` running script (the image's Magic is $REAL in it)."""
        bin_dir = tempfile.mkdtemp(dir=self.d)
        stand_in(bin_dir, "magic", "REAL=%s\n%s" % (self.real_magic, script))
        return {"PATH": bin_dir + os.pathsep + os.environ.get("PATH", "")}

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
        # typed by PX (round 1) from the gate's contract (calib/gate/README.md, "What the parcel provides": the
        # kits' extraction files) and calib/README.md's KLayout-PEX section (its catalog, a .json file)
        pdk = os.environ["PDK_ROOT"]
        self.assertEqual(flow.extraction_files("magic", "ihp-sg13g2"), [os.path.join(pdk, "ihp-sg13g2", "libs.tech", "magic", "ihp-sg13g2-extract.tech")])
        self.assertEqual(flow.extraction_files("magic", "sky130A"), [os.path.join(pdk, "sky130A", "libs.tech", "magic", "sky130A.tech")])
        for kit in ("ihp-sg13g2", "sky130A"):
            files = flow.extraction_files("kpex", kit)
            self.assertEqual(len(files), 1)
            self.assertIn("klayout_pex_protobuf", files[0])
            self.assertTrue(files[0].endswith(".json"))

    def test_offers_command(self):
        # typed by PX (round 1) from offers(): the two keys, OFFERED's pairs, Magic's version; the version's pattern by
        # PX2 (round 2)
        code, log, wd = self.run_flow("offers", "o.json")
        self.assertEqual(code, 0, log)
        data = json.load(io.open(os.path.join(wd, "o.json")))
        self.assertEqual(sorted(data), ["not_offered", "offers"])
        self.assertEqual([(o["extractor"], o["kit"]) for o in data["offers"]], flow.OFFERED)
        self.assertEqual([o["version"] for o in data["offers"]], [flow.magic_version()] * 2)
        self.assertRegex(flow.magic_version(), r"^magic [0-9]+\.[0-9]+\.[0-9]+$")

    def test_first_line_names_the_extracting_magic(self):
        # Magic's banner, 'Magic <major.minor> revision <n>', read here by the test's own pattern from the log; the
        # first line's words typed by PX2 (round 2) from extract()
        path, log, _ = self.extract("plate_b")
        m = re.search(r"^Magic ([0-9]+)\.([0-9]+) revision ([0-9]+) ", log, re.M)
        self.assertIsNotNone(m, log[-2000:])
        first = io.open(path, encoding="utf-8").read().split("\n")[0]
        self.assertTrue(first.startswith("* calib/flow.py: magic %s.%s.%s on ihp-sg13g2, cell plate_b; read " % m.groups()), first)

    def test_version_held_against_the_extracting_magic(self):
        # a `magic` first on PATH that gives another version for --version and runs the image's Magic otherwise:
        # the version would not be the extracting Magic's, so the flow refuses (PX2, for finding 7)
        env = self.path_with('if [ "$1" = "--version" ]; then echo 0.0.1; exit 0; fi\nexec "$REAL" "$@"\n')
        self.refused(("extract", "magic", "ihp-sg13g2", self.gds, "plate_b", "out.spice"),
                     "`magic --version` gives magic 0.0.1", env=env)

    def test_version_one_digit_short_refused(self):
        # --version gives the image's version with its revision one digit short (8.3.706 -> 8.3.70), the image's
        # Magic extracting: refused (PX3, for the verifier WPX2's finding 5 and the lead's key T4)
        short = self.real_version[:-1]
        env = self.path_with('if [ "$1" = "--version" ]; then echo %s; exit 0; fi\nexec "$REAL" "$@"\n' % short)
        self.refused(("extract", "magic", "ihp-sg13g2", self.gds, "plate_b", "out.spice"),
                     "`magic --version` gives magic %s" % short, env=env)

    def test_version_with_digits_after_refused(self):
        # --version gives the image's version with a digit after it (8.3.706 -> 8.3.7061), so the banner's version
        # is a part of it: refused, the two are compared whole (PX3, the same)
        longer = self.real_version + "1"
        env = self.path_with('if [ "$1" = "--version" ]; then echo %s; exit 0; fi\nexec "$REAL" "$@"\n' % longer)
        self.refused(("extract", "magic", "ihp-sg13g2", self.gds, "plate_b", "out.spice"),
                     "`magic --version` gives magic %s" % longer, env=env)

    def test_no_banner_refused(self):
        # the image's Magic extracting with its banner line taken out of its output: refused, exit 2 (PX3, the same)
        env = self.path_with('if [ "$1" = "--version" ]; then exec "$REAL" "$@"; fi\n'
                             '"$REAL" "$@" 2>&1 | grep -v "^Magic [0-9.]* revision"\n')
        self.refused(("extract", "magic", "ihp-sg13g2", self.gds, "plate_b", "out.spice"),
                     "the Magic that extracted gave no version in its banner", env=env)

    def test_magic_wrote_nothing_refused(self):
        # a `magic` that prints a banner and writes no file: refused by name (PX3, for finding 20)
        env = self.path_with('if [ "$1" = "--version" ]; then exec "$REAL" "$@"; fi\necho "Magic 8.3 revision 706 - a stand-in"\n')
        self.refused(("extract", "magic", "ihp-sg13g2", self.gds, "plate_b", "out.spice"), "Magic wrote no plate_b.ext", env=env)

    def test_no_substrate_refused(self):
        # a `magic` that writes a .ext with no substrate line and an empty SPICE: refused by name (PX3, finding 20)
        env = self.path_with('if [ "$1" = "--version" ]; then exec "$REAL" "$@"; fi\n'
                             'printf "timestamp 0\\n" > plate_b.ext\nprintf "* empty\\n" > plate_b.magic.spice\n')
        self.refused(("extract", "magic", "ihp-sg13g2", self.gds, "plate_b", "out.spice"),
                     "Magic's plate_b.ext names no substrate node", env=env)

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
        # typed by PX (round 1) from run_magic()'s log line 'PX: Magic reads <name> as <target>' (the test looks for
        # the words after 'PX: ')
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
        # typed by PX2 (round 2) from run_magic(): run.tcl, <cell>.ext and <cell>.magic.spice copied beside out.spice
        _, _, wd = self.extract("plate_b")
        self.assertEqual(sorted(os.listdir(wd)), ["out.spice", "plate_b.ext", "plate_b.magic.spice", "run.tcl"])

    def test_copy_out_over_a_file_or_link_refused(self):
        # an output directory that already holds run.tcl (a file), or plate_b.ext (a link to a file elsewhere):
        # refused before Magic starts, the file and the link's target as they were (PX3, for the verifier WPX2's
        # finding 8: round 2 replaced the one and wrote through the other)
        wd = tempfile.mkdtemp(dir=self.d)
        mine = os.path.join(wd, "run.tcl")
        with io.open(mine, "w", encoding="utf-8") as f:
            f.write("mine\n")
        self.refused(("extract", "magic", "ihp-sg13g2", self.gds, "plate_b", "out.spice"), "already holds run.tcl", wd=wd)
        self.assertEqual(io.open(mine, encoding="utf-8").read(), "mine\n")
        self.assertEqual(os.listdir(wd), ["run.tcl"])
        wd = tempfile.mkdtemp(dir=self.d)
        victim = os.path.join(self.d, "victim.txt")
        with io.open(victim, "w", encoding="utf-8") as f:
            f.write("a file of mine\n")
        os.symlink(victim, os.path.join(wd, "plate_b.ext"))
        self.refused(("extract", "magic", "ihp-sg13g2", self.gds, "plate_b", "out.spice"), "already holds plate_b.ext", wd=wd)
        self.assertEqual(io.open(victim, encoding="utf-8").read(), "a file of mine\n")
        self.assertEqual(os.readlink(os.path.join(wd, "plate_b.ext")), victim)

    def test_tcl_in_the_cell_name_refused(self):
        # a cell the GDS holds, named `c[puts PXINJECTED]`: refused before Magic starts, so Tcl never runs the
        # bracket (the verifier WPX2's run of round 2 printed its own such word and then crashed; PX3, for its
        # finding 10)
        log, wd = self.refused(("extract", "magic", "ihp-sg13g2", self.gds_tcl, "c[puts PXINJECTED]", "out.spice"),
                               "holds a character Tcl acts on")
        self.assertNotIn("\nPXINJECTED", log)
        self.assertEqual(os.listdir(wd), [])

    def refusal(self, log):
        """The flow's one line of refusal in its output, 'flow.py: ...' (main() writes FlowFault's message so)."""
        lines = [l for l in log.split("\n") if l.startswith("flow.py: ")]
        self.assertEqual(len(lines), 1, log[-2000:])
        return lines[0]

    @staticmethod
    def magic_left(cell):
        """What the output's directory holds after a refusal that comes after Magic: Magic's three files, sorted
        (PX4's list; PX5)."""
        return sorted(["run.tcl", cell + ".ext", cell + ".magic.spice"])

    def test_label_spelled_as_the_substrate_refused(self):
        # the cell `subnet`: a net labelled `sub`, SG13G2's substrate's name without its '!': refused (round 2 wrote
        # a netlist whose port `sub` had no card; PX3, for the verifier WPX2's finding 14); the whole line of the
        # refusal, naming `sub` and no other label, and what is left, PX5 (round 5)
        log, wd = self.refused(("extract", "magic", "ihp-sg13g2", self.gds, "subnet", "out.spice"),
                               "the label 'sub' is the substrate's name on ihp-sg13g2")
        self.assertEqual(self.refusal(log), GROUND % ("the label 'sub' is", "ihp-sg13g2"))
        self.assertEqual(sorted(os.listdir(wd)), self.magic_left("subnet"))

    def test_label_spelled_as_node_0_refused(self):
        # the cell `zeronet`: a net labelled `0`, the node the flow writes the substrate as: refused, exit 2, no
        # out.spice; the check runs after the extraction, so the output's directory holds Magic's three files (round 3
        # took the label, its net and the substrate one node; PX4, for the verifier WPX3's finding 3); the whole line
        # of the refusal, naming `0` and no other label, PX5 (round 5)
        log, wd = self.refused(("extract", "magic", "ihp-sg13g2", self.gds_labels, "zeronet", "out.spice"),
                               "the label '0' is the substrate's name on ihp-sg13g2 or 0, the node this flow writes "
                               "the substrate as")
        self.assertEqual(self.refusal(log), GROUND % ("the label '0' is", "ihp-sg13g2"))
        self.assertEqual(sorted(os.listdir(wd)), ["run.tcl", "zeronet.ext", "zeronet.magic.spice"])

    def test_label_gnd_refused(self):
        # two cases, the cell `gnd_lower` (a net labelled `gnd`) and `gnd_upper` (`GND`), each beside a net labelled
        # x: refused, exit 2, the refusal's whole line naming the label as written and no other, no out.spice, and
        # Magic's three files left. ngspice reads gnd, in either case, as its ground (test_ngspice_ground_names), so
        # the net and the substrate would be one node there (PX5, round 5, for the verifier WPX4's run r4, rows 8 and
        # 9, and the lead's run of 2026-12-16 04:20; round 4 took both, test_label_gnd_kept_apart_from_0)
        for cell, label in (("gnd_lower", "gnd"), ("gnd_upper", "GND")):
            log, wd = self.refused(("extract", "magic", "ihp-sg13g2", self.gds_labels, cell, "out.spice"),
                                   "the label '%s' is" % label)
            self.assertEqual(self.refusal(log), GROUND % ("the label '%s' is" % label, "ihp-sg13g2"), cell)
            self.assertEqual(sorted(os.listdir(wd)), self.magic_left(cell), cell)

    def test_label_no_node_refused(self):
        # four cells at Magic on SG13G2, each a net labelled as below beside one labelled x: refused, exit 2, the
        # refusal's whole line naming that label and no other, no out.spice, and Magic's three files left (PX5, round
        # 5, for the verifier WPX4's run r4, rows 7, 11 and 10, where round 4 logged each and wrote the netlist, and
        # the lead's key T3, `0!`, which no run had tried). Beside each, what the case also holds of why the label is
        # no node: Magic wrote the net as the substrate or as 0, so the log counts one card dropped as a self-join;
        # or Magic's own SPICE, kept beside the output, gives the net's card on `gnd`, the label without its '!'
        cases = [  # (cell, label, why)
            ("subbb", "sub!!", "self-join"),
            ("zero_blank", "0 ", "self-join"),
            ("gnd_bang", "gnd!", "card on gnd"),
            ("zero_bang", "0!", "self-join"),
        ]
        for cell, label, why in cases:
            log, wd = self.refused(("extract", "magic", "ihp-sg13g2", self.gds_labels, cell, "out.spice"),
                                   "the label '%s' is" % label)
            self.assertEqual(self.refusal(log), NO_NODE % ("the label '%s' is" % label), cell)
            self.assertEqual(sorted(os.listdir(wd)), self.magic_left(cell), cell)
            if why == "self-join":
                self.assertIn("PX: between the extractor and the netlist: %s (1)" % DROPPED_SELF, log,
                              (cell, log[-2000:]))
            else:
                spice = self.cards(os.path.join(wd, cell + ".magic.spice"))
                nodes = [n.lower() for c in spice if c[0] in "RrCc" for n in c.split()[1:3]]
                self.assertIn("gnd", nodes, (cell, spice))
                self.assertNotIn("gnd!", nodes, (cell, spice))

    def test_label_no_node_refused_sky130a(self):
        # Magic on sky130A, the cell `vsubs_bang`: a net labelled `VSUBS!` (sky130A's substrate name with a '!')
        # beside one labelled x: refused, exit 2, the refusal's whole line naming `VSUBS!` and no other, no
        # out.spice, Magic's three files left, and one card dropped as a self-join counted in the log (Magic wrote
        # the net as the substrate) (PX5, round 5, for the verifier WPX4's run r4, row 29)
        log, wd = self.refused(("extract", "magic", "sky130A", self.gds_sky_labels, "vsubs_bang", "out.spice"),
                               "the label 'VSUBS!' is")
        self.assertEqual(self.refusal(log), NO_NODE % "the label 'VSUBS!' is")
        self.assertEqual(sorted(os.listdir(wd)), self.magic_left("vsubs_bang"))
        self.assertIn("PX: between the extractor and the netlist: %s (1)" % DROPPED_SELF, log, log[-2000:])

    def test_label_no_node_refused_kpex(self):
        # KLayout-PEX on SG13G2, the cell `vsubs_kpex`: a net labelled `VSUBS` (text purpose) beside one labelled x:
        # refused, exit 2, the refusal's whole line naming `VSUBS` and no other, no out.spice, and nothing left in the
        # output's directory (KLayout-PEX ran in a directory of the flow's own, removed). KLayout-PEX wrote no card on
        # that net (PX5, round 5, for the verifier WPX4's run r4, row 47, where round 4 logged it and wrote the
        # netlist)
        log, wd = self.refused(("extract", "kpex", "ihp-sg13g2", self.gds_labels, "vsubs_kpex", "out.spice"),
                               "the label 'VSUBS' is")
        self.assertEqual(self.refusal(log), NO_NODE % "the label 'VSUBS' is")
        self.assertEqual(os.listdir(wd), [])

    def test_label_refusal_names_each_label(self):
        # each refusal names every label it refuses, sorted, and no other (PX5, round 5, for the lead's key T1 of
        # WPX4's reading; the two cells of three refused labels PX6, round 6, for the lead's key T1 of WPX5's
        # reading): five cells at Magic on SG13G2, each refused, exit 2, no out.spice, Magic's three files left
        cases = [  # (cell, the refusal's whole line)
            ("sub_after", GROUND % ("the label 'sub' is", "ihp-sg13g2")),           # `a` sorts before `sub`
            ("two_refused", GROUND % ("each of the labels '0', 'sub' is", "ihp-sg13g2")),   # not `a`
            ("two_no_node", NO_NODE % "each of the labels '0!', 'gnd!' is"),          # not x
            ("three_refused", GROUND % ("each of the labels '0', 'gnd', 'sub' is", "ihp-sg13g2")),   # not `a`
            ("three_no_node", NO_NODE % "each of the labels '0!', 'gnd!', 'sub!!' is"),          # not x
        ]
        for cell, line in cases:
            log, wd = self.refused(("extract", "magic", "ihp-sg13g2", self.gds_labels, cell, "out.spice"), "flow.py: ")
            self.assertEqual(self.refusal(log), line, cell)
            self.assertEqual(sorted(os.listdir(wd)), self.magic_left(cell), cell)

    def test_labels_folding_to_one_name_taken(self):
        # the label check's second refusal compares folded (flow.py's docstring), so a label whose text, folded, is
        # another label's node is taken: the cell `fold_x`, labels `x` and `X`, each on a net of its own, on SG13G2,
        # at Magic and at KLayout-PEX (PX6, round 6, for the verifier WPX5's finding 9 and its T8 rows 3 and 20).
        # Each case: exit 0 (self.extract), the netlist's `.subckt` line, and the nodes of its cards but 0, as
        # written, so which port holds a card: at Magic both `x` and `X`; at KLayout-PEX `x` only, and a card stands
        # on `pxn1`, KLayout-PEX's `X$1` renamed, the flow's comment line saying so. Then the gate's reader, given
        # the cell's labels as drawn, refuses the netlist: it folds the ports and reads `x` twice
        cases = [  # (extractor, the .subckt line, the nodes of the cards but 0, a line the netlist holds or None)
            ("magic", ".subckt fold_x x X", ["X", "x"], None),
            ("kpex", ".subckt fold_x x X", ["pxn1", "x"], "* calib/flow.py: node X$1 is written pxn1"),
        ]
        strict = gate_strict()
        for ext, head, nodes, line in cases:
            path, log, wd = self.extract("fold_x", gds=self.gds_labels, ext=ext)
            cards = self.cards(path)
            self.assertEqual(cards[0], head, (ext, cards))
            self.assertEqual(sorted({n for c in cards[1:-1] for n in c.split()[1:3]} - {"0"}), nodes, (ext, cards))
            if line is not None:
                self.assertIn(line, io.open(path, encoding="utf-8").read().split("\n"), ext)
            with self.assertRaises(strict.Refused, msg=ext) as caught:
                strict.read_rc_netlist(path, "fold_x", ["x", "X"])
            self.assertIn("the ports must be exactly ['X', 'x'], each once; the card gives ['x', 'x']",
                          str(caught.exception), ext)

    def test_ngspice_ground_names(self):
        # ngspice in the image, on calib/tests/ngspice_ground.py's two decks a name (PX5, round 5; the names are the
        # lead's brief of round 5's): 0, gnd and GND read as its ground at the top and as a subcircuit's port; 00, 0.0
        # and ground nodes and ports of their own. The reason the label check refuses gnd beside 0
        got = ngspice_ground().read_names(["0", "gnd", "GND", "00", "0.0", "ground"])
        want = {"0": ("ground", "ground"), "gnd": ("ground", "ground"), "GND": ("ground", "ground"),
                "00": ("a node of its own", "a port of its own"), "0.0": ("a node of its own", "a port of its own"),
                "ground": ("a node of its own", "a port of its own")}
        self.assertEqual({n: (k["top"][0], k["port"][0]) for n, k in got.items()}, want, got)
        for name, kinds in got.items():
            for kind, (_, code, _, _) in kinds.items():
                self.assertEqual(code, 0, (name, kind, kinds))

    def test_wire_resistance(self):
        # SG13G2's ITF: Metal1 RPSQ 0.110 ohm/sq; from the centre of pin a to that of pin b, 99.5 um at 0.5 um: 199
        # squares (PX); the band, 1 %, is the test's own
        path, _, _ = self.extract("wire")
        net = gate_strict().read_rc_netlist(path, "wire", ["a", "b"])
        r = gate_strict().effective_r(net["R"], "a", "b")
        self.assertIsNotNone(r)
        self.assertLess(abs(r / (0.110 * 199) - 1), 0.01, "%.3f" % r)

    def test_netlist_passes_the_gate_reader(self):
        # typed by PX (round 1) from the gate's contract: a plate's netlist holds C cards between bot, top and the
        # substrate 0 only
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

    def test_kpex_wire_one_net_no_r_card_refused(self):
        # KLayout-PEX's 2.5D engine on SG13G2 on the wire with two pins (pin labels a and b). First, KLayout-PEX's own
        # SPICE as run_kpex() returns it, before the flow shapes it (run_kpex() called in this process, its output
        # kept from the test's): no R card, the reason the flow gives for not offering it (PX2, for 13o: round 4
        # held it on the flow's netlist, of which there is none now); one or more C cards; and the nodes of its
        # cards, but for the substrate, one net, neither a nor b. Then `extract kpex` on the wire: neither label is
        # a node of the cards, so refused, exit 2, the refusal's whole line naming a and b and no other, no
        # out.spice, nothing left in the output's directory (PX5, round 5, for the lead's word on its question of
        # 2026-12-16 07:31; this test was round 4's test_kpex_writes_no_resistor)
        with contextlib.redirect_stdout(io.StringIO()):
            text, subs, _ = flow.run_kpex("ihp-sg13g2", self.gds, "wire", {}, self.d, ["a", "b"])
        cards = [l.strip() for l in text.split("\n") if l.strip() and l.strip()[0] not in "*."]
        self.assertEqual([c for c in cards if c[0] in "Rr"], [], text)
        self.assertTrue([c for c in cards if c[0] in "Cc"], text)
        nodes = {n.lower() for c in cards if c[0] in "RrCc" for n in c.split()[1:3]} - {s.lower() for s in subs}
        self.assertEqual(len(nodes), 1, (nodes, subs, text))
        self.assertFalse(nodes & {"a", "b"}, (nodes, text))
        log, wd = self.refused(("extract", "kpex", "ihp-sg13g2", self.gds, "wire", "out.spice"), "the labels 'a', 'b'")
        self.assertEqual(self.refusal(log), NO_NODE % "each of the labels 'a', 'b' is")
        self.assertEqual(os.listdir(wd), [])

    def test_kpex_refuses_a_copy(self):
        # `extract kpex` with replace.json: refused by run_kpex() before KLayout-PEX starts (PX3, finding 20)
        self.refused(("extract", "kpex", "ihp-sg13g2", self.gds, "plate_b", "out.spice", self.rj),
                     "this flow cannot hand KLayout-PEX a changed copy")

    def test_unread_replacement_refused(self):
        # typed by PX (round 1) from run_magic(): a copy of the kit's .magicrc, a file Magic does not read here
        kit_file = os.path.join(os.environ["PDK_ROOT"], "ihp-sg13g2", "libs.tech", "magic", "ihp-sg13g2.magicrc")
        copy = os.path.join(self.d, "copy2", "ihp-sg13g2.magicrc")
        os.makedirs(os.path.dirname(copy), exist_ok=True)
        shutil.copyfile(kit_file, copy)
        rj = os.path.join(self.d, "replace2.json")
        json.dump({"replace": {kit_file: copy}}, io.open(rj, "w"))
        self.refused(("extract", "magic", "ihp-sg13g2", self.gds, "plate_b", "out.spice", rj), "which Magic does not read")

    def test_replacement_by_another_spelling_refused(self):
        # the kit's extraction file named through a link to its directory, and by a relative path: each refused as a
        # file Magic does not read (calib/README.md, "replace.json"; PX3, for the verifier WPX2's finding 11 (b))
        link = os.path.join(self.d, "kitlink")
        if not os.path.lexists(link):
            os.symlink(os.path.dirname(self.extract_file), link)
        wd = tempfile.mkdtemp(dir=self.d)
        for n, key in enumerate((os.path.join(link, "ihp-sg13g2-extract.tech"), os.path.relpath(self.extract_file, wd))):
            rj = os.path.join(self.d, "replace_spelling%d.json" % n)
            json.dump({"replace": {key: self.copy}}, io.open(rj, "w"))
            self.refused(("extract", "magic", "ihp-sg13g2", self.gds, "plate_b", "out.spice", rj), "which Magic does not read",
                         wd=tempfile.mkdtemp(dir=self.d) if n == 0 else wd)

    def test_no_label_refused(self):
        # typed by PX (round 1) from labels_of()'s refusal, the words looked for too
        self.refused(("extract", "magic", "ihp-sg13g2", self.gds, "nolabel", "out.spice"), "has no label")

    def test_not_extracted_pairs_refused(self):
        # two pairs the flow does not take (magic on gf180mcuD, fastercap on sky130A), each by `extract` and by
        # `files`, and a command it does not know (PX, round 1, but fastercap's `extract` and the empty work
        # directory, PX2; the words added by PX3): exit 2, nothing left in the work directory
        for args, words in ((("extract", "magic", "gf180mcuD", self.gds, "plate_b", "out.spice"), "does not extract with magic on gf180mcuD"),
                            (("extract", "fastercap", "sky130A", self.gds, "plate_b", "out.spice"), "does not extract with fastercap on sky130A"),
                            (("files", "magic", "gf180mcuD", "f.json"), "does not extract with magic on gf180mcuD"),
                            (("files", "fastercap", "sky130A", "f.json"), "does not extract with fastercap on sky130A"),
                            (("bogus",), "usage:")):
            code, log, wd = self.run_flow(*args)
            self.assertEqual(code, 2, args)
            self.assertIn(words, log, args)
            self.assertEqual(os.listdir(wd), [], args)

    def test_labels(self):
        # typed by PX (round 1) from the labels drawn above, in the order first met; a cell the GDS does not hold
        self.assertEqual(flow.labels_of(self.gds, "plate_a"), ["bot", "top"])
        self.assertEqual(flow.labels_of(self.gds, "wire"), ["a", "b"])
        with self.assertRaises(flow.FlowFault):
            flow.labels_of(self.gds, "absent")

    def test_nothing_left_behind(self):
        # an ordinary run, its temporary directory a private one: no link in the output's directory and no
        # pxflow- directory left (a flow that is killed does leave one: calib/README.md); PX (round 1), the private
        # directory PX2 (round 2)
        tmp = tempfile.mkdtemp(dir=self.d)
        _, _, wd = self.extract("plate_b", self.rj, env={"TMPDIR": tmp})
        for top, dirs, files in os.walk(wd):
            for n in dirs + files:
                self.assertFalse(os.path.islink(os.path.join(top, n)), os.path.join(top, n))
        self.assertEqual([n for n in os.listdir(tmp) if n.startswith("pxflow-")], [])


if __name__ == "__main__":
    unittest.main()
