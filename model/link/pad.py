"""The pad model of spec/targets.json (``pad_model``, PLAN D16), at the receiver's input.

A source of open-circuit voltage ``vs`` behind ``r_source`` (the line, 50 ohm) drives the bond wire's
inductance ``l_bond`` into the pad node, which carries the pad's and the protection's capacitance ``c_total``
and the termination ``r_term`` to ground:

    vs --[r_source]--[l_bond]--+-- v_pad
                               |
                         c_total || r_term
                               |
                              gnd

    H(s) = r_term / (r_source + r_term + s (l_bond + r_source r_term c_total) + s^2 l_bond r_term c_total)

At DC that is r_term / (r_source + r_term), one half with 50 ohm each side. With no inductance it is one
pole at 1 / (2 pi (r_source || r_term) c_total), which is the figure ``pole_with_25_ohm_ghz`` in the targets
file states; the tests hold the module to it.
"""
import io
import json
import math
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class Pad(object):
    def __init__(self, c_total_f, l_bond_h, r_term=50.0, r_source=50.0):
        self.c = float(c_total_f)
        self.l = float(l_bond_h)
        self.rt = float(r_term)
        self.rs = float(r_source)

    @classmethod
    def from_targets(cls, end="top", targets=None):
        """The pad of the targets file at the top or bottom of its capacitance range (F3's lines are worked out
        at each end, by the targets file's pad_model.about)."""
        if targets is None:
            with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as f:
                targets = json.load(f)
        pm = targets["pad_model"]
        lo, hi = pm["total_capacitance_pf"]
        c = hi if end == "top" else lo
        return cls(c * 1e-12, pm["bond_inductance_nh"]["value"] * 1e-9, pm["termination_ohm"]["value"],
                   pm["termination_ohm"]["value"])

    def response(self, f_hz):
        s = 2j * np.pi * np.asarray(f_hz, dtype=np.float64)
        den = self.rs + self.rt + s * (self.l + self.rs * self.rt * self.c) + s * s * self.l * self.rt * self.c
        return self.rt / den

    def apply(self, vs, dt_s):
        """The pad voltage for a source sampled every ``dt_s`` seconds, held between samples, discretised
        exactly (zero-order hold) from the circuit's state equations."""
        vs = np.asarray(vs, dtype=np.float64)
        out = np.empty_like(vs)
        if self.l == 0.0:
            tau = self.c * self.rs * self.rt / (self.rs + self.rt)
            a = math.exp(-dt_s / tau)
            g = self.rt / (self.rs + self.rt)
            v = g * vs[0]
            for i in range(vs.size):
                v = a * v + (1.0 - a) * g * vs[i]
                out[i] = v
            return out
        # states: the inductor's current i and the pad's voltage v
        A = np.array([[-self.rs / self.l, -1.0 / self.l], [1.0 / self.c, -1.0 / (self.rt * self.c)]])
        B = np.array([1.0 / self.l, 0.0])
        big = np.zeros((3, 3))
        big[:2, :2] = A * dt_s
        big[:2, 2] = B * dt_s
        E = _expm(big)
        Ad, Bd = E[:2, :2], E[:2, 2]
        g = self.rt / (self.rs + self.rt)
        st = np.array([vs[0] / (self.rs + self.rt), g * vs[0]])     # at rest at the first sample's level
        for i in range(vs.size):
            st = Ad @ st + Bd * vs[i]
            out[i] = st[1]
        return out


def _expm(m):
    """Matrix exponential by scaling and squaring a Taylor series (small matrices only)."""
    nrm = np.abs(m).sum(axis=1).max()
    k = max(0, int(math.ceil(math.log2(nrm))) + 1) if nrm > 0 else 0
    a = m / (2.0 ** k)
    term = np.eye(m.shape[0])
    total = term.copy()
    for j in range(1, 20):
        term = term @ a / j
        total = total + term
    for _ in range(k):
        total = total @ total
    return total
