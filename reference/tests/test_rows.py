"""A row's words changed in a copy of the rows, as a row's writer might change them: the netlist follows, for the row and
for the rows that lean on it, and every other member stays as it was; or the words are of no form the generator knows,
and the member is refused by name."""
import io
import os
import unittest

from common import DEVICES, MEMBERS, MODELS, RESISTORS, ROOT, SUPPLY_V, Checks, Netlist, ask, changed, member, notes, number, open_kit, put, reference
from reference import generator, kitbook

M, C, F = "made", "conditions_words", "figure_words"


def texts(rows=None):
    got = ask(MEMBERS, rows=rows)["members"]
    return {m: (sorted(got[m]["typical"]["corner"].items()), got[m]["typical"].get("netlist") or sorted(got[m]["typical"]["netlists"].items()))
            for m in MEMBERS}


W, L, VGS, VDS, VBS, T = 2, 3, 4, 5, 6, 7          # places in an entry of DEVICES
# (row, field, its words, the words put in their place, {member that must follow: {place: value}})
DEVICE_CASES = [
    ("sky-k-idn", M, "W 7 um", "W 3.5 um", {"sky-k-idn": {W: 3.5}}),
    ("sky-k-idp", M, "L 0.15 um", "L 0.6 um", {"sky-k-idp": {L: 0.6}}),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate and drain at 1.2 V", {"sky-k-idn": {VGS: 1.2, VDS: 1.2}}),
    ("sky-k-idn", C, "27 C", "85 C", {"sky-k-idn": {T: 85}, "sky-k-idp": {T: 85}}),
    ("sky-k-idp", C, "gate and drain 1.8 V below", "gate and drain 1.5 V below", {"sky-k-idp": {VGS: -1.5, VDS: -1.5}}),
    ("sky-s-idn", M, "W 1.68 um and L 0.15 um", "W 5 um and L 2 um", {"sky-s-idn": {W: 5, L: 2}}),
    ("sky-s-idp", F, "gate and drain 1.8 V below", "gate and drain 1.4 V below", {"sky-s-idp": {VGS: -1.4, VDS: -1.4}}),
    ("gf-k-idn", C, "drain and gate at 3.3 V", "drain and gate at 2.5 V",
     {"gf-k-idn": {VGS: 2.5, VDS: 2.5}, "gf-k-idp": {VGS: -2.5, VDS: -2.5}}),
    ("gf-s-idn", C, "Vdd taken as 3.3 V", "Vdd taken as 3 V", {"gf-s-idn": {VGS: 3, VDS: 3}, "gf-s-idp": {VGS: -3, VDS: -3}}),
    ("gf-s-idn", C, "the body at 0 V", "the body at -0.5 V", {"gf-s-idn": {VBS: -0.5}, "gf-s-idp": {VBS: 0.5}}),
    ("sg-k-idn", M, "W 10 um and L 0.13 um", "W 5 um and L 0.26 um", {"sg-k-idn": {W: 5, L: 0.26}, "sg-k-vtn": {W: 5, L: 0.26}}),
    ("sg-k-idp", M, "W 10 um", "W 8 um", {"sg-k-idp": {W: 8}, "sg-k-vtp": {W: 8}}),
    ("sg-k-vtn", C, "drain at 0.05 V", "drain at 0.1 V", {"sg-k-vtn": {VDS: 0.1}, "sg-k-vtp": {VDS: -0.1}}),
    ("sg-s-idn", F, "gate and drain at 1.2 V", "gate and drain at 0.9 V", {"sg-s-idn": {VGS: 0.9, VDS: 0.9}}),
    ("sg-s-idn", F, "3.946 mA with the drain at 0.6 V", "3.946 mA with the drain at 0.7 V", {}),      # a further figure
    # the gate on its own, and a body or a drain above or below the source
    ("sg-s-idn", F, "gate and drain at 1.2 V", "the gate at 0.9 V, the drain at 1.2 V", {"sg-s-idn": {VGS: 0.9}}),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate at 1.2 V and drain at 1.8 V", {"sky-k-idn": {VGS: 1.2}}),
    # the words of a form in either case, and a full stop after the rows a row leans on
    ("sky-k-idn", C, "gate and drain at 1.8 V", "Gate and Drain at 1.2 V", {"sky-k-idn": {VGS: 1.2, VDS: 1.2}}),
    ("sky-s-idp", C, "as for the n-device", "as for the n-device.", {}),
    ("sg-k-vtn", M, "the n-device of the row above;", "the n-device of the row above.", {}),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate 1.2 V and drain 1.8 V above the source", {"sky-k-idn": {VGS: 1.2}}),
    ("sky-k-idn", C, "source and body at 0 V", "source at 0 V, body at -0.4 V", {"sky-k-idn": {VBS: -0.4}, "sky-k-idp": {VBS: 0.4}}),
    ("sg-k-idn", C, "body at 0 V", "body 0.3 V below the source", {"sg-k-idn": {VBS: -0.3}, "sg-k-idp": {VBS: 0.3}}),
    ("sky-s-idp", F, "body at the source", "body 0.3 V above the source", {"sky-s-idp": {VBS: 0.3}}),
    # two terminals named with no figure after them: no figure's terminals, and nothing changes
    ("sky-k-idn", C, "27 C", "27 C, the source/drain diffusion as drawn", {}),
    ("sky-k-idn", C, "27 C", "27 C, the drain-source path", {}),
    # a pair joined by "," with no space after it, and a temperature with its unit and other words after it
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate,drain at 0.9 V", {"sky-k-idn": {VGS: 0.9, VDS: 0.9}}),
    ("sky-k-idn", C, "27 C", "at 85 C or more", {"sky-k-idn": {T: 85}, "sky-k-idp": {T: 85}}),
]
# a side of the source in lower case and with a capital: (row, field, its words, the words put in their place, what must
# follow, or a word the refusal must hold)
SIDES = [
    ("sg-k-idn", C, "body at 0 V", "body 0.3 V above the source", {"sg-k-idn": {VBS: 0.3}, "sg-k-idp": {VBS: -0.3}}),
    ("sky-s-idp", F, "body at the source", "body 0.3 V above the source", {"sky-s-idp": {VBS: 0.3}}),
    ("sky-s-idp", F, "gate and drain 1.8 V below the source", "gate 1.8 V above the source and drain 1.8 V below the source",
     "the way that turns the device off"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate 1.2 V above the source and drain at 1.8 V", {"sky-k-idn": {VGS: 1.2}}),
]


class DeviceRows(Checks, unittest.TestCase):
    def test_the_netlist_follows_the_row(self):
        before = texts()
        for name, field, old, new, follow in DEVICE_CASES:
            what = "%s: '%s' made '%s'" % (name, old, new)
            rows = changed(name, field, old, new)
            for m, places in follow.items():
                want = list(DEVICES[m])
                for place, value in places.items():
                    want[place] = value
                at, net = member(m, rows=rows)
                self.held_device(net, want, "%s, %s" % (what, m))
                self.assertEqual(at["temperature_c"], want[T], "%s, %s" % (what, m))
            after = texts(rows)
            self.assertEqual([m for m in MEMBERS if after[m] != before[m]], [m for m in MEMBERS if m in follow], what)

    def test_a_side_in_either_case(self):
        """A side of the source written "Above" is read as "above": a body's voltage, a p-device's gate refused, an
        n-device's gate made."""
        for name, field, old, new, want in SIDES:
            for words in (new, new.replace("above", "Above")):
                rows = changed(name, field, old, words)
                if isinstance(want, str):
                    self.refused([name, want], [name], rows=rows)
                    continue
                for m, places in want.items():
                    got = list(DEVICES[m])
                    for place, value in places.items():
                        got[place] = value
                    self.held_device(member(m, rows=rows)[1], got, "%s: '%s', %s" % (name, words, m))

    def test_every_size_is_read(self):
        """W halved and L made three times as long in each row that gives them, one row at a time."""
        tried = 0
        for name, want in sorted(DEVICES.items()):
            row, = [r for r in reference()["members"] if r["id"] == name]
            if row["made"].startswith("the "):                 # the device of the row above
                continue
            rows = changed(name, M, "W %g um and L %g um" % (want[W], want[L]), "W %g um and L %g um" % (want[W] / 2.0, want[L] * 3))
            self.held_device(member(name, rows=rows)[1], want[:W] + (want[W] / 2.0, want[L] * 3) + want[VGS:], name)
            tried += 1
        self.assertEqual(tried, 12)

    def test_the_kind_follows_the_row(self):
        """The words of the bias change with it: 1.2 V below the source turns an n-device off, and is refused."""
        rows = changed("sg-s-idp", M, "one low-voltage p-device", "one low-voltage n-device")
        self.refused(["sg-s-idp", "below the source"], ["sg-s-idp"], rows=rows)
        want = list(DEVICES["sg-s-idp"])
        want[1], want[VGS], want[VDS] = "nmos", 1.2, 1.2
        rows = changed("sg-s-idp", F, "gate and drain 1.2 V below", "gate and drain 1.2 V above", rows)
        self.held_device(member("sg-s-idp", rows=rows)[1], want, "sg-s-idp as an n-device")

    def test_a_new_row(self):
        rows = put(reference(), "gf-k-idn", "sky-s-idn", "sky-s-long", made="one nfet_01v8, W 3 um and L 1 um; its drain current",
                   conditions_words="25 C assumed", figure_words="55 uA measured with the gate at 0.9 V and the drain at 1.8 V, source and body at 0 V")
        at, net = member("sky-s-long", rows=rows)
        self.held_device(net, ("sky130A", "nmos", 3, 1, 0.9, 1.8, 0), "a new row")
        self.assertEqual(at["temperature_c"], 25.0)

    def test_the_rows_above_are_of_the_same_kit(self):
        """A row of another kit put between a row and the one it leans on changes nothing."""
        for name, between in (("gf-k-idp", "sg-k-idn"), ("sg-k-vtn", "gf-k-idn"), ("sg-k-vtp", "gf-k-idp")):
            self.held_device(member(name, rows=put(reference(), name, between, "between"))[1], DEVICES[name], "%s below a row like %s" % (name, between))

    def test_no_row_above_to_lean_on(self):
        for name, word in (("sky-k-idp", "no n-device row"), ("sg-k-vtn", "no n-device row"), ("sg-k-vtp", "no p-device row")):
            rows = reference()
            rows["members"].sort(key=lambda r: r["id"] != name)
            self.refused([name, word], [name], rows=rows)


class OtherRows(Checks, unittest.TestCase):
    """The resistors, the pairs and the ring."""

    def resistor(self, name, rows):
        (_, _, params), = member(name, rows=rows)[1].devices.values()
        return sorted(number(v) for v in params.values()), list(member(name, rows=rows)[1].amps.values())[0]

    def test_resistor_width(self):
        rows = changed("gf-k-rpoly", C, "5 um wide", "2 um wide", changed("gf-k-rpoly", M, "5 um wide", "2 um wide"))
        got = self.resistor("gf-k-rpoly", rows)[0]
        self.near(got[0], 2e-6, "the width")
        self.near(got[1], 20e-6, "ten squares of it")

    def test_resistor_current(self):
        """gf-k-rpoly's is the one current the set states, so the two rows that state none follow it."""
        rows = changed("gf-k-rpoly", C, "measured at 100 uA", "measured at 40 uA")
        for name in RESISTORS:
            self.near(self.resistor(name, rows)[1], 40e-6, name)

    def test_resistor_least_width(self):
        rows = changed("sg-k-rppd", M, "2 um wide or wider", "20 um wide or wider")
        self.refused(["sg-k-rppd", "10 um", "20 um"], ["sg-k-rppd"], rows=rows)

    def test_pairs(self):
        rows = changed("gf-s-match", M, "W 0.44 um and L 0.28 um", "W 0.88 um and L 0.56 um")
        rows = changed("gf-s-match", C, "with the drain at 0.1 V", "with the gate at 0.9 V and the drain at 0.2 V", rows)
        got = ask(["gf-s-match"], rows=rows)["members"]["gf-s-match"]["typical"]["netlists"]
        for kind, sign in (("nmos", 1), ("pmos", -1)):
            net = Netlist(got[kind])
            for _, nodes, params in net.devices.values():
                self.held_size("gf180mcuD", params, 0.88, 0.56, kind)
                self.near(net.volts[nodes[0]], sign * 0.2, kind)
                self.near(net.volts[nodes[1]], sign * 0.9, kind)

    def test_ring(self):
        base = (13, (4, 3.4), (4, 1.3), 0.45, 1.2)
        for field, old, new, place, value in (
                (M, "a ring of 13 inverting", "a ring of 15 inverting", 0, 15), (M, "a ring of 13 inverting", "a ring of 5 inverting", 0, 5),
                (M, "width 4 x 3.4 um", "width 2 x 5 um", 1, (2, 5)), (M, "an n-device of 4 x 1.3 um", "an n-device of 6 x 0.9 um", 2, (6, 0.9)),
                (M, "at L 0.45 um", "at L 0.9 um", 3, 0.9), (C, "from a 1.2 V regulator", "from a 1 V regulator", 4, 1.0)):
            want = list(base)
            want[place] = value
            at, net = member("sg-s-ring", rows=changed("sg-s-ring", field, old, new))
            self.held_ring(net, *want, what=new)
            self.near(at["supply_v"], want[4], new)

    def test_ring_of_an_even_count(self):
        for stages in (14, 1):                           # and of one stage, which is no ring
            self.refused(["sg-s-ring", "a ring of %d " % stages], ["sg-s-ring"], rows=changed("sg-s-ring", M, "a ring of 13 inverting", "a ring of %d inverting" % stages))

    def test_ring_of_no_fingers(self):
        for old, new in (("width 4 x 3.4 um", "width 0 x 3.4 um"), ("an n-device of 4 x 1.3 um", "an n-device of 0 x 1.3 um")):
            self.refused(["sg-s-ring", "0 fingers"], ["sg-s-ring"], rows=changed("sg-s-ring", M, old, new))

    def test_pairs_and_rings_of_every_kit(self):
        """A new row of pairs and one of a ring on each kit, in the words the README gives for the kit's devices."""
        words = {"sky130A": ("nfet_01v8 devices", "pfet_01v8 devices", "nfet_01v8 and pfet_01v8 devices", 0.3, 1.8),
                 "gf180mcuD": ("3.3 V n-devices", "3.3 V p-devices", "3.3 V devices", 0.56, 3.3),
                 "ihp-sg13g2": ("low-voltage n-devices", "p-devices", "low-voltage devices", 0.26, 1.2)}
        for kit, (n, p, both, l, supply) in sorted(words.items()):
            rows = put(reference(), "gf-s-match", "gf-s-match", "new-pairs", kit=kit, conditions_words="with the gate at 0.9 V and the drain at 0.2 V; 27 C",
                       made="a pair of %s and a pair of %s, each device W 1 um and L %g um; a spread" % (n, p, l), figure_words="about 5 mV for each")
            rows = put(rows, "sg-s-ring", "sg-s-ring", "new-ring", kit=kit, conditions_words="27 C", figure_words="100 MHz",
                       made="a ring of 7 inverting stages of %s at L %g um, each stage a p-device of width 2 x 1.5 um and an n-device of 1 x 1 um; its frequency" % (both, l))
            try:
                got = generator.answer({"members": {"new-pairs": ["typical"], "new-ring": ["typical"]}, "pairs": {"new-pairs": {"copies": 1}}}, rows, open_kit)[0]
            except kitbook.Refused as exc:
                self.fail("%s: refused, and it must be made: %s" % (kit, exc))
            for kind, sign in (("nmos", 1), ("pmos", -1)):
                net = Netlist(got["members"]["new-pairs"]["typical"]["netlists"][kind])
                self.assertEqual(len(net.devices), 2, kit)
                for model, nodes, params in net.devices.values():
                    self.assertEqual(model, MODELS[kit][kind], kit)
                    self.held_size(kit, params, 1, l, "%s %s" % (kit, kind))
                    self.near(net.volts[nodes[0]], sign * 0.2, "%s %s drain" % (kit, kind))
                    self.near(net.volts[nodes[1]], sign * 0.9, "%s %s gate" % (kit, kind))
            self.held_ring(Netlist(got["members"]["new-ring"]["typical"]["netlist"]), 7, (2, 1.5), (1, 1), l, supply, "%s ring" % kit, kit)

    def test_words_in_either_case(self):
        """The words of every form read from `conditions_words` and `figure_words`, in capitals: the row is made, with
        the same notes, or refused, as it is in lower case."""
        for name, field, old, lower, capitals, made in CAPITALS:
            self.assertNotEqual(lower, capitals)
            want = outcome(name, changed(name, field, old, lower))
            self.assertEqual(isinstance(want, tuple), made, "%s: '%s': %s" % (name, lower, want))
            self.assertEqual(outcome(name, changed(name, field, old, capitals)), want, "%s: '%s' is read otherwise than '%s'" % (name, capitals, lower))

    def test_ring_supply_unstated_is_the_kits(self):
        at, net = member("sg-s-ring", rows=changed("sg-s-ring", C, "from a 1.2 V regulator", "from a regulator"))
        self.near(at["supply_v"], SUPPLY_V["ihp-sg13g2"], "the corner's supply")
        self.near(list(net.volts.values())[0], SUPPLY_V["ihp-sg13g2"], "the ring's source")


def outcome(name, rows):
    """What the generator makes of one member at its typical corner, with the notes; or its refusal, in lower case."""
    request = {"members": {name: ["typical"]}, "pairs": {name: {"copies": 2}} if name == "gf-s-match" else {}}
    try:
        return generator.answer(request, rows, open_kit)
    except kitbook.Refused as exc:
        return "refused: %s" % str(exc).lower()


# (row, field, its words, the words in lower case, the same words with capitals, whether the row is made)
CAPITALS = [
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate and drain at 1.2 V", "GATE AND DRAIN AT 1.2 V", True),
    ("sky-k-idn", C, "1.8 V, source and body at 0 V", "1.8 V and source and body at 0 V", "1.8 V AND source and body at 0 V", True),
    ("gf-k-idn", C, "3.3 V in magnitude", "3.3 V in magnitude", "3.3 V IN MAGNITUDE", True),
    ("sky-s-idp", F, "gate and drain 1.8 V below the source", "gate and drain 1.8 V below the source", "gate and drain 1.8 V BELOW THE SOURCE", True),
    ("sky-s-idp", F, "body at the source", "body at the source", "body AT THE SOURCE", True),
    ("gf-s-idn", C, "drain and gate at Vdd,", "drain and gate at Vdd,", "drain and gate at VDD,", True),
    ("gf-s-idn", C, "Vdd taken as 3.3 V", "Vdd taken as 3 V", "VDD TAKEN AS 3 V", True),
    ("gf-k-rpoly", C, "measured at 100 uA", "measured at 40 uA", "MEASURED AT 40 uA", True),
    ("gf-k-rpoly", C, "stated: 5 um wide,", "stated: 5 um wide,", "stated: 5 um WIDE,", True),
    ("sg-s-ring", C, "from a 1.2 V regulator", "from a 1 V regulator", "FROM A 1 V REGULATOR", True),
    ("sky-k-idp", C, "as for the n-device,", "as for the n-device,", "As for the n-device,", True),
    ("sky-k-idp", C, "as for the n-device,", "as for the n-device,", "AS FOR THE N-DEVICE,", True),
    ("gf-s-match", F, "about 25 mV for the n pair", "about 25 mV for the n pair", "About 25 mV FOR the n pair", True),
    ("sg-k-vtp", F, "0.47 V in magnitude", "0.47 V in magnitude", "0.47 V In Magnitude", True),
    ("sky-k-rpoly", C, "the electrical width of poly drawn 0.15 um as 0.094 um", "the electrical width of poly drawn 0.15 um as 0.094 um",
     "THE ELECTRICAL WIDTH OF POLY DRAWN 0.15 um AS 0.094 um", True),
    ("sg-k-rppd", C, "advise 2 um or wider", "advise 2 um or wider", "ADVISE 2 um OR WIDER", True),
    ("sg-s-idn", C, "27 C", "at 85", "AT 85", False),
    ("sg-s-idn", C, "27 C", "at 85 to 90", "AT 85 TO 90", False),
    ("sg-s-idn", C, "27 C", "at 85 or 90", "At 85 Or 90", False),
    ("sg-s-idn", C, "27 C", "at 85 and 90", "AT 85 AND 90", False),
    ("sky-k-rpoly", C, "no width, current or temperature is stated", "a width of 2", "A WIDTH OF 2", False),
    ("sky-k-rpoly", C, "no width, current or temperature is stated", "10 squares", "10 SQUARES", False),
    ("gf-s-match", C, "the threshold is the gate voltage", "the threshold is the gate voltage", "THE THRESHOLD IS THE GATE VOLTAGE", True),
]

# (row, field, its words, the words put in their place, a word the refusal must hold beside the member's name)
BIAS = [
    ("sg-k-idn", C, "body at 0 V", "bulk at -0.3 V", "bulk at"),
    ("sg-k-vtn", C, "drain at 0.05 V", "drain at 50 mV", "50 mV"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate and drain at 1.2 to 1.8 V", "1.2 to 1.8 V"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate and drain at 1.8 V or 1.6 V", "1.8 V or 1.6 V"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate and drain at 1.8 V less 10 percent", "1.8 V"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate at half the supply, drain at 1.8 V", "gate at"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "Vgs = Vds = 1.8 V", "1.8 V"),
    ("sky-s-idn", F, "gate and drain at 1.8 V", "gate and drain at 1.8 V on a card of 3 V", "3 V"),
    ("gf-s-idn", C, "drain and gate at Vdd,", "drain and gate at Vdd/2,", "Vdd/2"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate/drain at 1.8 V", "'gate/drain'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate & drain at 1.8 V", "'gate & drain'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate-drain at 1.8 V", "'gate-drain'"),
    # a terminal joined to those a form takes by other words than "and" or ",", whatever follows them
    ("gf-s-idn", C, "drain and gate at Vdd,", "gate/drain Vdd,", "'gate/drain'"),
    ("gf-s-idn", C, "drain and gate at Vdd,", "gate & drain Vdd,", "'gate & drain'"),
    ("gf-s-idn", C, "drain and gate at Vdd,", "gate/drain VDD,", "'gate/drain'"),
    ("sky-s-idp", F, "body at the source", "drain/body the source", "'drain/body'"),
    ("sky-k-idn", C, "source and body at 0 V", "source/body the source", "'source/body'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate to drain at 1.2 V", "'gate to drain'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate/drain 1.8 V", "'gate/drain'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "GATE/DRAIN AT 1.2 V", "'GATE/DRAIN'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "GATE AT half the supply, drain at 1.8 V", "'GATE AT'"),
    # a mark with no space after it, which ends no clause; a terminal directly after a mark; terminals of a kind
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate;drain at 0.9 V", "'gate;drain'"),
    ("sky-k-idn", C, ": gate and drain at 1.8 V", ",gate/drain at 1.8 V", "'gate/drain'"),
    ("sky-k-idn", C, ": gate and drain at 1.8 V", ";gate to drain at 1.8 V", "'gate to drain'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gates and the drain at 1.8 V", "'gates and the drain'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "GATES AND THE DRAIN AT 1.8 V", "'GATES AND THE DRAIN'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gates at half the supply, drain at 1.8 V", "'gates at'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V, source and body at 0 V", "bodies and the gate at 1.2 V, drain at 1.8 V, source at 0 V",
     "'bodies and the gate'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate drain at 1.8 V", "'gate drain'"),
    # each plural before "at", and before the terminals a form takes
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate and drains at 1.8 V", "'drains at'"),
    ("sky-k-idn", C, "source and body at 0 V", "sources at 0 V, body at 0 V", "'sources at'"),
    ("sky-k-idn", C, "source and body at 0 V", "source and bodies at 0 V", "'bodies at'"),
    ("sg-k-idn", C, "body at 0 V", "bulks at 0 V", "'bulks at'"),
    ("sky-k-idn", C, "source and body at 0 V", "drains and the source and body at 0 V", "'drains and the source'"),
    ("sky-k-idn", C, "source and body at 0 V", "sources and the body at 0 V", "'sources and the body'"),
    ("sky-k-idn", C, "source and body at 0 V", "bulks and the source at 0 V", "'bulks and the source'"),
    # a gate or a body that the words name, where the row states no voltage of it, in either case and plural
    ("sky-k-idn", C, "gate and drain at 1.8 V, source and body at 0 V", "gate; drain at 0.9 V, source and body at 0 V", "its words name the gate ('gate'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V, source and body at 0 V", "gate , drain at 0.9 V, source and body at 0 V", "its words name the gate ('gate'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V, source and body at 0 V", "drain at 1.8 V, gate; source; body at 0 V", "its words name the gate ('gate'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V, source and body at 0 V", "gate and drain at 1.8 V, body; source at 0 V", "its words name the body ('body'"),
    ("sky-k-idn", C, "source and body at 0 V", "source at 0 V, the body tied to the drain", "its words name the body ('body'"),
    ("sky-k-idn", C, "source and body at 0 V", "source at 0 V, the BODIES tied to the drain", "its words name the body ('BODIES'"),
    ("sky-k-idn", C, "source and body at 0 V", "source at 0 V, the bulk tied to the drain", "its words name the body ('bulk'"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "drain at 1.8 V, the Gates tied to it", "its words name the gate ('Gates'"),
    # a unit after a hyphen, and "as for" before other words than "the n-device"
    ("sky-k-idn", C, "27 C", "27 C, for the kit's 1.8-V devices", "'1.8-V'"),
    ("sky-s-idp", C, "as for the n-device", "as for sky-s-idn", "'as for the n-device'"),
    ("gf-s-idn", C, "drain and gate at Vdd,", "drain and gate at 0.9 Vdd,", "0.9 Vdd"),
    ("gf-s-idn", C, "Vdd taken as 3.3 V", "Vdd not stated", "Vdd"),
    ("gf-s-idn", C, "Vdd taken as 3.3 V by the lead, the row not giving its value", "the row not giving its value", "gives Vdd no value"),
    ("gf-s-idn", C, "drain and gate at Vdd,", "drain at 0.1 V,", "no terminal is at Vdd"),
    ("sky-k-idn", C, "source and body at 0 V", "source at 0.2 V", "source"),
    ("sky-k-idn", C, "gate and drain at 1.8 V", "gate at 1.8 V", "no drain voltage"),
    ("gf-k-idn", C, "drain and gate at 3.3 V in magnitude", "gate at 3.3 V in magnitude", "no drain voltage"),
    ("gf-s-match", C, "with the drain at 0.1 V", "with the drain low", "no drain voltage"),
    ("gf-k-idp", C, "as for the n-device, with the signs turned", "as for the p-device below", "as for the n-device"),
    # two values, in one text and in the two
    ("sg-k-vtn", C, "drain at 0.05 V", "drain at 0.05 V, or the drain at 0.1 V", "2 values (0.05; 0.1)"),
    ("sg-s-idn", F, "body at 0 V, which is 442.7 uA/um; 3.946", "body at 0 V, and 3.946", "2 values (0.6; 1.2)"),
    ("sky-s-idn", C, "27 C assumed", "the maker's page has gate and drain at 1.6 V; 27 C assumed", "2 values (1.6; 1.8)"),
]
SIGNS = [
    ("gf-k-idp", C, "as for the n-device, with the signs turned", "stated: drain and gate at -3.3 V; 25 C assumed", "-3.3 V"),
    ("sky-s-idp", F, "gate and drain 1.8 V below the source", "gate and drain at -1.8 V", "-1.8 V"),
    ("sg-k-vtp", C, "as for the n-device, with the signs turned", "stated: drain at -0.05 V; 27 C", "-0.05 V"),
    ("gf-s-match", C, "with the drain at 0.1 V", "with the drain at -0.1 V", "-0.1 V"),
    ("gf-s-match", C, "with the drain at 0.1 V", "with the drain 0.1 V below the source", "below the source"),
    ("gf-s-idp", C, "with the signs turned", "with the signs turned and the body at 0.5 V", "body at 0.5 V"),
    ("sky-s-idp", F, "gate and drain 1.8 V below the source", "gate and drain 1.8 V above the source", "above the source"),
    ("sg-k-idn", C, "body at 0 V", "body -0.3 V below the source", "-0.3 V"),
]
TEMPERATURE = [
    ("sg-s-idn", C, "27 C", "400 K", "400 K"),
    ("sg-s-idn", C, "27 C", "85 degrees C", "85 degrees C"),
    ("sg-s-idn", C, "27 C", "85 degrees", "85 degrees"),
    ("sg-s-idn", C, "27 C", "-40 to 125 C", "-40 to 125 C"),
    ("sg-s-idn", C, "27 C", "27-C", "'27-C'"),
    ("sky-s-idn", C, "27 C assumed", "taken between 25 C and 85 C", "25 C and 85 C"),
    ("sky-k-idn", C, "27 C", "27 C, then 85 C", "temperature: the words give 2 values (27; 85)"),
    ("sky-s-idn", F, "818.07 uA measured", "818.07 uA measured at 85 C", "temperature: the words give 2 values (27; 85)"),
    ("sg-s-ring", C, "room temperature with no number", "300 K", "300 K"),
    # a figure without its unit
    ("sg-s-idn", C, "27 C", "at 85", "'at 85'"),
    ("sg-s-idn", C, "27 C", "85", "'85'"),
    ("sg-k-vtn", C, "27 C", "85", "'85'"),
    ("sg-s-ring", C, "room temperature with no number", "at 25 to 85", "'at 25 to 85'"),
    ("sg-k-rppd", C, "27 C as", "measured at 50, 27 C as", "'at 50'"),
    # the first number after "at" without its unit, whatever stands between and whatever follows; a unit after a space
    # and a hyphen
    ("sg-s-idn", C, "27 C", "at 85 or more", "'at 85'"),
    ("sg-s-idn", C, "27 C", "at 85 and up", "'at 85'"),
    ("sg-s-idn", C, "27 C", "at 85 through 90", "'at 85'"),
    ("sg-s-idn", C, "27 C", "at 85 or so", "'at 85'"),
    ("sg-s-idn", C, "27 C", "at about 85", "'at about 85'"),
    ("sg-s-idn", C, "27 C", "27 -C", "'27 -C'"),
    ("sg-s-idn", C, "27 C", "85 -C", "'85 -C'"),
    # what may stand between "at" and the number: any words and marks, brackets and a full stop among them; "temperature"
    # as "at" is; each of JOIN's words, and three numbers joined; a unit of temperature standing alone; a hyphen with a
    # space after it only
    ("sg-s-idn", C, "27 C", "at ~85", "'at ~85'"),
    ("sg-s-idn", C, "27 C", "at T=85", "'at T=85'"),
    ("sg-s-idn", C, "27 C", "at (about) 85", "'at (about) 85'"),
    ("sg-s-idn", C, "27 C", "at about (85)", "'at about (85'"),
    ("sg-s-idn", C, "27 C", "at about85", "'at about85'"),
    ("sg-s-idn", C, "27 C", "at85", "'at85'"),
    ("sg-s-idn", C, "27 C", "@ 85", "'@ 85'"),
    ("sg-s-idn", C, "27 C", "at approx. 85", "'at approx. 85'"),
    ("sg-s-idn", C, "27 C", "27 C, measured at the probe. 3 runs each", "'at the probe. 3'"),
    ("sg-s-idn", C, "27 C", "a temperature of 85", "'temperature of 85'"),
    ("sg-s-idn", C, "27 C", "at 85 or 90", "'at 85 or 90'"),
    ("sg-s-idn", C, "27 C", "at 25-85", "'at 25-85'"),
    ("sg-s-idn", C, "27 C", "at 85 and 90", "'at 85 and 90'"),
    ("sg-s-idn", C, "27 C", "at 85/90", "'at 85/90'"),
    ("sg-s-idn", C, "27 C", "at 25 to 85 to 125", "'at 25 to 85 to 125'"),
    ("sg-s-idn", C, "27 C", "85 \u2013 C", "'C' in 'stated in the file: 85 \u2013 C'"),
    ("sg-s-idn", C, "27 C", "85 --C", "'C' in 'stated in the file: 85 --C'"),
    ("sg-s-idn", C, "27 C", "85- C", "'85- C'"),
    ("sg-s-idn", C, "27 C", "85 celsius", "'celsius'"),
    ("sg-s-idn", C, "27 C", "85deg", "'deg'"),
]
RESISTOR = [
    ("sg-k-rppd", C, "27 C as", "measured at 1 mA; 27 C as", "1 mA"),
    ("sg-k-rppd", C, "27 C as", "at a current of 50 uA; 27 C as", "50 uA"),
    ("gf-k-rpoly", C, "measured at 100 uA", "measured at 50 to 100 uA", "50 to 100 uA"),
    ("sg-k-rppd", C, "27 C as", "measured at 1 V; 27 C as", "1 V"),
    ("gf-k-rpoly", M, "unsalicided P+ poly, 5 um wide;", "unsalicided P+ poly;", "a width of 5 um, and `made` gives none"),
    ("gf-k-rpoly", M, "5 um wide;", "2 um wide;", "a width of 5 um, and `made` gives 2 um"),
    ("sky-k-rpoly", C, "no width, current or temperature is stated", "2 um wide; no current or temperature is stated", "a width of 2 um, and `made` gives none"),
    ("sg-k-rppd", C, "27 C as", "2 um wide; 27 C as", "a width of 2 um, and `made` gives 2 um or wider"),
    ("sky-k-rpoly", C, "no width, current or temperature is stated", "the bar is 2 um by 20 um", "'2 um'"),
    ("sky-k-rpoly", C, "no width, current or temperature is stated", "W = 2 um", "'2 um'"),
    ("sky-k-rpoly", C, "no width, current or temperature is stated", "a strip 2 um across", "'2 um'"),
    ("gf-k-rpoly", C, "stated: 5 um wide,", "stated: 5 um by 50 um,", "'5 um'"),
    ("sky-k-rpoly", C, "no width, current or temperature is stated", "a 2-um-wide strip", "'2-um'"),
    ("sky-k-rpoly", C, "no width, current or temperature is stated", "a strip drawn at 2 um", "'2 um'"),
    ("gf-k-rpoly", C, "stated: 5 um wide,", "stated: 5-um wide,", "'5-um wide'"),
    ("gf-k-rpoly", C, "5 um wide,", "5 um wide, 200 um long,", "200 um long"),
    ("sky-k-rpoly", M, "generic poly", "high-sheet poly", "high-sheet poly"),
    ("gf-k-rpoly", M, "unsalicided P+ poly", "salicided P+ poly", "'salicided P+ poly'"),
    ("sg-k-rppd", M, "unsalicided p-poly", "unsalicided n-poly", "'unsalicided n-poly'"),
]
RING = [
    ("sg-s-ring", C, "from a 1.2 V regulator on the board", "at 1.5 V", "1.5 V"),
    ("sg-s-ring", C, "from a 1.2 V regulator", "from a 1.2 V or 1.5 V regulator", "1.2 V or 1.5 V"),
    ("sg-s-ring", C, "from a 1.2 V regulator", "from a -1.2 V regulator", "-1.2 V"),
    ("sg-s-ring", M, "a p-device of width 4 x 3.4 um and an n-device of 4 x 1.3 um", "an n-device of width 4 x 1.3 um and a p-device of 4 x 3.4 um", "a ring of 13"),
]
MADE = [
    ("sky-k-idn", M, "one nfet_01v8", "one diode", "diode"),
    ("sky-k-idn", M, "one nfet_01v8", "one nfet_05v0", "nfet_05v0"),
    ("gf-k-idn", M, "one 3.3 V n-device", "one 5 V n-device", "5 V"),
    ("sg-k-idn", M, "one low-voltage n-device", "one high-voltage n-device", "high-voltage"),
    ("sg-k-idn", M, "one low-voltage n-device", "one low-voltage n-device and one low-voltage p-device", "and one low-voltage p-device"),
    ("gf-k-idn", M, "one 3.3 V n-device", "one 3.3 V n-device and one 3.3 V p-device", "and one 3.3 V p-device"),
    ("sky-k-idn", M, "one nfet_01v8", "one nfet_01v8 and one pfet_01v8", "and one pfet_01v8"),
    ("sky-k-idn", M, "one nfet_01v8", "one inverter of a pfet_01v8", "inverter of a pfet_01v8"),
    ("sky-k-idn", M, "W 7 um and L 0.15 um", "W 7 um and L 0.15 um, and a pfet_01v8, W 14 um and L 0.15 um", "14 um"),
    ("sg-k-idn", M, "one low-voltage n-device", "one low-voltage RF n-device", "RF"),
    ("sg-k-idn", M, "one low-voltage n-device", "one two-finger low-voltage n-device", "two-finger"),
    ("sg-k-idn", M, "W 10 um and L 0.13 um", "W 10 um and L 0.13 um in 4 fingers", "4 fingers"),
    ("sg-k-idn", M, "W 10 um", "W 2 x 5 um", "one low-voltage n-device"),
    ("gf-k-idn", M, "one 3.3 V n-device", "one 3.3 V deep-n-well n-device", "deep-n-well"),
    ("sg-k-vtn", M, "the n-device of the row above;", "the n-device of the row above at W 5 um;", "W 5 um"),
    ("sg-s-ring", M, "of low-voltage devices", "of low-voltage and high-voltage devices", "low-voltage and high-voltage"),
    ("gf-s-match", M, "a pair of 3.3 V n-devices", "a pair of 3.3 V RF n-devices", "RF"),
    ("gf-s-match", M, "a pair of p-devices", "a pair of RF p-devices", "'RF p-devices'"),
]


class WordsNotUnderstood(Checks, unittest.TestCase):
    """What the row does not say in a form the generator knows is refused, naming the member once."""

    def held(self, cases):
        for name, field, old, new, word in cases:
            text = self.refused([word], [name], rows=changed(name, field, old, new))
            self.assertTrue(text.startswith(name + ": "), text)
            self.assertEqual(text.count(name + ":"), 1, text)

    def test_bias(self):
        self.held(BIAS)

    def test_signs(self):
        self.held(SIGNS)

    def test_temperature(self):
        self.held(TEMPERATURE)

    def test_a_resistors_words(self):
        self.held(RESISTOR)

    def test_a_rings_words(self):
        self.held(RING)

    def test_what_is_made(self):
        self.held(MADE)

    def test_a_fault_in_the_row_it_leans_on(self):
        """The refusal names the member asked for and the row whose words it is of."""
        rows = changed("sky-k-idn", C, "27 C", "300 K")
        self.refused(["sky-k-idp: sky-k-idn: ", "300 K"], ["sky-k-idp"], rows=rows)
        rows = changed("sky-k-idn", C, "source and body at 0 V", "source at 0 V, the body tied to the drain")
        self.refused(["sky-k-idp: sky-k-idn: ", "its words name the body ('body'"], ["sky-k-idp"], rows=rows)

    def test_temperature_unstated_and_the_others_disagree(self):
        self.refused(["sg-s-ring", "temperature"], ["sg-s-ring"], rows=changed("sg-s-idn", C, "27 C", "35 C"))

    def test_current_unstated_and_none_in_the_set(self):
        self.refused(["sky-k-rpoly", "current"], ["sky-k-rpoly"], rows=changed("gf-k-rpoly", C, "measured at 100 uA", "measured"))


# ---------------------------------------------------------------------------------------------------------------- the notes
GATE, BODY = "the row states no gate voltage: the gate is at the supply", "the row states no body: the body is at the source"
WIDTH = "the row leaves the width to the gate's writer: %s um (reference/choices.json)"
LENGTH = "the row leaves the length to the gate's writer: %s drawn squares (reference/choices.json)"
CURRENT = "the row states no current: %s uA, the one measurement current the set states"
WARMTH = "the row states no temperature: %s C, which the kit's other rows state"
SUPPLY = "the row states no supply: the kit's"
NOTES = {"sky-k-rpoly": [WIDTH % 10, LENGTH % 10, CURRENT % 100], "gf-k-idn": [BODY], "gf-k-idp": [BODY], "gf-k-rpoly": [LENGTH % 10],
         "gf-s-match": [GATE, BODY, WARMTH % 25], "sg-k-vtn": [GATE, BODY], "sg-k-vtp": [GATE, BODY],
         "sg-k-rppd": [WIDTH % 10, LENGTH % 10, CURRENT % 100], "sg-s-ring": [WARMTH % 27]}


class Notes(unittest.TestCase):
    """Each rule for what a row leaves unstated is noted when it is used, with the figure taken, and not otherwise."""

    def test_the_notes_of_every_member(self):
        for m in MEMBERS:
            self.assertEqual(notes(m), NOTES.get(m, []), m)

    def test_a_note_gives_the_figure_taken(self):
        rows = changed("gf-k-rpoly", C, "measured at 100 uA", "measured at 40 uA")
        self.assertEqual(notes("sky-k-rpoly", rows)[2], CURRENT % 40)
        for name in ("gf-k-idn", "gf-k-rpoly", "gf-s-idn"):
            rows = changed(name, C, "25 C", "60 C", rows)
        self.assertEqual(notes("gf-s-match", rows)[2], WARMTH % 60)

    def test_a_ring_with_no_supply_stated(self):
        rows = changed("sg-s-ring", C, "from a 1.2 V regulator", "from a regulator")
        self.assertEqual(notes("sg-s-ring", rows), [SUPPLY, WARMTH % 27])

    def test_what_is_stated_is_not_noted(self):
        rows = changed("sg-k-vtn", C, "drain at 0.05 V", "gate at 1 V, drain at 0.05 V, body at 0 V")
        self.assertEqual(notes("sg-k-vtn", rows), [])


class WritersChoices(unittest.TestCase):
    def test_choices_are_the_gate_readmes(self):
        """The two figures of reference/choices.json against the table of the gate's writer's choices."""
        from reference.rows import choices
        with io.open(os.path.join(ROOT, "reference", "gate", "README.md"), encoding="utf-8") as f:
            table = {(x[1].strip(), x[2].strip()): x[3].strip() for x in (line.split("|") for line in f) if len(x) == 6}
        got = choices()
        width, squares = got["resistor_width_um"], got["resistor_squares"]
        for (name, field), want in {("sky-k-rpoly", "w_um"): width, ("sg-k-rppd", "w_um"): width, ("sky-k-rpoly", "l_um"): width * squares,
                                    ("sg-k-rppd", "l_um"): width * squares, ("gf-k-rpoly", "l_um"): 5 * squares}.items():
            self.assertEqual(float(table[name, field]), want, "%s %s" % (name, field))
