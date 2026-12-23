"""Each named member against what was read out of its row by hand, and a member against a drawn device of its figures."""
import unittest

from common import (CORNERS, DEVICES, KITS, MEMBERS, KIT_OF, MODELS, RESISTORS, SECTIONS, SUPPLY_V, Checks, Netlist, ask, drawn, member,
                    number, reference)


class Members(Checks, unittest.TestCase):
    def test_every_member_built_by_r_is_here(self):
        self.assertEqual(sorted(r["id"] for r in reference()["members"] if r["built_by"] == "R"), sorted(MEMBERS))

    def test_devices(self):
        for name, want in DEVICES.items():
            for corner in CORNERS:
                self.held_device(member(name, corner=corner)[1], want, "%s %s" % (name, corner))

    def test_resistors(self):
        names = {"sky130A": ("w", "l"), "gf180mcuD": ("r_width", "r_length"), "ihp-sg13g2": ("w", "l")}
        for name, (kit, w, l, ua, _) in RESISTORS.items():
            net = member(name)[1]
            (model, nodes, params), = net.devices.values()
            self.assertEqual(model, MODELS[kit]["resistor"])
            self.assertEqual(sorted(params), sorted(names[kit]), name)
            self.held_size(kit, params, w, l, name, names[kit])
            self.assertEqual(len(nodes), 2 if kit == "sky130A" else 3, name)
            self.assertEqual(sorted(net.amps), [nodes[0]], name)
            self.near(net.amps[nodes[0]], ua * 1e-6, name + " current")
            self.assertEqual(net.volts, {n: 0.0 for n in nodes[1:]}, name)
            self.assertNotIn(nodes[0], nodes[1:], name)

    def test_pairs(self):
        for copies in (1, 7):
            got = ask({"gf-s-match": ["typical"]}, copies=copies)["members"]["gf-s-match"]["typical"]
            self.assertEqual(sorted(got["netlists"]), ["nmos", "pmos"])
            for kind, sign in (("nmos", 1), ("pmos", -1)):
                net = Netlist(got["netlists"][kind])
                self.assertEqual(len(net.devices), 2 * copies)
                drains = []
                for model, nodes, params in net.devices.values():
                    self.assertEqual(model, MODELS["gf180mcuD"][kind])
                    self.held_size("gf180mcuD", params, 0.44, 0.28, "gf-s-match " + kind)
                    self.near(net.volts[nodes[0]], sign * 0.1, kind + " drain")
                    self.near(net.volts[nodes[1]], sign * 3.3, kind + " gate")
                    self.assertEqual((net.volts[nodes[2]], net.volts[nodes[3]]), (0.0, 0.0))
                    drains.append(nodes[0])
                self.assertEqual(len(set(drains)), 2 * copies, "a drain is shared")
                self.assertEqual(len({n[1] for _, n, _ in net.devices.values()}), 1, "the gate is not shared")

    def test_ring(self):
        self.held_ring(member("sg-s-ring")[1], 13, (4, 3.4), (4, 1.3), 0.45, 1.2)

    def test_corner_of_every_member(self):
        temperature = dict([(m, v[-1]) for m, v in list(DEVICES.items()) + list(RESISTORS.items())] + [("gf-s-match", 25), ("sg-s-ring", 27)])
        got = ask({m: list(CORNERS) for m in MEMBERS})["members"]
        for m in MEMBERS:
            for i, corner in enumerate(CORNERS):
                self.assertEqual(got[m][corner]["corner"], {"process_section": SECTIONS[KIT_OF[m]][i], "supply_v": SUPPLY_V[KIT_OF[m]],
                                                           "temperature_c": temperature[m]}, "%s %s" % (m, corner))

    def test_corner_of_drawn_devices_of_both_kinds(self):
        for kit in KITS:
            for kind in ("nmos", "pmos"):
                for i, corner in enumerate(CORNERS):
                    got = ask(drawn=[drawn(kit, kind, 1, 0.5, temperature=61.5, corner=corner)])["drawn"]["mine"]["corner"]
                    self.assertEqual(got, {"process_section": SECTIONS[kit][i], "supply_v": SUPPLY_V[kit], "temperature_c": 61.5})

    def test_a_member_and_a_drawn_device_of_its_figures_are_made_alike(self):
        for name, (kit, kind, w, l, vgs, vds, vbs, t) in DEVICES.items():
            for corner in CORNERS:
                at, net = member(name, corner=corner)
                got = ask(drawn=[drawn(kit, kind, w, l, vgs, vds, vbs, t, corner)])["drawn"]["mine"]
                self.assertEqual(Netlist(got["netlist"]).lines, net.lines, name)
                self.assertEqual(got["corner"], at, name)

    def test_numbers_are_plain(self):
        got = ask(MEMBERS)["members"]
        for m in MEMBERS:
            for text in [got[m]["typical"].get("netlist")] if m != "gf-s-match" else got[m]["typical"]["netlists"].values():
                for model, nodes, params in Netlist(text).devices.values():
                    for v in params.values():
                        number(v)
