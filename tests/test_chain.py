"""Tests of sim/chain.py, gate A's SPICE chain (moved from tools/profile/gate/spicechain.py on 2026-12-10). No simulator
is needed: the deck is read as text, and the arithmetic is run on a stand-in for sim/spice.py.

    python -I -m unittest discover -s tests -t . -p "test_chain.py"
"""
import types
import unittest

from sim import chain, spice


class Deck(unittest.TestCase):
    def test_the_held_chain_is_nine_stages_each_driving_four_loaded_inputs(self):
        for kit in ("ihp-sg13g2", "sky130A", "gf180mcuD"):
            lines = chain.body(kit, 100.0, "twolevel").split("\n")
            cells = [l for l in lines if l.startswith("X")]
            self.assertEqual(len(cells), 9 + 9 * 3 + 9 * 3 * 3, kit)
            self.assertEqual(sum(1 for l in cells if l.startswith("Xd")), 9)
            self.assertEqual(sum(1 for l in cells if l.startswith("Xl")), 27)
            self.assertEqual(sum(1 for l in cells if l.startswith("Xm")), 81)
            self.assertEqual(lines[:3], ["Vdd vdd 0 {vdd}", "Vss vss 0 0", "Vin n0 0 pwl(0 0 400p 0 500p {vdd})"])
            self.assertIn(".tran 2.5p 3100p", lines)
            self.assertEqual(lines[-3:], [".control", "set num_threads=1", ".endc"])
            meas = [l for l in lines if l.startswith(".meas")]
            self.assertEqual(len(meas), 8)
            self.assertEqual(meas[4], ".meas tran t5 trig v(n5) val='vdd/2' fall=1 targ v(n6) val='vdd/2' rise=1")
            self.assertEqual(meas[5], ".meas tran t6 trig v(n6) val='vdd/2' rise=1 targ v(n7) val='vdd/2' fall=1")

    def test_the_stimulus_and_step_follow_the_scale(self):
        lines = chain.body("ihp-sg13g2", 96.682, "twolevel").split("\n")
        self.assertEqual(lines[2], "Vin n0 0 pwl(0 0 386.7p 0 483.4p {vdd})")
        self.assertIn(".tran 2.417p 2997p", lines)

    def test_no_run_in_the_control_block(self):
        self.assertEqual(chain.CONTROL, [".control", "set num_threads=1", ".endc"])


class Arithmetic(unittest.TestCase):
    def test_stages_five_and_six_are_read_and_three_four_seven_give_the_settledness(self):
        seen = {}

        def fake_run(kit, corner, body, name, cells=True, need=()):
            seen.update(kit=kit, name=name, need=list(need), cells=cells)
            ps = {3: 100.0, 4: 200.0, 5: 110.0, 6: 220.0, 7: 121.0}
            return types.SimpleNamespace(measures={"t%d" % k: ps.get(k, 150.0) * 1e-12 for k in range(1, 9)}, workdir="w")
        saved = spice.run
        spice.run = fake_run
        try:
            r = chain.chain_delay("ihp-sg13g2", {"process_section": "tt", "supply_v": 1.2, "temperature_c": 25.0}, 60.0, "n", "twolevel")
        finally:
            spice.run = saved
        self.assertAlmostEqual(r["rise_ps"], 110.0)
        self.assertAlmostEqual(r["fall_ps"], 220.0)
        self.assertAlmostEqual(r["mean_ps"], 165.0)
        self.assertAlmostEqual(r["settled_pct"], 10.0)
        self.assertEqual(seen["need"], ["t%d" % k for k in range(1, 9)])
        self.assertEqual((seen["kit"], seen["name"], seen["cells"]), ("ihp-sg13g2", "n", True))


if __name__ == "__main__":
    unittest.main()
