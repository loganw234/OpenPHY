"""Tests that hold the refusals of the profile loader (spec/profile.py) and of spec/extractors.py that
tests/test_p0a.py does not hold.

A verifier removed each refusal in turn and ran tests/test_p0a.py: for some the tests still passed. Most tests
here are each of one refusal and look for it by its words, with the place the message names. Three kinds are not:
  - a test whose name says what "is accepted", "is not refused", "allows" or "passes nothing": a control, which
    holds that what is in order is not refused (a refusal that always fired would fail it);
  - test_the_walk_takes_a_quantity_whole_and_does_not_look_inside_it: it holds the walk's stopping place, which
    is no refusal;
  - test_a_range_with_not_a_number_in_it_is_refused_as_running_high_to_low: it holds the order check, which is
    what refuses NaN in a range (the finiteness check after it is not reached; see the test).
Where a test asserts with assertRaises and then on the message, the message is held whole or by its words.
"""
import copy
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from spec import profile, extractors   # noqa: E402

GOOD = os.path.join(ROOT, "tests", "fixtures", "profile_good.json")


def good():
    with io.open(GOOD, encoding="utf-8") as f:
        return json.load(f)


def scratch(test):
    d = tempfile.mkdtemp(prefix="openphy-profile-refusals-")
    test.addCleanup(shutil.rmtree, d, True)
    return d


def quantity(**kw):
    q = {"unit": "ps", "standing": "assumed", "source": "x"}
    q.update(kw)
    return q


class Schema(unittest.TestCase):
    """What the loader says of a schema it cannot act on."""

    def test_a_schema_that_is_not_an_object(self):
        for schema in ([], "object", 3, None):
            with self.assertRaisesRegex(profile.ProfileError, r"^schema: a schema must be an object$"):
                profile._check_schema(schema, {})

    def test_a_schema_below_the_top_that_is_not_an_object_is_named_by_its_place(self):
        with self.assertRaisesRegex(profile.ProfileError, r"^schema\.a\[\]: a schema must be an object$"):
            profile._check_schema({"properties": {"a": {"items": 3}}}, {})

    def test_a_schema_type_the_loader_does_not_know(self):
        with self.assertRaisesRegex(profile.ProfileError, r"^schema\.a: schema type not understood by the loader: 'blob'$"):
            profile._check_schema({"properties": {"a": {"type": "blob"}}}, {})

    def test_a_schema_type_that_is_not_text(self):
        with self.assertRaises(profile.ProfileError) as cm:
            profile._check_schema({"type": 3}, {})
        self.assertIn("schema type not understood by the loader: 3", str(cm.exception))

    def test_a_schema_type_that_cannot_be_a_key_is_refused_by_name_and_not_by_a_crash(self):
        for bad in (["string", "null"], {"a": 1}, [[]]):
            with self.assertRaises(profile.ProfileError) as cm:
                profile._check_schema({"properties": {"a": {"type": bad}}}, {})
            self.assertEqual(str(cm.exception), "schema.a: schema type not understood by the loader: %r" % (bad,))

    def test_additional_properties_that_is_not_true_false_or_a_schema(self):
        for extra in (3, "no", None, [1]):
            with self.assertRaisesRegex(profile.ProfileError, r"^schema: additionalProperties must be true, false or a schema$"):
                profile._check_schema({"additionalProperties": extra}, {})

    def test_additional_properties_that_is_a_schema_is_held_to_the_same_rules(self):
        with self.assertRaisesRegex(profile.ProfileError, r"^schema\.\*: schema type not understood by the loader: 'blob'$"):
            profile._check_schema({"additionalProperties": {"type": "blob"}}, {})

    def test_a_schema_that_is_in_order_is_accepted(self):
        profile._check_schema({"type": "object", "additionalProperties": False, "properties": {"a": {"$ref": "d"}},
                               "definitions": {"d": {"type": "string"}}}, {"d": {}})


