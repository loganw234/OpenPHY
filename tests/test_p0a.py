"""The lead's tests of P0a's own files. Each refusal is checked by its name, not only by its failing."""
import copy
import io
import json
import os
import subprocess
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

    def test_backward_range_refused_wherever_the_quantity_is(self):
        self.refused(lambda d: d["devices"]["nmos"]["vth_v"].update(range=[0.5, 0.4]) or d["devices"]["nmos"]["vth_v"].pop("value"),
                     "devices.nmos.vth_v: range runs high to low")

    def test_value_and_range_together_refused_wherever_the_quantity_is(self):
        self.refused(lambda d: d["metals"][0]["thickness_um"].update(range=[0.4, 0.5]), "exactly one of 'value' and 'range'")

    def test_not_a_number_refused_outside_a_quantity_too(self):
        # A profile built in Python never passes the JSON reader, so the schema pass must refuse this itself.
        self.refused(lambda d: d["corners"]["slow"].update(temperature_c=float("nan")), "corners.slow.temperature_c: nan is not a finite number")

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

    # --- what P0a's verifier loaded that should not have loaded, and the checks whose removal no test noticed

    def test_corner_without_temperature_refused(self):
        self.refused(lambda d: d["corners"]["slow"].pop("temperature_c"), "missing 'temperature_c'")

    def test_temperature_outside_any_use_refused(self):
        self.refused(lambda d: d["corners"]["slow"].update(temperature_c=398.0), "is above 200")
        self.refused(lambda d: d["corners"]["fast"].update(temperature_c=-1000), "is below -60")

    def test_empty_process_section_refused(self):
        self.refused(lambda d: d["corners"]["slow"].update(process_section=" "), "process_section: is empty")

    def test_slow_and_fast_sharing_a_section_refused(self):
        self.refused(lambda d: d["corners"]["fast"].update(process_section="ss"), "slow and fast name the same process section")

    def test_supplies_out_of_order_refused(self):
        self.refused(lambda d: d["corners"]["slow"].update(supply_v=9.0), "do not run low to high")

    def test_supply_of_zero_refused(self):
        self.refused(lambda d: d["corners"]["slow"].update(supply_v=0), "is not above 0")

    def test_not_a_number_refused(self):
        self.refused(lambda d: d["supplies"]["core_v"].update(value=float("nan")), "not a finite number")
        self.refused(lambda d: d["supplies"]["core_v"].update(value=float("inf")), "not a finite number")
        d = tempfile.mkdtemp()
        path = os.path.join(d, "nan.json")
        with io.open(GOOD, encoding="utf-8") as f:
            text = f.read().replace('"value": 1.2,', '"value": NaN,')
        self.assertIn("NaN", text)
        with io.open(path, "w", encoding="utf-8") as f:
            f.write(text)
        with self.assertRaisesRegex(profile.ProfileError, "'NaN' is not a number a profile may hold"):
            profile.load(path)

    def test_an_entry_written_twice_refused(self):
        d = tempfile.mkdtemp()
        path = os.path.join(d, "twice.json")
        with io.open(GOOD, encoding="utf-8") as f:
            text = f.read().replace('"kit": "fixture-kit",', '"kit": "fixture-kit", "kit": "another",')
        with io.open(path, "w", encoding="utf-8") as f:
            f.write(text)
        with self.assertRaisesRegex(profile.ProfileError, "'kit' appears twice"):
            profile.load(path)

    def test_true_is_not_a_number(self):
        self.refused(lambda d: d["corners"]["slow"].update(supply_v=True), "expected number, found bool")

    def test_a_range_of_three_refused(self):
        self.refused(lambda d: d["gate_delay_ps"]["typical"].update(range=[60.0, 61.0, 62.0]), "allows at most 2")

    def test_gate_delay_of_zero_refused(self):
        def zero(d):
            d["gate_delay_ps"]["slow"]["value"] = 0.0
            d["gate_delay_ps"]["typical"] = {"value": 0.0, "unit": "ps", "standing": "computed", "source": "x"}
        self.refused(zero, "a gate delay must be above zero")

    def test_wrong_unit_refused(self):
        self.refused(lambda d: d["gate_delay_ps"]["slow"].update(unit="V"), "a gate delay is in ps")
        self.refused(lambda d: d["supplies"]["core_v"].update(unit="mV"), "a supply is in V")

    def test_delay_whose_corner_entry_names_another_refused(self):
        self.refused(lambda d: d["gate_delay_ps"]["slow"].update(corner="typical"), "its 'corner' entry says 'typical'")

    def test_a_figure_at_a_corner_that_does_not_exist_refused(self):
        self.refused(lambda d: d["pads"]["input_pad_pf"].update(corner="hot"), "there is no corner of that name")

    def test_a_bare_number_under_devices_refused(self):
        self.refused(lambda d: d["devices"]["nmos"].update(vth_v=0.4), "devices.nmos.vth_v: expected object")
        self.refused(lambda d: d["devices"]["nmos"]["vth_v"].update(standing="bogus"), "is not one of")
        self.refused(lambda d: d["devices"]["nmos"].pop("model"), "missing 'model'")

    def test_a_hash_that_is_not_a_hash_refused(self):
        for bad in ("", "zzz", "0000"):
            self.refused(lambda d: d["files"][0].update(sha256=bad), "does not have the form")

    def test_two_metals_of_one_name_refused(self):
        self.refused(lambda d: d["metals"].append({"name": "Metal1"}), "two metals are named 'Metal1'")

    def test_a_schema_keyword_the_loader_does_not_act_on_is_refused_wherever_it_sits(self):
        for schema in ({"type": "object", "oneOf": []},
                       {"type": "object", "properties": {"never_present": {"type": "string", "format": "uri"}}},
                       {"type": "array", "items": {"uniqueItems": True}},
                       {"type": "object", "additionalProperties": {"const": 1}},
                       {"definitions": {"x": {"maxLength": 3}}}):
            with self.assertRaisesRegex(profile.ProfileError, "schema keyword not understood"):
                profile._check_schema(schema, {})
        with self.assertRaisesRegex(profile.ProfileError, "unknown definition"):
            profile._check_schema({"$ref": "nowhere"}, {})

    def test_the_schema_file_itself_holds_only_what_the_loader_acts_on(self):
        with io.open(profile.SCHEMA_PATH, encoding="utf-8") as f:
            schema = json.load(f)
        profile._check_schema(schema, schema["definitions"])

    def test_a_device_can_be_asked_for(self):
        dev = profile.load(GOOD).device("nmos")
        self.assertEqual(dev["model"], "fixture_nmos")
        self.assertAlmostEqual(dev["vth_v"].value(), 0.4)

    def test_asking_for_what_is_not_there_is_refused_by_name(self):
        p = profile.load(GOOD)
        with self.assertRaisesRegex(profile.ProfileError, "no corner named 'cold'"):
            p.corner("cold")
        with self.assertRaisesRegex(profile.ProfileError, "no metal named 'Metal9'"):
            p.metal("Metal9")
        with self.assertRaisesRegex(profile.ProfileError, "no profile at"):
            profile.load(os.path.join(ROOT, "tests", "fixtures", "absent.json"))


