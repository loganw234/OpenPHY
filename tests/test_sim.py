"""Tests of sim/spice.py's reading of a simulator's log. No simulator is needed.

    python -I -m unittest discover -s tests -t . -p "test_sim.py"
"""
import unittest

from sim import spice

LOG = ("Doing analysis at TEMP = 125.000000 and TNOM = 27.000000\n"
       "\n"
       "  Measurements for Transient Analysis\n"
       "\n"
       "tpd                 =  9.668000e-11 targ=  1.2e-09 trig=  1.1e-09\n"
       "t2                  =  1.375100e-10\n")


class Measures(unittest.TestCase):
    def test_a_measurement_asked_for_is_read(self):
        m = spice.measures_of(LOG, ["tpd", "T2"], "a run", "build/sim/x")
        self.assertEqual(m["tpd"], 9.668e-11)
        self.assertEqual(m["t2"], 1.3751e-10)

    def test_a_missing_measurement_is_refused_by_name(self):
        with self.assertRaises(spice.SpiceError) as c:
            spice.measures_of(LOG, ["tpd", "t3"], "a run", "build/sim/x")
        self.assertIn("no measurement named t3", str(c.exception))
        self.assertNotIn("tpd,", str(c.exception).splitlines()[0])

    def test_a_measurement_printed_twice_is_refused_by_name_and_the_last_is_not_kept(self):
        """What a `run` inside a .control block does under -b: every .meas line comes twice. The second need not
        equal the first, and until 2026-12-09 it was the one kept."""
        twice = LOG + "tpd                 =  1.000000e-12\n"
        with self.assertRaises(spice.SpiceError) as c:
            spice.measures_of(twice, ["tpd", "t2"], "a run", "build/sim/x")
        first = str(c.exception).splitlines()[0]
        self.assertIn("measured more than once: tpd", first)
        self.assertNotIn("t2", first)

    def test_a_name_nobody_asked_for_may_repeat(self):
        """The log has other lines of this form (the simulator's own); only what the caller needs is held to once."""
        noisy = LOG + "t2                  =  5.0e-10\n"
        self.assertEqual(spice.measures_of(noisy, ["tpd"], "a run", "build/sim/x")["tpd"], 9.668e-11)


if __name__ == "__main__":
    unittest.main()
