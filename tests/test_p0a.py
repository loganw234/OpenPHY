"""The lead's tests of P0a's own files. Each refusal is checked by its name, not only by its failing."""
import copy
import io
import json
import os
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys
sys.path.insert(0, ROOT)
from spec import profile, extractors, budget   # noqa: E402

GOOD = os.path.join(ROOT, "tests", "fixtures", "profile_good.json")


def good():
    with io.open(GOOD, encoding="utf-8") as f:
        return json.load(f)


class ProfileLoader(unittest.TestCase):
    def test_good_profile_loads(self):
        p = profile.load(GOOD)
        self.assertEqual(p.kit, "fixture-kit")
        self.assertAlmostEqual(p.gate_delay_ps("slow").value(), 96.7)
        self.assertEqual(p.corner("slow")["process_section"], "ss")
        self.assertAlmostEqual(p.metal("Metal1")["thickness_um"].value(), 0.42)

    def test_a_range_stays_a_range(self):
        q = profile.load(GOOD).gate_delay_ps("typical")
        self.assertTrue(q.is_range)
        self.assertEqual((q.lo(), q.hi()), (60.0, 62.0))
        with self.assertRaisesRegex(profile.ProfileError, "is a range"):
            q.value()

    def refused(self, change, words):
        data = good()
        change(data)
        with self.assertRaisesRegex(profile.ProfileError, words):
            profile.validate(data, "changed fixture")

    def test_missing_slow_corner_is_refused_by_name(self):
        self.refused(lambda d: d["corners"].pop("slow"), "missing 'slow'")

    def test_value_and_range_together_refused(self):
        self.refused(lambda d: d["gate_delay_ps"]["slow"].update(range=[90, 100]), "exactly one of 'value' and 'range'")

    def test_backward_range_refused(self):
        self.refused(lambda d: d["gate_delay_ps"]["typical"].update(range=[62.0, 60.0]), "high to low")

    def test_quantity_without_standing_refused(self):
        self.refused(lambda d: d["supplies"]["core_v"].pop("standing"), "missing 'standing'")

    def test_unknown_standing_refused(self):
        self.refused(lambda d: d["supplies"]["core_v"].update(standing="probably"), "is not one of")

    def test_unknown_entry_refused(self):
        self.refused(lambda d: d.update(colour="blue"), "'colour' is not an entry the schema knows")

    def test_delay_at_unnamed_corner_refused(self):
        self.refused(lambda d: d["gate_delay_ps"].update(
            hot={"value": 1.0, "unit": "ps", "standing": "assumed", "source": "x"}), "no corner of that name")

    def test_slow_faster_than_typical_refused(self):
        self.refused(lambda d: d["gate_delay_ps"]["slow"].update(value=10.0), "below the typical")

    def test_asking_for_what_is_not_there_is_refused_by_name(self):
        p = profile.load(GOOD)
        with self.assertRaisesRegex(profile.ProfileError, "no corner named 'cold'"):
            p.corner("cold")
        with self.assertRaisesRegex(profile.ProfileError, "no metal named 'Metal9'"):
            p.metal("Metal9")
        with self.assertRaisesRegex(profile.ProfileError, "no profile at"):
            profile.load(os.path.join(ROOT, "tests", "fixtures", "absent.json"))


class Extractors(unittest.TestCase):
    def write(self, records):
        d = tempfile.mkdtemp()
        path = os.path.join(d, "passed.json")
        with io.open(path, "w", encoding="utf-8") as f:
            json.dump({"results": records}, f)
        return path

    REC = {"extractor": "magic", "kit": "ihp-sg13g2", "version": "x", "evidence": "calib/x"}

    def test_no_file_refuses_everything(self):
        with self.assertRaisesRegex(extractors.ExtractorRefused, "does not exist"):
            extractors.require("magic", "ihp-sg13g2", "other", path=os.path.join(tempfile.mkdtemp(), "passed.json"))

    def test_the_real_tree_refuses_until_x_has_written(self):
        if not os.path.isfile(extractors.PASSED):
            with self.assertRaises(extractors.ExtractorRefused):
                extractors.require("magic", "ihp-sg13g2", "ring")

    def test_passed_allows_a_ring(self):
        path = self.write([dict(self.REC, result="passed")])
        self.assertEqual(extractors.require("magic", "ihp-sg13g2", "ring", path=path)["result"], "passed")

    def test_coupling_unchecked_refuses_ring_rotator_and_clock(self):
        path = self.write([dict(self.REC, result="passed, coupling unchecked")])
        for claim in ("ring", "rotator", "clock wiring"):
            with self.assertRaisesRegex(extractors.ExtractorRefused, "coupled-pair check was not done"):
                extractors.require("magic", "ihp-sg13g2", claim, path=path)
        self.assertEqual(extractors.require("magic", "ihp-sg13g2", "other", path=path)["kit"], "ihp-sg13g2")

    def test_another_kit_or_extractor_is_refused(self):
        path = self.write([dict(self.REC, result="passed")])
        with self.assertRaisesRegex(extractors.ExtractorRefused, "no record of it passing"):
            extractors.require("magic", "sky130A", "other", path=path)
        with self.assertRaisesRegex(extractors.ExtractorRefused, "no record of it passing"):
            extractors.require("openrcx", "ihp-sg13g2", "other", path=path)

    def test_an_unknown_result_or_claim_is_refused(self):
        path = self.write([dict(self.REC, result="fine")])
        with self.assertRaisesRegex(extractors.ExtractorRefused, "not a result this file knows"):
            extractors.require("magic", "ihp-sg13g2", "other", path=path)
        with self.assertRaisesRegex(extractors.ExtractorRefused, "not a kind of claim"):
            extractors.require("magic", "ihp-sg13g2", "speed", path=self.write([dict(self.REC, result="passed")]))


