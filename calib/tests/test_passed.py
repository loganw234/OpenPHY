"""Tests of calib/passed.json against the flow's own offers (what the gate found is the gate's to hold)."""
import io
import json
import os
import shutil
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CALIB = os.path.dirname(HERE)
sys.path.insert(0, CALIB)
import flow  # noqa: E402

RESULTS = ("passed", "passed, coupling unchecked")


class Passed(unittest.TestCase):
    def setUp(self):
        with io.open(os.path.join(CALIB, "passed.json"), encoding="utf-8") as f:
            self.data = json.load(f)

    def test_shape(self):
        self.assertEqual(sorted(self.data), ["results"])
        for r in self.data["results"]:
            self.assertEqual(sorted(r), ["evidence", "extractor", "kit", "result", "version"])
            self.assertTrue(all(isinstance(v, str) and v.strip() for v in r.values()), r)

    def test_records(self):
        got = [(r["extractor"], r["kit"], r["result"]) for r in self.data["results"]]
        self.assertEqual(got, [("magic", "ihp-sg13g2", "passed"), ("magic", "sky130A", "passed, coupling unchecked")])
        for r in self.data["results"]:
            self.assertIn((r["extractor"], r["kit"]), flow.OFFERED)
            self.assertIn(r["result"], RESULTS)

    @unittest.skipUnless(os.environ.get("PDK_ROOT") and shutil.which("magic"), "needs the tool image")
    def test_version_is_the_flows(self):
        for r in self.data["results"]:
            self.assertEqual(r["version"], flow.magic_version())


if __name__ == "__main__":
    unittest.main()
