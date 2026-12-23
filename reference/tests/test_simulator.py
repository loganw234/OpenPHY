"""The simulator's own word for a size: each kit's devices, made by the generator at the sizes of test_sizes, go into one
deck, and the simulator is asked for the width and the length its model was given. This is the one test that does not
rest on this repository's reading of a kit's units. One simulation a kit (sky130A's takes most of a minute).
"""
import unittest

from common import FINGERS, KITS, MODELS, Checks, Netlist, ask, drawn, member, number
from sim import spice
from test_sizes import SIZES

# how the simulator names the model's own device inside the kit's subcircuit, for an instance x
INSIDE = {"sky130A": "m.%s.m{model}", "gf180mcuD": "m.%s.m0", "ihp-sg13g2": "n.%s.n{model}"}


def joined(nets):
    """Many one-device netlists as one circuit: each one's nodes and names made its own."""
    lines = []
    for k, net in enumerate(nets):
        for line in net.lines:
            t = line.split()
            count = 5 if t[0][0] == "X" else 2
            lines.append(" ".join(["%s_%d" % (t[0], k)] + [n if n == "0" else "%s_%d" % (n, k) for n in t[1:count]] + t[count:]))
    return lines


class Simulated(Checks, unittest.TestCase):
    def test_the_size_the_model_was_given(self):
        for kit in KITS:
            cases = [(kind, w, l) for kind in ("nmos", "pmos") for w, l in SIZES[kit]]
            nets = []
            for kind, w, l in cases:
                s = 1 if kind == "nmos" else -1
                nets.append(Netlist(ask(drawn=[drawn(kit, kind, w, l, s * 1.0, s * 0.6)])["drawn"]["mine"]["netlist"]))
            show, need = ["op"], []
            for k, (kind, _, _) in enumerate(cases):
                inside = (INSIDE[kit] % ("x1_%d" % k)).format(model=MODELS[kit][kind])
                for what, vector in (("w", "@%s[w]" % inside), ("l", "@%s[l]" % inside), ("i", "i(vd_%d)" % k)):
                    show += ["let %s%d = %s" % (what, k, vector), "print %s%d" % (what, k)]
                    need.append("%s%d" % (what, k))
            saves = [".save all"] + [".save @%s[%s]" % ((INSIDE[kit] % ("x1_%d" % k)).format(model=MODELS[kit][kind]), q)
                                     for k, (kind, _, _) in enumerate(cases) for q in "wl"]
            corner = ask(drawn=[drawn(kit, "nmos", 1, 1)])["drawn"]["mine"]["corner"]
            got = spice.run(kit, corner, "\n".join(joined(nets) + saves + [".control"] + show + [".endc"]), "reference-sizes-" + kit,
                            cells=False, need=tuple(need)).measures
            for k, (kind, w, l) in enumerate(cases):
                what = "%s %s W %s L %s um in the simulator" % (kit, kind, w, l)
                for name, um in (("w", w), ("l", l)):
                    self.assertTrue(abs(got[name + str(k)] / (um * 1e-6) - 1) < 1e-5, "%s: %s is %r m" % (what, name, got[name + str(k)]))
                # the source i(vd) counts a current into the drain as negative
                self.assertTrue(got["i%d" % k] * (1 if kind == "nmos" else -1) < 0, "%s: the drain current %r has the wrong sign" % (what, got["i%d" % k]))
