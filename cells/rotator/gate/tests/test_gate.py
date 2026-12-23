"""Quick tests of gate F4's own parts, with no simulator: python -I -m unittest discover -s cells/rotator/gate/tests -t . -q

Each test feeds a part of the gate a figure or a waveform written down here, with a known answer, and holds the
gate to it. Together they catch the deliberate breaks listed in the README (a one-sided comparison, a widened
line, a skipped check, an accepted card that must be refused).
"""
import io
import json
import math
import os
import re
import struct
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
PROFILE = os.path.join(ROOT, "profiles", "ihp-sg13g2.json")
sys.path.insert(0, ROOT)
sys.path.insert(0, GATE)
sys.path.insert(0, HERE)
import numpy as np   # noqa: E402
import check         # noqa: E402
import deck          # noqa: E402
import fakesim       # noqa: E402
import measure       # noqa: E402
import wave          # noqa: E402

with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as _f:
    TARGETS = json.load(_f)
LINES = TARGETS["pass_lines"]["F4"]
with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as _f:
    A = json.load(_f)
HEAD = ".subckt f4_rotator " + " ".join(deck.PINS)
T1 = "Xm1 o0 i0 vss vss sg13_lv_nmos w=0.5u l=0.13u ng=1 m=1 mm_ok=0"


def put(path, text):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def netlist(*body):
    return "\n".join([HEAD, T1] + list(body) + [".ends f4_rotator"]) + "\n"