class Budget(unittest.TestCase):
    def setUp(self):
        self.t = budget.build()

    def test_q_at_1e12(self):
        self.assertAlmostEqual(budget.q_of(1e-12), 7.034, places=2)

    def test_every_rate_closes_and_adds_up(self):
        for key, e in self.t["rates"].items():
            self.assertGreater(e["left_ui"], 0, key)
            self.assertAlmostEqual(e["used_ui"] + e["left_ui"], 1.0, places=3)
            rx = e["receiver"]
            parts = (rx["rotator_step_ui"] + rx["rotator_nonlinearity_ui_pp"] + rx["phase_spacing_ui_pp"]
                     + rx["tracking_ui_pp"] + rx["loop_dither_ui_pp"] + rx["sampler_window_ui_pp"])
            self.assertAlmostEqual(parts, rx["bounded_total_ui"], places=3)

    def test_rotator_step_is_one_sixty_fourth_at_d1(self):
        self.assertAlmostEqual(self.t["rates"]["5g0"]["receiver"]["rotator_step_ui"], 1 / 64.0, places=4)
        self.assertAlmostEqual(self.t["rates"]["2g5"]["receiver"]["rotator_step_ui"], 1 / 128.0, places=4)
        self.assertAlmostEqual(self.t["rates"]["1g25"]["receiver"]["rotator_step_ui"], 1 / 256.0, places=4)

    def test_margin_lines_are_the_plans(self):
        lines = self.t["margin_d13"]["lines_ghz"]
        self.assertAlmostEqual(lines["1.25"]["extracted"], 1.62, places=2)
        self.assertAlmostEqual(lines["1.25"]["schematic"], 1.92, places=2)
        self.assertAlmostEqual(lines["1.62"]["schematic"], 2.49, places=2)
        self.assertAlmostEqual(lines["0.625"]["schematic"], 0.96, places=2)

    def test_a_budget_that_does_not_close_stops_the_script(self):
        keep = budget.ALLOT["tracking_ui_peak"]
        budget.ALLOT["tracking_ui_peak"] = 0.5
        try:
            with self.assertRaises(SystemExit):
                budget.build()
        finally:
            budget.ALLOT["tracking_ui_peak"] = keep

    def test_every_allotment_and_assumption_says_what_it_is(self):
        self.assertEqual(self.t["allotments"]["standing"], "allotted")
        for key, e in self.t["rates"].items():
            self.assertIn(e["incoming"]["standing"], ("confirmed", "read once", "assumed"), key)
        self.assertEqual(self.t["stand_ins"]["interpolator_load"]["standing"], "assumed")


class Seams(unittest.TestCase):
    """Seam tests that belong to no parcel (PLAN section 6). They wait for the parcels' work."""

    def test_a_profile_written_by_a_loads_and_f1_takes_its_first_step(self):
        path = os.path.join(ROOT, "profiles", "ihp-sg13g2.json")
        if not os.path.isfile(path):
            self.skipTest("parcel A has not written profiles/ihp-sg13g2.json yet")
        p = profile.load(path)
        gen = os.path.join(ROOT, "cells", "ring", "generator.py")
        if not os.path.isfile(gen):
            self.skipTest("parcel F1 has not written cells/ring/generator.py yet")
        from cells.ring import generator
        first = generator.first_step(p, self.targets())
        self.assertGreater(first["stage_delay_ps"], 0)

    def targets(self):
        with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as f:
            return json.load(f)


if __name__ == "__main__":
    unittest.main()