def with_chain(d=None):
    """The good fixture with a chain_delay_ps at all three of its corners (it has slow, typical and fast)."""
    d = d or good()
    d["chain_delay_ps"] = {c: {"value": v, "unit": "ps", "standing": "simulated", "source": "fixture", "corner": c}
                           for c, v in (("slow", 111.6), ("typical", 71.5), ("fast", 47.7))}
    return d


class ChainDelay(unittest.TestCase):
    """chain_delay_ps (added 2026-12-10, gate A round 6): optional, the same shape and checks as gate_delay_ps, and the
    typical corner's not below the fast one's. Each refusal by its name."""

    def refused(self, change, words):
        data = with_chain()
        change(data)
        with self.assertRaisesRegex(profile.ProfileError, words):
            profile.validate(data, "changed fixture")

    def write(self, data):
        path = os.path.join(tempfile.mkdtemp(), "p.json")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f)
        return path

    def test_a_profile_without_it_still_loads_and_says_so_when_asked(self):
        p = profile.load(GOOD)
        with self.assertRaisesRegex(profile.ProfileError, "holds no chain_delay_ps"):
            p.chain_delay_ps("slow")

    def test_a_profile_with_it_loads_and_answers_per_corner(self):
        p = profile.load(self.write(with_chain()))
        self.assertAlmostEqual(p.chain_delay_ps("slow").value(), 111.6)
        self.assertAlmostEqual(p.chain_delay_ps("fast").value(), 47.7)
        self.assertEqual(p.chain_delay_ps("typical").unit, "ps")
        with self.assertRaisesRegex(profile.ProfileError, "no chain delay at corner 'cold'"):
            p.chain_delay_ps("cold")

    def test_a_missing_slow_or_typical_entry_is_refused(self):
        self.refused(lambda d: d["chain_delay_ps"].pop("slow"), "chain_delay_ps: missing 'slow'")
        self.refused(lambda d: d["chain_delay_ps"].pop("typical"), "chain_delay_ps: missing 'typical'")

    def test_a_corner_that_does_not_exist_is_refused(self):
        self.refused(lambda d: d["chain_delay_ps"].update(hot={"value": 1.0, "unit": "ps", "standing": "simulated", "source": "x"}),
                     "chain_delay_ps.hot: there is no corner of that name")

    def test_a_corner_entry_naming_another_is_refused(self):
        self.refused(lambda d: d["chain_delay_ps"]["slow"].update(corner="typical"), "chain_delay_ps.slow: its 'corner' entry says 'typical'")

    def test_a_unit_other_than_ps_is_refused(self):
        self.refused(lambda d: d["chain_delay_ps"]["slow"].update(unit="ns"), "a chain delay is in ps")

    def test_zero_or_below_is_refused(self):
        def zero(d):
            for c in ("slow", "typical", "fast"):
                d["chain_delay_ps"][c]["value"] = 0.0
        self.refused(zero, "a chain delay must be above zero")

    def test_slow_faster_than_typical_is_refused(self):
        self.refused(lambda d: d["chain_delay_ps"]["slow"].update(value=70.0), "the slow corner's chain delay .* is below the typical one")

    def test_typical_faster_than_fast_is_refused(self):
        self.refused(lambda d: d["chain_delay_ps"]["fast"].update(value=80.0), "the typical corner's chain delay .* is below the fast one")

    def test_equal_corners_are_not_refused(self):
        d = with_chain()
        d["chain_delay_ps"]["slow"]["value"] = 71.5
        d["chain_delay_ps"]["fast"]["value"] = 71.5
        profile.validate(d, "equal corners")

    def test_a_bare_number_or_an_unknown_entry_is_refused(self):
        self.refused(lambda d: d["chain_delay_ps"].update(slow=111.6), "chain_delay_ps.slow: expected object")
        self.refused(lambda d: d["chain_delay_ps"]["slow"].update(colour="blue"), "'colour' is not an entry the schema knows")
        self.refused(lambda d: d["chain_delay_ps"]["slow"].update(range=[100.0, 120.0]), "exactly one of 'value' and 'range'")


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
        if os.path.isfile(extractors.PASSED):
            self.skipTest("parcel X has written calib/passed.json; this test is of the tree before that")
        with self.assertRaisesRegex(extractors.ExtractorRefused, "does not exist"):
            extractors.require("magic", "ihp-sg13g2", "ring")

    def test_two_records_for_one_extractor_and_kit_refuse_in_either_order(self):
        a, b = dict(self.REC, result="passed"), dict(self.REC, result="passed, coupling unchecked")
        for records in ([a, b], [b, a], [a, a]):
            with self.assertRaisesRegex(extractors.ExtractorRefused, "has two records"):
                extractors.require("magic", "ihp-sg13g2", "ring", path=self.write(records))

    def test_a_file_that_is_not_what_it_should_be_refuses_by_name(self):
        d = tempfile.mkdtemp()
        for text, words in (("{not json", "cannot be read as JSON"), ("", "cannot be read as JSON"),
                            ("[]", "has no 'results' list"), ("null", "has no 'results' list"),
                            ('{"results": [[1, 2]]}', "a record is not an object")):
            path = os.path.join(d, "passed.json")
            with io.open(path, "w", encoding="utf-8") as f:
                f.write(text)
            with self.assertRaisesRegex(extractors.ExtractorRefused, words):
                extractors.require("magic", "ihp-sg13g2", "other", path=path)

    def test_a_record_without_its_version_or_evidence_refuses(self):
        for key in ("version", "evidence"):
            rec = dict(self.REC, result="passed")
            rec.pop(key)
            with self.assertRaisesRegex(extractors.ExtractorRefused, "lacks '%s'" % key):
                extractors.require("magic", "ihp-sg13g2", "other", path=self.write([rec]))
            with self.assertRaisesRegex(extractors.ExtractorRefused, "'%s' is empty" % key):
                extractors.require("magic", "ihp-sg13g2", "other", path=self.write([dict(self.REC, result="passed", **{key: " "})]))

    def test_a_claim_that_is_not_text_refuses(self):
        path = self.write([dict(self.REC, result="passed")])
        for claim in (None, ["ring"], "Ring"):
            with self.assertRaisesRegex(extractors.ExtractorRefused, "not a kind of claim"):
                extractors.require("magic", "ihp-sg13g2", claim, path=path)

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

    def test_errors_in_time_shrink_with_the_divider(self):
        for key, e in self.t["rates"].items():
            rx, turn_ui = e["receiver"], 4.0 / e["divider"]
            self.assertAlmostEqual(rx["rotator_nonlinearity_ui_pp"], 0.0075 * turn_ui, places=5, msg=key)
            self.assertAlmostEqual(rx["phase_spacing_ring_ui_pp"], 0.0075 * turn_ui, places=5, msg=key)
            self.assertAlmostEqual(rx["rotator_step_ui"], turn_ui / 256.0, places=5, msg=key)

    def test_what_arrives_is_the_figure_read(self):
        self.assertAlmostEqual(self.t["rates"]["3g125"]["incoming"]["bounded_ui"], 0.35)   # XAUI, FINDINGS 2.4
        self.assertAlmostEqual(self.t["rates"]["1g5"]["incoming"]["bounded_ui"], 0.37)     # SATA
        self.assertAlmostEqual(self.t["rates"]["6g0"]["incoming"]["bounded_ui"], 0.52)
        # PCI Express sets 5g0's margin (the lead's SB5 G2): 0.68 - 2 Q x 3.4/200 of its stressed eye, reading (i);
        # USB's 0.2 (40 ps in 200) stays in rates.5g0.by_protocol.USB
        self.assertAlmostEqual(self.t["rates"]["5g0"]["incoming"]["bounded_ui"], 0.4408)

    def test_every_pass_line_says_what_it_rests_on(self):
        for parcel, held in self.t["pass_lines"].items():
            named = set(k for k in held if k not in ("about", "rests_on") and not k.endswith("_note"))
            self.assertEqual(named, set(held["rests_on"]), parcel)
            for key, why in held["rests_on"].items():
                self.assertTrue(why.strip(), "%s.%s" % (parcel, key))

    def test_f1_spacing_line_is_the_same_share_of_a_bit_at_every_frequency(self):
        f1 = self.t["pass_lines"]["F1"]
        for ghz, ps in f1["phase_spacing_ps_pp_at_ghz"].items():
            ui_ps_at_d1 = 1000.0 / (4.0 * float(ghz))
            self.assertAlmostEqual(ps / ui_ps_at_d1, 0.030, places=3, msg=ghz)

    def test_a_standing_outside_the_list_stops_the_script(self):
        keep = budget.SPREAD["standing"]
        budget.SPREAD["standing"] = "fairly sure"
        try:
            with self.assertRaises(SystemExit):
                budget.build()
        finally:
            budget.SPREAD["standing"] = keep

    def test_every_allotment_and_assumption_says_what_it_is(self):
        self.assertEqual(self.t["allotments"]["standing"], "allotted")
        for key, e in self.t["rates"].items():
            self.assertIn(e["incoming"]["standing"], ("confirmed", "read once", "assumed"), key)
        self.assertEqual(self.t["stand_ins"]["interpolator_load"]["standing"], "assumed")


