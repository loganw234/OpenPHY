"""Tests of calib/passed.json against the flow's own offers and calib/README.md's headings (what the gate found is
the gate's to hold). The records' expected values were typed by PX (round 1, commit bac8302) from flow.OFFERED and
the gate's two results (calib/gate/README.md); the evidence test by PX3 (round 3)."""
import io
import json
import os
import re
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

    def test_evidence_names_a_section_there(self):
        # each record's evidence names, in quotes, a section of calib/README.md that stands there as a '## ' heading
        # (PX3, for the lead's L1: round 2 named 'The gate's runs', which no heading is)
        with io.open(os.path.join(CALIB, "README.md"), encoding="utf-8") as f:
            heads = [l[3:].strip() for l in f.read().split("\n") if l.startswith("## ")]
        for r in self.data["results"]:
            m = re.match(r"^calib/README\.md, '([^']+)': ", r["evidence"])
            self.assertIsNotNone(m, r["evidence"])
            self.assertIn(m.group(1), heads, r["evidence"])

    @unittest.skipUnless(os.environ.get("PDK_ROOT") and shutil.which("magic"), "needs the tool image")
    def test_version_is_the_flows(self):
        for r in self.data["results"]:
            self.assertEqual(r["version"], flow.magic_version())


if __name__ == "__main__":
    unittest.main()