class Keywords(unittest.TestCase):
    """_check is a validator for the keywords of profile.schema.json; each keyword refuses by its words."""

    def errors(self, node, schema, defs=None):
        out = []
        profile._check(node, schema, defs or {}, "here", out)
        return out

    def test_a_list_with_too_few_entries(self):
        self.assertEqual(self.errors([1], {"type": "array", "minItems": 2}), ["here: has 1 entries, needs at least 2"])

    def test_a_list_with_enough_entries_is_not_refused(self):
        self.assertEqual(self.errors([1, 2], {"type": "array", "minItems": 2}), [])

    def test_a_list_with_too_many_entries(self):
        self.assertEqual(self.errors([1, 2, 3], {"type": "array", "maxItems": 2}), ["here: has 3 entries, allows at most 2"])

    def test_the_entries_of_a_list_are_checked_one_by_one_and_named_by_place(self):
        self.assertEqual(self.errors([1, "a", 2], {"type": "array", "items": {"type": "number"}}), ["here[1]: expected number, found str"])

    def test_a_missing_entry(self):
        self.assertEqual(self.errors({}, {"type": "object", "required": ["a"]}), ["here: missing 'a'"])

    def test_an_entry_the_schema_does_not_know(self):
        self.assertEqual(self.errors({"b": 1}, {"type": "object", "additionalProperties": False}),
                         ["here: 'b' is not an entry the schema knows"])

    def test_an_entry_the_schema_does_not_name_is_held_to_the_schema_of_the_rest(self):
        self.assertEqual(self.errors({"b": "x"}, {"type": "object", "additionalProperties": {"type": "number"}}),
                         ["here.b: expected number, found str"])

    def test_an_entry_the_schema_does_not_name_is_free_when_the_schema_says_true(self):
        self.assertEqual(self.errors({"b": "x"}, {"type": "object", "additionalProperties": True}), [])

    def test_a_number_that_is_not_one_of_the_choices(self):
        self.assertEqual(self.errors(3, {"type": "integer", "enum": [1, 2]}), ["here: 3 is not one of [1, 2]"])

    def test_a_number_below_the_minimum(self):
        self.assertEqual(self.errors(-5, {"type": "number", "minimum": -1}), ["here: -5 is below -1"])

    def test_a_number_at_the_minimum_is_not_refused(self):
        self.assertEqual(self.errors(-1, {"type": "number", "minimum": -1}), [])

    def test_a_number_above_the_maximum(self):
        self.assertEqual(self.errors(5, {"type": "number", "maximum": 1}), ["here: 5 is above 1"])

    def test_a_number_at_the_maximum_is_not_refused(self):
        self.assertEqual(self.errors(1, {"type": "number", "maximum": 1}), [])

    def test_a_number_not_above_the_exclusive_minimum(self):
        self.assertEqual(self.errors(0, {"type": "number", "exclusiveMinimum": 0}), ["here: 0 is not above 0"])

    def test_a_string_with_nothing_in_it(self):
        self.assertEqual(self.errors("  ", {"type": "string", "minLength": 1}), ["here: is empty"])

    def test_a_string_that_has_not_the_form(self):
        self.assertEqual(self.errors("abc", {"type": "string", "pattern": "^[0-9]+$"}), ["here: 'abc' does not have the form ^[0-9]+$"])

    def test_a_number_that_is_infinite_or_not_a_number_says_so_and_nothing_else(self):
        for x in (float("inf"), float("-inf"), float("nan")):
            self.assertEqual(self.errors(x, {"type": "number", "minimum": 0, "maximum": 1}), ["here: %r is not a finite number" % x])

    def test_a_type_that_does_not_fit_says_so_and_nothing_else(self):
        self.assertEqual(self.errors("a", {"type": "number", "minimum": 0, "enum": [1]}), ["here: expected number, found str"])

    def test_true_is_not_a_number_and_not_an_integer(self):
        self.assertEqual(self.errors(True, {"type": "number"}), ["here: expected number, found bool"])
        self.assertEqual(self.errors(False, {"type": "integer"}), ["here: expected integer, found bool"])

    def test_an_integer_is_a_number_and_a_float_is_not_an_integer(self):
        self.assertEqual(self.errors(3, {"type": "number"}), [])
        self.assertEqual(self.errors(3.5, {"type": "integer"}), ["here: expected integer, found float"])

    def test_a_reference_is_followed_into_the_definitions(self):
        defs = {"d": {"type": "string"}}
        self.assertEqual(self.errors(3, {"$ref": "d"}, defs), ["here: expected string, found int"])


