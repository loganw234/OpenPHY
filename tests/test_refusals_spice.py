"""Tests that hold the refusals of sim/spice.py that tests/test_sim.py does not hold: the corner that lacks
something, the simulator that did not finish, the simulator that failed (each of the four signs of it), and
the log that has no measurement or two. No simulator and no kit is needed: the one subprocess call, the
two lookups into the kit's files, the simulator found at load and the start-up files read then are replaced by
made-up ones, and the deck goes to a scratch directory.
"""
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

from sim import spice

CORNER = {"process_section": "tt", "supply_v": 1.2, "temperature_c": 27}
GOOD_LOG = b"Doing analysis at TEMP = 27\ntpd                 =  9.668000e-11 targ=  1.2e-09\n"


class Runner(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="openphy-spice-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.init = os.path.join(self.work, "spiceinit")
        with open(self.init, "w") as f:
            f.write("* init\n")

    def run_with(self, out=GOOD_LOG, code=0, raises=None, corner=CORNER, **kw):
        def fake(*a, **k):
            if raises:
                raise raises
            return subprocess.CompletedProcess(a[0], code, stdout=out)
        paths = {"init": self.init, "cells": "cells.spice"}
        # SP1d (WSP1's finding 9): the simulator as sim/spice.py found it at load, and the start-up files it read
        # then, are made up too, so that no test here depends on the PATH or the home of the machine it runs on.
        with mock.patch.object(spice, "simulator", side_effect=lambda environ: ("/made-up/ngspice", dict(environ))), \
                mock.patch.object(spice, "INITS", {self.init: "* init\n"}), \
                mock.patch.object(spice, "ROOT", self.work), \
                mock.patch.object(spice.kits, "model_lines", return_value=[".lib models tt"]), \
                mock.patch.object(spice.kits, "path_of", side_effect=lambda kit, what: paths[what]), \
                mock.patch.object(spice.subprocess, "run", side_effect=fake):
            return spice.run("ihp-sg13g2", corner, "* the body", name="a run", **kw)

    def refused(self, words, **kw):
        with self.assertRaises(spice.SpiceError) as cm:
            self.run_with(**kw)
        self.assertIn(words, str(cm.exception))
        return str(cm.exception)

    def test_a_run_that_is_in_order_returns_its_measurements(self):
        r = self.run_with(need=["tpd"])
        self.assertEqual(r.measures["tpd"], 9.668e-11)

    def test_a_corner_without_each_key_is_refused_by_the_key(self):
        for key in ("process_section", "supply_v", "temperature_c"):
            corner = dict(CORNER)
            del corner[key]
            self.assertEqual(self.refused("the corner has no '%s'" % key, corner=corner), "the corner has no '%s'" % key)

    def test_a_simulator_that_did_not_finish_is_refused_by_name_and_time(self):
        text = self.refused("a run: the simulator did not finish in 7 s (deck in ", raises=subprocess.TimeoutExpired("ngspice", 7), timeout=7)
        self.assertNotIn("failed", text)

    def test_a_simulator_that_exits_non_zero_failed_though_its_log_is_clean(self):
        text = self.refused("a run: the simulator failed (exit 3; deck in ", out=GOOD_LOG, code=3)
        self.assertIn("tpd", text)           # the end of the log is shown

    def test_a_log_with_fatal_in_it_failed_though_the_exit_code_is_zero(self):
        self.refused("the simulator failed (exit 0; deck in ", out=GOOD_LOG + b"Error: FATAL: no model\n")

    def test_a_log_that_says_the_simulation_was_interrupted_failed_though_the_exit_code_is_zero(self):
        self.refused("the simulator failed (exit 0; deck in ", out=GOOD_LOG + b"run: Simulation interrupted\n")

    def test_a_log_that_could_not_find_an_include_failed_though_the_exit_code_is_zero(self):
        self.refused("the simulator failed (exit 0; deck in ", out=GOOD_LOG + b"Could not find include file x.lib\n")

    def test_a_measurement_asked_for_that_the_log_lacks_is_refused_by_name(self):
        text = self.refused("a run: no measurement named t9 in the log (deck in ", need=["tpd", "t9"])
        self.assertNotIn("named tpd", text)

    def test_a_measurement_asked_for_that_the_log_has_twice_is_refused_by_name(self):
        text = self.refused("a run: measured more than once: tpd (deck in ", out=GOOD_LOG + b"tpd = 1.0e-12\n", need=["tpd"])
        self.assertNotIn("no measurement named", text)

    def test_a_measurement_nobody_asked_for_may_be_missing_and_may_repeat(self):
        r = self.run_with(out=GOOD_LOG + b"tpd = 1.0e-12\n", need=[])
        self.assertEqual(r.measures["tpd"], 1.0e-12)

    def test_the_deck_and_the_log_are_left_where_the_error_says(self):
        text = self.refused("the simulator failed", code=1)
        work = text.split("deck in ")[1].split("):")[0]
        self.assertTrue(os.path.isfile(os.path.join(work, "deck.spice")))
        self.assertTrue(os.path.isfile(os.path.join(work, "log.txt")))


if __name__ == "__main__":
    unittest.main()
