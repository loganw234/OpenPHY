"""Sizes nobody listed: the kit's units, its limits, and the bias of each terminal."""
import re
import unittest

from common import KITS, Checks, Netlist, ask, drawn, number

# W and L in um, by kit: the kit's least and greatest of each with each, and between
SIZES = {
    "sky130A": [(0.42, 0.15), (99.99, 0.15), (0.42, 99.99), (99.99, 99.99), (1, 0.15), (1.68, 0.15), (3, 0.18), (7, 1), (5.37, 0.35), (20, 2),
                (0.74, 8), (50, 20)],
    "gf180mcuD": [(0.22, 0.28), (100, 0.28), (0.22, 50), (100, 50), (0.5, 0.28), (1.2, 0.6), (3.7, 1.5), (10, 0.5), (25, 10), (0.9, 20), (60, 3)],
    "ihp-sg13g2": [(0.15, 0.13), (10, 0.13), (0.15, 10), (10, 10), (0.35, 0.34), (1, 0.5), (2.5, 0.13), (6.33, 0.53), (0.74, 5), (4.2, 2), (8, 0.9)],
}
# by kit: sizes just outside, and the word the refusal must hold
OUTSIDE = {
    "sky130A": [((0.41, 0.15), "W 0.41"), ((0.42, 0.14), "L 0.14"), ((100, 1), "W 100 um"), ((1, 100), "L 100 um"), ((150, 1), "W 150 um")],
    "gf180mcuD": [((0.21, 0.28), "W 0.21"), ((0.22, 0.27), "L 0.27"), ((100.01, 1), "W 100.01"), ((1, 50.01), "L 50.01"), ((1, 80), "L 80 um")],
    "ihp-sg13g2": [((0.14, 0.13), "W 0.14"), ((0.15, 0.12), "L 0.12"), ((10.01, 1), "W 10.01"), ((1, 10.01), "L 10.01"), ((13.6, 0.45), "W 13.6")],
}


class Sizes(Checks, unittest.TestCase):
    def test_ten_sizes_or_more_a_kit(self):
        self.assertEqual([k for k in KITS if len(set(SIZES[k])) < 10], [])

    def test_sizes_and_bias_of_both_kinds(self):
        """The four voltages differ, so that two terminals changed over are seen."""
        for kit in KITS:
            for i, (w, l) in enumerate(SIZES[kit]):
                for kind, sign in (("nmos", 1), ("pmos", -1)):
                    v = (sign * (0.7 + i / 100.0), sign * (1.1 - i / 100.0), -sign * 0.3)
                    got = ask(drawn=[drawn(kit, kind, w, l, *v)])["drawn"]["mine"]
                    self.held_device(Netlist(got["netlist"]), (kit, kind, w, l) + v, "%s %s W %s L %s" % (kit, kind, w, l))

    def test_the_unit_as_it_is_written(self):
        """sky130A's plain micrometres and the others' metres with a scale, in the netlist's own letters."""
        for kit, want in (("sky130A", "w=5.37 l=0.35"), ("gf180mcuD", "w=5.37u l=0.35u"), ("ihp-sg13g2", "w=5.37u l=0.35u")):
            text = ask(drawn=[drawn(kit, "nmos", 5.37, 0.35)])["drawn"]["mine"]["netlist"]
            self.assertIn(want + " ", text + " ")

    def test_outside_the_limits(self):
        for kit in KITS:
            for kind in ("nmos", "pmos"):
                for (w, l), word in OUTSIDE[kit]:
                    self.refused([word, kit, "mine"], drawn=[drawn(kit, kind, w, l)])

    def test_a_width_nobody_would_write(self):
        """A figure with many digits is written to a part in 1e9, and with no exponent."""
        for kit in KITS:
            text = ask(drawn=[drawn(kit, "nmos", 1.23456789012, 1 / 3.0, vds=1e-6)])["drawn"]["mine"]["netlist"]
            (_, nodes, params), = Netlist(text).devices.values()
            self.held_size(kit, params, 1.23456789012, 1 / 3.0, kit)
            self.near(Netlist(text).volts[nodes[0]], 1e-6, kit)
            self.assertIsNone(re.search(r"[0-9]e[-+]?[0-9]", text))
            for v in params.values():
                number(v)