class Quantities(unittest.TestCase):
    def test_the_walk_takes_a_quantity_whole_and_does_not_look_inside_it(self):
        # (TR3: renamed from "a quantity is one thing and what is inside it is not another"; it holds no refusal,
        # it holds the walk's `return`, which is the by-hand removal "a quantity of the wrong size ends the walk")
        # Accepted by the lead (round 2): the `return` after the append cannot show in any profile that passes the schema, and it stays in the code;
        # this test calls the private function to hold it.
        found = []
        profile._walk_quantities({"a": {"value": 1, "unit": "V", "inner": {"value": 2}}, "b": [{"range": [1, 2]}]}, "p", found)
        self.assertEqual([where for where, q in found], ["p.a", "p.b[0]"])

    def test_a_value_that_is_infinite_or_not_a_number(self):
        for x in (float("inf"), float("-inf"), float("nan")):
            with self.assertRaisesRegex(profile.ProfileError, r"^here: is not a finite number$"):
                profile.Quantity(quantity(value=x), "here")

    def test_a_range_with_an_infinite_end(self):
        with self.assertRaisesRegex(profile.ProfileError, r"^here: is not a finite number$"):
            profile.Quantity(quantity(range=[1.0, float("inf")]), "here")

    def test_a_range_with_not_a_number_in_it_is_refused_as_not_finite(self):
        # (TR4, F8) Finiteness is checked before order: NaN compares false with anything, so with the order check
        # first a range with NaN in it, at either end, was refused as running high to low and the finiteness check
        # was never reached for it. With the order put back first, this test fails.
        for r in ([float("nan"), 1.0], [1.0, float("nan")], [float("nan"), float("nan")]):
            with self.assertRaisesRegex(profile.ProfileError, r"^here: is not a finite number$"):
                profile.Quantity(quantity(range=r), "here")

    def test_neither_a_value_nor_a_range_and_both(self):
        for extra in ({}, {"value": 1, "range": [1, 2]}):
            with self.assertRaisesRegex(profile.ProfileError, r"^here: needs exactly one of 'value' and 'range'$"):
                profile.Quantity(quantity(**extra), "here")

    def test_a_range_that_runs_high_to_low(self):
        with self.assertRaisesRegex(profile.ProfileError, r"^here: range runs high to low \(2, 1\)$"):
            profile.Quantity(quantity(range=[2, 1]), "here")

    def test_a_range_of_one_point_is_a_range(self):
        q = profile.Quantity(quantity(range=[1, 1]), "here")
        self.assertTrue(q.is_range)
        with self.assertRaisesRegex(profile.ProfileError, r"^here is a range \(1 to 1 ps\); ask for lo\(\) or hi\(\)$"):
            q.value()


