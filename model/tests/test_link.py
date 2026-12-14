"""Parcel M's tests of the link pieces (model/link/). The gate has no line for any of them: these tests are
their only check. Each figure is held against arithmetic done here or against the owning file
(spec/targets.json), but two: the channel's response at half the bit rate (channel.response) and the pad's
time-domain output at 3 GHz, which is held against the pad's own formula (Pad.response). Those two hold only
that the module's time-domain and frequency-domain halves agree with each other."""
import io
import json
import math
import os
import sys
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from model.link import chain, channel, pad, transmitter  # noqa: E402

with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as _f:
    TARGETS = json.load(_f)


class Transmitter(unittest.TestCase):
    def test_deemphasis_and_swing(self):
        bits = np.array([0, 1, 1, 1, 0, 0, 1, 0, 1, 1])
        for de in TARGETS["read"]["deemphasis_db"]["pcie"]["2.5"] + TARGETS["read"]["deemphasis_db"]["pcie"]["5"] + [0.0, 3.0, 4.0, 9.5]:
            lv = transmitter.levels(bits, 1.0, de)
            changed = bits[1:] != bits[:-1]
            full = np.abs(lv[1:][changed])
            kept = np.abs(lv[1:][~changed])
            np.testing.assert_allclose(full, 0.5, rtol=0, atol=1e-12)         # the swing: 1.0 V pp at a transition
            got = 20 * math.log10(full.mean() / kept.mean())
            self.assertAlmostEqual(got, de, places=9)
            np.testing.assert_array_equal(np.sign(lv), 2 * bits - 1)           # every bit keeps its polarity

    def test_waveform_is_held_for_a_bit(self):
        """Each bit's level held for its eight samples, the levels worked out here: 0.8 V pp, 3.5 dB; the first
        bit is taken to repeat the one before it, so it is de-emphasised."""
        w = transmitter.waveform([0, 1, 1], 0.8, 3.5, os=8)
        full = 0.4
        low = full * 10.0 ** (-3.5 / 20.0)
        np.testing.assert_allclose(w, np.repeat([-low, full, low], 8), rtol=0, atol=1e-12)


class Channel(unittest.TestCase):
    def test_loss_at_half_rate_and_none_at_dc(self):
        rate, os = 5e9, 32
        for loss in TARGETS["channel"]["range"] + [3.0]:
            # measured in the time domain, from a sine at half the bit rate after the transient
            n = 64 * os
            t = np.arange(n)
            sine = np.sin(2 * np.pi * 0.5 * t / os)
            out = channel.apply(sine, loss, rate, os)[n // 2:]
            got = -20 * math.log10((out.max() - out.min()) / 2.0)
            # a sampled-and-held sine loses a little in the hold itself: sinc(f / f_sample)
            hold = -20 * math.log10(abs(np.sinc(0.5 / os)))
            self.assertAlmostEqual(got - hold, loss, delta=0.05, msg="loss %g dB" % loss)
            self.assertAlmostEqual(channel.apply(np.ones(4000), loss, rate, os)[-1], 1.0, places=9)
            self.assertAlmostEqual(-20 * math.log10(abs(channel.response(rate / 2, loss, rate))), loss, places=9)


class Pad(unittest.TestCase):
    def test_pole_matches_the_targets_file(self):
        """With the bond wire removed the response is one pole, which spec/targets.json states for 25 ohm."""
        want = TARGETS["pad_model"]["pole_with_25_ohm_ghz"]
        for end, ghz in (("top", min(want)), ("bottom", max(want))):
            p = pad.Pad.from_targets(end, TARGETS)
            p.l = 0.0
            f = ghz * 1e9
            mag = abs(p.response(f)) / abs(p.response(0.0))
            self.assertAlmostEqual(20 * math.log10(mag), -3.0103, delta=0.06, msg=end)

    def test_dc_gain_inductance_and_time_domain(self):
        pm = TARGETS["pad_model"]
        for end, c_pf in (("top", max(pm["total_capacitance_pf"])), ("bottom", min(pm["total_capacitance_pf"]))):
            q = pad.Pad.from_targets(end, TARGETS)
            self.assertAlmostEqual(q.l / (pm["bond_inductance_nh"]["value"] * 1e-9), 1.0, places=12, msg=end)
            self.assertAlmostEqual(q.c / (c_pf * 1e-12), 1.0, places=12, msg=end)
            self.assertEqual((q.rt, q.rs), (pm["termination_ohm"]["value"], pm["termination_ohm"]["value"]))
        p = pad.Pad.from_targets("top", TARGETS)
        self.assertAlmostEqual(abs(p.response(0.0)), 0.5, places=12)
        dt = 1e-12
        step = p.apply(np.concatenate([np.zeros(10), np.ones(4000)]), dt)
        self.assertAlmostEqual(step[-1], 0.5, places=6)
        # the response of the time-domain model at one frequency against the circuit's formula
        f = 3e9
        n = 20000
        t = np.arange(n) * dt
        out = p.apply(np.sin(2 * np.pi * f * t), dt)[n // 2:]
        got = (out.max() - out.min()) / 2.0
        want = abs(p.response(f)) * abs(np.sinc(f * dt))
        self.assertAlmostEqual(got / want, 1.0, delta=0.01)
        # with no inductance the step's 10 to 90 percent time is 2.197 time constants of 25 ohm and C
        p.l = 0.0
        s = p.apply(np.concatenate([np.zeros(10), np.ones(4000)]), 0.05e-12)
        tau = 25.0 * p.c
        t10 = np.argmax(s >= 0.05) * 0.05e-12
        t90 = np.argmax(s >= 0.45) * 0.05e-12
        self.assertAlmostEqual((t90 - t10) / (math.log(9) * tau), 1.0, delta=0.01)


class Chain(unittest.TestCase):
    def test_deemphasis_opens_a_lossy_channel(self):
        """Through 6 dB of loss the edges spread with the data; 3.5 dB of de-emphasis gathers them again, and
        with no loss and no pad there is no spread at all."""
        bits = chain.prbs7(1500)
        p = pad.Pad.from_targets("top", TARGETS)
        isi = {}
        for de, loss, withpad in ((0.0, 0.0, False), (0.0, 6.0, True), (3.5, 6.0, True)):
            e = chain.edges(bits, 5e9, 1.0, de, loss, p if withpad else None)
            isi[(de, loss)] = np.nanmax(e) - np.nanmin(e)
        self.assertLess(isi[(0.0, 0.0)], 1e-3)
        self.assertGreater(isi[(0.0, 6.0)], 0.05)
        self.assertLess(isi[(3.5, 6.0)], 0.5 * isi[(0.0, 6.0)])

    def test_prbs7_period_and_balance(self):
        """Period 127 with 64 ones, and each bit made from the bits 6 and 7 before it (x^7 + x^6 + 1), which
        another polynomial of period 127 does not do."""
        b = chain.prbs7(254)
        np.testing.assert_array_equal(b[:127], b[127:])
        self.assertEqual(int(b[:127].sum()), 64)
        np.testing.assert_array_equal(b[7:], b[1:-6] ^ b[:-7])


if __name__ == "__main__":
    unittest.main()