class Seams(unittest.TestCase):
    """Seam tests that belong to no parcel (PLAN section 6). Each skips, saying so, while the work it needs is not in
    the tree, and runs when it is."""

    def test_a_profile_written_by_a_loads_and_f1_takes_its_first_step(self):
        """A's SG13G2 profile loads through spec/profile.py, and parcel F1's generator, given it and the supplies gate
        F1 gives (from the gate's authority.json, as cells/ring/gate/check.py builds them), writes a stage for every
        supply option and predicts each from the profile's slow gate delay, its first step. It reads no kit file and
        runs no simulator. What it does not show: that the stage oscillates or meets a line (gate F1's), or that the
        prediction is right; what the netlists hold, and so whether the generator sized each option at the supplies
        it was given; that check.py builds those supplies so today, for the test builds them by the same rule in its
        own code and does not call check.py; and that the generator does the same in the gate's environment, for
        the test runs it in its own."""
        path = os.path.join(ROOT, "profiles", "ihp-sg13g2.json")
        if not os.path.isfile(path):
            self.skipTest("parcel A has not written profiles/ihp-sg13g2.json yet")
        p = profile.load(path)
        gen = os.path.join(ROOT, "cells", "ring", "generate.py")
        if not os.path.isfile(gen):
            self.skipTest("parcel F1's generator, cells/ring/generate.py, is not in the tree")
        with io.open(os.path.join(ROOT, "cells", "ring", "gate", "authority.json"), encoding="utf-8") as f:
            so = json.load(f)["supply_options"]
        volts = {}
        for name in so["order"]:
            o = so[name]
            if "from_profile_supply" in o:
                v = p.supply(o["from_profile_supply"]).value()
                volts[name] = {"slow_v": v, "fast_v": v}
            else:
                volts[name] = {"slow_v": o["slow_v"], "fast_v": o["fast_v"]}
        self.assertEqual(sorted(volts), ["core_regulated", "io_regulated"])
        with tempfile.TemporaryDirectory() as d:
            sup = os.path.join(d, "supplies.json")
            with io.open(sup, "w", encoding="utf-8") as f:
                json.dump({"kit": p.kit, "options": volts}, f)
            out = os.path.join(d, "out")
            r = subprocess.run([sys.executable, "-I", "-B", gen, "--profile", path, "--supplies", sup, "--out", out],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
            written = sorted(os.listdir(out))
            with io.open(os.path.join(out, "prediction.json"), encoding="utf-8") as f:
                pred = json.load(f)
        self.assertEqual(written, ["prediction.json", "ring_stage.core_regulated.spice", "ring_stage.io_regulated.spice"])
        self.assertEqual(pred["claimed_option"], "core_regulated")
        self.assertEqual(sorted(pred["options"]), sorted(volts))
        tau = p.gate_delay_ps("slow").value()
        self.assertGreater(tau, 0)
        for name, e in sorted(pred["options"].items()):
            self.assertGreater(e["stage_delay_ps"], 0, name)
            self.assertAlmostEqual(e["frequency_ghz"], 1000.0 / (8.0 * e["stage_delay_ps"]), places=3, msg=name)
            self.assertIn("slow corner, %.4f ps" % tau, e["from"], name)


if __name__ == "__main__":
    unittest.main()