class Asking(unittest.TestCase):
    """What a profile says when it is asked for what it does not have."""

    def setUp(self):
        self.p = profile.load(GOOD)

    def test_a_gate_delay_at_a_corner_that_has_none(self):
        with self.assertRaisesRegex(profile.ProfileError, r"^%s: no gate delay at corner 'fast' \(has \['slow', 'typical'\]\)$" % GOOD.replace("\\", "\\\\")):
            self.p.gate_delay_ps("fast")

    def test_a_supply_that_is_not_there(self):
        with self.assertRaisesRegex(profile.ProfileError, r"no supply named 'io_v' \(has \['core_v'\]\)$"):
            self.p.supply("io_v")

    def test_the_supply_asked_for_by_no_name_is_the_core_supply(self):
        self.assertAlmostEqual(self.p.supply().value(), 1.2)

    def test_a_pad_figure_that_is_not_there(self):
        with self.assertRaisesRegex(profile.ProfileError, r"no pad figure named 'output_pad_pf' \(has \['input_pad_pf'\]\)$"):
            self.p.pad("output_pad_pf")

    def test_a_pad_figure_that_is_there(self):
        self.assertAlmostEqual(self.p.pad("input_pad_pf").value(), 0.234)

    def test_a_device_that_is_not_there(self):
        with self.assertRaisesRegex(profile.ProfileError, r"no device named 'pmos' \(has \['nmos'\]\)$"):
            self.p.device("pmos")

    def test_a_profile_with_no_pads_and_no_devices_still_refuses_by_name(self):
        data = good()
        del data["pads"]
        del data["devices"]
        p = profile.Profile(data, "x.json")
        with self.assertRaisesRegex(profile.ProfileError, r"^x.json: no pad figure named 'a' \(has \[\]\)$"):
            p.pad("a")
        with self.assertRaisesRegex(profile.ProfileError, r"^x.json: no device named 'a' \(has \[\]\)$"):
            p.device("a")

    def test_a_corner_that_is_not_there_is_named_with_its_file(self):
        with self.assertRaisesRegex(profile.ProfileError, r"no corner named 'cold' \(has \['fast', 'slow', 'typical'\]\)$"):
            self.p.corner("cold")


class Validation(unittest.TestCase):
    def test_the_schema_file_is_itself_checked_every_time_a_profile_is(self):
        keep = profile.SCHEMA_PATH
        path = os.path.join(scratch(self), "schema.json")
        with io.open(path, "w", encoding="utf-8") as f:
            f.write('{"type": "object", "oneOf": []}')
        profile.SCHEMA_PATH = path
        try:
            with self.assertRaisesRegex(profile.ProfileError, r"^schema: schema keyword not understood by the loader: \['oneOf'\]$"):
                profile.validate(good(), "x.json")
        finally:
            profile.SCHEMA_PATH = keep

    def refused(self, change, words):
        data = good()
        change(data)
        with self.assertRaisesRegex(profile.ProfileError, words):
            profile.validate(data, "changed fixture")

    def test_a_file_listed_twice(self):
        self.refused(lambda d: d["files"].append(dict(d["files"][0])),
                     r"^changed fixture files: 'fixture/stdcell_slow.lib' is listed twice$")

    def test_no_files_at_all(self):
        self.refused(lambda d: d.update(files=[]), "profile.files: has 0 entries, needs at least 1")

    def test_a_figure_at_a_corner_that_does_not_exist_is_named_by_place_and_corner(self):
        self.refused(lambda d: d["pads"]["input_pad_pf"].update(corner="hot"),
                     r"changed fixture profile\.pads\.input_pad_pf: its 'corner' entry says 'hot', and there is no corner of that name")

    def test_a_figure_in_a_list_at_a_corner_that_does_not_exist_is_named_by_place(self):
        self.refused(lambda d: d["metals"][0]["thickness_um"].update(corner="hot"),
                     r"changed fixture profile\.metals\[0\]\.thickness_um: its 'corner' entry says 'hot'")

    def test_a_figure_at_a_corner_that_does_exist_is_accepted(self):
        data = good()
        data["pads"]["input_pad_pf"]["corner"] = "fast"
        profile.validate(data, "changed fixture")

    def test_a_delay_at_no_corner_names_the_place(self):
        self.refused(lambda d: d["gate_delay_ps"].update(hot=quantity(value=1.0)),
                     r"^changed fixture gate_delay_ps\.hot: there is no corner of that name$")

    def test_a_supply_in_the_wrong_unit_names_the_supply_and_the_unit(self):
        self.refused(lambda d: d["supplies"]["core_v"].update(unit="mV"),
                     r"^changed fixture supplies\.core_v: the unit is 'mV', and a supply is in V$")

    def test_a_delay_in_the_wrong_unit_names_the_corner_and_the_unit(self):
        self.refused(lambda d: d["gate_delay_ps"]["slow"].update(unit="ns"),
                     r"^changed fixture gate_delay_ps\.slow: the unit is 'ns', and a gate delay is in ps$")

    def test_a_delay_of_zero_names_the_corner(self):
        def zero(d):
            d["gate_delay_ps"]["slow"]["value"] = 0.0
            d["gate_delay_ps"]["typical"] = quantity(value=0.0)
        self.refused(zero, r"^changed fixture gate_delay_ps\.(slow|typical): a gate delay must be above zero$")

    def test_a_delay_range_that_starts_at_zero_is_not_above_zero(self):
        self.refused(lambda d: d["gate_delay_ps"]["typical"].update(range=[0.0, 62.0]),
                     r"^changed fixture gate_delay_ps\.typical: a gate delay must be above zero$")

    def test_a_slow_delay_below_the_typical_names_both_figures(self):
        self.refused(lambda d: d["gate_delay_ps"]["slow"].update(value=10.0),
                     r"^changed fixture: the slow corner's gate delay \(10 ps\) is below the typical one \(60 ps\)$")

    def test_supplies_out_of_order_names_the_three(self):
        self.refused(lambda d: d["corners"]["slow"].update(supply_v=9.0),
                     r"^changed fixture corners: the supplies do not run low to high from slow to fast \(9, 1\.2, 1\.32 V\)$")

    def test_slow_and_fast_in_one_section_names_the_section(self):
        self.refused(lambda d: d["corners"]["fast"].update(process_section="ss"),
                     r"^changed fixture corners: slow and fast name the same process section \('ss'\)$")

    def test_two_metals_of_one_name_names_the_metal(self):
        self.refused(lambda d: d["metals"].append({"name": "Metal1"}), r"^changed fixture metals: two metals are named 'Metal1'$")

    def test_what_does_not_fit_the_schema_is_all_named_at_once(self):
        def two(d):
            d["supplies"]["core_v"].pop("standing")
            d["corners"]["slow"].update(temperature_c=999)
        with self.assertRaises(profile.ProfileError) as cm:
            profile.validate(self.change(two), "changed fixture")
        text = str(cm.exception)
        self.assertTrue(text.startswith("changed fixture does not fit the schema:\n  "), text)
        self.assertIn("profile.supplies.core_v: missing 'standing'", text)
        self.assertIn("profile.corners.slow.temperature_c: 999 is above 200", text)

    def change(self, f):
        data = good()
        f(data)
        return data