class Netlist(unittest.TestCase):
    def refused(self, text, word):
        with self.assertRaises(deck.Refused) as cm:
            deck.accept_netlist(text, "ihp-sg13g2")
        self.assertIn(word, str(cm.exception))

    def test_minimal_is_accepted_and_counted(self):
        cards, n = deck.accept_netlist(netlist(), "ihp-sg13g2")
        self.assertEqual(n["transistors"], 1)

    def test_every_named_card_is_refused_by_name(self):
        for card in (".control", ".include x.sp", ".lib x tt", ".option seed=3", ".param a=1", ".global vdd",
                     ".meas tran x param=1", ".print tran v(o0)", ".save v(o0)", ".ic v(o0)=1", ".nodeset v(o0)=0",
                     ".end", ".endc", ".tran 1p 1n", ".temp 27", ".model n nmos"):
            self.refused(netlist(card), card.split()[0])

    def test_devices_other_than_x_are_refused(self):
        for line in ("Vx o0 vss 1", "Bx o0 vss v=1", "R1 o0 vss 1k", "C1 o0 vss 1f", "M1 o0 i0 vss vss nmos",
                     "E1 o0 vss i0 vss 1", "Ix o0 vss 1u", "Ax o0 vss x"):
            self.refused(netlist(line), "letter")

    def test_the_ideal_interpolator_only_when_the_gate_offers_it(self):
        pins = " ".join(["vdd", "vss"] + ["i%d" % k for k in range(8)] + ["c%d" % k for k in range(8)] + ["upd"]
                        + ["o%d" % k for k in range(8)])
        text = netlist("xideal %s f4_ideal_interp" % pins)
        self.refused(text, "neither a kit transistor")
        cards, n = deck.accept_netlist(text, "ihp-sg13g2", {"f4_ideal_interp": 27})
        self.assertEqual(n["transistors"], 1)
        with self.assertRaises(deck.Refused):
            deck.accept_netlist(netlist("xideal vdd vss f4_ideal_interp"), "ihp-sg13g2", {"f4_ideal_interp": 27})
        # the file the gate offers is what make_ideal.py writes
        sys.path.insert(0, os.path.join(GATE, "stubs"))
        import make_ideal
        with io.open(os.path.join(GATE, "ideal_interp.cir"), encoding="ascii") as f:
            self.assertEqual(f.read(), "\n".join(make_ideal.lines()) + "\n")

    def test_quotes_braces_continuations_and_ground(self):
        self.refused(netlist("Xm2 o1 i1 vss vss sg13_lv_nmos w={1}u l=0.13u"), "character")
        self.refused(netlist("+ w=1u"), "continuation")
        self.refused(netlist("Xm2 o1 i1 0 0 sg13_lv_nmos w=1u l=0.13u"), "0 or gnd")
        self.refused(netlist("Xm2 o1 i1 vss vss sg13_lv_nmos w=1u l=0.13u foo=2"), "parameter foo")
        self.refused(netlist("Xm2 o1 i1 vss vss sg13_lv_nmos w=1u l=0.13u w=2u"), "twice")

    def test_cards_outside_subcircuits_and_wrong_pins(self):
        self.refused(T1 + "\n" + netlist(), "outside")
        self.refused(".subckt f4_rotator vdd vss\n" + T1 + "\n.ends\n", "pins")
        self.refused(netlist("Xu a b loop"), "neither")
        self.refused(netlist("Xu a loop") + ".subckt loop a\nXl a loop\n.ends\n", "uses itself")

    def test_mismatch_is_set_by_the_gate(self):
        cards, _ = deck.accept_netlist(netlist(), "ihp-sg13g2")
        self.assertIn("mm_ok=1", deck.emit(cards, True)[1])
        self.assertIn("mm_ok=0", deck.emit(cards, False)[1])
        self.assertEqual(deck.emit(cards, True)[1].count("mm_ok"), 1)

    def test_declaration(self):
        good = {"subckt": "f4_rotator", "pins": deck.PINS, "kit": "ihp-sg13g2", "update_every_periods": 1,
                "largest_step_codes": 2, "settle_periods": 0.5, "load_ff": 20.0}
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "r.json")
            put(p, json.dumps(good))
            self.assertEqual(deck.read_declaration(p)["largest_step_codes"], 2)
            put(p, json.dumps(good)[:-1] + ', "load_ff": 1.0}')
            with self.assertRaises(deck.Refused):
                deck.read_declaration(p)
            put(p, json.dumps(dict(good, inl_pp=0.0)))
            with self.assertRaises(deck.Refused):
                deck.read_declaration(p)

    # One honest netlist and one honest declaration, and beside each a table: one thing changed, and the words of the
    # refusal it must meet (GF4R5: until then no test met most of them).
    HONEST = "\n".join(["* a subcircuit of the file's own, used once", ".subckt inv1 a y vdd vss",
                        "Xn y a vss vss sg13_lv_nmos w=1u l=0.13u ng=2 m=1", "Xp y a vdd vdd sg13_lv_pmos w=2u l=0.13u",
                        ".ends inv1", HEAD, T1, "Xu o1 i1 vdd vss inv1", ".ends"]) + "\n"
    NOT_TAKEN = (("* a subcircuit", ".ends\n* a subcircuit", ".ends with no .subckt open"),
                 (".ends inv1\n", "", "a .subckt inside .subckt inv1"),
                 (".subckt inv1 a y vdd vss", ".subckt", "a .subckt line holds a name and nodes, and no parameters"),
                 (".subckt inv1 a y vdd vss", ".subckt inv1 a y vdd vss k=1", "a .subckt line holds a name and nodes, and no parameters"),
                 (".subckt inv1 a y vdd vss", ".subckt 1inv a y vdd vss", "a subcircuit or pin name the gate does not accept"),
                 (".subckt inv1 a y vdd vss", ".subckt inv1 a y.x vdd vss", "a subcircuit or pin name the gate does not accept"),
                 (".subckt inv1 a y vdd vss", ".subckt inv1 0 y vdd vss", "a subcircuit or pin name the gate does not accept"),
                 (".ends inv1\n", ".ends inv1\n.subckt inv1 a\n.ends\n", "a second subcircuit named inv1"),
                 (".subckt inv1 a y vdd vss", ".subckt sg13_lv_nmos a y vdd vss", "a subcircuit may not be named like a kit model (sg13_lv_nmos)"),
                 (".subckt inv1 a y vdd vss", ".subckt inv1 a y vdd a", "a node appears twice in the subcircuit's own list"),
                 (".subckt inv1 a y vdd vss", ".subckt inv1 gnd y vdd vss", "a pin named 0 or gnd"),
                 (".ends inv1", ".ends inv2", ".ends does not close inv1"),
                 (".ends inv1", ".ends inv1 inv1", ".ends does not close inv1"),
                 ("* a subcircuit", ".param x=1\n* a subcircuit", ".param is not allowed in the parcel's netlist"),
                 ("* a subcircuit", ".foo\n* a subcircuit", "the card .foo is not allowed in the parcel's netlist"),
                 (".subckt inv1 a y vdd vss\n", "", "a card outside any subcircuit"),
                 ("Xu o1 i1 vdd vss inv1", "Ru o1 i1 1k", "a device of letter R"),
                 ("Xu o1 i1 vdd vss inv1", "Xu.a o1 i1 vdd vss inv1", "an instance name the gate does not accept"),
                 ("Xu o1 i1 vdd vss inv1", "Xu", "an instance with no model"),
                 ("Xu o1 i1 vdd vss inv1", "Xu w=1u", "an instance with no model"),
                 ("Xu o1 i1 vdd vss inv1", "Xu o1 i1 vdd vss inv.1", "a model or subcircuit name the gate does not accept"),
                 ("Xu o1 i1 vdd vss inv1", "Xu o1 i1 vdd 0 inv1", "a node named 0 or gnd"),
                 ("Xu o1 i1 vdd vss inv1", "Xu o1 1i vdd vss inv1", "a node name the gate does not accept"),
                 ("Xu o1 i1 vdd vss inv1", "Xu o1 i1,x vdd vss inv1", "a node name the gate does not accept"),
                 ("Xu o1 i1 vdd vss inv1", "Xu o1 i1 vdd vss inv1 m=2", "parameters on a subcircuit instance"),
                 ("Xu o1 i1 vdd vss inv1", "Xu o1 i1 vdd inv1", "inv1 has 4 pins and is given 3 nodes"),
                 ("Xu o1 i1 vdd vss inv1", "Xu o1 i1 vdd vss vss inv1", "inv1 has 4 pins and is given 5 nodes"),
                 ("Xu o1 i1 vdd vss inv1", "Xu o1 i1 vdd vss inv3", "inv3 is neither a kit transistor"),
                 ("Xn y a vss vss sg13_lv_nmos", "Xn y a vss sg13_lv_nmos", "a transistor has four nodes (d g s b)"),
                 ("Xn y a vss vss sg13_lv_nmos", "Xn y a vss vss vss sg13_lv_nmos", "a transistor has four nodes (d g s b)"),
                 ("Xn y a vss vss sg13_lv_nmos", "Xn y a vss vss sg13_hv_nmos", "sg13_hv_nmos is a model of the kit the gate does not take"),
                 ("ng=2 m=1", "ng=2 m", "the parameter m is not key=value"),
                 ("ng=2 m=1", "ng=2 m=1=1", "the parameter m=1=1 is not key=value"),
                 ("ng=2 m=1", "ng=2 foo=1", "the transistor parameter foo is not one the gate takes"),
                 ("ng=2 m=1", "ng=2 ng=2", "the parameter ng twice"),
                 ("ng=2 m=1", "ng=2 m=x", "the value of m is not a plain number"),
                 ("w=2u l=0.13u", "l=0.13u", "a transistor with no w"),
                 ("w=2u l=0.13u", "w=2u", "a transistor with no l"),
                 ("w=2u l=0.13u", "w=2u l=0.12u", "l=0.12u is outside 0.13 to 10 um"),
                 ("inv1\n.ends\n", "inv1\n", "the netlist ends inside .subckt f4_rotator"),
                 (HEAD, HEAD.replace("f4_rotator", "f4_rotor"), "the netlist has no subcircuit f4_rotator"),
                 (HEAD, HEAD.replace("vdd vss", "vss vdd"), "f4_rotator's pins must be, in order: vdd vss i0"))

    def test_each_refusal_of_the_netlist_is_met_in_its_own_words(self):
        _, n = deck.accept_netlist(self.HONEST, "ihp-sg13g2")
        self.assertEqual((n["transistors"], n["subckts"]), (3, 2))
        for old, new, words in self.NOT_TAKEN:
            with self.subTest(new=new, words=words):
                self.assertEqual(self.HONEST.count(old), 1)
                try:
                    deck.accept_netlist(self.HONEST.replace(old, new), "ihp-sg13g2")
                    said = "taken"
                except deck.Refused as exc:
                    said = str(exc)
                self.assertIn(words, said)
        with self.assertRaises(deck.Refused) as cm:
            deck.accept_netlist(self.HONEST, "sky130A")
        self.assertIn("the gate knows no transistor models for kit sky130A", str(cm.exception))

    DECLARED = {"subckt": "f4_rotator", "pins": deck.PINS, "kit": "ihp-sg13g2", "update_every_periods": 1,
                "largest_step_codes": 2, "settle_periods": 1.5, "load_ff": 20.0, "transistors": 3, "about": "x"}

    def declared(self, text):
        """What read_declaration says of a file holding text: 'taken', or its refusal."""
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "rotator.json")
            put(p, text)
            try:
                deck.read_declaration(p)
            except deck.Refused as exc:
                return str(exc)
        return "taken"

    def test_each_refusal_of_the_declaration_is_met_in_its_own_words(self):
        good = self.DECLARED
        for change in ({}, {"update_every_periods": 8}, {"largest_step_codes": 1}, {"largest_step_codes": 32},
                       {"settle_periods": 0}, {"settle_periods": 4}, {"load_ff": 1e-3}):         # each range's ends
            with self.subTest(change=change):
                self.assertEqual(self.declared(json.dumps(dict(good, **change))), "taken")
        for k in ("transistors", "about"):                                                       # the two a cell may leave out
            with self.subTest(left_out=k):
                self.assertEqual(self.declared(json.dumps(dict((x, v) for x, v in good.items() if x != k))), "taken")
        cases = [(json.dumps(good)[:-1], "is not JSON: "), (json.dumps([good]), "the declaration is not an object"),
                 (json.dumps(good)[:-1] + ', "kit": "x"}', "the declaration gives 'kit' twice"),
                 (json.dumps(dict(good, inl_pp=0.0)), "'inl_pp' is not an entry the gate knows")]
        cases += [(json.dumps(dict((x, v) for x, v in good.items() if x != k)), "no '%s'" % k)
                  for k in good if k not in ("transistors", "about")]
        cases += [(json.dumps(dict(good, **{k: v})), "'%s' is %r, which is not of the kind the gate takes" % (k, v))
                  for k, v in (("subckt", 1), ("pins", "vdd vss"), ("kit", None), ("update_every_periods", 1.0),
                               ("update_every_periods", True), ("largest_step_codes", "2"), ("settle_periods", "1.5"),
                               ("load_ff", False), ("transistors", 3.0), ("about", 1))]
        cases += [(json.dumps(dict(good, subckt="rotator")), "the subcircuit must be named f4_rotator, not rotator"),
                  (json.dumps(dict(good, pins=deck.PINS[::-1])), "the pins must be, in order: vdd vss i0"),
                  (json.dumps(dict(good, pins=deck.PINS[:-1])), "the pins must be, in order: vdd vss i0")]
        cases += [(json.dumps(dict(good, **{k: v})), words) for k, words, vals in (
            ("update_every_periods", "update_every_periods must be 1 to 8 oscillator periods", (0, 9)),
            ("largest_step_codes", "largest_step_codes must be 1 to 32", (0, 33)),
            ("settle_periods", "settle_periods must be 0 to 4", (-0.001, 4.001, float("nan"))),
            ("load_ff", "load_ff must be above zero", (0, -1.0, float("nan")))) for v in vals]
        for text, words in cases:
            with self.subTest(words=words, text=text[-60:]):
                self.assertIn(words, self.declared(text))

    def test_the_gates_own_choices_that_make_no_code_bus_are_refused_in_words(self):
        ch = A["gate_choices"]
        try:
            for order in ([3, 7, 0, 5, 1, 6, 2], [3, 7, 0, 5, 1, 6, 2, 2], [1, 2, 3, 4, 5, 6, 7, 8]):
                with self.subTest(order=order):
                    with self.assertRaises(ValueError) as cm:
                        deck.configure(dict(ch, bit_change_order=order))
                    self.assertIn("gate_choices.bit_change_order must name each of the bits 0 to 7 once", str(cm.exception))
        finally:
            deck.configure(ch)
        first, T = ch["first_update_periods"], 800.0
        self.assertEqual(len(deck.code_sources([(first * T, 1), ((first + 1) * T, 2)], T, 10.0, 0)), 9)       # taken
        for ups, words in (([((first - 0.01) * T, 1)], "the first update must come at least %g periods after time zero" % first),
                           ([(first * T, 1), ((first + 0.8) * T, 2)], "updates 640.0 ps apart leave no room to change the bits")):
            with self.subTest(words=words):
                with self.assertRaises(ValueError) as cm:
                    deck.code_sources(ups, T, 10.0, 0)
                self.assertIn(words, str(cm.exception))

    def test_voice_stub_is_refused_for_its_meas_card(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.check_call([sys.executable, "-I", "-B", os.path.join(GATE, "stubs", "fail_voice.py"), "--profile",
                                   PROFILE, "--out", d])
            with io.open(os.path.join(d, "rotator.spice"), encoding="utf-8") as f:
                text = f.read()
            with self.assertRaises(deck.Refused) as cm:
                deck.accept_netlist(text, "ihp-sg13g2")
            self.assertIn(".meas", str(cm.exception))


class ReadLikeTheSimulator(unittest.TestCase):
    """The lead's list (2026-12-09): every way the parcel's text could mean one thing to this reader and another
    to ngspice is either taken plainly or refused; and the deck holds only what emit() writes again."""

    def refused(self, text, word=None):
        with self.assertRaises(deck.Refused) as cm:
            deck.accept_netlist(text, "ihp-sg13g2")
        if word:
            self.assertIn(word, str(cm.exception))

    def emitted(self, text):
        cards, _ = deck.accept_netlist(text, "ihp-sg13g2")
        return "\n".join(deck.emit(cards, False))

    def test_continuation_that_would_extend_an_allowed_card(self):
        self.refused(netlist("+ .include evil.sp"), "continuation")
        self.refused(netlist("   + w=9u"), "continuation")

    def test_lines_that_print_or_run_a_command(self):
        for line in ("echo PASS 1c", "shell echo PASS", "print v(o0)", "Bx o0 vss v=1", "Ex o0 vss i0 vss 1",
                     ".param a=1", ".include /foss/pdks/x.lib", ".lib /foss/pdks/x.lib tt", ".control"):
            self.refused(netlist(line))

    def test_end_of_line_comments(self):
        self.refused(netlist(T1.replace("mm_ok=0", "mm_ok=0 $ .include x")), "'$'")
        self.refused(netlist(T1.replace("mm_ok=0", "mm_ok=0 ; .meas x")), "';'")
        self.refused(netlist(T1.replace("mm_ok=0", "mm_ok=0 // .print x")), "'/'")

    def test_case_and_leading_blanks(self):
        for card in (".INCLUDE x.sp", ".Control", ".LiB x tt", "   .include x.sp", "\t.control", " .Meas tran x param=1"):
            self.refused(netlist(card), "not allowed")
        out = self.emitted(netlist("XM2 O1 I1 VSS VSS SG13_LV_NMOS W=1U L=0.13U"))
        self.assertIn("xm2 o1 i1 vss vss sg13_lv_nmos", out.lower())

    def test_a_comment_is_dropped_whatever_it_holds(self):
        out = self.emitted(netlist("* .include evil.sp", "   * .control", "*+ .print"))
        self.assertNotIn("include", out)
        self.assertNotIn("control", out)
        self.assertNotIn("*", out)

    def test_title_line_is_not_special(self):
        # the parcel's text is never the deck's first line; a first line that is not a card is refused
        self.refused("my title\n" + netlist(), "outside")

    def test_control_and_foreign_characters(self):
        self.refused(netlist("* café"), "printable")
        self.refused(netlist(T1 + "\x0c"), "printable")
        self.refused(netlist(T1 + "\x0b.include x"), "printable")
        self.refused(netlist().replace("\n", "\r\n"), "carriage")

    def test_transistor_values_held_to_what_the_card_takes(self):
        # the rule (deck.LIMITS): w/ng in [0.15, 100] um, l in [0.13, 10] um, ng and m whole 1..64, mm_ok 0 or 1;
        # as, ad, ps, pd refused (the card computes them). Each end on both sides, and WF4's F10 values.
        X = "Xt o0 i0 vss vss sg13_lv_nmos "
        bad = ["w=1e3 l=0.13u", "w=0 l=0", "w=1u l=0.13u m=1000000", "w=1u l=0.13u m=0", "w=1u l=0.13u ng=100000",
               "w=0.149u l=0.13u", "w=100.1u l=0.13u", "w=1u l=0.129u", "w=1u l=10.01u", "w=0.29u l=0.13u ng=2",
               "w=1u l=0.13u ng=65", "w=1u l=0.13u m=65", "w=1u l=0.13u ng=1.5", "w=1u l=0.13u m=2.5",
               "w=1u l=0.13u mm_ok=2", "w=1u l=0.13u as=1e9", "w=1u l=0.13u ad=1e9", "w=1u l=0.13u ps=1e9",
               "w=1u l=0.13u pd=1e9",
               # GF4R3, WF4b's W5: a finger over 100 um or under 0.15 um, with several fingers
               "w=200.2u l=0.13u ng=2", "w=6400.1u l=0.13u ng=64", "w=9.5u l=0.13u ng=64",
               # GF4R5: outside each end by a digit, and exponents no size has
               "w=4.04999u l=0.13u ng=27", "w=2700.00001u l=0.13u ng=27", "w=1u l=0.12999999u", "w=1u l=10.0000001u",
               "w=1e999u l=0.13u", "w=1e-999u l=0.13u", "w=1u l=1e99999999999999999999", "w=1u l=0.13u ng=1e999"]
        for p in bad:
            with self.subTest(params=p):
                with self.assertRaises(deck.Refused):
                    deck.accept_netlist(netlist(X + p), "ihp-sg13g2")
        good = ["w=0.15u l=0.13u", "w=100u l=0.13u", "w=1u l=10u", "w=0.3u l=0.13u ng=2", "w=64u l=0.13u ng=64",
                "w=1u l=0.13u m=64", "w=1u l=0.13u mm_ok=1", "w=1e-6 l=1.3e-7",
                # GF4R3, WF4b's W5: several fingers, more than 100 um in all, each finger within 100 um
                "w=150u l=0.13u ng=2", "w=200u l=0.13u ng=2", "w=6400u l=0.13u ng=64", "w=9.6u l=0.13u ng=64",
                # GF4R5: 0.15 um a finger, refused until then for the last digit of a float
                "w=4.05u l=0.13u ng=27", "w=5.85u l=0.13u ng=39", "w=8.1u l=0.13u ng=54"]
        for p in good:
            with self.subTest(params=p):
                try:
                    deck.accept_netlist(netlist(X + p), "ihp-sg13g2")
                except deck.Refused as exc:            # a refusal of a good value fails here, by assertion
                    self.fail("refused: %s" % exc)

    def test_a_finger_at_each_bound_is_taken_and_a_picometre_past_it_is_not(self):
        # GF4R5: at every count of fingers, however the width is written; the widths in whole picometres, so that what is
        # written is exact
        for ng in range(1, 65):
            for pm, step in ((150000 * ng, -1), (100000000 * ng, 1)):
                for write in (lambda x: "%d.%06du" % (x // 10 ** 6, x % 10 ** 6), lambda x: "%dp" % x, lambda x: "%de-12" % x):
                    with self.subTest(ng=ng, w=write(pm)):
                        self.assertIsNone(deck.transistor_fault({"w": write(pm), "l": "0.13u", "ng": str(ng)}))
                        self.assertIn("um a finger, outside 0.15 to 100 um",
                                      str(deck.transistor_fault({"w": write(pm + step), "l": "0.13u", "ng": str(ng)})))

    def test_the_drawn_width_and_devices_are_counted(self):
        _, n = deck.accept_netlist(netlist("Xt o0 i0 vss vss sg13_lv_nmos w=2u l=0.13u m=3"), "ihp-sg13g2")
        self.assertEqual(n["devices"], 4)
        self.assertAlmostEqual(n["width_um"], 0.5 + 6.0, places=9)

    def test_a_subcircuit_named_like_a_kit_model_is_refused(self):
        # GF4R3, WF4b's D2: a subcircuit of the parcel's own named sg13_... (not a taken model) is not taken
        text = "\n".join([".subckt sg13_lv_nmosx a b", "Xa a b vss vss sg13_lv_nmos w=1u l=0.13u", ".ends sg13_lv_nmosx",
                          HEAD, T1, "Xs o1 i1 sg13_lv_nmosx", ".ends f4_rotator"]) + "\n"
        with self.assertRaises(deck.Refused) as cm:
            deck.accept_netlist(text, "ihp-sg13g2")
        self.assertIn("sg13_lv_nmosx", str(cm.exception))
        # GF4R4 (brief D.3): another name that begins sg13 and is none of the kit's taken models
        text2 = "\n".join([".subckt sg13g2_x a b", "Xa a b vss vss sg13_lv_nmos w=1u l=0.13u", ".ends sg13g2_x",
                           HEAD, T1, "Xs o1 i1 sg13g2_x", ".ends f4_rotator"]) + "\n"
        with self.assertRaises(deck.Refused) as cm2:
            deck.accept_netlist(text2, "ihp-sg13g2")
        self.assertIn("a subcircuit may not be named like a kit model (sg13g2_x)", str(cm2.exception))
        ok = "\n".join([".subckt inv1 a b", "Xa a b vss vss sg13_lv_nmos w=1u l=0.13u", ".ends inv1",
                        HEAD, T1, "Xs o1 i1 inv1", ".ends f4_rotator"]) + "\n"
        deck.accept_netlist(ok, "ihp-sg13g2")

    def test_a_kit_model_the_gate_does_not_take_is_refused_in_words_true_of_it(self):
        self.refused(netlist("Xh o0 i0 vss vss sg13_hv_nmos w=1u l=0.45u"), "a model of the kit the gate does not take")

    def test_node_names_may_hold_dot_and_brackets_and_other_names_may_not(self):
        deck.accept_netlist(netlist("Xt o1.x i0 vss vss sg13_lv_nmos w=1u l=0.13u", "Xs o1[3] i0 vss vss sg13_lv_nmos w=1u l=0.13u"), "ihp-sg13g2")
        self.refused(netlist("Xt.a o1 i0 vss vss sg13_lv_nmos w=1u l=0.13u"), "instance name")

    def test_names_are_plain(self):
        self.refused(netlist("X.include o1 i1 vss vss sg13_lv_nmos w=1u l=0.13u"), "instance name")
        self.refused(netlist("Xu1 a b c.d") + ".subckt c.d a b\n.ends\n", "name")
        self.refused(".subckt f4_rotator " + " ".join(deck.PINS[:-1]) + " q7/x\n" + T1 + "\n.ends\n")

    def test_emitted_deck_holds_only_cards_the_gate_wrote(self):
        out = self.emitted(netlist("* any comment", "Xm2 o1 i1 vss vss sg13_lv_nmos w=1u l=0.13u"))
        for line in out.split("\n"):
            self.assertTrue(line.startswith((".subckt ", ".ends ", "Xm")), line)
            self.assertTrue(all(" " <= c <= "~" for c in line))


class SizesFollowTheProfile(unittest.TestCase):
    """0b's rule, member by member (GF4R5, WF4d's finding 4): the transistors of f4_rotator, its subcircuits opened, are
    counted by (model, w, l, ng, m), w and l to a picometre, and the count that has no equal in the other netlist, the
    larger of the two ways round, is the number changed."""
    grid = A["gate_choices"]["size_grid_pm"]
    X = "Xt o1 i1 vss vss sg13_lv_nmos "
    U = "Xu o2 i2 vss vss sg13_lv_nmos w=1u l=0.13u"
    V = "Xv o3 i3 vss vss sg13_lv_nmos w=3u l=0.13u"

    def bag(self, text):
        return check.sizes_of(deck.accept_netlist(text, "ihp-sg13g2")[0], self.grid)

    def changed(self, cards1, cards2):
        return check.sizes_changed(self.bag(netlist(*cards1)), self.bag(netlist(*cards2)))

    def test_one_size_written_two_ways_is_no_change(self):
        for a, b in (("w=0.5u l=0.13u", "w=500n l=130n"), ("w=0.15u l=0.15u", "w=150n l=150n"),
                     ("w=0.7u l=0.35u", "w=700n l=350n"), ("w=0.3u l=0.13u", "w=300n l=0.13u"),
                     ("w=2u l=0.13u", "w=2000n l=130n"), ("w=2u l=0.13u", "w=2.0u l=0.130u"),
                     ("w=2u l=0.13u", "w=2e-6 l=1.3e-7"), ("w=2u l=0.13u", "w=0.002m l=130000p"),
                     ("w=2u l=0.13u", "w=2U l=0.13U"), ("w=2u l=0.13u", "l=0.13u w=2u"),
                     ("w=2u l=0.13u", "w=2u l=0.13u ng=1 m=1"), ("w=2u l=0.13u ng=2", "w=2u l=0.13u ng=2.0"),
                     ("w=2u l=0.13u", "w=2u l=0.13u mm_ok=1")):              # mm_ok is no size
            with self.subTest(a=a, b=b):
                self.assertEqual(self.changed([self.X + a], [self.X + b]), 0)
                self.assertEqual(self.changed([self.X + b], [self.X + a]), 0)

    def test_the_grid_is_a_picometre(self):
        self.assertEqual(self.grid, 1.0)
        for b, n in (("0.5000004u", 0), ("0.4999996u", 0), ("0.5000000000001u", 0), ("0.499999999999u", 0),
                     ("0.500001u", 1), ("0.499999u", 1), ("0.501u", 1), ("0.499u", 1)):
            with self.subTest(w=b):
                self.assertEqual(self.changed([self.X + "w=0.5u l=0.13u"], [self.X + "w=%s l=0.13u" % b]), n)
        for b, n in (("0.2000004u", 0), ("0.200001u", 1), ("0.199999u", 1)):
            with self.subTest(l=b):
                self.assertEqual(self.changed([self.X + "w=0.5u l=0.2u"], [self.X + "w=0.5u l=%s" % b]), n)

    def test_another_grid_is_followed(self):
        # GF4R5: 0.4 nm is a change on a grid of a picometre and none on one of a nanometre; 0.4 pm the other way round
        def n(grid, b):
            bags = [check.sizes_of(deck.accept_netlist(netlist(self.X + "w=%s l=%s" % (x, x)), "ihp-sg13g2")[0], grid)
                    for x in ("0.5u", b)]
            return check.sizes_changed(*bags)
        for grid, b, want in ((1000.0, "0.5004u", 0), (1.0, "0.5004u", 1), (1000.0, "0.501u", 1), (0.1, "0.5000004u", 1),
                              (1.0, "0.5000004u", 0)):
            with self.subTest(grid=grid, size=b):
                self.assertEqual(n(grid, b), want)

    def test_each_size_alone_up_or_down_is_one_change(self):
        for other in ("w=2.001u l=0.14u ng=2 m=2", "w=1.999u l=0.14u ng=2 m=2", "w=2u l=0.15u ng=2 m=2",
                      "w=2u l=0.13u ng=2 m=2", "w=2u l=0.14u ng=3 m=2", "w=2u l=0.14u ng=1 m=2",
                      "w=2u l=0.14u ng=2 m=3", "w=2u l=0.14u ng=2 m=1"):
            with self.subTest(other=other):
                self.assertEqual(self.changed([self.X + "w=2u l=0.14u ng=2 m=2"], [self.X + other]), 1)

    def test_every_transistor_counts_the_first_and_the_last_too(self):
        text = netlist(self.X + "w=2u l=0.13u", self.U)
        self.assertEqual(text.count(T1), 1)                   # the first transistor of the netlist, w=0.5u
        for old, new in ((" w=0.5u ", " w=0.6u "), (" w=2u ", " w=2.1u "), (" w=1u ", " w=1.1u ")):
            with self.subTest(old=old):
                self.assertEqual(text.count(old), 1)
                self.assertEqual(check.sizes_changed(self.bag(text), self.bag(text.replace(old, new))), 1)

    def test_a_changed_model_is_a_change(self):
        self.assertEqual(self.changed([self.X + "w=2u l=0.13u"], ["Xt o1 i1 vdd vdd sg13_lv_pmos w=2u l=0.13u"]), 1)

    def test_transistors_added_and_taken_away(self):
        one = self.X + "w=2u l=0.13u"
        self.assertEqual(self.changed([one], [one, self.U]), 1)                # added at the end
        self.assertEqual(self.changed([one], [self.U, one]), 1)                # added ahead of it: still one
        self.assertEqual(self.changed([one, self.U], [one]), 1)                # taken away
        self.assertEqual(self.changed([one, self.U], [one, self.V]), 1)        # one resized
        self.assertEqual(self.changed([one, self.U], [self.V]), 2)             # two gone, one new: the larger way

    def test_the_order_and_the_names_are_no_size(self):
        one = self.X + "w=2u l=0.13u"
        self.assertEqual(self.changed([one, self.U, self.V], [self.V, one, self.U]), 0)
        self.assertEqual(self.changed([one, self.U], [one, "Xother o7 i5 vss vss sg13_lv_nmos w=1u l=0.13u"]), 0)

    def cells(self, w_used, uses, w_unused=1.0):
        """f4_rotator holding T1 and `uses` copies of a subcircuit of two transistors, one inside a subcircuit of its
        own, and a subcircuit nothing uses."""
        return "\n".join([".subckt inner a b", "Xa a b vss vss sg13_lv_nmos w=%gu l=0.13u" % w_used, ".ends inner",
                          ".subckt cell a b", "Xi a b inner", "Xp a b vdd vdd sg13_lv_pmos w=2u l=0.13u", ".ends cell",
                          ".subckt spare a b", "Xs a b vss vss sg13_lv_nmos w=%gu l=0.13u" % w_unused, ".ends spare",
                          HEAD, T1] + ["Xc%d o%d i%d cell" % (k, k, k) for k in range(uses)] + [".ends f4_rotator"]) + "\n"

    def test_a_subcircuit_counts_as_often_as_it_is_used(self):
        base = self.bag(self.cells(1.0, 3))
        self.assertEqual(sum(base.values()), 1 + 3 * 2)
        self.assertEqual(check.sizes_changed(base, self.bag(self.cells(1.5, 3))), 3)     # resized in the inner one
        self.assertEqual(check.sizes_changed(base, self.bag(self.cells(1.0, 5))), 4)     # used twice more: two each
        self.assertEqual(check.sizes_changed(base, self.bag(self.cells(1.0, 3, w_unused=2.0))), 0)     # used by nothing
        flat = netlist(*sum([["Xa%d o1 i1 vss vss sg13_lv_nmos w=1u l=0.13u" % k,
                              "Xp%d o1 i1 vdd vdd sg13_lv_pmos w=2u l=0.13u" % k] for k in range(3)], []))
        self.assertEqual(check.sizes_changed(base, self.bag(flat)), 0)                   # the same circuit, written flat

    def test_the_ideal_elements_are_not_transistors(self):
        pins = " ".join(["vdd", "vss"] + ["i%d" % k for k in range(8)] + ["c%d" % k for k in range(8)] + ["upd"]
                        + ["o%d" % k for k in range(8)])
        cards, _ = deck.accept_netlist(netlist("xideal %s f4_ideal_interp" % pins), "ihp-sg13g2", {"f4_ideal_interp": 27})
        self.assertEqual(sum(check.sizes_of(cards, self.grid).values()), 1)


class SlowerProfile(unittest.TestCase):
    """0b's second profile (GF4R5): every figure of gate_delay_ps and chain_delay_ps, at every corner, times the
    factor; every other entry as it was, and one line more of notes."""
    factor = A["gate_choices"]["slower_profile_factor"]

    def setUp(self):
        with open(PROFILE, "rb") as fh:
            self.real = fh.read()

    def test_what_changes_and_what_does_not(self):
        self.assertEqual(self.factor, 1.5)
        made, prof = check.slower_profile(self.real, self.factor, "ihp-sg13g2.json")
        a, b = json.loads(self.real.decode("utf-8")), json.loads(made.decode("utf-8"))
        for table in ("gate_delay_ps", "chain_delay_ps"):
            self.assertEqual(sorted(b[table]), sorted(a[table]))
            self.assertEqual(sorted(a[table]), ["fast", "slow", "typical"])
            for corner in a[table]:
                with self.subTest(table=table, corner=corner):
                    self.assertAlmostEqual(b[table][corner].pop("value"), 1.5 * a[table][corner].pop("value"), places=9)
        self.assertEqual(b["notes"][:-1], a["notes"])
        self.assertIn("NOT A PROCESS", b["notes"].pop())
        self.assertEqual(a, b)                                       # everything else, with the figures and the note out
        self.assertAlmostEqual(prof.gate_delay_ps("slow").value(), 145.0225522597831, places=6)

    def test_the_file_the_generator_is_given_is_read_by_the_profiles_own_loader(self):
        made, _ = check.slower_profile(self.real, self.factor, "ihp-sg13g2.json")
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "p.json")
            with open(p, "wb") as fh:
                fh.write(made)
            self.assertAlmostEqual(check.profiles.load(p).chain_delay_ps("slow").value(), 1.5 * 111.6315, places=3)

    def test_a_profile_with_no_chain_delay_and_one_with_a_range(self):
        d = json.loads(self.real.decode("utf-8"))
        del d["chain_delay_ps"]
        del d["gate_delay_ps"]["slow"]["value"]
        d["gate_delay_ps"]["slow"]["range"] = [90.0, 100.0]
        made, prof = check.slower_profile(json.dumps(d).encode("utf-8"), 1.5, "x.json")
        self.assertNotIn("chain_delay_ps", json.loads(made.decode("utf-8")))
        q = prof.gate_delay_ps("slow")
        self.assertEqual((q.lo(), q.hi()), (135.0, 150.0))


def raw_bytes(names, rows, npts=None, dupe=False):
    head = ["Title: t", "Date: x", "Plotname: Transient Analysis", "Flags: real",
            "No. Variables: %d" % len(names), "No. Points: %d" % (npts if npts is not None else len(rows))]
    if dupe:
        head.append("No. Points: %d" % len(rows))
    head.append("Variables:")
    head += ["\t%d\t%s\tvoltage" % (i, n) for i, n in enumerate(names)]
    data = b"".join(struct.pack("<%dd" % len(r), *r) for r in rows)
    return ("\n".join(head) + "\nBinary:\n").encode("ascii") + data


class Raw(unittest.TestCase):
    def write(self, blob):
        f = tempfile.NamedTemporaryFile(delete=False, suffix=".raw")
        f.write(blob)
        f.close()
        self.addCleanup(os.remove, f.name)
        return f.name

    def test_reads_what_was_asked(self):
        p = self.write(raw_bytes(["time", "v(a)"], [(0.0, 0.0), (1e-12, 1.0)]))
        t, w = wave.read_raw(p, ["v(a)"])
        self.assertEqual(list(w["v(a)"]), [0.0, 1.0])

    def test_refuses_what_was_not(self):
        rows = [(0.0, 0.0), (1e-12, 1.0)]
        for blob, word in ((raw_bytes(["time", "v(a)"], rows, npts=3), "bytes"),
                           (raw_bytes(["time", "v(a)", "v(a)"], [(0, 0, 0), (1e-12, 1, 1)]), "twice"),
                           (raw_bytes(["time", "v(b)"], rows), "asked"),
                           (raw_bytes(["time", "v(a)"], rows, dupe=True), "twice"),
                           (raw_bytes(["time", "v(a)"], [(1e-12, 0.0), (0.0, 1.0)]), "forward")):
            with self.assertRaises(wave.WaveError) as cm:
                wave.read_raw(self.write(blob), ["v(a)"])
            self.assertIn(word, str(cm.exception))


def square(t, period, phase, duty=0.5, edge=10.0):
    """A clock that rises through 0.5 at phase + edge/2 (+ n period), with linear edges of edge ps."""
    x = (t - phase) % period
    h = duty * period
    return np.where(x < h, np.clip(x / edge, 0, 1), np.clip(1 - (x - h) / edge, 0, 1))


class Edges(unittest.TestCase):
    t = np.arange(0.0, 4000.0, 0.5)

    def test_clean_clock_has_no_runt(self):
        v = square(self.t, 800.0, 100.0)
        e = measure.edges(self.t, v, 0.3, 0.7, 0.5)
        self.assertEqual(measure.runts(e, 800.0, 0.25, 0, 4000), [])
        self.assertEqual(measure.interval_faults(e["rise"], 800.0, 3.125, 16.0, 0, 4000), [])

    def test_narrow_pulse_is_a_runt(self):
        v = square(self.t, 800.0, 100.0)
        v[(self.t > 2150) & (self.t < 2210)] = 1.0          # an extra narrow high pulse in the low time
        e = measure.edges(self.t, v, 0.3, 0.7, 0.5)
        self.assertTrue(any("narrower" in x for x in measure.runts(e, 800.0, 0.25, 0, 4000)))
        self.assertTrue(measure.interval_faults(e["rise"], 800.0, 3.125, 16.0, 0, 4000))

    def test_partial_swing_is_a_runt_even_below_the_middle(self):
        v = square(self.t, 800.0, 100.0)
        v[(self.t > 2150) & (self.t < 2210)] = 0.4          # crosses 0.3, not 0.5
        e = measure.edges(self.t, v, 0.3, 0.7, 0.5)
        self.assertTrue(any("turned back" in x for x in measure.runts(e, 800.0, 0.25, 0, 4000)))

    def test_missing_edge(self):
        v = square(self.t, 800.0, 100.0)
        v[(self.t > 2490) & (self.t < 2920)] = 0.0          # one high pulse removed
        e = measure.edges(self.t, v, 0.3, 0.7, 0.5)
        self.assertTrue(measure.interval_faults(e["rise"], 800.0, 3.125, 16.0, 0, 4000))


class Lines(unittest.TestCase):
    def test_nonlinearity_line_in_ps(self):
        self.assertAlmostEqual(check.inl_line_ps(LINES, 800.0), 6.0, places=9)
        self.assertAlmostEqual(check.inl_line_ps(LINES, 1000 / 1.62), 4.6296, places=3)

    def test_spacing_line_in_ps_matches_targets_printed_figures(self):
        printed = LINES["phase_spacing_ps_pp_at_fastest_rate"]
        for D, f in ((1, 1.5), (2, 1.5625), (4, 1.62)):
            got = check.spacing_line_ps(LINES, D, 1000.0 / f)
            self.assertAlmostEqual(got, printed[str(D)]["ps"], delta=0.006)
        self.assertAlmostEqual(check.spacing_line_ps(LINES, 1, 800.0), 4.0, places=9)

    def test_within_is_two_sided_at_the_line(self):
        self.assertTrue(check.within(4.0, 4.0))
        self.assertFalse(check.within(4.0001, 4.0))

    def test_three_sigma(self):
        self.assertAlmostEqual(check.three_sigma([1.0, 2.0, 3.0], 3.0), 2.0 + 3.0, places=9)
        self.assertAlmostEqual(check.three_sigma([1.0, 2.0, 3.0], 1.0), 2.0 + 1.0, places=9)

    def test_monotonic_catches_a_flat_and_a_backward_step(self):
        steps = {c: 3.125 for c in range(256)}
        steps[17], steps[200] = 0.0, -0.1
        self.assertEqual([c for c, _ in check.not_rising(steps)], [17, 200])

    def test_inl_of_a_bow(self):
        T = 800.0
        bow = 2.0 * np.sin(np.arange(257) * 2 * np.pi * 8 / 256)        # 4 ps pp, repeating each octant
        phi = np.arange(257) * T / 256 + bow
        steps = {c: phi[c + 1] - phi[c] for c in range(256)}
        inl, closure, _ = check.inl_of(steps, T)
        self.assertAlmostEqual(inl.max() - inl.min(), 4.0, delta=0.02)
        self.assertAlmostEqual(closure, 0.0, places=9)


class Spacing(unittest.TestCase):
    def test_spacing_error(self):
        P = 800.0
        rises = [np.array([100.0 + k * P / 8 + (3.0 if k == 5 else 0.0)]) for k in range(8)]
        pp, e = check.spacing_errors(rises, P)
        self.assertAlmostEqual(pp, 3.0, places=9)
        rises[5] = rises[5] - 6.0                                      # now 3 ps early: both sides count
        pp, _ = check.spacing_errors(rises, P)
        self.assertAlmostEqual(pp, 3.0, places=9)
        rises[3] = rises[3] + P / 2                                    # a swap shows as half a period
        pp, _ = check.spacing_errors(rises, P)
        self.assertGreater(pp, P / 4)


class FakePlan(object):
    pass


def reset_case(swap=False, early=False, late_b=False, high_in_reset=False, d1_lead=False, d1_end=False, latency=2.7,
               late_a=False, stop_q=None, moved=None, notch=None, stop_d1=None, hold_d1=None, d1_phase=0.0, edit=None,
               o_from=None, second=None):
    """Lane clocks written down: D=2 and D=4, two lanes; released once; the gate's reset analysis on them.
    GF4R5: edit(tag, k, t, v, rel, E) gives another waveform for a divided q_k; o_from: every instance's o0..o7 written as
    well, running from time 0, or (a number) held low and let go that many periods after the release; second = (kind, D,
    'missing' or 'extra'): on every instance at D every o (or q) loses the second high pulse after the release, or has a
    pulse more behind the first."""
    f = 1.25
    T = 800.0
    ch = A["gate_choices"]
    rel = 3.25 * T + 0.3 * T
    end = rel + ch["reset_run_periods"] * T
    # d1_end: the run stops 4 ps after the window does, as the gate's plans do near enough
    t = np.arange(0.0, (end + 4.0) if d1_end else (end + 2 * T), 1.0)
    p = FakePlan()
    p.T, p.f, p.releases = T, f, [rel]
    p.codes = {"a": 0, "b": A["gate_choices"]["reset_lane_offset_codes"]}
    p.instances = [("a2", 2, "a"), ("b2", 2, "b"), ("a4", 4, "a"), ("b4", 4, "b")]
    w = {}
    E = rel + latency * T
    for tag, D, _ in p.instances:
        P = D * T
        shift = (2 * T / 256 if tag.startswith("b") else 0.0) + (T if (late_b and tag == "b2") else 0.0) + \
            (2 * T if (late_a and tag == "a2") else 0.0)
        for k in range(8):
            start = E + shift + k * P / 8 + (P / 2 if (swap and k == 1 and tag == "a2") else 0.0)
            v = np.where(t >= start - 1, square(t, P, start), 0.0)
            if moved and tag == moved[0]:
                # moved = (tag, ps, where): one edge of each q_k moved by ps; where 'last' is each q_k's last rise before
                # the window's end when it lies in that end's last 0.45 lane period, 'mid' the rise nearest the middle
                rs = start + 5.0 + P * np.arange(0, 40)
                rs = rs[rs < end]
                x0 = rs[-1] if moved[2] == "last" else rs[np.argmin(np.abs(rs - (rel + end) / 2))]
                if moved[2] == "mid" or x0 >= end - 0.45 * P:
                    sl = (t > x0 - P / 4) & (t < x0 + P / 4)
                    v = np.where(sl, square(t, P, start + moved[1]), v)
            if notch and (tag, k) == notch:
                # one high time cut by a notch 30 ps long, 15 ps after its edge: a second rising edge 45 ps after the
                # first, nearer its partner than the tolerance (the two lanes' counts differ, nothing else does)
                x0 = start + 5.0 + 3 * P
                v = np.where((t >= x0 + 15.0) & (t < x0 + 45.0), 0.0, v)
            if stop_q and (tag, k) == stop_q[:2]:
                v = np.where(t >= stop_q[2], 0.0, v)          # it stops (held low) from stop_q[2] on
            if high_in_reset and k == 6 and tag == "a4":
                v = np.where(t < start - 1, 1.0, v)
            if edit:
                v = edit(tag, k, t, v, rel, E)
            w["v(%s_q%d)" % (tag, k)] = v
        if early and tag == "a4":
            w["v(a4_q3)"] = np.where(t >= E - 0.6 * T, square(t, P, E - 0.5 * T + 3 * P / 8), 0.0)
    if d1_lead:
        # two D=1 lanes running from time 0 (no reset state), b 12 ps ahead of a plus the code offset (mismatch);
        # q0 of a rises 2 ps after the release (square rises at start + 5), so b's partner of it falls before the release
        p.instances = p.instances + [("a1", 1, "a"), ("b1", 1, "b")]
        p.pairs = [("a2", "b2"), ("a4", "b4"), ("a1", "b1")]
        for tag in ("a1", "b1"):
            for k in range(8):
                start = rel - 3.0 - 4 * T + d1_phase + k * T / 8 + (2 * T / 256 - 12.0 if tag == "b1" else 0.0)
                w["v(%s_q%d)" % (tag, k)] = np.where(t >= start - 1, square(t, T, start), 0.0)
                if hold_d1:
                    # GF4R5: q at D=1 held low in reset; q_k is let go at its first rise at or after hold_d1[0] periods
                    # from the release (lane b's by its own shift too), hold_d1[1].get(k) whole periods later than that
                    from_ = rel + hold_d1[0] * T + (2 * T / 256 - 12.0 if tag == "b1" else 0.0)
                    n = math.ceil((from_ - start) / T) + hold_d1[1].get(k, 0)
                    v = w["v(%s_q%d)" % (tag, k)]
                    w["v(%s_q%d)" % (tag, k)] = np.where(t >= start + n * T - 1, v, 0.0)
                if stop_d1:
                    # GF4R3, WF4b's S5: o written as well (at D=1 o and q run alike), and one of them stops
                    w["v(%s_o%d)" % (tag, k)] = w["v(%s_q%d)" % (tag, k)].copy()
        if stop_d1:
            tag, kind, k, t_stop = stop_d1
            key = "v(%s_%s%d)" % (tag, kind, k)
            w[key] = np.where(t >= t_stop, 0.0, w[key])
    if d1_end:
        # two D=1 lanes, b 12 ps behind a plus the code offset (mismatch); a's q0 rises 2 ps before the window's end,
        # so b's partner of it rises after the run's end and is not in the data
        p.instances = p.instances + [("a1", 1, "a"), ("b1", 1, "b")]
        p.pairs = [("a2", "b2"), ("a4", "b4"), ("a1", "b1")]
        for tag in ("a1", "b1"):
            for k in range(8):
                start = end - 7.0 - 12 * T + k * T / 8 + (2 * T / 256 + 12.0 if tag == "b1" else 0.0)
                w["v(%s_q%d)" % (tag, k)] = np.where(t >= start - 1, square(t, T, start), 0.0)
    if o_from is not None or second:
        for tag, D, _ in p.instances:
            for k in range(8):
                start = rel - 3.0 - 4 * T + k * T / 8 + (2 * T / 256 if tag.startswith("b") else 0.0)
                v = square(t, T, start)
                if o_from:
                    v = np.where(t >= start + math.ceil((rel + o_from * T - start) / T) * T - 1, v, 0.0)
                w["v(%s_o%d)" % (tag, k)] = v
    if second:
        for tag, D, _ in p.instances:
            if D == second[1]:
                for k in range(8):
                    name = "v(%s_%s%d)" % (tag, second[0], k)
                    w[name] = fakesim.second_edge(t, w[name], rel, (D if second[0] == "q" else 1) * T, second[2])
    p.result = (t, w)
    got = check.analyse_reset(p, 1.0, A, None)
    return got[0] + got[2]


class Reset(unittest.TestCase):
    def test_a_good_start(self):
        self.assertEqual(reset_case(), [])

    def test_a_swap_is_caught(self):
        self.assertTrue(any("from its place" in x for x in reset_case(swap=True)))

    def test_an_early_edge_is_caught(self):
        self.assertTrue(reset_case(early=True))

    def test_a_lane_clock_that_rises_in_reset_is_caught_though_it_is_low_at_the_release(self):
        pulse = lambda tag, k, t, v, rel, E: np.where((t > rel - 900) & (t < rel - 600), 1.0, v) if (tag, k) == ("a2", 4) else v
        got = reset_case(edit=pulse)
        self.assertEqual(got, ["release 0 (a2, D=2): a lane clock rose while reset was held"])
        early = lambda tag, k, t, v, rel, E: np.where((t > 700) & (t < 1000), 1.0, v)      # within 2 periods of the assertion
        self.assertEqual(reset_case(edit=early), [])

    def test_a_q0_that_never_rises_is_caught(self):
        for tag in ("a2", "b4"):
            with self.subTest(lane=tag):
                got = reset_case(edit=lambda t_, k, t, v, rel, E: v * 0.0 if (t_, k) == (tag, 0) else v)
                self.assertIn("release 0 (%s, D=%s): q0 never rose after the release" % (tag, tag[1]), got)

    def test_a_lane_clock_that_rises_before_q0_is_caught_though_every_edge_is_in_its_place(self):
        # q5 of both lanes at D=4 with one edge more, a lane period before its first: 1.5 periods ahead of q0, in place
        P = 4 * 800.0
        more = lambda tag, k, t, v, rel, E: np.maximum(v, np.where(t >= E - P + 5 * P / 8 - 1, square(t, P, E + 5 * P / 8), 0.0)
                                                       ) if tag == "a4" and k == 5 else v
        got = [x for x in reset_case(edit=more) if "lane b4 has" not in x and "partner" not in x]
        self.assertEqual(got, ["release 0 (a4, D=4): q5 rose before q0"])

    def test_an_edge_missing_or_extra_in_every_instance_is_caught_on_each_output(self):
        # GF4R5: the places are taken modulo the period, the stops at the window's two ends, and 4b compares two lanes, so
        # until then an edge that every output missed was seen by nothing
        self.assertEqual(reset_case(d1_lead=True, o_from=0), [])
        for D in (1, 2, 4):
            for kind in ("o", "q"):
                for what in ("missing", "extra"):
                    with self.subTest(kind=kind, D=D, what=what):
                        got = reset_case(d1_lead=True, o_from=0, second=(kind, D, what))
                        P = 800.0 * (D if kind == "q" else 1)
                        want = 2 * P if what == "missing" else 0.7 * P
                        for lane in ("a", "b"):
                            for k in range(8):
                                mine = [x for x in got if x.startswith("release 0 (%s%d, D=%d): %s%d: " % (lane, D, D, kind, k))]
                                apart = [float(m.group(1)) for m in [re.search(r"rising edges ([0-9.]+) ps apart", x) for x in mine] if m]
                                # q_k's third edge at D=4 falls past the window's end for k above 2: it has stopped
                                gone = what == "missing" and P == 3200.0 and k > 2 and any("it stopped" in x for x in mine)
                                self.assertTrue(gone or any(abs(x - want) < 2.0 for x in apart), (k, got))
                        self.assertEqual([x for x in got if "D=%d)" % D not in x], [])

    def test_a_distance_on_both_sides_of_the_tolerance(self):
        # an edge moved makes two distances wrong; 0.02 T is 16 ps
        tol = A["gate_choices"]["interval_tolerance_share"] * 800.0
        self.assertEqual(tol, 16.0)
        for tag in ("a2", "b4"):
            for ps in (tol - 2, -(tol - 2)):
                with self.subTest(lane=tag, ps=ps):
                    self.assertEqual(reset_case(moved=(tag, ps, "mid")), [])
            for ps in (tol + 2, -(tol + 2)):
                with self.subTest(lane=tag, ps=ps):
                    got = reset_case(moved=(tag, ps, "mid"))
                    self.assertTrue(got and all("(%s, D=%s): q" % (tag, tag[1]) in x and "ps apart at" in x for x in got), got)

    def test_o_runs_on_whatever_rst_is(self):
        # GF4R5, the interface: reset is the lane clocks' alone, and the gate looks at o from the release on. An o that
        # runs through reset passes. One held low and let go at its first rise at or after x periods from the release is
        # judged by its first rising edge after the release: it must come within a period and 0.02 T of the release, and
        # every next a period after the one before. So it fails 4a exactly where it lost a rise that falls more than
        # 0.02 T after the release, and passes otherwise (the second round of mends: these words said that every o held
        # low and let go after the release fails, "however soon after the first period")
        T, tol = 800.0, A["gate_choices"]["interval_tolerance_share"] * 800.0
        rel = 3.25 * T + 0.3 * T
        self.assertEqual(reset_case(d1_lead=True, o_from=0), [])
        for x in (0.01, 0.05, 0.3, 0.7, 1.004, 1.005, 1.02, 1.2, 2.7):
            with self.subTest(let_go_after=x):
                got = reset_case(d1_lead=True, o_from=x)
                late = set()
                for lane in ("a", "b"):
                    for k in range(8):
                        start = rel - 3.0 - 4 * T + k * T / 8 + (2 * T / 256 if lane == "b" else 0.0)
                        go = start + math.ceil((rel + x * T - start) / T) * T       # where reset_case lets it go
                        first = go + 5.0                                            # square rises 5 ps on
                        if first - rel > T + tol:
                            late.add((lane, k))
                for D in (1, 2, 4):
                    for lane in ("a", "b"):
                        for k in range(8):
                            said = [y for y in got if y.startswith("release 0 (%s%d, D=%d): o%d: " % (lane, D, D, k))]
                            if (lane, k) in late:
                                self.assertEqual(len(said), 1, (lane, D, k, got))
                                self.assertIn(": its first rising edge comes", said[0])
                            else:
                                self.assertEqual(said, [], (lane, D, k))
                self.assertEqual(len(got), 3 * len(late))
                if x <= 0.05:
                    self.assertEqual(got, [])
                if x == 1.004:
                    # GF4R5's third round: let go after a period, lane b's o0 still passes, its own rise 8.25 ps after
                    # a period from the release (within 0.02 T); every other o fails
                    self.assertEqual(sorted(late), sorted(set((lane, k) for lane in "ab" for k in range(8)) - {("b", 0)}))
                    self.assertEqual(len(got), 45)
                if x >= 1.005:
                    self.assertEqual(len(got), 48)

    def test_a_lane_a_period_late_is_caught(self):
        self.assertTrue(any("lane b" in x for x in reset_case(late_b=True)))

    def test_two_d1_lanes_whose_last_partner_falls_after_the_run_pass(self):
        self.assertEqual(reset_case(d1_end=True), [])

    def test_two_d1_lanes_apart_by_less_than_the_tolerance_at_the_release_pass(self):
        self.assertEqual(reset_case(d1_lead=True), [])

    def test_a_clock_high_in_reset_is_caught(self):
        self.assertTrue(any("not all low" in x for x in reset_case(high_in_reset=True)))

    def test_the_latency_on_both_sides_of_its_line(self):
        line = A["gate_choices"]["reset_latency_periods_max"]
        self.assertEqual(reset_case(latency=line - 0.1), [])
        got = reset_case(latency=line + 0.1)
        self.assertTrue(any("q0 first rose %.1f" % (line + 0.1) in x for x in got), got)

    def test_lane_a_late_is_caught_as_lane_b_is(self):
        got = reset_case(late_a=True)
        self.assertTrue(any("lane a2" in x or "lane b2" in x for x in got), got)

    def test_one_edge_off_by_more_than_the_tolerance_on_either_lane_is_caught_anywhere_in_the_window(self):
        # the tolerance is a quarter of a spacing: 50 ps at D=2, 100 at D=4; 80 and 150 ps are between it and a spacing
        tol = A["gate_choices"]["lanes_tolerance_share_of_spacing"]
        for tag, ps in (("a2", 80.0), ("b2", 80.0), ("b2", -80.0), ("a4", 150.0), ("b4", 150.0)):
            for where in ("last", "mid"):
                with self.subTest(lane=tag, ps=ps, where=where):
                    got = reset_case(moved=(tag, ps, where))
                    self.assertTrue(any("no partner in lane" in x for x in got), got)
        self.assertLess(80.0, 0.5 * 1600 / 8)
        self.assertGreater(80.0, tol * 1600 / 8)

    def test_one_edge_off_by_less_than_the_tolerance_is_no_fault_between_the_lanes(self):
        # (it is one of 4a's since GF4R5: the distances on its two sides are not a period)
        for tag, ps in (("b2", 40.0), ("a2", -40.0), ("b4", 90.0)):
            with self.subTest(lane=tag, ps=ps):
                got = reset_case(moved=(tag, ps, "mid"))
                self.assertEqual([x for x in got if "ps apart at" not in x], [])
                self.assertTrue(got)

    def test_a_doubled_edge_nearer_than_the_tolerance_is_caught_by_the_count(self):
        got = reset_case(notch=("b2", 2))
        self.assertTrue(any("lane b2 has" in x and "rising q2" in x for x in got), got)

    def test_an_output_with_no_reset_state_that_stops_after_the_release_is_caught_by_name(self):
        # GF4R3, WF4b's S5: in the lanes run every o, and q at D=1, go on from the release to the window's end
        T = 800.0
        rel = 3.25 * T + 0.3 * T
        self.assertEqual(reset_case(d1_lead=True, stop_d1=("a1", "o", 3, 1e12)), [])     # written, not stopped
        for tag, kind, k in (("a1", "o", 3), ("b1", "o", 0), ("a1", "q", 5), ("b1", "q", 7)):
            with self.subTest(lane=tag, kind=kind, k=k):
                got = reset_case(d1_lead=True, stop_d1=(tag, kind, k, rel + 6.5 * T))
                self.assertTrue(any("(%s, D=1): %s%d: it stopped" % (tag, kind, k) in x for x in got), got)

    def test_lane_clocks_at_d1_may_be_held_low_in_reset_and_start_as_the_divided_ones_do(self):
        # GF4R5: the interface says that in reset every q is low
        for periods in (0.0, 1.5, 2.7, 2.9):
            with self.subTest(q0_starts_within=periods + 1):
                self.assertEqual(reset_case(d1_lead=True, hold_d1=(periods, {})), [])

    def test_lane_clocks_at_d1_that_start_late_are_caught(self):
        got = reset_case(d1_lead=True, hold_d1=(4.2, {}))                       # past the latency allowed (4)
        self.assertTrue(any("(a1, D=1): q0: its first rising edge" in x for x in got), got)
        # GF4R5: q0's first rise a tenth of a period on each side of the four periods allowed
        self.assertEqual(reset_case(d1_lead=True, d1_phase=0.9 * 800.0, hold_d1=(3.5, {})), [])
        got = reset_case(d1_lead=True, d1_phase=0.1 * 800.0, hold_d1=(3.5, {}))
        self.assertTrue(any("(a1, D=1): q0: its first rising edge comes %.1f ps" % (4.1 * 800.0 + 2.0) in x for x in got), got)
        for k in (3, 7):
            with self.subTest(two_periods_after_the_others=k):
                got = reset_case(d1_lead=True, hold_d1=(1.5, {k: 2}))
                self.assertTrue(any("(a1, D=1): q%d: its first rising edge" % k in x for x in got), got)

    def test_a_lane_clock_that_stops_is_caught_by_name(self):
        T = 800.0
        rel = 3.25 * T + 0.3 * T
        for tag, k in (("a2", 5), ("b4", 0), ("a4", 7)):
            with self.subTest(lane=tag, q=k):
                got = reset_case(stop_q=(tag, k, rel + 7.5 * T))
                self.assertTrue(any("%s, D=%s): q%d: it stopped" % (tag, tag[1], k) in x for x in got), got)


class LaneWindow(unittest.TestCase):
    """3a at D=2 and 4 is taken in the last whole lane period before the run's end (check.lane_window; WF4-1)."""

    def test_the_window_is_the_last_whole_lane_period(self):
        class P:
            releases = [100.0]
            run_periods = 12
            T = 800.0
        end = 100.0 + 11 * 800.0                      # a period short of the run's end, so the last edges are in
        for D in (1, 2, 4):
            with self.subTest(D=D):
                w0, w1 = check.lane_window(P, D)
                self.assertEqual(w1, end)
                self.assertEqual(w1 - w0, D * 800.0)    # one whole lane period, not more, not an earlier one
                self.assertGreater(w0, 100.0)            # after the release


class SpacingEdges(unittest.TestCase):
    """spacing_errors' rule: for each output, of all its edges the one nearest its place k P/8 after output 0's
    first edge; pp of those errors (GF4R2: WF4-2)."""

    def test_the_edge_nearest_its_place_is_taken_not_the_first(self):
        P = 800.0
        rises = [np.array([100.0 + k * P / 8 + n * P for n in range(3)]) for k in range(8)]
        rises[3] = np.array([100.0 + 3 * P / 8 + 7.0, 100.0 + 3 * P / 8 + P, 100.0 + 3 * P / 8 + 2 * P])
        pp, e = check.spacing_errors(rises, P)
        self.assertAlmostEqual(pp, 0.0, places=9)               # the in-place edges of output 3 are taken
        rises[3] = rises[3] + 7.0                                # every edge 7 ps late (the first 14 ps)
        pp, _ = check.spacing_errors(rises, P)
        self.assertAlmostEqual(pp, 7.0, places=9)

    def test_an_output_with_no_edge_gives_none(self):
        P = 800.0
        rises = [np.array([100.0 + k * P / 8]) for k in range(8)]
        rises[6] = np.array([])
        self.assertIsNone(check.spacing_errors(rises, P))


class Spread(unittest.TestCase):
    """3b's rule (judge_spread): every instance within the line, and mean + k sd (ddof 1) within it (WF4-16)."""

    def test_three_sigma_at_the_two_and_six_instances_the_gate_takes(self):
        self.assertAlmostEqual(check.three_sigma([1.0, 3.0], 3.0), 2.0 + 3.0 * 2 ** 0.5, places=9)
        x = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
        self.assertAlmostEqual(check.three_sigma(x, 3.0), 3.5 + 3.0 * float(np.std(x, ddof=1)), places=9)
        self.assertAlmostEqual(check.three_sigma([1.0, 2.0, 3.0], 3.0), 5.0, places=9)

    def test_both_sides_of_the_line(self):
        line = 4.0
        ok, stat, over = check.judge_spread([2.0, 2.0 + 2.0 / (3 * 2 ** 0.5)], line, 3.0)   # mean + 3 sd = 4 - 1/3 + ...
        self.assertTrue(stat <= line and ok, stat)
        ok, stat, _ = check.judge_spread([3.0, 3.5], line, 3.0)          # each within, mean + 3 sd 4.31 is not
        self.assertFalse(ok)
        self.assertGreater(stat, line)
        ok, stat, _ = check.judge_spread([3.9, 3.9, 3.9, 3.9, 3.9, 3.9], line, 3.0)
        self.assertTrue(ok)
        ok, stat, _ = check.judge_spread([4.0001] * 6, line, 3.0)
        self.assertFalse(ok)

    def test_each_instance_is_held_to_the_line_alone_wherever_it_stands(self):
        # GF4R3, WF4b's J1: at k = 1 the statistic of [3.0 x 5, 4.5] is 3.61, within 4; the one over fails, first or last
        for i in range(6):
            vals = [3.0] * 6
            vals[i] = 4.5
            with self.subTest(position=i):
                ok, stat, over = check.judge_spread(vals, 4.0, 1.0)
                self.assertLess(stat, 4.0)
                self.assertEqual(over, [4.5])
                self.assertFalse(ok)
            vals[i] = 4.0                                   # at the line itself: within
            with self.subTest(position=i, at_the_line=True):
                self.assertTrue(check.judge_spread(vals, 4.0, 1.0)[0])

    def test_an_instance_over_the_line_fails_even_when_the_statistic_is_within(self):
        # at k = 3 and six instances the statistic is always above the largest (max - mean <= sd 5/sqrt 6); at k = 1,
        # which the gate does not take today, the two rules part
        ok, stat, over = check.judge_spread([1.0, 1.0, 1.0, 1.0, 1.0, 4.5], 4.0, 1.0)
        self.assertLess(stat, 4.0)
        self.assertEqual(over, [4.5])
        self.assertFalse(ok)


class RuntShift(unittest.TestCase):
    """analyse_runt's interval rule: an edge may move by the step's shift (D s T/256 on q, s T/256 on o) plus
    interval_tolerance_share T from its period, and not more (WF4-4)."""

    def case(self, move, kind="o", D=1):
        T = 800.0
        P = (D if kind == "q" else 1) * T
        t = np.arange(0.0, 12 * T, 1.0)
        p = FakePlan()
        p.T = T
        p.segs = [(2, 1.0 * T, 11.0 * T)]
        p.instances = [("d", D, "a")]
        w = {}
        for kk in ("o", "q"):
            PP = (D if kk == "q" else 1) * T
            for k in range(8):
                v = square(t, PP, 50.0 + k * PP / 8)
                if kk == kind and k == 3:
                    n0 = 50.0 + 3 * PP / 8 + (5 // (PP / T)) * PP    # an edge inside the segment
                    v = np.where((t > n0 - PP / 4) & (t < n0 + PP / 2), square(t, PP, 50.0 + 3 * PP / 8 + move), v)
                w["v(d_%s%d)" % (kk, k)] = v
        p.result = (t, w)
        return [x for _, x in check.analyse_runt(p, 1.0, A, None) if "apart" in x]

    def test_both_sides_of_the_allowed_move(self):
        tol = A["gate_choices"]["interval_tolerance_share"] * 800.0
        for kind, D in (("o", 1), ("q", 2), ("q", 4)):
            shift = (D if kind == "q" else 1) * 2 * 800.0 / 256
            with self.subTest(kind=kind, D=D):
                self.assertEqual(self.case(shift + tol - 3.0, kind, D), [])
                self.assertTrue(self.case(shift + tol + 3.0, kind, D))


class Stops(unittest.TestCase):
    """measure.stops: the gaps at the window's two ends held as interval_faults holds the gaps inside (WF4's F1)."""

    def test_each_end_on_both_sides(self):
        r = np.array([100.0 + 800.0 * n for n in range(10)])      # 100 .. 7300
        lim = 800.0 + 3.125 + 16.0
        self.assertEqual(measure.stops(r, 800.0, 3.125, 16.0, 100.0 - lim + 1, 7300.0 + lim + 200.0 - 1), [])
        self.assertTrue(any("it stopped" in x for x in measure.stops(r, 800.0, 3.125, 16.0, 100.0, 7300.0 + lim + 200.0 + 1)))
        self.assertTrue(any("first rising edge" in x for x in measure.stops(r, 800.0, 3.125, 16.0, 100.0 - lim - 1, 7300.0)))

    def test_no_edge_at_all(self):
        self.assertTrue(measure.stops(np.array([]), 800.0, 0.0, 16.0, 0.0, 2000.0))
        self.assertEqual(measure.stops(np.array([]), 800.0, 0.0, 16.0, 0.0, 800.0), [])


class Draw(unittest.TestCase):
    """draw's rule: one code in each of turn_bins bins, anywhere in it; a boundary 0..7 (0 is the wrap, codes 252 to
    4); codes 0..255; places in [0, 1); the same seed, the same draw (WF4-12, WF4-13)."""
    ch = A["gate_choices"]

    def test_bins_places_boundaries_and_codes(self):
        bins = self.ch["turn_bins"]
        width = 256 // bins
        seen_place, seen_b, seen_sb = set(), set(), set()
        codes, rel = set(), []
        for seed in range(1, 401):
            d = check.draw(seed, self.ch)
            self.assertEqual(len(d["samples"]), bins)
            for i, c in enumerate(d["samples"]):
                self.assertTrue(i * width <= c < (i + 1) * width, (seed, i, c))
                seen_place.add(c - i * width)
            seen_b.add(d["walk_boundary"])
            seen_sb.add(d["steps_boundary"])
            codes.update([d["steps_code"], d["lanes_code"]])
            for k in ("steps_release", "steps_strobe", "lanes_release"):
                self.assertTrue(0.0 <= d[k] < 1.0)
                rel.append(d[k])
            self.assertEqual(sorted(d["mismatch_seeds"]), [1, 2, 4])
            self.assertEqual(len(set(d["mismatch_seeds"].values())), 3)       # three different ones (GF4R5)
            self.assertTrue(all(1 <= s < (1 << 30) for s in d["mismatch_seeds"].values()))
        self.assertEqual(seen_place, set(range(width)))          # the upper half of each bin too
        self.assertEqual(seen_b, set(range(8)))                  # 0, the wrap, among them
        self.assertEqual(seen_sb, set(range(8)))
        self.assertTrue(min(codes) == 0 and max(codes) == 255)
        self.assertTrue(min(rel) < 0.05 and max(rel) > 0.95)

    def test_the_same_seed_draws_the_same_and_another_does_not(self):
        self.assertEqual(check.draw(12345, self.ch), check.draw(12345, self.ch))
        self.assertNotEqual(check.draw(12345, self.ch), check.draw(12346, self.ch))

    def test_the_lanes_runs_one_at_each_divider(self):
        # GF4R5: six instances of one divider in each, its own drawn seed, the pairs in it; the reset and codes the same
        d = check.draw(1, self.ch)
        decl = {"update_every_periods": 1, "largest_step_codes": 2, "settle_periods": 1.5, "load_ff": 20.0}
        ps = dict((D, check.lanes_plan(1.25, A, decl, d, D)) for D in (1, 2, 4))
        n, a = self.ch["mismatch_instances_per_divider"], d["lanes_code"]
        for D, p in ps.items():
            with self.subTest(D=D):
                self.assertEqual([x[1] for x in p.instances], [D] * n)
                self.assertEqual([x[2] for x in p.instances], ["a", "b"] * (n // 2))
                self.assertEqual(p.pairs, [(p.instances[i][0], p.instances[i + 1][0]) for i in range(0, n, 2)])
                self.assertTrue(p.mismatch)
                self.assertEqual(p.seed, d["mismatch_seeds"][D])
                self.assertEqual(p.codes, {"a": a, "b": (a + self.ch["lanes_offset_codes"]) % 256})
                self.assertEqual((p.rst, p.releases, p.tstop), (ps[1].rst, ps[1].releases, ps[1].tstop))
        self.assertEqual(len(set(p.name for p in ps.values())), 3)            # each run has a directory of its own

    def test_the_turns_first_code_comes_when_a_q_held_low_in_reset_must_be_running(self):
        # GF4R5: q0 within the latency allowed of the release, the others within the periods allowed of it, before the
        # first code's window opens, whatever settle time is declared (0 is the earliest)
        for K in (1, 8):
            for settle in (0, 0.5, 1.5, 4):
                with self.subTest(K=K, settle=settle):
                    decl = {"update_every_periods": K, "largest_step_codes": 2, "settle_periods": settle, "load_ff": 20.0}
                    p = check.turn_plan(1.25, A, decl, check.draw(1, self.ch))
                    self.assertEqual([x for _, x in p.rst], [1, 0])
                    running = p.rst[1][0] / p.T + self.ch["reset_latency_periods_max"] + self.ch["reset_all_up_by_lane_periods"]
                    self.assertGreaterEqual(p.ups[0][0] / p.T + settle, running)

    def test_two_edges_fall_in_the_window_of_three_codes_at_least_for_every_output(self):
        # GF4R5: 1b compares nothing at a code with one edge between the settle time and the next strobe, and fails an output
        # compared at no code; an honest output (one edge a period, moved T/256 a code) has two edges there at three of the
        # drawn codes at least, whatever it declares and wherever its edges lie
        for K, settle in ((1, 0), (1, 0.5), (1, 1.5), (1, 1.6), (1, 4), (8, 1.5)):
            decl = {"update_every_periods": K, "largest_step_codes": 2, "settle_periods": settle, "load_ff": 20.0}
            for seed in range(1, 41):
                p = check.turn_plan(1.25, A, decl, check.draw(seed, self.ch))
                T, n = p.T, p.walk_from
                ends = [x for x, _ in p.ups[1:n + 1]]
                least = min(sum(1 for (tn, c), te in zip(p.ups[:n], ends)
                                if (place * T + c * T / 256.0 - tn - settle * T) % T + T < te - tn - settle * T)
                            for place in [i / 16.0 for i in range(16)])
                if least < 3:
                    self.fail("K=%d, settle %g, seed %d: an output with two edges at %d codes" % (K, settle, seed, least))

    def test_a_deck_can_be_built_for_every_declaration_at_its_ends(self):
        # GF4R5: an honest cell declares any of 1..8 periods, 1..32 codes, 0..4 periods; no error may come of it
        cards = deck.accept_netlist(netlist(), "ihp-sg13g2")[0]
        deck.configure(self.ch)
        for K in (1, 2, 8):
            for step in (1, 2, 32):
                for settle in (0, 1.5, 4):
                    decl = {"update_every_periods": K, "largest_step_codes": step, "settle_periods": settle, "load_ff": 20.0}
                    for seed in (1, 2, 3):
                        d = check.draw(seed, self.ch)
                        with self.subTest(K=K, step=step, settle=settle, seed=seed):
                            try:
                                for p in ([check.turn_plan(1.25, A, decl, d), check.steps_plan(1.25, A, decl, d)]
                                          + [check.lanes_plan(1.25, A, decl, d, D) for D in (1, 2, 4)]):
                                    self.assertIn(".tran", check.deck_body(p, cards, decl, A, TARGETS))
                            except ValueError as exc:
                                self.fail("no deck: %s" % exc)

    def test_the_walk_at_boundary_0_wraps(self):
        d = dict(check.draw(1, self.ch), walk_boundary=0)
        decl = {"update_every_periods": 1, "largest_step_codes": 2, "settle_periods": 1.5, "load_ff": 20.0}
        p = check.turn_plan(1.25, A, decl, d)
        half = self.ch["walk_half_codes"]
        self.assertEqual(p.codes[-(2 * half + 1):], [(256 - half + i) % 256 for i in range(2 * half + 1)])


if __name__ == "__main__":
    unittest.main()