class Loading(unittest.TestCase):
    def write(self, text):
        path = os.path.join(scratch(self), "p.json")
        with io.open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        return path

    def test_a_file_that_is_not_json_is_named_with_its_path(self):
        path = self.write("{not json")
        with self.assertRaises(profile.ProfileError) as cm:
            profile.load(path)
        self.assertTrue(str(cm.exception).startswith(path + " is not JSON: "), str(cm.exception))

    def test_an_empty_file_is_not_json(self):
        path = self.write("")
        with self.assertRaisesRegex(profile.ProfileError, "is not JSON"):
            profile.load(path)

    def test_a_not_a_number_in_the_file_is_refused_with_the_path_in_front(self):
        with io.open(GOOD, encoding="utf-8") as f:
            text = f.read().replace('"value": 1.2,', '"value": Infinity,')
        path = self.write(text)
        with self.assertRaises(profile.ProfileError) as cm:
            profile.load(path)
        self.assertEqual(str(cm.exception), "%s: 'Infinity' is not a number a profile may hold" % path)

    def test_an_entry_twice_is_refused_with_the_path_in_front(self):
        with io.open(GOOD, encoding="utf-8") as f:
            text = f.read().replace('"kit": "fixture-kit",', '"kit": "fixture-kit", "kit": "another",')
        path = self.write(text)
        with self.assertRaises(profile.ProfileError) as cm:
            profile.load(path)
        self.assertEqual(str(cm.exception), "%s: the entry 'kit' appears twice in one object" % path)

    def test_a_directory_is_not_a_profile(self):
        with self.assertRaisesRegex(profile.ProfileError, r"^no profile at "):
            profile.load(scratch(self))


class Extractors(unittest.TestCase):
    REC = {"extractor": "magic", "kit": "ihp-sg13g2", "version": "x", "evidence": "calib/x", "result": "passed"}

    def write(self, records):
        path = os.path.join(scratch(self), "passed.json")
        with io.open(path, "w", encoding="utf-8") as f:
            json.dump({"results": records}, f)
        return path

    def refuses(self, records, words, claim="other", extractor="magic", kit="ihp-sg13g2"):
        path = self.write(records)
        with self.assertRaises(extractors.ExtractorRefused) as cm:
            extractors.require(extractor, kit, claim, path=path)
        self.assertTrue(words in str(cm.exception).replace(path, "PATH"), str(cm.exception))

    def test_a_record_that_lacks_each_key_is_named_by_the_key(self):
        for key in extractors.KEYS:
            rec = dict(self.REC)
            del rec[key]
            self.refuses([rec], "PATH: a record lacks '%s': " % key)

    def test_a_record_whose_entry_is_not_text_is_named_by_the_key(self):
        for key in extractors.KEYS:
            for bad in (5, None, ["x"], True):
                self.refuses([dict(self.REC, **{key: bad})], "PATH: a record's '%s' is empty or not text: " % key)

    def test_a_record_whose_entry_is_blank_is_named_by_the_key(self):
        for key in extractors.KEYS:
            self.refuses([dict(self.REC, **{key: "  "})], "PATH: a record's '%s' is empty or not text: " % key)

    def test_a_result_this_file_does_not_know_is_named_with_the_two_it_knows(self):
        self.refuses([dict(self.REC, result="fine")], "PATH: 'fine' is not a result this file knows (passed | passed, coupling unchecked)")

    def test_two_records_are_named_by_extractor_and_kit(self):
        self.refuses([self.REC, dict(self.REC)], "PATH: extractor 'magic' on kit 'ihp-sg13g2' has two records; there must be one answer")

    def test_two_records_for_other_kits_or_extractors_are_not_two_records_for_one(self):
        recs = [self.REC, dict(self.REC, kit="sky130A"), dict(self.REC, extractor="openrcx")]
        self.assertEqual(extractors.require("magic", "sky130A", "ring", path=self.write(recs))["kit"], "sky130A")
        self.assertEqual(extractors.require("openrcx", "ihp-sg13g2", "ring", path=self.write(recs))["extractor"], "openrcx")

    def test_a_file_that_does_not_exist_names_the_extractor_the_kit_and_the_path(self):
        path = os.path.join(scratch(self), "passed.json")
        with self.assertRaises(extractors.ExtractorRefused) as cm:
            extractors.require("magic", "ihp-sg13g2", "ring", path=path)
        self.assertEqual(str(cm.exception), "extractor 'magic' on kit 'ihp-sg13g2': refused, because %s does not exist; "
                                            "no extractor has passed parcel X's check" % path)

    def test_a_file_that_is_not_json_names_the_path(self):
        path = os.path.join(scratch(self), "passed.json")
        with io.open(path, "w", encoding="utf-8") as f:
            f.write("{not json")
        with self.assertRaisesRegex(extractors.ExtractorRefused, "^" + path.replace("\\", "\\\\") + " cannot be read as JSON .*; nothing in it counts$"):
            extractors.require("magic", "ihp-sg13g2", "ring", path=path)

    def test_a_file_with_no_results_list_names_the_path(self):
        path = os.path.join(scratch(self), "passed.json")
        with io.open(path, "w", encoding="utf-8") as f:
            f.write('{"results": {"a": 1}}')
        with self.assertRaises(extractors.ExtractorRefused) as cm:
            extractors.require("magic", "ihp-sg13g2", "ring", path=path)
        self.assertEqual(str(cm.exception), "%s has no 'results' list; nothing in it counts" % path)

    def test_a_record_that_is_not_an_object_is_named_with_the_record(self):
        self.refuses([5], "PATH: a record is not an object: 5")

    def test_a_claim_that_is_not_a_kind_names_the_claim_and_the_kinds(self):
        for claim in ("speed", "", None, 3, ["ring"]):
            with self.assertRaises(extractors.ExtractorRefused) as cm:
                extractors.require("magic", "ihp-sg13g2", claim, path=self.write([self.REC]))
            self.assertEqual(str(cm.exception), "%r is not a kind of claim this file knows (ring | rotator | clock wiring | other)" % (claim,))

    def test_a_claim_that_is_not_text_is_refused_though_it_says_it_equals_a_kind(self):
        # Accepted by the lead (round 2): `not isinstance(claim, str)` is redundant for any real claim and stays in the code; an object whose __eq__
        # always says True is the only way to hold it.
        class Claims(object):
            def __eq__(self, other):
                return True
            __hash__ = None
        with self.assertRaisesRegex(extractors.ExtractorRefused, "is not a kind of claim this file knows"):
            extractors.require("magic", "ihp-sg13g2", Claims(), path=self.write([self.REC]))

    def test_a_claim_is_refused_before_the_file_is_read(self):
        with self.assertRaisesRegex(extractors.ExtractorRefused, "not a kind of claim"):
            extractors.require("magic", "ihp-sg13g2", "speed", path=os.path.join(scratch(self), "absent.json"))

    def test_coupling_unchecked_refuses_each_claim_that_needs_coupling_by_name(self):
        path = self.write([dict(self.REC, result="passed, coupling unchecked")])
        for claim in ("ring", "rotator", "clock wiring"):
            with self.assertRaises(extractors.ExtractorRefused) as cm:
                extractors.require("magic", "ihp-sg13g2", claim, path=path)
            self.assertEqual(str(cm.exception), "extractor 'magic' on kit 'ihp-sg13g2': refused for a claim about %s, because "
                                                "its coupled-pair check was not done (PLAN D13)" % claim)

    def test_coupling_unchecked_allows_a_claim_that_needs_none(self):
        path = self.write([dict(self.REC, result="passed, coupling unchecked")])
        self.assertEqual(extractors.require("magic", "ihp-sg13g2", "other", path=path)["result"], "passed, coupling unchecked")

    def test_passed_allows_every_claim(self):
        path = self.write([self.REC])
        for claim in extractors.CLAIMS:
            self.assertEqual(extractors.require("magic", "ihp-sg13g2", claim, path=path)["result"], "passed")

    def test_an_extractor_with_no_record_names_the_extractor_the_kit_and_the_path(self):
        path = self.write([self.REC])
        with self.assertRaises(extractors.ExtractorRefused) as cm:
            extractors.require("magic", "sky130A", "ring", path=path)
        self.assertEqual(str(cm.exception), "extractor 'magic' on kit 'sky130A': refused, because %s has no record of it passing" % path)

    def test_a_record_for_the_same_kit_by_another_extractor_does_not_pass_this_one(self):
        with self.assertRaisesRegex(extractors.ExtractorRefused, "no record of it passing"):
            extractors.require("openrcx", "ihp-sg13g2", "ring", path=self.write([self.REC]))

    def test_a_record_for_the_same_extractor_on_another_kit_does_not_pass_this_kit(self):
        with self.assertRaisesRegex(extractors.ExtractorRefused, "no record of it passing"):
            extractors.require("magic", "sky130A", "ring", path=self.write([self.REC]))

    def test_the_record_returned_is_a_copy(self):
        path = self.write([self.REC])
        rec = extractors.require("magic", "ihp-sg13g2", "ring", path=path)
        rec["result"] = "changed"
        self.assertEqual(extractors.require("magic", "ihp-sg13g2", "ring", path=path)["result"], "passed")

    def test_an_empty_list_of_results_passes_nothing(self):
        with self.assertRaisesRegex(extractors.ExtractorRefused, "no record of it passing"):
            extractors.require("magic", "ihp-sg13g2", "other", path=self.write([]))


if __name__ == "__main__":
    unittest.main()
