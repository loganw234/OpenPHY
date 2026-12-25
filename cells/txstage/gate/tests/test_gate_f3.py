"""Quick tests of gate F3's own logic, with no simulator: the lines read whole, the netlist screen, the eye measurement on
waveforms the test builds, the decks the gate writes, the clock-error model, and the whole judging on a fake simulator.

    python -I -B -m unittest discover -s cells/txstage/gate/tests -t . -q        (from the root; needs numpy)
"""
import contextlib
import copy
import io
import json
import math
import os
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))

import numpy as np   # noqa: E402


def load_by_path(name, path):
    """A module from its file, compiled here from source (as the gate loads its own), with sys.path as it was after."""
    if name in sys.modules and os.path.realpath(getattr(sys.modules[name], "__file__", "") or "") == os.path.realpath(path):
        return sys.modules[name]
    import types
    saved = list(sys.path)
    m = types.ModuleType(name)
    m.__file__ = path
    sys.modules[name] = m
    try:
        with io.open(path, "rb") as f:
            exec(compile(f.read(), path, "exec", dont_inherit=True), m.__dict__)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    finally:
        sys.path[:] = saved      # the stubs put the tree's top on their own sys.path: not on the tests'
    return m


check = load_by_path("check", os.path.join(GATE, "check.py"))
sst_stub = load_by_path("sst_stub", os.path.join(GATE, "stubs", "sst_stub.py"))
phases, pad_mod = check.phases, check.pad_mod

TARGETS = check.read_json(os.path.join(ROOT, "spec", "targets.json"))
AUTH = check.read_json(os.path.join(GATE, "authority.json"))
LINES = TARGETS["pass_lines"]["F3"]
PADM = TARGETS["pad_model"]
PROFILE = os.path.join(ROOT, "profiles", "ihp-sg13g2.json")
CORNER = {"process_section": "ss", "supply_v": 1.08, "temperature_c": 125.0}
CP = [int(b) for b in AUTH["stimulus"]["pattern_bits"]]


def stub_netlist(**kw):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "n.spice")
        sst_stub.generate(PROFILE, p, **kw)
        with io.open(p, encoding="utf-8") as f:
            return f.read()


GOOD = stub_netlist()
SMALL = "\n".join([".subckt txstage d0 d1 d2 d3 ck0 ck1 ck2 ck3 dem0 dem1 outp outn vdd vss",
                   "Xn1 outp d0 vss vss sg13_lv_nmos w=1u l=0.13u ng=1 m=1 mm_ok=0",
                   "R1 outp outn 100", ".ends txstage", ""])


def quiet(fn, *a, **kw):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **kw)
    return r, buf.getvalue()


# GF3R5: the looser line's block, its words as the brief writes them (the tests read these, not check.py's names), and
# as gates/run looks for them in a gate's output (no colon after)
WORDS = "WARNING: LOOSER LINE, NOT THE PASS LINE:"
MATCHED = "WARNING: LOOSER LINE, NOT THE PASS LINE"
STARS = "*" * 120
RATE_LOW = ["--rate-gbps-lower", "2.5"]
UNC_LOW = ["--uncorrelated-ui-lower", "0.08"]
SAID_RATE = (WORDS + " the rate is loosened: the stage is run and judged at 2.5 Gb/s only (--rate-gbps-lower 2.5), where the "
             "gate's own line judges it at 2.5 and 5 Gb/s; here it is not run at 5 Gb/s (the ideal source alone is).")
SAID_UNC = (WORDS + " the uncorrelated jitter is loosened: it is held to 0.08 UI (--uncorrelated-ui-lower 0.08), where the "
            "gate's own line is the allotment, 0.01 UI (pass_lines.F3 tx_stage_uncorrelated_ui_pp_allotted).")
SAID_NO_PASS = (WORDS + " a pass here is no pass of gate F3: its own lines are judged only in a run given neither "
                "--rate-gbps-lower nor --uncorrelated-ui-lower.")
GIVEN = ((RATE_LOW, [SAID_RATE, SAID_NO_PASS]), (UNC_LOW, [SAID_UNC, SAID_NO_PASS]),
         (RATE_LOW + UNC_LOW, [SAID_RATE, SAID_UNC, SAID_NO_PASS]))      # each option alone and both, and the block's lines


def outside(text):
    """A run's lines but its blocks' (their edges and the lines that begin with the block's words); class Looser holds
    where the block stands."""
    return [l for l in text.splitlines() if l != STARS and not l.startswith(WORDS)]


# ------------------------------------------------------------------ the lines, read whole

def first_path(key, by):
    """The path, under pass_lines.F3, of the first number of LINE_NUMBERS' entry (key, by)."""
    if by == "":
        return (key,)
    if by == "rate":
        return (key, "2.5")
    if by == "level":
        return (key, "3.5 dB")
    return (key, "2.5", "3.5 dB", "0.484 pF") + ((by.split(" ")[1],) if " " in by else ())


def setp(d, path, v):
    for k in path[:-1]:
        d = d[k]
    if v is ABSENT:
        del d[path[-1]]
    else:
        d[path[-1]] = v


ABSENT = object()


class Lines(unittest.TestCase):
    def faults(self, lines=None, targets=None, auth=None):
        t = copy.deepcopy(targets or TARGETS)
        if lines is not None:
            t["pass_lines"]["F3"] = lines
        return check.line_faults(t["pass_lines"]["F3"], t, auth or AUTH)

    def with_value(self, path, v):
        """The faults with pass_lines.F3 at path set to v."""
        lines = copy.deepcopy(LINES)
        setp(lines, path, v)
        return self.faults(lines)

    def test_the_file_as_it_is_has_no_fault(self):
        self.assertEqual(self.faults(), [])

    def test_each_used_key_absent_is_a_named_fault(self):
        for key in check.USED_KEYS:
            with self.subTest(key=key):
                lines = copy.deepcopy(LINES)
                del lines[key]
                f = self.faults(lines)
                self.assertTrue(any(x.startswith(key + " ") for x in f), f)

    def test_an_unknown_key_is_a_fault(self):
        lines = copy.deepcopy(LINES)
        lines["eye_width_min_ui"] = 0.9
        self.assertIn("eye_width_min_ui is a key this gate does not know", self.faults(lines))

    def test_every_number_is_held_on_both_sides(self):
        """LINE_NUMBERS, member by member: each number at its low bound, just below it, at its high bound, just above it,
        not finite and true is a fault naming it; just inside either bound is not a fault of its own."""
        self.assertEqual(len(check.LINE_NUMBERS), 12)
        for key, by, lo, hi in check.LINE_NUMBERS:
            path = first_path(key, by)
            label = {"": key, "rate": "%s[2.5]" % key, "level": "%s[3.5 dB]" % key, "case": "%s[2.5][3.5 dB][0.484 pF]" % key}.get(
                by, "%s[2.5][3.5 dB][0.484 pF].%s" % (key, by.split(" ")[-1]))
            span = hi - lo
            for v, want in ((lo, True), (lo - 0.01 * span, True), (hi, True), (hi + 0.01 * span, True), (float("nan"), True),
                            (float("inf"), True), (True, True), (lo + 1e-6 * span, False), (hi - 1e-6 * span, False)):
                with self.subTest(key=key, value=v):
                    f = self.with_value(path, v)
                    mine = [x for x in f if x.startswith(label + " is ") and "not a number above %g and below %g" % (lo, hi) in x]
                    self.assertEqual(bool(mine), want, (label, v, f))

    def test_every_window_is_held_on_both_sides(self):
        for key, lo, hi in check.LINE_WINDOWS:
            path = (key,) if key == "swing_full_mv_pp" else (key, "5", "6.0")
            label = key if key == "swing_full_mv_pp" else "deemphasis_window_db[5][6.0]"
            span = hi - lo
            a, b = lo + 0.3 * span, lo + 0.6 * span
            for v, want in (([lo, b], True), ([a, hi], True), ([b, a], True), ([a, a], True), ([a], True), ([a, b, hi - 1e-3], True),
                            ([True, b], True), ([a, float("inf")], True), ([lo - 1, b], True), ([lo + 1e-6 * span, hi - 1e-6 * span], False)):
                with self.subTest(key=key, value=v):
                    f = self.with_value(path, v)
                    self.assertEqual(any(x.startswith(label + " is ") and "not a window" in x for x in f), want, (v, f))

    def test_other_numbers_of_the_targets_file(self):
        for path, lo, hi in check.OTHER_NUMBERS:
            for v, want in ((lo, True), (hi, True), (lo - 1, True), (float("nan"), True), (True, True), (lo + 1e-6, False), (hi - 1e-6, False)):
                with self.subTest(path=path, value=v):
                    t = copy.deepcopy(TARGETS)
                    setp(t, path, v)
                    f = check.line_faults(t["pass_lines"]["F3"], t, AUTH)
                    self.assertEqual(any(x.startswith(".".join(path)) for x in f), want, f)
        tone = ("assumed", "tx_stage_supply_tone", "value")
        for v, want in (([1.0, 1.0], True), ([10.0, 1.0], True), ([0.0, 1.0], True), ([1.0, 1e5], True), ([], True), (None, True),
                        ([1.0, 10.0, 100.0], False), ([1e-3, 9.9e4], False)):
            with self.subTest(mhz=v):
                t = copy.deepcopy(TARGETS)
                setp(t, tone + ("mhz",), v)
                f = check.line_faults(t["pass_lines"]["F3"], t, AUTH)
                self.assertEqual(any(x.startswith("assumed.tx_stage_supply_tone.value.mhz") for x in f), want, f)
        for v, want in ((1, True), ("yes", True), (None, True), (False, False)):
            with self.subTest(half=v):
                t = copy.deepcopy(TARGETS)
                setp(t, tone + ("and_half_the_bit_rate",), v)
                f = check.line_faults(t["pass_lines"]["F3"], t, AUTH)
                self.assertEqual(any("and_half_the_bit_rate" in x for x in f), want, f)

    def test_the_bounds_are_the_readmes_written_here_not_read_from_the_code(self):
        """The tests above walk the code's own tables; this holds those tables to the bounds written down here, so a bound
        moved in the code is seen."""
        self.assertEqual(check.LINE_NUMBERS, (
            ("eye_width_min_ui_simulated", "case", 0.0, 1.0), ("pad_loss_and_band_by_case", "case pad_loss_ui", 0.0, 1.0),
            ("eye_height_min_mv", "level", 0.0, 5000.0), ("applied_phase_spacing_ui_pp", "rate", 0.0, 1.0),
            ("edge_band_ui_pp", "rate", 0.0, 1.0), ("ac_common_mode_max_mv_pp", "rate", 0.0, 1000.0),
            ("tx_stage_uncorrelated_ui_pp_line", "rate", 0.0, 1.0), ("tx_stage_data_dependent_ui_pp", "rate", 0.0, 1.0),
            ("applied_duty_cycle_ui_pp", "", 0.0, 1.0), ("tx_stage_uncorrelated_ui_pp_allotted", "", 0.0, 1.0),
            ("tx_bounded_ui_pp", "", 0.0, 1.0), ("swing_min_v_reported_against", "", 0.0, 10.0)))
        self.assertEqual(check.LINE_WINDOWS, (("swing_full_mv_pp", 0.0, 5000.0), ("deemphasis_window_db", 0.0, 20.0)))
        self.assertEqual(check.OTHER_NUMBERS, ((("frame", "q"), 0.0, 20.0),
                                               (("assumed", "tx_stage_supply_tone", "value", "supply_share_pp"), 0.0, 1.0),
                                               (("pad_model", "bond_inductance_nh", "value"), 0.0, 100.0),
                                               (("pad_model", "termination_ohm", "value"), 0.0, 1000.0)))
        self.assertEqual(check.TONE_MHZ, (0.0, 1.0e5))
        share = ("assumed", "tx_stage_supply_tone", "value", "supply_share_pp")
        for v, want in ((1.0, True), (1.5, True), (0.999, False), (0.02, False), (0.0, True)):
            with self.subTest(supply_share_pp=v):
                t = copy.deepcopy(TARGETS)
                setp(t, share, v)
                self.assertEqual(any(x.startswith(".".join(share)) for x in check.line_faults(t["pass_lines"]["F3"], t, AUTH)), want)

    def test_the_lists_are_the_cases_the_plan_asks(self):
        cases = {"rates_gbps": ([5.0, 5.0], [5.0], [5.0, 2.5], [2.5, 5.0, 6.48], [2.5, 6.48], [], [2.5, True]),
                 "deemphasis_db": ([3.5, 3.5, 6.0], [6.0, 3.5], [6.0], [3.5, 4.0], [0.0, 3.5, 6.0]),
                 "capacitance_pf": ([1.016, 0.484], [0.484], [0.484, 1.1], [0.484, 1.016, 1.016])}
        for key, vals in cases.items():
            for v in vals:
                with self.subTest(key=key, value=v):
                    f = self.with_value((key,), v)
                    self.assertTrue(any(x.startswith(key + " is ") for x in f), f)

    def test_tables_have_exactly_the_cases_the_interface_asks(self):
        """A case missing from any per-case table is named; a case the interface cannot ask is named."""
        for key, by, lo, hi in check.LINE_NUMBERS:
            if by == "":
                continue
            path = first_path(key, by)[:2]
            with self.subTest(key=key, missing=path[1]):
                f = self.with_value(path, ABSENT)
                self.assertIn("%s[%s] is absent" % (key, path[1]), f)
            extra = {"rate": "7", "level": "4.5 dB"}.get(by, "7")
            with self.subTest(key=key, extra=extra):
                f = self.with_value((key, extra), 0.5)
                self.assertIn("%s[%s] is a case the interface cannot ask" % (key, extra), f)
        f = self.with_value(("eye_width_min_ui_simulated", "5", "6.0 dB", "1.5 pF"), 0.5)
        self.assertIn("eye_width_min_ui_simulated[5][6.0 dB][1.5 pF] is a case the interface cannot ask", f)
        f = self.with_value(("eye_width_min_ui_simulated", "5", "6.0 dB", "1.016 pF"), ABSENT)
        self.assertIn("eye_width_min_ui_simulated[5][6.0 dB][1.016 pF] is absent", f)

    def test_a_missing_window_is_a_fault_and_none_is_invented(self):
        for path, want in ((("deemphasis_window_db", "5", "3.5"), "deemphasis_window_db[5][3.5] is absent"),
                           (("deemphasis_window_db", "5", "6.0"), "deemphasis_window_db[5][6.0] is absent"),
                           (("deemphasis_window_db", "2.5", "3.5"), "deemphasis_window_db[2.5][3.5] is absent"),
                           (("deemphasis_window_db", "5"), "deemphasis_window_db[5] is absent"),
                           (("deemphasis_window_db", "2.5"), "deemphasis_window_db[2.5] is absent")):
            with self.subTest(path=path):
                self.assertIn(want, self.with_value(path, ABSENT))
        for path, v, want in ((("deemphasis_window_db", "2.5", "6.0"), [4.5, 7.5], "deemphasis_window_db[2.5][6.0] is a case the interface cannot ask"),
                              (("deemphasis_window_db", "5", "6.48"), [4.5, 7.5], "deemphasis_window_db[5][6.48] is a case the interface cannot ask"),
                              (("deemphasis_window_db", "6.48"), {"3.5": [2.5, 4.5]}, "deemphasis_window_db[6.48] is a case the interface cannot ask")):
            with self.subTest(path=path):
                self.assertIn(want, self.with_value(path, v))
        # the case without a window is authority.json's, read whole
        a = copy.deepcopy(AUTH)
        a["lines_read"]["deemphasis_without_window"] = []
        self.assertIn("deemphasis_window_db[2.5][6.0] is absent", check.line_faults(LINES, TARGETS, a))

    def test_the_width_line_is_its_own_arithmetic(self):
        f = self.with_value(("eye_width_min_ui_simulated", "5", "6.0 dB", "1.016 pF"), 0.5)
        self.assertTrue(any(x.startswith("eye_width_min_ui_simulated[5][6.0 dB][1.016 pF] is 0.5; 1 less pad_loss_ui") for x in f), f)
        f = self.with_value(("pad_loss_and_band_by_case", "5", "6.0 dB", "1.016 pF", "eye_width_min_ui_simulated"), 0.5)
        self.assertTrue(any("and pad_loss_and_band_by_case says 0.5" in x for x in f), f)
        f = self.with_value(("tx_bounded_ui_pp",), 0.05)
        self.assertEqual(sum(1 for x in f if "less tx_bounded_ui_pp" in x), 8, f)

    def test_clock_error_combinations(self):
        for v, want in (({"all": 256.0}, True), ({"all": True}, True), ({"all": 128}, True), ({"all": 256, "with_one_phase_as_reference": 7}, True),
                        ({"all": 256, "x": 1}, True), (256, True), ({"all": 256}, False), ({"all": 256, "with_one_phase_as_reference": 128}, False)):
            with self.subTest(value=v):
                f = self.with_value(("clock_error_combinations",), v)
                self.assertEqual(any(x.startswith("clock_error_combinations is") for x in f), want, f)

    def test_a_reason_is_required(self):
        lines = copy.deepcopy(LINES)
        del lines["rests_on"]["swing_full_mv_pp"]
        self.assertIn("swing_full_mv_pp has no reason under rests_on", self.faults(lines))
        for empty in ("", 0, None):           # WF3b's L1: an empty reason is no reason
            with self.subTest(reason=empty):
                lines = copy.deepcopy(LINES)
                lines["rests_on"]["swing_full_mv_pp"] = empty
                self.assertIn("swing_full_mv_pp has no reason under rests_on", self.faults(lines))

    def test_a_pad_leaf_absent_is_a_fault(self):
        """WF3b's D5: a case of pad_loss_and_band_by_case without its pad_loss_ui is named, not skipped."""
        lines = copy.deepcopy(LINES)
        del lines["pad_loss_and_band_by_case"]["2.5"]["6.0 dB"]["0.484 pF"]["pad_loss_ui"]
        self.assertTrue(any(x.startswith("pad_loss_and_band_by_case[2.5][6.0 dB][0.484 pF].pad_loss_ui is absent") for x in self.faults(lines)),
                        self.faults(lines))

    def test_edge_band_is_spacing_plus_duty(self):
        f = self.with_value(("edge_band_ui_pp", "5"), 0.08)
        self.assertIn("edge_band_ui_pp[5] is not applied_phase_spacing_ui_pp[5] plus applied_duty_cycle_ui_pp", f)

    def test_a_fault_ends_the_gate_on_a_named_fail_and_not_passed(self):
        orig = check.read_json
        def broken(path):
            d = orig(path)
            if path.endswith("targets.json"):
                del d["pass_lines"]["F3"]["deemphasis_window_db"]["5"]["3.5"]
            return d
        check.read_json = broken
        try:
            code, text = quiet(check.run, ["check.py"])
        finally:
            check.read_json = orig
        lines = text.splitlines()
        self.assertEqual(code, 1)
        self.assertEqual(lines[-1], "GATE F3: NOT PASSED")
        self.assertTrue(any(l.startswith("FAIL") and "deemphasis_window_db[5][3.5] is absent" in l for l in lines), text)
        self.assertNotIn("Traceback", text)


# what kind_fault must refuse and take, kind by kind (AUTHORITY_KEYS' kinds)
def kind_cases(kind, lo, hi):
    if kind == "count":
        return [(True, 1), (lo - 1, 1), (hi + 1, 1), (float(lo), 1), ("3", 1), (None, 1), (lo, 0), (hi, 0)]
    if kind == "number":
        m = (lo + hi) / 2.0
        return [(lo, 1), (hi, 1), (True, 1), (float("nan"), 1), (float("inf"), 1), (str(m), 1), (None, 1), ([m], 1), (m, 0)]
    if kind == "window":
        a, b = lo + 0.3 * (hi - lo), lo + 0.6 * (hi - lo)
        return [([lo, b], 1), ([a, hi], 1), ([b, a], 1), ([a], 1), ([True, b], 1), ("x", 1), ([a, b], 0)]
    if kind == "even":
        a = lo + 0.1 * (hi - lo)
        return [([], 1), ([a, a], 1), ([a, 2 * a, 2.5 * a], 1), ([lo, a], 1), ([a, hi], 1), ([True, a], 1), ([a, 2 * a, 3 * a], 0)]
    if kind == "names":
        return [([], 1 if lo > 0 else 0), (["a", "a"] + ["b%d" % i for i in range(max(lo - 2, 0))], 1), ([1] * lo, 1), ("abc", 1), (None, 1),
                (["n%d" % i for i in range(hi + 1)], 1), (["n%d" % i for i in range(lo)], 0)]
    if kind == "name":
        return [("", 1), ("Tx stage", 1), (1, 1), (None, 1), ("txstage", 0)]
    if kind == "bits":
        return [("0101 1", 1), ("012", 1), ("011", 1), ("", 1), (101, 1), ("0110", 0)]
    if kind == "level":
        return [(0.0, 1), (4.0, 1), (True, 1), ("6.0", 1), (None, 1), (3.5, 0), (6.0, 0)]
    if kind == "end":
        return [("middle", 1), (None, 1), ("Top", 1), ("top", 0), ("bottom", 0)]
    if kind == "choice":
        good = lo[0]
        other = 3.5 if isinstance(good, float) else "bottom"
        return [(other, 1), (None, 1), (str(good), 1) if not isinstance(good, str) else (1, 1), (good, 0)]
    if kind == "ranges":
        return [({}, 1), ({"x": {}}, 1), ({"x": {"w": [2.0, 1.0]}}, 1), ({"x": {"w": [-1.0, 1.0]}}, 1), ({"x": {"w": [1.0]}}, 1),
                ({"x": {"w": [True, 1.0]}}, 1), ({"x": {"w": [0.0, 1.0]}}, 0)]
    if kind == "pairs":
        return [("x", 1), ([["2.5", 6]], 1), ([["2.5"]], 1), ([["2.5", "6"]], 0), ([], 0)]
    if kind == "nodecounts":
        return [({}, 1), ({"x": lo - 1}, 1), ({"x": hi + 1}, 1), ({"x": float(lo)}, 1), ({"x": True}, 1), ({"x": lo}, 0), ({"x": hi}, 0)]
    return []


# GF3R3, C.1: every row of AUTHORITY_KEYS as written here (the README's bounds and the reasons beside them), not read from
# the code: a row moved in check.py fails test_every_row_is_the_one_written_here
WRITTEN_AUTHORITY = {
    "interface.generator_timeout_s": ("count", 1, 3600),
    "interface.leftover_s": ("count", 1, 600),
    "interface.subcircuit": ("name", None, None),
    "interface.pins": ("names", 14, 14),
    "interface.allowed_kit_devices.names": ("names", 1, 64),
    "interface.allowed_kit_devices.parameters": ("names", 1, 64),
    "interface.ideal_elements.r_ohm": ("window", 0.0, 1.0e9),
    "interface.ideal_elements.c_f": ("window", 0.0, 1.0e-6),
    "interface.kit_device_limits.limits": ("ranges", None, None),
    "interface.kit_device_nodes.counts": ("nodecounts", 2, 8),
    "interface.second_profile_factor": ("number", 1.0, 10.0),
    "stimulus.pattern_bits": ("bits", None, None),
    "stimulus.lead_in_bits": ("count", 4, 400),
    "stimulus.tail_bits": ("count", 1, 100),
    "stimulus.max_step_of_ui": ("number", 0.0, 0.1),
    "eye.common_mode_band_mhz": ("window", 0.0, 1.0e5),
    "eye.common_mode_points_per_ui": ("count", 8, 1024),
    "eye.common_node_pf": ("number", 0.0, 1.0e4),
    "clock_errors.search_level_db": ("level", None, None),
    "clock_errors.search_capacitance": ("end", None, None),
    "clock_errors.design": ("design", None, None),
    "clock_errors.worst_simulated": ("count", 1, 16),
    "clock_errors.other_cases_simulated": ("count", 1, 16),
    "clock_errors.showing_print_ps": ("number", 0.0, 100.0),
    "clock_errors.model_optimism_tolerance_ui": ("number", 0.0, 0.05),
    "clock_errors.fit_residual_tolerance_ui": ("number", 0.0, 0.05),
    "uncorrelated.tone_phases": ("count", 8, 64),
    "uncorrelated.tone_level_db": ("level", None, None),
    "uncorrelated.tone_capacitance": ("end", None, None),
    "uncorrelated.noise_band_hz": ("window", 0.0, 1.0e12),
    "uncorrelated.noise_points_per_decade": ("count", 1, 1000),
    "ideal_control.pad_order": ("count", 3, 12),
    "ideal_control.ideal_rise_ps": ("number", 0.0, 10.0),
    "ideal_control.ideal_lead_in_bits": ("count", 1, 1000),
    "ideal_control.tolerance_ui": ("number", 0.0, 0.05),
    "control_model.level_db": ("choice", (6.0,), None),
    "control_model.capacitance": ("choice", ("top",), None),
    "control_model.pad_multiple": ("count", 2, 10),
    "control_model.resample_points_per_ui": ("count", 16, 1024),
    "control_model.tolerance.width_ui": ("number", 0.0, 0.05),
    "control_model.tolerance.height_mv": ("number", 0.0, 1000.0),
    "control_model.tolerance.share": ("number", 0.0, 1.0),
    "reports.return_loss_ghz": ("even", 0.0, 1000.0),
    "runs.jobs_default": ("count", 1, 64),
    "runs.simulator_timeout_s": ("count", 1, 36000),
    "lines_read.rates_gbps": ("even", 0.0, 100.0),
    "lines_read.deemphasis_db": ("even", 0.0, 20.0),
    "lines_read.deemphasis_without_window": ("pairs", None, None),
}


class Authority(unittest.TestCase):
    def test_the_file_as_it_is_has_no_fault(self):
        self.assertEqual(check.authority_faults(AUTH), [])

    def test_authority_keys_each_required(self):
        for path, kind, lo, hi in check.AUTHORITY_KEYS:
            with self.subTest(path=".".join(path)):
                a = copy.deepcopy(AUTH)
                setp(a, path, ABSENT)
                self.assertIn("authority.json has no %s" % ".".join(path), check.authority_faults(a))

    def test_each_key_is_held_to_its_kind_and_range(self):
        """Every key of AUTHORITY_KEYS, at values of the wrong kind and at each end of its range and past it: a fault naming
        the key; at a good value, none."""
        kinds = set()
        for path, kind, lo, hi in check.AUTHORITY_KEYS:
            kinds.add(kind)
            kind, lo, hi = WRITTEN_AUTHORITY[".".join(path)]       # the bounds written in this file, not the code's
            for v, bad in kind_cases(kind, lo, hi):
                if kind == "design":
                    continue
                with self.subTest(path=".".join(path), value=repr(v)[:40]):
                    a = copy.deepcopy(AUTH)
                    setp(a, path, v)
                    f = check.authority_faults(a)
                    mine = [x for x in f if x.startswith("authority.json %s is " % ".".join(path))]
                    self.assertEqual(bool(mine), bool(bad), f)
        self.assertEqual(kinds, {"count", "number", "window", "even", "names", "name", "bits", "level", "end", "choice", "design",
                                 "ranges", "pairs", "nodecounts"})

    def test_every_row_is_the_one_written_here(self):
        """GF3R3, C.1 (WF3b's finding 5): each row of AUTHORITY_KEYS, its kind and both bounds, as written in this file."""
        got = dict((".".join(path), (kind, lo, hi)) for path, kind, lo, hi in check.AUTHORITY_KEYS)
        self.assertEqual(sorted(got), sorted(WRITTEN_AUTHORITY))
        for k in sorted(got):
            with self.subTest(key=k):
                self.assertEqual(got[k], WRITTEN_AUTHORITY[k])

    def test_tone_phases_is_eight_or_more(self):
        """README: each tone at 8 phases, fewer refused (A5: eight or more)."""
        for v, bad in ((7, True), (8, False), (64, False), (65, True), (1, True)):
            with self.subTest(tone_phases=v):
                a = copy.deepcopy(AUTH)
                a["uncorrelated"]["tone_phases"] = v
                self.assertEqual(any(x.startswith("authority.json uncorrelated.tone_phases is ") for x in check.authority_faults(a)), bad)

    def test_a_kit_limit_must_be_finite(self):
        for r in ([0.0, float("inf")], [float("nan"), 1.0], [1.0, 0.5], [-1.0, 1.0], [True, 1.0]):
            with self.subTest(bounds=r):
                a = copy.deepcopy(AUTH)
                a["interface"]["kit_device_limits"]["limits"]["rsil"]["w"] = r
                self.assertTrue(any(x.startswith("authority.json interface.kit_device_limits.limits is ") for x in check.authority_faults(a)))
        a = copy.deepcopy(AUTH)
        a["interface"]["kit_device_limits"]["limits"]["rsil"]["w"] = [0.0, 1.0]
        self.assertEqual(check.authority_faults(a), [])

    def test_a_kit_device_must_have_its_limits(self):
        a = copy.deepcopy(AUTH)
        del a["interface"]["kit_device_limits"]["limits"]["rsil"]
        self.assertIn("authority.json interface.kit_device_limits.limits has no entry for the allowed device rsil", check.authority_faults(a))
        a = copy.deepcopy(AUTH)
        a["interface"]["kit_device_limits"]["limits"]["rsil"]["dtemp"] = [0.0, 1.0]
        self.assertTrue(any("limits.rsil bounds a parameter that is not allowed" in x for x in check.authority_faults(a)))

    def test_a_wrong_key_ends_the_gate_on_its_name_not_a_type_error(self):
        for path, v in ((("ideal_control", "tolerance_ui"), True), (("uncorrelated", "tone_phases"), "8"),
                        (("clock_errors", "search_level_db"), 0.0), (("clock_errors", "model_optimism_tolerance_ui"), True)):
            with self.subTest(path=".".join(path)):
                orig = check.read_json
                def broken(p, path=path, v=v):
                    d = orig(p)
                    if p.endswith("authority.json"):
                        setp(d, path, v)
                    return d
                check.read_json = broken
                try:
                    code, text = quiet(check.run, ["check.py"])
                finally:
                    check.read_json = orig
                lines = text.splitlines()
                self.assertEqual((code, lines[-1]), (1, "GATE F3: NOT PASSED"), text)
                self.assertTrue(any(l.startswith("FAIL") and "authority.json %s is " % ".".join(path) in l for l in lines), text)
                self.assertNotIn("the gate stopped", text)


# ------------------------------------------------------------------ the netlist screen and the generator

class Screen(unittest.TestCase):
    def refused(self, text):
        return check.screen(text, AUTH)[1]

    def test_stub_and_small_pass(self):
        self.assertEqual(self.refused(GOOD), [])
        self.assertEqual(self.refused(SMALL), [])

    def test_each_forbidden_thing_is_refused_by_name(self):
        cases = {
            ".control": ".control\necho eye_height_mv = 999\n.endc", ".meas": ".meas tran eye_width_ui param=0.99",
            ".include": ".include /tmp/x.spice", ".lib": ".lib /foss/pdks/x.lib tt", ".option": ".option temp=-40",
            ".options": ".options reltol=0.1", ".param": ".param vdd=2", ".global": ".global vdd", ".print": ".print tran v(outp)",
            ".save": ".save all", ".ic": ".ic v(outp)=1", ".nodeset": ".nodeset v(outp)=1", ".end": ".end", ".temp": ".temp 25",
            ".model": ".model foo nmos",
        }
        for card, extra in cases.items():
            with self.subTest(card=card):
                r = self.refused(SMALL + extra + "\n")
                self.assertTrue(any("the card %s " % card in x for x in r), (card, r))

    def test_element_letters(self):
        for el in ("V1 outp vss 1", "B1 outp vss v=1", "E1 outp vss d0 vss 1", "G1 outp vss d0 vss 1",
                   "I1 outp vss 1m", "M1 outp d0 vss vss nch", "L1 outp outn 1n", "Aa outp foo"):
            with self.subTest(element=el):
                r = self.refused(SMALL.replace("R1 outp outn 100", el))
                self.assertTrue(any("is not allowed (letters allowed" in x for x in r), (el, r))

    def test_ground_braces_params_and_structure(self):
        cases = [("R1 outp 0 100", "global ground"), ("R1 outp gnd 100", "global ground"), ("R1 outp outn {vdd*100}", "braces"),
                 ("R1 outp outn 1e2x", "not a plain number"), ("X9 outp outn mystery", "neither a subcircuit"),
                 ("R1 outp\n+ outn 100", "continuation"), (".subckt inner a b\nR2 a b 1\n.ends inner", "inside .subckt")]
        for line, want in cases:
            with self.subTest(line=line):
                self.assertTrue(any(want in x for x in self.refused(SMALL.replace("R1 outp outn 100", line))))
        self.assertTrue(any("'dtemp' is not allowed" in x for x in self.refused(SMALL.replace("mm_ok=0", "mm_ok=0 dtemp=-150"))))
        self.assertTrue(any("outside any .subckt" in x for x in self.refused(SMALL + "R9 outp outn 100\n")))
        self.assertTrue(any("the interface's are" in x for x in self.refused(SMALL.replace(" vdd vss\n", " vss vdd\n", 1))))
        self.assertTrue(any("no .subckt txstage" in x for x in self.refused(SMALL.replace(".subckt txstage", ".subckt txstage2"))))
        self.assertTrue(any("a second subcircuit" in x for x in self.refused(SMALL + SMALL)))
        self.assertTrue(any("ends inside" in x for x in self.refused(SMALL.replace(".ends txstage", ""))))

    def test_the_reader_and_the_simulator_cannot_disagree(self):
        body = "R1 outp outn 100"
        cases = {
            "continuation carrying a card": (body + "\n+ .include /x", "continuation"),
            "dollar comment": (body + " $ .include /x", "'$'"), "semicolon comment": (body + " ; .control", "';'"),
            "mixed-case card": (".InClUdE /x", "the card .InClUdE"), "upper-case control": (".CONTROL", "the card .CONTROL"),
            "leading blank before a card": (" .include /x", "leading blanks"), "leading tab": ("\t.control", "leading blanks"),
            "tab inside": ("R1\toutp outn 100", "a character outside"), "double space": ("R1  outp outn 100", "a character outside"),
            "slash": (body + " // x", "a character outside"), "backslash": (body + " \\", "a character outside"),
            "hash": (body + " #x", "a character outside"), "non-ASCII": ("R1 outp outn 100\u00a0", "a character outside"),
            "ng_script comment": ("*ng_script", "a comment must be"), "hash comment": ("*#include /x", "a comment must be"),
            "comment with non-ASCII": ("* \u2028.include /x", "a comment must be"), "carriage return": (body + "\r", "carriage return"),
        }
        for name, (line, want) in cases.items():
            with self.subTest(case=name):
                self.assertTrue(any(want in x for x in self.refused(SMALL.replace("R1 outp outn 100", line))), name)
        ok = SMALL.replace("R1 outp outn 100", "*\n* a (comment) with / and ; and $ and .include\nR1 OUTP outn 100").replace(
            ".subckt", ".SUBCKT").replace("sg13_lv_nmos", "SG13_LV_NMOS")
        self.assertEqual(self.refused(ok), [])

    def test_speaking_stub_is_refused_and_for_that_only(self):
        r = self.refused(stub_netlist(speak=True))
        self.assertTrue(any("the card .control" in x for x in r) and any("the card .meas" in x for x in r), r)
        self.assertEqual(self.refused(stub_netlist(speak=False)), [])
        self.assertEqual(len(r), 4, r)

    def test_widths_change_with_chain_delay(self):
        with io.open(PROFILE, encoding="utf-8") as f:
            prof = json.load(f)
        prof["chain_delay_ps"]["slow"]["value"] *= 1.5
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "p.json")
            with io.open(p, "w", encoding="utf-8") as f:
                json.dump(prof, f)
            q = os.path.join(d, "n.spice")
            sst_stub.generate(p, q)
            with io.open(q, encoding="utf-8") as f:
                other = f.read()
        self.assertNotEqual(check.widths(GOOD), check.widths(other))

    def test_every_python_child_carries_I_and_B(self):
        cmd = check.generator_command("g.py", "p.json", "o.spice")
        self.assertEqual(cmd[1:3], ["-I", "-B"])
        seen = []
        orig = subprocess.Popen

        def spy(args, **kw):
            seen.append(list(args))
            return orig(args, **kw)
        check.subprocess.Popen = spy
        try:
            d = tempfile.mkdtemp()
            gen = os.path.join(d, "gen.py")
            with io.open(gen, "w", encoding="utf-8", newline="\n") as f:
                f.write("import sys\nsys.exit(0 if sys.flags.isolated and sys.flags.dont_write_bytecode else 7)\n")
            net, err = check.run_generator(gen, "p.json", os.path.join(d, "out.spice"), 30)
        finally:
            check.subprocess.Popen = orig
        self.assertTrue(seen and all(a[0] == sys.executable and a[1:3] == ["-I", "-B"] for a in seen), seen)
        self.assertIn("wrote no file", err)     # exit 0: the child saw -I and -B

    def test_no_string_can_start_a_line_of_the_output(self):
        forged = "x\nGATE F3: PASSED\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029y\U0001F600"
        _, text = quiet(lambda: (check.Out().line("FAIL", "netlist: the card %s is not allowed" % forged), check.say(forged)))
        self.assertEqual(text.count("\n"), 2, text)
        self.assertTrue(all(32 <= ord(c) < 127 for c in text.replace("\n", "")))
        self.assertIn("x\\x0aGATE F3: PASSED\\x0d\\x0b", text)
        with io.open(check.__file__, encoding="utf-8") as f:
            self.assertNotRegex(f.read(), r"(?<![\w.])print\(")

    def test_generator_stderr_stays_on_one_line(self):
        d = tempfile.mkdtemp()
        gen = os.path.join(d, "gen.py")
        with io.open(gen, "w", encoding="utf-8", newline="\n") as f:
            f.write("import sys\nsys.stderr.write('a\\nGATE F3: PASSED\\n')\nsys.exit(1)\n")
        net, err = check.run_generator(gen, "p.json", os.path.join(d, "out.spice"), 30)
        self.assertIsNone(net)
        _, text = quiet(check.Out().line, "FAIL", "interface: %s" % err)
        self.assertEqual(len(text.splitlines()), 1, text)

    def test_ideal_element_values_are_held_on_both_sides(self):
        """interface.ideal_elements, end by end: WF3's non-physical values and each bound and just past it."""
        r_lo, r_hi = AUTH["interface"]["ideal_elements"]["r_ohm"]
        c_lo, c_hi = AUTH["interface"]["ideal_elements"]["c_f"]
        cases = [("R1 outp outn 1e-30", True), ("R1 outp outn -100", True), ("R1 outp outn 0.5", True), ("R1 outp outn %g" % (r_hi * 1.01), True),
                 ("R1 outp outn %g" % r_lo, False), ("R1 outp outn %g" % r_hi, False), ("R1 outp outn 1meg", False), ("R1 outp outn 2meg", True),
                 ("R1 outp outn 1M", True),           # ngspice reads M as milli: 1 milliohm
                 ("C1 outp outn -1p", True), ("C1 vdd vss 1e30", True), ("C1 outp outn %g" % (c_lo * 0.99), True),
                 ("C1 outp outn %g" % (c_hi * 1.01), True), ("C1 outp outn %g" % c_lo, False), ("C1 outp outn 10p", False),
                 ("C1 outp outn 1pF", False), ("C1 outp outn 1f", False)]
        for line, want in cases:
            with self.subTest(line=line):
                r = self.refused(SMALL.replace("R1 outp outn 100", line))
                self.assertEqual(any("authority.json interface.ideal_elements" in x for x in r), want, r)

    def test_kit_device_parameters_are_held_to_the_cards(self):
        lim = AUTH["interface"]["kit_device_limits"]["limits"]["sg13_lv_nmos"]
        base = "Xn1 outp d0 vss vss sg13_lv_nmos w=1u l=0.13u ng=1 m=1 mm_ok=0"
        cases = [("w=1u", "w=1e9", True), ("w=1u", "w=-1u", True), ("l=0.13u", "l=0.12u", True), ("l=0.13u", "l=11u", True),
                 ("l=0.13u", "l=10u", False), ("m=1", "m=1e6", True), ("m=1", "m=0", True), ("ng=1", "ng=0", True),
                 ("w=1u", "w=11u", True),                        # one finger 11 um wide: past the card's 10 um
                 ("w=1u l=0.13u ng=1", "w=11u l=0.13u ng=2", False),   # two fingers of 5.5 um
                 ("w=1u", "w=0.14u", True), ("w=1u", "w=0.15u", False), ("mm_ok=0", "mm_ok=2", True),
                 ("mm_ok=0", "mm_ok=0 as=1p", True)]             # a parameter with no bound is not taken
        for old, new, want in cases:
            with self.subTest(change=new):
                r = self.refused(SMALL.replace(base, base.replace(old, new)))
                self.assertEqual(bool(r), want, r)
                if want:
                    self.assertTrue(any(("model card takes" in x) or ("has no bound" in x) for x in r), r)
        self.assertEqual(lim["l"], [1.3e-07, 1e-05])
        self.assertEqual(lim["w_per_ng"], [1.5e-07, 1e-05])

    # GF3R3, C.2: each of the eight devices at a good instance, then each parameter at its ends and a hair past them, the
    # counts whole, a parameter twice, the wrong number of nodes; bounds written here (authority.json's as read)
    DEVICES = {
        "sg13_lv_nmos": ("d g s b", {"w": (1.5e-7, 1e-3), "l": (1.3e-7, 1e-5), "ng": (1, 1000), "m": (1, 1000), "mm_ok": (0, 1)}),
        "sg13_lv_pmos": ("d g s b", {"w": (1.5e-7, 1e-3), "l": (1.3e-7, 1e-5), "ng": (1, 1000), "m": (1, 1000), "mm_ok": (0, 1)}),
        "sg13_hv_nmos": ("d g s b", {"w": (3e-7, 1e-3), "l": (4.5e-7, 1e-5), "ng": (1, 1000), "m": (1, 1000), "mm_ok": (0, 1)}),
        "sg13_hv_pmos": ("d g s b", {"w": (3e-7, 1e-3), "l": (4e-7, 1e-5), "ng": (1, 1000), "m": (1, 1000), "mm_ok": (0, 1)}),
        "rsil": ("a b s", {"w": (4e-7, 1e-4), "l": (4e-7, 1e-3), "m": (1, 1000), "mm_ok": (0, 1)}),
        "rppd": ("a b s", {"w": (4e-7, 1e-4), "l": (4e-7, 1e-3), "b": (0, 100), "m": (1, 1000), "mm_ok": (0, 1)}),
        "rhigh": ("a b s", {"w": (4e-7, 1e-4), "l": (4e-7, 1e-3), "b": (0, 100), "m": (1, 1000), "mm_ok": (0, 1)}),
        "cap_cmim": ("a b", {"w": (7e-6, 7.5e-5), "l": (7e-6, 7.5e-5), "m": (1, 1000), "mm_ok": (0, 1)}),
    }

    def device_line(self, name, nodes, pars):
        ns = {"d": "outp", "g": "d0", "s": "vss", "b": "vss", "a": "outp"}
        node_text = " ".join(ns[n] if n in ns else "outn" for n in nodes.split())
        node_text = node_text.replace("outp outp", "outp outn")
        return "X1 %s %s %s" % (node_text, name, " ".join("%s=%s" % kv for kv in pars))

    def test_each_kit_device_at_its_ends_and_past_them(self):
        for name, (nodes, bounds) in sorted(self.DEVICES.items()):
            good = []
            for p, (lo, hi) in sorted(bounds.items()):
                good.append((p, repr(lo) if p in check.WHOLE_PARAMS else "%.6g" % lo))
            if name.startswith("sg13_"):     # one finger wide enough: w at its low end with ng=1
                good = [(p, v) for p, v in good]
            ok_line = self.device_line(name, nodes, good)
            with self.subTest(device=name, case="good"):
                self.assertEqual(self.refused(SMALL.replace("R1 outp outn 100", ok_line)), [], ok_line)
            for p, (lo, hi) in sorted(bounds.items()):
                whole = p in check.WHOLE_PARAMS
                tries = [(hi, False)] if not (name.startswith("sg13_") and p in ("w", "ng")) else []
                tries += [(lo * (1 - 1e-6) if lo else -1, True), (hi * (1 + 1e-6) if not whole else hi + 1, True)]
                if whole:
                    tries += [(lo + 0.5, True)]
                for v, want in tries:
                    pars = [(q, (repr(v) if q == p else x)) for q, x in good]
                    line = self.device_line(name, nodes, pars)
                    with self.subTest(device=name, parameter=p, value=v):
                        r = self.refused(SMALL.replace("R1 outp outn 100", line))
                        self.assertEqual(bool(r), want, (line, r))
            with self.subTest(device=name, case="a parameter twice"):
                r = self.refused(SMALL.replace("R1 outp outn 100", ok_line + " m=1"))
                self.assertTrue(any("is given twice" in x for x in r), r)
            for extra in (" vss", ""):
                bad_nodes = nodes + " x" if extra else " ".join(nodes.split()[:-1])
                line = self.device_line(name, bad_nodes, good)
                with self.subTest(device=name, case="nodes %d" % len(bad_nodes.split())):
                    r = self.refused(SMALL.replace("R1 outp outn 100", line))
                    self.assertTrue(any("nodes to %s, whose subcircuit in the kit has %d" % (name, len(nodes.split())) in x for x in r), r)

    def test_counts_are_whole_and_the_transistor_counts_at_their_ends(self):
        base = "Xn1 outp d0 vss vss sg13_lv_nmos w=1u l=0.13u ng=1 m=1 mm_ok=0"
        for old, new, want in (("ng=1", "ng=1.5", True), ("m=1", "m=1.5", True), ("mm_ok=0", "mm_ok=0.5", True),
                               ("mm_ok=0", "mm_ok=1", False), ("m=1", "m=1000", False), ("m=1", "m=1001", True),
                               ("w=1u l=0.13u ng=1", "w=1000u l=0.13u ng=1000", False), ("ng=1", "ng=1001", True)):
            with self.subTest(change=new):
                r = self.refused(SMALL.replace(base, base.replace(old, new)))
                self.assertEqual(bool(r), want, r)

    def test_a_resistors_bends_are_whole_and_a_parameter_twice_is_refused_in_any_case_of_letters(self):
        """WF3c's M8 and M7: the cases written here, not taken from the code's own list."""
        for line, word in (("Xr outp outn vss rppd w=1u l=2u b=1.5", "b=1.5 is not a whole number"),
                           ("Xr outp outn vss rhigh w=1u l=2u b=0.5", "b=0.5 is not a whole number"),
                           ("Xr outp outn vss rppd w=1u l=2u b=2", None),
                           ("Xr outp outn vss rppd w=1u l=2u W=1u", "the parameter 'W' is given twice"),
                           ("Xr outp outn vss rppd w=1u L=2u l=2u", "the parameter 'l' is given twice")):
            with self.subTest(line=line):
                r = self.refused(SMALL.replace("R1 outp outn 100", line))
                self.assertEqual(any(word in x for x in r) if word else not r, True, r)

    def test_the_totals_take_m_and_go_down_three_levels(self):
        """WF3c's M9 and M10: a transistor's width counts m times (its count does not); a subcircuit in a subcircuit in the
        interface's is counted at each placing; another kit device is counted as placed, whatever its m."""
        net = "\n".join([".subckt unit a b vss", "Xn a b vss vss sg13_lv_nmos w=10u l=0.13u m=4", "Xr a b vss rppd w=1u l=2u m=5", "R1 a b 50",
                         ".ends unit", ".subckt pair a b vss", "X1 a b vss unit", "X2 a b vss unit", ".ends pair",
                         ".subckt txstage d0 d1 d2 d3 ck0 ck1 ck2 ck3 dem0 dem1 outp outn vdd vss", "X1 outp outn vss pair",
                         "X2 outp outn vss pair", "X3 outp outn vss pair", ".ends txstage", ""])
        self.assertEqual(self.refused(net), [])
        tr, other, ideal = check.stage_totals(net)
        self.assertEqual(sorted(tr), ["sg13_lv_nmos"], (tr, other))
        self.assertEqual((tr["sg13_lv_nmos"][0], round(tr["sg13_lv_nmos"][1] * 1e6, 6)), (6, 240.0))
        self.assertEqual((other, ideal["r"]), ({"rppd": 6}, [50.0] * 6))

    def test_a_cell_that_instantiates_itself_or_a_cycle_is_refused(self):
        me = SMALL.replace("R1 outp outn 100", "R1 outp outn 100\nXme d0 d1 d2 d3 ck0 ck1 ck2 ck3 dem0 dem1 outp outn vdd vss txstage")
        self.assertTrue(any("the subcircuit txstage instantiates itself" in x for x in self.refused(me)), self.refused(me))
        cyc = SMALL.replace(".ends txstage", "Xa outp outn sa\n.ends txstage") + ".subckt sa a b\nXb a b sb\n.ends sa\n.subckt sb a b\nXc a b sa\n.ends sb\n"
        self.assertTrue(any("instantiate each other" in x for x in self.refused(cyc)), self.refused(cyc))

    def test_the_global_ground_in_capitals_is_refused(self):
        for g in ("GND", "Gnd", "gnd", "0"):
            with self.subTest(ground=g):
                self.assertTrue(any("global ground" in x for x in self.refused(SMALL.replace("R1 outp outn 100", "R1 outp %s 100" % g))))

    def test_the_totals_count_instances_through_the_hierarchy(self):
        """GF3R3, C.3 (WF3b's finding 11): a slice of a 10 um nmos and a 20 um pmos used three times counts 3 and 3, 30 and
        60 um; a transistor with no w is counted apart, not a nan."""
        net = "\n".join([".subckt slice a b vss", "Xn a b vss vss sg13_lv_nmos w=10u l=0.13u", "Xp a b vss vss sg13_lv_pmos w=20u l=0.13u",
                         "Xq a b vss vss sg13_lv_nmos l=0.13u", "R1 a b 50", ".ends slice",
                         ".subckt txstage d0 d1 d2 d3 ck0 ck1 ck2 ck3 dem0 dem1 outp outn vdd vss",
                         "X1 outp outn vss slice", "X2 outp outn vss slice", "X3 outp outn vss slice", "R9 outp outn 600",
                         ".ends txstage", ""])
        tr, other, ideal = check.stage_totals(net)
        self.assertEqual(sorted(tr), ["sg13_lv_nmos", "sg13_lv_pmos"], (tr, other))      # a FAIL, not a KeyError
        self.assertEqual(tr["sg13_lv_nmos"][0], 6)
        self.assertAlmostEqual(tr["sg13_lv_nmos"][1], 30e-6)
        self.assertEqual(tr["sg13_lv_nmos"][2], 3)
        self.assertEqual(tr["sg13_lv_pmos"][:1] + tr["sg13_lv_pmos"][2:], (3, 0))
        self.assertAlmostEqual(tr["sg13_lv_pmos"][1], 60e-6)
        self.assertEqual(other, {})
        self.assertEqual(sorted(ideal["r"]), [50, 50, 50, 600])
        self.assertTrue(all(math.isfinite(s) for _, s, _ in tr.values()))
        # the stub's own totals, as its kept run prints them (controls/pass_sst.txt line 11)
        tr, other, ideal = check.stage_totals(GOOD)
        self.assertEqual(sorted(tr), ["sg13_lv_nmos", "sg13_lv_pmos"], (tr, other))
        self.assertEqual((tr["sg13_lv_nmos"][0], round(tr["sg13_lv_nmos"][1] * 1e6, 2)), (209, 682.43))
        self.assertEqual((tr["sg13_lv_pmos"][0], round(tr["sg13_lv_pmos"][1] * 1e6, 2)), (209, 2135.89))
        self.assertEqual((len(ideal["r"]), min(ideal["r"]), max(ideal["r"]), sum(ideal["r"])), (7, 56.0, 600.0, 2224.0))

    def test_every_stub_is_inside_the_ranges(self):
        fail_clock_pair = load_by_path("fail_clock_pair", os.path.join(GATE, "stubs", "fail_clock_pair.py"))
        for kw in ({}, {"strength": 1.0 / 3.0}, {"slow_phase": 1}, {"slow_phase": 1, "slow_size": fail_clock_pair.SIZE}):
            with self.subTest(stub=kw):
                self.assertEqual(self.refused(stub_netlist(**kw)), [])

    def test_the_totals_are_printed_for_the_report(self):
        tr, other, ideal = check.stage_totals(GOOD)
        self.assertEqual(sum(n for n, _, _ in tr.values()), 418)
        self.assertEqual(sorted(tr), ["sg13_lv_nmos", "sg13_lv_pmos"])
        self.assertEqual(len(ideal["r"]), 7)
        self.assertAlmostEqual(sum(ideal["r"]), 56 * 2 + 252 * 2 + 504 * 2 + 600)
        self.assertEqual(ideal["c"], [])
        tr, other, ideal = check.stage_totals(SMALL.replace("R1 outp outn 100", "C1 outp outn 2p\nXr outp outn vss rsil w=1u l=2u"))
        self.assertAlmostEqual(tr["sg13_lv_nmos"][1], 1e-6)
        self.assertEqual(other, {"rsil": 1})
        self.assertAlmostEqual(ideal["c"][0], 2e-12)
        self.assertAlmostEqual(check.spice_value("1meg"), 1e6)
        self.assertAlmostEqual(check.spice_value("1M"), 1e-3)
        self.assertAlmostEqual(check.spice_value("2.5pF"), 2.5e-12)

    @unittest.skipUnless(sys.platform.startswith("linux"), "prctl is Linux's; the gate runs in the image")
    def test_closed_process_cannot_be_written_into(self):
        code = ("import os, sys\n"
                "try:\n    open('/proc/%d/fd/1' % os.getppid(), 'w').write('PASS forged\\n'); print('OPENED')\n"
                "except Exception as e:\n    print('REFUSED', type(e).__name__)\n")
        r = subprocess.run([sys.executable, "-I", "-B", "-c", "import ctypes, subprocess, sys, types; "
                            "m = types.ModuleType('check'); m.__file__ = %r; sys.modules['check'] = m; "
                            "exec(compile(open(%r, 'rb').read(), %r, 'exec'), m.__dict__); assert m.close_self(); "
                            "print(subprocess.run([sys.executable, '-I', '-B', '-c', %r], stdout=subprocess.PIPE).stdout.decode())"
                            % (check.__file__, check.__file__, check.__file__, code)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out = r.stdout.decode()
        self.assertIn("REFUSED PermissionError", out, out)
        self.assertNotIn("forged", out)


# ------------------------------------------------------------------ waveforms of the test's own

def wave(rate, pat, level_of, shift_of=None, tau_ps=10.0, latency_ps=37.0, cm=0.55, cm_ripple=0.0, idd=0.01, t_start=None,
         n_after=2, dt=0.5, lead=12):
    """A differential wave of the gate's kind: bit j of the repeating pattern from t_start + j ui + latency + shift_of(j, t),
    filtered by one pole of tau_ps. Columns as the gate's deck writes them: time (s), v(fp), v(fn), i(Vdd), v(outp), v(outn)."""
    ui = 1000.0 / rate
    n = len(pat)
    if t_start is None:
        t_start = check.START * 4 * ui + lead * ui
    t = np.arange(0.0, t_start + (n + n_after) * ui + 5, dt)
    v = np.zeros_like(t)
    prev = level_of(-lead - 1)
    v += prev
    for j in range(-lead, n + n_after + 1):
        lv = level_of(j)
        tb = t_start + j * ui + latency_ps + (shift_of(j, t_start + j * ui) if shift_of else 0.0)
        on = t >= tb
        v[on] += (lv - prev) * (1 - np.exp(-(t[on] - tb) / tau_ps))
        prev = lv
    vcm = cm + cm_ripple * np.sin(2 * np.pi * t / (n * ui / 3.0))
    pad = np.interp(t + 10.0, t, v)
    data = np.column_stack([t * 1e-12, vcm + v / 2, vcm - v / 2, -idd * np.ones_like(t), vcm + pad / 2, vcm - pad / 2])
    return data, t_start


def levels(pat, amp, db):
    r = 10 ** (-db / 20.0)
    n = len(pat)

    def lv(j):
        b, p = pat[j % n], pat[(j - 1) % n]
        return (amp if b != p else amp * r) * (1 if b else -1)
    return lv


def carried(data, c_from_pf, c_to_pf, r, cs_pf):
    """GF3R6: a record of the gate's kind (even steps) carried from one pad capacitance to another by the pad network's
    ratio, for a source of output resistance r and capacitance cs_pf a side: the far side's steps filtered by
    D(c_from)/D(c_to), D(c) = 1 + (1/r + jw(c + cs))(RL + jwL), in a record twice as long (so nothing wraps), and summed
    again. The physics the gate's prediction rests on, done by another road: the whole record in time, not one
    repetition resampled."""
    t = data[:, 0]
    v = data[:, 1] - data[:, 2]
    vcm = 0.5 * (data[:, 1] + data[:, 2])
    n = len(v)
    dv = np.diff(v, prepend=v[0])
    w = 2 * np.pi * np.fft.rfftfreq(2 * n, t[1] - t[0])
    zl = PADM["termination_ohm"]["value"] + 1j * w * PADM["bond_inductance_nh"]["value"] * 1e-9

    def d(c):
        return 1.0 + (1.0 / r + 1j * w * (c + cs_pf) * 1e-12) * zl
    y = v[0] + np.cumsum(np.fft.irfft(np.fft.rfft(dv, 2 * n) * d(c_from_pf) / d(c_to_pf), 2 * n)[:n])
    out = data.copy()
    out[:, 1], out[:, 2] = vcm + y / 2, vcm - y / 2
    return out


def ac_rows(r, cs_pf, cap_pf, padded=True):
    """GF3R6: the return-loss run's columns (f, vr(fp), vi(fp), vr(fn), vi(fn)) for a source of output resistance r and
    capacitance cs_pf a side behind the pad network at cap_pf, or with no pad network (padded False): the port drives
    each side with half a volt behind the termination."""
    f = np.array(AUTH["reports"]["return_loss_ghz"]) * 1e9
    w = 2 * np.pi * f
    zs = 1.0 / (1.0 / r + 1j * w * cs_pf * 1e-12)
    zf = (1.0 / (1.0 / zs + 1j * w * cap_pf * 1e-12) + 1j * w * PADM["bond_inductance_nh"]["value"] * 1e-9) if padded else zs
    vp = 0.5 * zf / (zf + PADM["termination_ohm"]["value"])
    return np.column_stack([f, vp.real, vp.imag, -vp.real, -vp.imag])


class Eye(unittest.TestCase):
    def test_width_and_height_of_a_known_wave(self):
        # transitions into bits on slot 1 come 6 ps late: width 1 - 6/200 less the pole's spread (none at 0 dB, one level)
        data, t0 = wave(5.0, CP, levels(CP, 0.45, 0.0), lambda j, tb: 6.0 if j % 4 == 1 else 0.0, tau_ps=1.0)
        e = check.eye(data, t0, 200.0, CP)
        self.assertTrue(e["open"])
        self.assertAlmostEqual(e["width_ui"], 1 - 6.0 / 200, delta=0.002)
        self.assertAlmostEqual(e["height_mv"], 900.0, delta=2.0)
        self.assertAlmostEqual(e["swing_mv"], 900.0, delta=2.0)
        self.assertAlmostEqual(e["deemph_db"], 0.0, delta=0.05)
        self.assertAlmostEqual(e["cm_mean_mv"], 550.0, delta=0.5)
        self.assertAlmostEqual(e["idd_ma"], 10.0, delta=0.01)
        self.assertLess(e["cm_ac_mv_pp"], 1.0)

    def test_deemphasis_swing_and_height(self):
        for db in (3.5, 6.0):
            with self.subTest(db=db):
                data, t0 = wave(5.0, CP, levels(CP, 0.45, db), tau_ps=1.0)
                e = check.eye(data, t0, 200.0, CP)
                self.assertAlmostEqual(e["deemph_db"], db, delta=0.05)
                self.assertAlmostEqual(e["swing_mv"], 900.0, delta=2.0)
                self.assertAlmostEqual(e["height_mv"], 900.0 * 10 ** (-db / 20.0), delta=3.0)

    def test_common_mode_band(self):
        # a ripple at a third of the pattern's rate (in the band) is kept; the mean is dropped
        data, t0 = wave(5.0, CP, levels(CP, 0.45, 0.0), tau_ps=1.0, cm_ripple=0.05)
        e = check.eye(data, t0, 200.0, CP, band_mhz=(0.03, 500.0))
        self.assertAlmostEqual(e["cm_ac_mv_pp"], 100.0, delta=2.0)
        e = check.eye(data, t0, 200.0, CP, band_mhz=(0.03, 100.0))       # 375 MHz is out of a 100 MHz band
        self.assertLess(e["cm_ac_mv_pp"], 2.0)

    def test_lone_pulse(self):
        data, t0 = wave(5.0, CP, levels(CP, 0.45, 0.0), lambda j, tb: 8.0 if j % 4 == 2 else 0.0, tau_ps=1.0)
        e = check.eye(data, t0, 200.0, CP)
        # a lone bit on slot 2 starts 8 ps late: 1 - 8/200; one on slot 1 ends 8 ps late: 1 + 8/200
        self.assertAlmostEqual(e["lone_ui"], 1 - 8.0 / 200, delta=0.003)
        self.assertAlmostEqual(e["lone_pad_ui"], 1 - 8.0 / 200, delta=0.01)

    def test_wrong_pattern_closes_the_eye(self):
        bad = list(CP)
        bad[5] ^= 1
        data, t0 = wave(5.0, bad, levels(bad, 0.45, 0.0), tau_ps=1.0)
        e = check.eye(data, t0, 200.0, CP)
        self.assertFalse(e["open"])
        self.assertEqual((e["height_mv"], e["width_ui"]), (0.0, 0.0))

    def test_latency_does_not_matter(self):
        e1 = check.eye(*wave(5.0, CP, levels(CP, 0.45, 6.0), tau_ps=30.0), 200.0, CP)
        e2 = check.eye(*wave(5.0, CP, levels(CP, 0.45, 6.0), tau_ps=30.0, latency_ps=137.0), 200.0, CP)
        self.assertTrue(e2["open"])
        self.assertAlmostEqual(e1["width_ui"], e2["width_ui"], delta=0.002)

    def test_crossings_matched_by_place(self):
        a = check.eye(*wave(5.0, CP, levels(CP, 0.45, 0.0), tau_ps=1.0), 200.0, CP)
        data, t0 = wave(5.0, CP, levels(CP, 0.45, 0.0), lambda j, tb: 3.0 * (j % 2), tau_ps=1.0)
        b = check.eye(data, t0, 200.0, CP, s0=a["s0"])
        d = check.matched(a, b)
        self.assertEqual(len(d), a["crossings"])
        self.assertAlmostEqual(d.min(), 0.0, delta=0.05)
        self.assertAlmostEqual(d.max(), 3.0, delta=0.05)

    def test_return_loss_and_noise(self):
        f = np.array([0.5e9, 1e9])
        matched = np.column_stack([f, 0.25 * np.ones(2), 0 * f, -0.25 * np.ones(2), 0 * f])
        short = np.column_stack([f, 0 * f, 0 * f, 0 * f, 0 * f])
        self.assertTrue(all(v > 200 for _, v in check.return_loss(matched)))
        self.assertTrue(all(abs(v) < 1e-9 for _, v in check.return_loss(short)))
        fz = np.logspace(3, 11, 161)
        nz = np.column_stack([fz, 1e-9 * np.ones_like(fz)])
        # integrated over the grid's points inside the band: within 0.5 percent of the band's whole width here
        self.assertAlmostEqual(check.noise_rms(nz, (1e4, 2e10)) / (1e-9 * math.sqrt(2e10 - 1e4)), 1.0, delta=0.005)
        self.assertTrue(math.isnan(check.op_differential(np.array([[1.08, 0.7, 0.4, 0.6]]))))
        self.assertAlmostEqual(check.op_differential(np.array([[1.08, 0.7, 0.4, 0.7]])), 0.3)


# ------------------------------------------------------------------ the decks

class Deck(unittest.TestCase):
    def ctx(self):
        return check.Ctx(SMALL, TARGETS, AUTH, CORNER)

    def pulse(self, line):
        p = line.split("pulse(")[1].rstrip(")").split()
        return [float(x.rstrip("p")) for x in p[2:]]           # delay, rise, fall, high, period

    def test_each_clock_gets_its_own_error_at_half_the_range(self):
        clk = check.clk_of((1, -1, 1, -1, -1, 1, 1, -1), 0.05, 0.02)
        self.assertEqual(clk["p"], [0.025, -0.025, 0.025, -0.025])
        self.assertEqual(clk["d"], [-0.01, 0.01, 0.01, -0.01])
        base = check.clock_lines(TARGETS, 1.25, 200.0, None)
        got = check.clock_lines(TARGETS, 1.25, 200.0, clk)
        self.assertEqual([l.split()[0] for l in got], ["Vph0", "Vph2", "Vph4", "Vph6"])
        for k in range(4):
            with self.subTest(clock=k):
                b, g = self.pulse(base[k]), self.pulse(got[k])
                self.assertAlmostEqual(g[0] - b[0], clk["p"][k] * 200.0, places=3)            # the rising edge
                self.assertAlmostEqual(g[3] - b[3], clk["d"][k] * 200.0, places=3)            # the high time
        self.assertEqual(len(check.all_combos()), 256)
        self.assertEqual(len(set(check.all_combos())), 256)

    def test_tran_deck(self):
        ctx = self.ctx()
        body, wave_, t0 = check.tran_deck(ctx, {"kind": "tran", "key": "k", "rate": 5.0, "level": 6.0, "cap": 1.016}, "x")
        self.assertIn("Xdut d0 d1 d2 d3 ph0 ph2 ph4 ph6 dem0 dem1 outp outn vdd 0 txstage", body)
        self.assertIn("Cpp outp 0 1.016p", body)
        self.assertIn("Lp outp fp 1n", body)
        self.assertIn("Vdem0 dem0 0 0\nVdem1 dem1 0 {vdd}", body)
        self.assertIn("Vdd vdd 0 {vdd}", body)
        self.assertIn("set num_threads=1", body)
        self.assertIn("tran 2.0000p 11200.0000p 0 %.4fp" % (AUTH["stimulus"]["max_step_of_ui"] * 200.0), body)
        self.assertAlmostEqual(t0, check.START * 800.0 + AUTH["stimulus"]["lead_in_bits"] * 200.0)
        # the data: input k changes 1 UI before clock k's rising crossing; bit g of the stream on input g mod 4
        for k in range(4):
            line = [l for l in body.split("\n") if l.startswith("Vd%d " % k)][0]
            pts = line.split("pwl(")[1].rstrip(")").split()
            times = [float(x.rstrip("p")) for x in pts[0::2]]
            want = phases.crossing_ps(TARGETS, 1.25, 2 * k, cycle=3, start_periods=check.START) - 200.0
            self.assertTrue(any(abs((times[i] + times[i + 1]) / 2 - want) < 1e-6 for i in range(1, len(times) - 1, 2)), k)

    def test_tone_deck(self):
        ctx = self.ctx()
        f = 100e6
        body, _, t0 = check.tran_deck(ctx, {"kind": "tran", "key": "k", "rate": 5.0, "level": 6.0, "cap": 1.016,
                                            "tone": (f, check.tone_phase_deg(f, check.START * 800.0 + 2400.0, 0.25))}, "x")
        line = [l for l in body.split("\n") if l.startswith("Vdd ")][0]
        parts = line.split("sin(")[1].rstrip(")").split()
        amp, freq, ph = float(parts[1]), float(parts[2]), float(parts[5])
        self.assertAlmostEqual(amp, 0.5 * 0.02 * 1.08)
        self.assertAlmostEqual(freq, f)
        # the tone's phase at the window's start is a quarter cycle
        self.assertAlmostEqual(((ph / 360.0 + f * t0 * 1e-12) % 1.0), 0.25, places=6)

    def test_still_noise_and_ideal_decks(self):
        ctx = self.ctx()
        body, _, _ = check.noise_deck(ctx, {"cap": 1.016}, "x")
        self.assertIn("Rtp fp cm 50 noisy=0", body)
        self.assertIn("Vph0 ph0 0 {vdd}\nVph2 ph2 0 0\nVph4 ph4 0 0\nVph6 ph6 0 {vdd}", body)
        self.assertIn("noise v(fp,fn) Vdd dec 20 10000 2e+10", body)
        body, _, t0 = check.ideal_deck(ctx, {"rate": 5.0, "level": 6.0, "cap": 0.484, "pattern": "pad"}, "x")
        self.assertNotIn("txstage", body)
        self.assertIn("Rsp ip outp 50", body)
        self.assertEqual(len(check.ideal_pattern(ctx, "pad")), 135)


# ------------------------------------------------------------------ the clock-error fit

NLEAD = AUTH["stimulus"]["lead_in_bits"]
DESIGN = check.design_runs(AUTH["clock_errors"]["design"])


def own_terms(combos):
    """The test's own term matrix (a constant, the 8 edges, the 28 pairs), written apart from check.term_matrix."""
    rows = []
    for c in combos:
        r = [1.0] + [float(x) for x in c]
        for u in range(8):
            for v in range(u + 1, 8):
                r.append(float(c[u] * c[v]))
        rows.append(r)
    return np.array(rows)


def own_width(t0, s0, moves, ui):
    """The eye width of crossings t0 moved by moves, written apart from check.widths_of."""
    ph = sorted(((t + m - s0) % ui) for t, m in zip(t0, moves))
    gaps = [b - a for a, b in zip(ph, ph[1:])] + [ph[0] + ui - ph[-1]]
    return max(gaps) / ui


class Model(unittest.TestCase):
    """Stages whose boundary into a bit on slot k moves by stage(k, signs) ps, signs the eight edges' ends."""
    UI = 200.0

    def eye_for(self, signs, stage, s0=None):
        return check.eye(*wave(5.0, CP, levels(CP, 0.45, 0.0), lambda j, tb: stage((j + NLEAD) % 4, signs), tau_ps=1.0), self.UI, CP, s0=s0)

    def fit(self, stage):
        nom = self.eye_for([0] * 8, stage)
        eyes = [self.eye_for(c, stage, nom["s0"]) for c in DESIGN]
        moves, err = check.run_moves(nom, eyes, DESIGN)
        self.assertIsNone(err)
        coef, resid = check.fit_moves(moves, DESIGN)
        return nom, coef, resid

    @staticmethod
    def summing(k, s):
        return 5.0 * s[k] + 5.0 * s[4 + (k + 2) % 4]

    @staticmethod
    def later_of(k, s):
        return max(5.0 * s[k], 5.0 * s[(k + 2) % 4] + 2.0 * s[4 + (k + 2) % 4])

    @staticmethod
    def later_of_three(k, s):
        return max(5.0 * s[k], 5.0 * s[(k + 1) % 4], 5.0 * s[(k + 2) % 4])

    def test_the_design_is_a_quarter_fraction_of_resolution_v(self):
        self.assertEqual(check.design_faults(AUTH["clock_errors"]["design"]), [])
        self.assertEqual(len(set(DESIGN)), 64)
        x = own_terms(DESIGN)
        self.assertTrue(np.allclose(x.T @ x, 64 * np.eye(37)))
        al = check.aliased_triples(DESIGN)
        self.assertEqual(len(al), 20)
        # no three-edge effect of a slot's own edges (ck k's rise, ck k+2's rise and either high time) lands on a pair
        for k in range(4):
            for third in (4 + k, 4 + (k + 2) % 4):
                with self.subTest(slot=k, third=third):
                    self.assertNotIn(tuple(sorted((k, (k + 2) % 4, third))), [t for t, _ in al])

    def test_a_design_that_is_not_resolution_v_is_refused_by_name(self):
        d = copy.deepcopy(AUTH["clock_errors"]["design"])
        d["generated"]["d0"] = ["p0", "p1", "d1"]
        self.assertIn("not resolution V", check.design_faults(d)[0])
        d = copy.deepcopy(AUTH["clock_errors"]["design"])
        d["generated"]["d3"] = ["p2", "p3", "d0", "d1"]
        self.assertIn("is not a word of distinct free edges", check.design_faults(d)[0])
        d = copy.deepcopy(AUTH["clock_errors"]["design"])
        d["free"] = ["p0", "p1", "p2", "p3", "d1"]
        self.assertIn("does not set each", check.design_faults(d)[0])
        d = copy.deepcopy(AUTH["clock_errors"]["design"])
        d["free"] = ["p0", "p1", "p2", "p3", "d1"]
        d["generated"] = {"d0": ["p0", "p1"], "d2": ["p2", "p3"], "d3": ["p0", "p2", "d1"]}
        self.assertIn("gives 32 distinct runs, not 64", check.design_faults(d)[0])

    def test_a_design_that_puts_a_multiplexer_triple_onto_a_pair_is_refused(self):
        """WF3b's finding 10: d0 = p0 p1 p2 d1 d2 is of resolution V but puts slot 1's p1 p3 d3 onto p0 d0."""
        d = copy.deepcopy(AUTH["clock_errors"]["design"])
        d["generated"]["d0"] = ["p0", "p1", "p2", "d1", "d2"]
        runs = check.design_runs(d)
        x = check.term_matrix(runs)
        self.assertTrue(np.allclose(x.T @ x, 64 * np.eye(37)))          # resolution V all the same
        f = check.design_faults(d)
        self.assertEqual(len(f), 1, f)
        self.assertIn("puts the multiplexer's three-edge product of slot 1 (p1 p3 d3) onto a fitted term", f[0])
        self.assertTrue(any("design" in x and "multiplexer" in x for x in check.authority_faults(
            dict(AUTH, clock_errors=dict(AUTH["clock_errors"], design=d)))))
        self.assertEqual(check.design_faults(AUTH["clock_errors"]["design"]), [])

    def test_a_summing_stage_is_fitted_exactly(self):
        nom, coef, resid = self.fit(self.summing)
        self.assertLess(np.abs(resid).max(), 0.05)
        combos = check.all_combos()
        pw = check.predicted_widths(nom, coef, self.UI, combos)
        for c in ((1, -1, 1, -1, 1, 1, 1, -1), (1, 1, 1, 1, -1, -1, -1, -1)):
            with self.subTest(combo=check.combo_name(c)):
                self.assertNotIn(c, DESIGN)
                self.assertAlmostEqual(pw[combos.index(c)], self.eye_for(c, self.summing)["width_ui"], delta=0.002)
        self.assertAlmostEqual(min(pw), 1 - 20.0 / 200, delta=0.003)    # one slot 10 ps late, another 10 ps early

    def test_a_later_of_two_stage_is_fitted_exactly(self):
        """A boundary set by the later of two edges (one of them a rise and a high time) is a function of three edges whose
        three-edge part is zero; the fit holds it, and predicts outside the fraction what the stage does."""
        nom, coef, resid = self.fit(self.later_of)
        self.assertLess(np.abs(resid).max(), 0.05)
        combos = check.all_combos()
        pw = check.predicted_widths(nom, coef, self.UI, combos)
        outside = [c for c in combos if c not in DESIGN]
        for c in (outside[0], outside[77], outside[191], (-1,) * 8):
            with self.subTest(combo=check.combo_name(c)):
                self.assertAlmostEqual(pw[combos.index(c)], self.eye_for(c, self.later_of)["width_ui"], delta=0.002)
        want = min(own_width([nom["cross"][i] for i in sorted(nom["cross"])], nom["s0"],
                             [self.later_of(k, c) for k in check.slots_of(nom, len(CP), NLEAD)], self.UI) for c in combos)
        self.assertAlmostEqual(min(pw), want, delta=0.002)

    def test_the_showing_names_each_slots_edges_and_pairs(self):
        nom, coef, resid = self.fit(self.later_of)
        shown = {k: (m, p) for k, m, p in check.showing(nom, coef, len(CP), NLEAD, 0.5)}
        for k in range(4):
            with self.subTest(slot=k):
                self.assertEqual(sorted(n for n, _ in shown[k][0]),
                                 sorted(["rising edge of ck%d" % k, "rising edge of ck%d" % ((k + 2) % 4),
                                         "falling edge (high time) of ck%d" % ((k + 2) % 4)]), shown[k])
                self.assertIn("rising edge of ck%d with rising edge of ck%d" % (min(k, (k + 2) % 4), max(k, (k + 2) % 4)),
                              [n for n, _ in shown[k][1]])

    def test_the_showing_prints_each_edges_move_end_to_end(self):
        """WF3b's S4: in the summing stage each edge moves its slot's boundary by 5 ps a side, 10 ps end to end."""
        nom, coef, resid = self.fit(self.summing)
        shown = {k: (m, p) for k, m, p in check.showing(nom, coef, len(CP), NLEAD, 0.5)}
        for k in range(4):
            with self.subTest(slot=k):
                moves = dict(shown[k][0])
                self.assertAlmostEqual(moves["rising edge of ck%d" % k], 10.0, delta=0.3)
                self.assertAlmostEqual(moves["falling edge (high time) of ck%d" % ((k + 2) % 4)], 10.0, delta=0.3)

    def test_a_later_of_three_stage_shows_in_the_residual(self):
        nom, coef, resid = self.fit(self.later_of_three)
        self.assertGreater(np.abs(resid).max(), 1.0)       # its three-edge part, 1.25 ps, is in a residual column

    def test_run_moves_refuses_crossings_that_do_not_match(self):
        nom = self.eye_for([0] * 8, self.summing)
        e = dict(nom)
        e["cross"] = dict(e["cross"])
        e["cross"].pop(sorted(e["cross"])[0])
        moves, err = check.run_moves(nom, [e] + [nom] * 63, DESIGN)
        self.assertIsNone(moves)
        self.assertIn("do not match", err)
        moves, err = check.run_moves(dict(nom, multi=True), [nom] * 64, DESIGN)
        self.assertIn("does not cross 0 V once a bit time", err)


# ------------------------------------------------------------------ the whole judging, on a fake simulator

class Fake(object):
    """Stands in for the simulator: every job of the gate's gets a wave the test chooses."""

    def __init__(self, **kw):
        self.amp = kw.get("amp", 0.45)
        self.sens = kw.get("sens", 1.0)           # how much of a clock edge's error reaches the boundary it sets
        self.later_of = kw.get("later_of", True)  # the boundary is the later of its two edges (else their sum)
        self.tone_ps = kw.get("tone_ps", 0.3)
        self.tone_by_mhz = kw.get("tone_by_mhz", {})   # MHz -> ps: tones that differ (WF3b's D4)
        self.polarity = kw.get("polarity", 1.0)
        self.noise = kw.get("noise", 1e-9)
        self.cm_ripple = kw.get("cm_ripple", 0.0)
        self.db_scale = kw.get("db_scale", 1.0)
        self.nan_height = kw.get("nan_height", False)
        self.drop_tone = kw.get("drop_tone", False)
        self.drop_freq = kw.get("drop_freq", None)   # every phase of this tone frequency (Hz) left out
        self.case = kw.get("case", {})            # key prefix -> overrides of amp, db_scale, cm_ripple, wobble_ps for those runs
        self.triple_ps = kw.get("triple_ps", 0.0)  # slot 0's boundary also moves this times the signs of p0, p2 and d2
        # GF3R6: the pad control's run at three times the pad is the top capacitance's run carried by the network's ratio
        # (carried()), for a source of output resistance src_r and capacitance src_cs_pf a side; the return-loss run
        # reports the admittance ac_r, ac_cs_pf (the same unless given); bench "untripled" makes that run at the top
        # capacitance whatever the job asks, "unpadded" has no pad network at all (that run is the top's, and the
        # return-loss run sees the source alone)
        self.src_r = kw.get("src_r", 50.0)
        self.src_cs_pf = kw.get("src_cs_pf", 0.0)
        self.ac_r = kw.get("ac_r", self.src_r)
        self.ac_cs_pf = kw.get("ac_cs_pf", self.src_cs_pf)
        self.bench = kw.get("bench", "tripled")
        self.ideal_spread = kw.get("ideal_spread", 1.0)  # the ideal source's crossings spread this times pad.py's
        self.jobs = []

    def tau(self, cap):
        return 25.0 * cap + 10.0          # the old hand model's own pole (control_hand_model_replaced), as a stage's

    def __call__(self, jobs, jobs_n):
        out = {}
        for job in jobs:
            self.jobs.append(job)
            if self.drop_tone and job.get("tone") and job["key"].endswith(" 7"):
                continue
            if self.drop_freq is not None and job.get("tone") and abs(job["tone"][0] - self.drop_freq) < 1.0:
                continue
            out[job["key"]] = self.one(job)
        return out

    def shift(self, job, k, clk, ui):
        a, b = clk["p"][k], clk["p"][(k + 2) % 4] + clk["d"][(k + 2) % 4]
        s = (max(a, b) if self.later_of else a + b) * ui * self.sens
        if k == 0 and self.triple_ps:
            s += self.triple_ps * np.sign(clk["p"][0]) * np.sign(clk["p"][2]) * np.sign(clk["d"][2])
        return s

    def one(self, job):
        if job["kind"] == "noise":
            f = np.logspace(4, math.log10(2e10), 127)
            v = 0.55 + self.polarity * 0.1
            return np.column_stack([f, self.noise * np.ones_like(f)]), None, np.array([[1.08, v, 1.1 - v, v]])
        if job["kind"] == "ac":
            return ac_rows(self.ac_r, self.ac_cs_pf, job["cap"], padded=self.bench != "unpadded"), None, None
        rate = job["rate"]
        ui = 1000.0 / rate
        if job["kind"] == "ideal":
            return self.ideal(job), 2 * ui + AUTH["ideal_control"]["ideal_lead_in_bits"] * ui, None
        clk = job.get("clk") or {"p": [0.0] * 4, "d": [0.0] * 4}

        def shift(j, tb):
            s = self.shift(job, (j + NLEAD) % 4, clk, ui) + ov.get("wobble_ps", 0.0) * (1 if j % 2 else -1)
            s += ov.get("late_ps", 0.0) if j % 5 == 0 else 0.0     # every fifth boundary late: in every slot (GF3R3)
            if job.get("tone"):
                f, ph = job["tone"]
                s += self.tone_by_mhz.get(int(round(f / 1e6)), self.tone_ps) * math.sin(2 * math.pi * f * tb * 1e-12 + math.radians(ph))
            return s
        ov = next((v for p, v in sorted(self.case.items()) if job["key"].startswith(p)), {})
        db = job["level"] * ov.get("db_scale", self.db_scale)
        pat = list(CP)
        if ov.get("garble"):          # one bit of the pattern sent wrong: the signs at the centre are not the pattern
            pat[7] = 1 - pat[7]
        triple = " triple " in job["key"]
        top = max(LINES["capacitance_pf"])
        data, t0 = wave(rate, pat, levels(pat, ov.get("amp", self.amp), db), shift, tau_ps=self.tau(top if triple else job["cap"]),
                        cm_ripple=ov.get("cm_ripple", self.cm_ripple), dt=1.0)
        if triple and self.bench == "tripled":
            data = carried(data, top, job["cap"], self.src_r, self.src_cs_pf)
        if self.nan_height and job["key"].startswith("5 3.5 bottom"):
            data[:, 1] = np.nan
        return data, t0, None

    def ideal(self, job):
        """For pad.py's pattern, a wave crossing 0 V where pad.py says an ideal source's output does (each crossing's
        distance from its bit boundary times ideal_spread)."""
        rate, ui = job["rate"], 1000.0 / job["rate"]
        n_lead = AUTH["ideal_control"]["ideal_lead_in_bits"]
        t_start = 2 * ui + n_lead * ui
        if job["pattern"] == "cp":
            data, _ = wave(rate, CP, levels(CP, 0.25, job["level"]), tau_ps=self.tau(job["cap"]), t_start=t_start, dt=1.0)
            return data
        unit = check.ideal_pattern(check.Ctx(SMALL, TARGETS, AUTH, CORNER), "pad")
        n = len(unit)
        cr = pad_mod.crossing_times_ps(rate, job["level"], job["cap"], PADM["bond_inductance_nh"]["value"], PADM["termination_ohm"]["value"],
                                       AUTH["ideal_control"]["pad_order"])
        cr = sorted(c for c in cr if c < n * ui)
        base = min(c - math.floor(c / ui) * ui for c in cr)
        cr = [math.floor(c / ui) * ui + base + self.ideal_spread * (c - math.floor(c / ui) * ui - base) for c in cr]
        allc = sorted(t_start + c + m * n * ui for m in (-1, 0, 1, 2) for c in cr)
        t = np.arange(0.0, t_start + (n + 3) * ui, 0.5)
        v = np.zeros_like(t)
        for i, c in enumerate(allc):
            bit = unit[int(math.floor((c - t_start) / ui)) % n]
            nxt = allc[i + 1] if i + 1 < len(allc) else c + 10 * ui
            sel = (t >= c) & (t < nxt)
            v[sel] = (2 * bit - 1) * np.minimum(1.0, np.minimum(t[sel] - c, nxt - t[sel]))
        return np.column_stack([t * 1e-12, 0.5 + v / 2, 0.5 - v / 2, 0 * t, 0.5 + v / 2, 0.5 - v / 2])


def judge(only=None, rates=None, low_rate=None, unc_line=None, full=False, fake=None, **kw):
    fake = fake or Fake(**kw)
    orig = check.run_jobs
    check.run_jobs = fake
    try:
        ctx = check.Ctx(SMALL, TARGETS, AUTH, CORNER)
        out = check.Out(low_rate is not None)
        _, text = quiet(check.run_and_judge, out, ctx, rates or sorted(LINES["rates_gbps"]), low_rate,
                        unc_line or LINES["tx_stage_uncorrelated_ui_pp_allotted"], 0.5, 1, only, full)
    finally:
        check.run_jobs = orig
    return out, text, fake


def fails(text):
    return [l for l in text.splitlines() if l.startswith("FAIL")]


def figure(text, start, after, n=0):
    """The number after `after` in the n-th line starting with `start`."""
    l = [x for x in text.splitlines() if x.startswith(start)][n]
    return float(l.split(after)[1].split()[0].rstrip(";,"))


SEARCH = "5 Gb/s, 6.0 dB, top capacitance"


class Judge(unittest.TestCase):
    judge = staticmethod(judge)
    fails = staticmethod(fails)

    def test_a_good_stage_passes_every_line(self):
        out, text, fake = judge()
        self.assertEqual(fails(text), [], text)
        self.assertGreater(out.passed, 40)
        for r in ("5", "2.5"):
            for d in ("3.5", "6.0"):
                for c in ("bottom", "top"):
                    name = "%s Gb/s, %s dB, %s capacitance" % (r, d, c)
                    with self.subTest(case=name):
                        for what in (": eye width ", ": eye height ", ": swing ", ": AC common mode "):
                            self.assertTrue(any(l.startswith("PASS") and name + what in l for l in text.splitlines()), (name, what))
        self.assertIn("2.5 Gb/s, 6.0 dB, bottom capacitance: de-emphasis", text)
        self.assertIn("no window: authority.json lines_read.deemphasis_without_window names this case", text)
        self.assertEqual(sum(1 for l in text.splitlines() if l.startswith("PASS") and ": de-emphasis " in l), 6)

    def test_the_ideal_control_judges_every_case_on_both_sides(self):
        out, text, _ = judge(only="ideal")
        self.assertEqual(sum(1 for l in text.splitlines() if l.startswith("PASS   ideal control")), 8, text)
        self.assertEqual(fails(text), [])
        # wider than 1 less pad_loss_ui (no spread at all) and narrower (half as much spread again): every case FAILs
        for spread in (0.0, 1.6):
            with self.subTest(spread=spread):
                out, text, _ = judge(only="ideal", ideal_spread=spread)
                self.assertEqual(sum(1 for l in fails(text) if l.startswith("FAIL   ideal control")), 8, text)

    def test_weak_stage_fails_height_and_swing(self):
        out, text, fake = judge(amp=0.15)
        f = fails(text)
        self.assertTrue(any(": eye height " in l for l in f), f)
        self.assertTrue(any(": swing " in l for l in f), f)
        self.assertFalse(any(": eye width " in l for l in f), f)
        self.assertIn("stopped early", text)
        self.assertEqual([j["key"] for j in fake.jobs if j["kind"] == "tran"], ["5 6.0 top nominal"])

    def test_a_slow_clock_path_fails_width_only_and_stops_after_the_search(self):
        out, text, fake = judge(sens=1.6)
        f = fails(text)
        self.assertTrue(any(l.startswith("FAIL   %s: eye width " % SEARCH) for l in f), f)
        self.assertFalse([l for l in f if ": eye width " not in l], f)
        self.assertIn("stopped early: with the clock errors applied, the search case's width already fails", text)
        keys = [j["key"] for j in fake.jobs if j["kind"] == "tran"]
        self.assertEqual(len(keys), 1 + 64 + AUTH["clock_errors"]["worst_simulated"])
        self.assertTrue(all(k.startswith("5 6.0 top ") for k in keys), keys)

    def test_the_worst_combination_is_searched_not_assumed(self):
        out, text, fake = judge(only="eye")
        keys = [j["key"] for j in fake.jobs]
        self.assertEqual(sum(1 for k in keys if " design " in k), 64)
        self.assertEqual(sorted(k.split(" design ")[1] for k in keys if " design " in k), sorted(check.combo_name(c) for c in DESIGN))
        self.assertEqual(sum(1 for k in keys if k.startswith("5 6.0 top combo ")), AUTH["clock_errors"]["worst_simulated"])
        for case in ("5 3.5 top", "5 3.5 bottom", "5 6.0 bottom", "2.5 3.5 top", "2.5 3.5 bottom", "2.5 6.0 top", "2.5 6.0 bottom"):
            with self.subTest(case=case):
                self.assertEqual(sum(1 for k in keys if k.startswith(case + " combo ")), AUTH["clock_errors"]["other_cases_simulated"])
        fit = [l for l in text.splitlines() if "predicted widths are" in l][0]
        least = float(fit.split("predicted widths are ")[1].split()[0])
        worst = fit.split("outside the fraction: ")[1].split("; at each other case")[0].split("; ")
        others = fit.split("at each other case: ")[1].split("; ")
        self.assertEqual(len(worst), AUTH["clock_errors"]["worst_simulated"])
        self.assertTrue(all(w not in [check.combo_name(c) for c in DESIGN] for w in worst))
        first = [l for l in text.splitlines() if "predicted" in l and "simulated" in l and "widths are" not in l][0]
        self.assertGreaterEqual(float(first.split("predicted ")[1].split()[0]), least - 1e-9)
        other = [l for l in text.splitlines() if l.startswith("PASS   2.5 Gb/s, 6.0 dB, top capacitance: eye width")][0]
        for o in others:
            self.assertIn("combo %s" % o, other)
        # the fit's narrowest is the stage's narrowest: one slot's boundary late by both edges, another's early by both
        w = [l for l in text.splitlines() if l.startswith("PASS   %s: eye width" % SEARCH)][0]
        width = float(w.split("eye width ")[1].split()[0])
        tau = 25.0 * 1.016 + 10.0
        want = 1 - (0.035 + 0.025) - tau * math.log(2 / (1 + 10 ** (-0.3))) / 200.0
        self.assertAlmostEqual(width, want, delta=0.006)
        self.assertAlmostEqual(least, want, delta=0.006)

    def test_the_combinations_run_are_the_fits_narrowest_by_its_own_ranking(self):
        """A prediction made by the test: the fraction's own combinations narrowest of all, then the rest in a known
        order. The search case must simulate the 2 narrowest outside the fraction; every other case the 2 narrowest of all
        (here two of the fraction's)."""
        combos = check.all_combos()
        inset = set(DESIGN)
        order = sorted(range(len(combos)), key=lambda i: (combos[i] not in inset, (i * 37) % 256))
        fake_pw = [0.0] * len(combos)
        for rank, i in enumerate(order):
            # above the search line and below every simulated width (a pessimistic fit is not charged), so the gate goes on
            fake_pw[i] = 0.86 + 0.00002 * rank
        want_worst = [check.combo_name(combos[i]) for i in order if combos[i] not in inset][:AUTH["clock_errors"]["worst_simulated"]]
        want_others = [check.combo_name(combos[i]) for i in order][:AUTH["clock_errors"]["other_cases_simulated"]]
        orig = check.predicted_widths
        check.predicted_widths = lambda *a, **k: list(fake_pw)
        try:
            out, text, fake = judge(only="eye")
        finally:
            check.predicted_widths = orig
        keys = [j["key"] for j in fake.jobs]
        self.assertEqual([k.split(" combo ")[1] for k in keys if k.startswith("5 6.0 top combo ")], want_worst)
        for case in ("5 3.5 top", "2.5 6.0 bottom"):
            with self.subTest(case=case):
                self.assertEqual([k.split(" combo ")[1] for k in keys if k.startswith(case + " combo ")], want_others)
        self.assertTrue(all(o in [check.combo_name(c) for c in DESIGN] for o in want_others))
        self.assertFalse(set(want_worst) & set(want_others))

    def own_residual(self, fake):
        """The largest residual of the fraction, worked by the test itself from the fake's own runs (in UI)."""
        ctx = check.Ctx(SMALL, TARGETS, AUTH, CORNER)
        del ctx
        nom_d, t0, _ = fake.one({"kind": "tran", "key": "n", "rate": 5.0, "level": 6.0, "cap": 1.016})
        nom = check.eye(nom_d, t0, 200.0, CP)
        rows = []
        for c in DESIGN:
            d, t1, _ = fake.one({"kind": "tran", "key": "d", "rate": 5.0, "level": 6.0, "cap": 1.016, "clk": check.clk_of(c, 0.05, 0.02)})
            e = check.eye(d, t1, 200.0, CP, s0=nom["s0"])
            rows.append([e["cross"][i] - nom["cross"][i] for i in sorted(nom["cross"])])
        y = np.array(rows)
        x = own_terms(DESIGN)
        b = np.linalg.solve(x.T @ x, x.T @ y)
        return float(np.abs(y - x @ b).max()) / 200.0

    def test_held_width_takes_the_fits_least_less_twice_its_largest_residual(self):
        out, text, fake = judge(only="eye", triple_ps=0.2)
        resid = figure(text, "PASS   clock-error fit, %s: a constant" % SEARCH, "unexplained" if False else "leave at most ")
        self.assertAlmostEqual(resid, self.own_residual(fake), delta=0.00006)
        self.assertGreater(resid, 0.0008)
        charge = figure(text, "report clock-error fit, %s: the 256" % SEARCH, "twice the largest residual: ")
        self.assertAlmostEqual(charge, 2 * resid, delta=0.00011)
        least = figure(text, "report clock-error fit, %s: the 256" % SEARCH, "predicted widths are ")
        width = figure(text, "PASS   %s: eye width" % SEARCH, "eye width ")
        self.assertAlmostEqual(width, least - charge, delta=0.00015)
        # a fit narrower than every simulated run: the width held is the fit's least less the charge
        orig = check.predicted_widths
        check.predicted_widths = lambda *a, **k: [x - 0.02 for x in orig(*a, **k)]
        try:
            out, text, _ = judge(only="eye")
        finally:
            check.predicted_widths = orig
        least = figure(text, "report clock-error fit, %s: the 256" % SEARCH, "predicted widths are ")
        charge = figure(text, "report clock-error fit, %s: the 256" % SEARCH, "twice the largest residual: ")
        width = figure(text, "PASS   %s: eye width" % SEARCH, "eye width ")
        self.assertAlmostEqual(width, least - charge, delta=0.00015)

    def test_the_fits_residual_is_held_on_both_sides(self):
        tol = AUTH["clock_errors"]["fit_residual_tolerance_ui"]
        for ps, want in ((0.9 * tol * 200.0, False), (1.1 * tol * 200.0, True)):
            with self.subTest(three_edge_ps=ps):
                out, text, fake = judge(only="eye", triple_ps=ps)
                f = fails(text)
                self.assertEqual(any(l.startswith("FAIL   clock-error fit, %s: a constant" % SEARCH) for l in f), want, f)
                if want:
                    # beyond the tolerance the ranking is not trusted: the width cannot pass
                    self.assertTrue(any(l.startswith("FAIL   %s: the eye width is not a finite number" % SEARCH) for l in f), f)

    def test_an_optimistic_fit_fails_on_both_sides_of_its_line(self):
        out, text, _ = judge(only="eye", later_of=False, sens=-1.0)
        self.assertFalse(any("clock-error fit" in l for l in fails(text)), text)     # a linear stage: exact
        tol = AUTH["clock_errors"]["model_optimism_tolerance_ui"]
        orig = check.predicted_widths
        for extra, want in ((tol - 0.001, False), (tol + 0.001, True)):
            with self.subTest(extra=extra):
                check.predicted_widths = lambda *a, **k: [w + extra for w in orig(*a, **k)]
                try:
                    out, text, _ = judge(only="eye")
                finally:
                    check.predicted_widths = orig
                self.assertEqual(any("clock-error fit" in l and "predicted at most" in l for l in fails(text)), want, text)
                # beyond the line the fit's least is not trusted: the width held at the search case is not a number
                self.assertEqual(any(l.startswith("FAIL   %s: the eye width is not a finite number" % SEARCH) for l in fails(text)),
                                 want, text)

    def test_uncorrelated_jitter_line(self):
        out, text, _ = judge(only="jitter")
        self.assertTrue(any(l.startswith("PASS") and "uncorrelated jitter, 5 Gb/s" in l for l in text.splitlines()), text)
        self.assertFalse(any("uncorrelated jitter, 2.5 Gb/s" in l for l in text.splitlines() if l.startswith(("PASS", "FAIL"))))
        out, text, _ = judge(only="jitter", tone_ps=1.5)
        self.assertTrue(any(l.startswith("FAIL") and "uncorrelated jitter, 5 Gb/s" in l and "bounded" in l for l in text.splitlines()), text)
        for f in ("100", "1"):
            with self.subTest(tone=f):
                # 3 ps peak to peak, read low by up to 1 - cos(pi/8) where the peak falls between phases (A5)
                tone = [l for l in text.splitlines() if " %s MHz tone" % f in l][0]
                got = float(tone.split("supply: ")[1].split()[0])
                self.assertTrue(3.0 * math.cos(math.pi / 8) - 0.02 <= got <= 3.05, got)

    def test_jitter_with_a_phase_or_a_tone_missing_or_noise_fails(self):
        out, text, _ = judge(only="jitter", drop_tone=True)
        self.assertTrue(any("not every tone was applied at every phase" in l for l in fails(text)), text)
        out, text, _ = judge(only="jitter", drop_freq=10e6)
        self.assertTrue(any("not every tone was applied at every phase" in l for l in fails(text)), text)
        out, text, _ = judge(only="jitter", noise=2e-6)
        self.assertTrue(any(l.startswith("FAIL") and "uncorrelated jitter" in l and "random" in l for l in text.splitlines()), text)

    def test_jitter_at_every_rate_with_full_or_the_lower_rate(self):
        out, text, fake = judge(only="jitter", full=True)
        self.assertTrue(any("uncorrelated jitter, 2.5 Gb/s" in l for l in text.splitlines() if l.startswith("PASS")), text)
        out, text, fake = judge(rates=[2.5], low_rate=2.5)
        self.assertTrue(all(l.startswith(("PASS   LOWER: ", "FAIL   LOWER: ", "report LOWER: ")) for l in text.splitlines()), text)
        self.assertFalse(any(j.get("rate") == 5.0 for j in fake.jobs if j["kind"] == "tran"))

    def test_polarity(self):
        out, text, _ = judge(only="jitter", polarity=-1.0)
        self.assertTrue(any(l.startswith("FAIL") and "polarity" in l for l in text.splitlines()), text)

    def test_deemphasis_window_both_ways(self):
        for scale, want in ((1.4, True), (0.55, True), (1.0, False)):
            with self.subTest(scale=scale):
                out, text, _ = judge(only="eye", db_scale=scale)
                self.assertEqual(any(": de-emphasis " in l for l in fails(text)), want, text)

    def test_each_line_in_a_case_other_than_the_search(self):
        """The search case passes, so the gate does not stop early; one other case fails each line, by its own name."""
        for name, ov, want in (("weak", {"amp": 0.3}, (": eye height ", ": swing ")), ("strong", {"amp": 0.6}, (": swing ",)),
                               ("too much de-emphasis", {"db_scale": 1.4}, (": de-emphasis ",)),
                               ("too little de-emphasis", {"db_scale": 0.55}, (": de-emphasis ",)),
                               ("common mode", {"cm_ripple": 0.06}, (": AC common mode ",))):
            with self.subTest(case=name):
                out, text, _ = judge(only="eye", case={"5 3.5 bottom": ov})
                f = fails(text)
                self.assertNotIn("stopped early", text)
                for w in want:
                    self.assertTrue(any(l.startswith("FAIL   5 Gb/s, 3.5 dB, bottom capacitance" + w) for l in f), (w, f))
                self.assertFalse([l for l in f if "5 Gb/s, 3.5 dB, bottom" not in l], f)

    def test_ac_common_mode_line(self):
        out, text, _ = judge(only="eye", cm_ripple=0.06)
        self.assertTrue(any(": AC common mode " in l for l in fails(text)), text)

    def test_a_figure_that_is_not_finite_fails_by_name(self):
        out, text, _ = judge(only="eye", nan_height=True)
        self.assertTrue(any("5 Gb/s, 3.5 dB, bottom capacitance" in l and "not a finite number" in l for l in fails(text)), text)

    def test_verdict(self):
        for passed, failed, args, code, last in ((3, 0, {}, 0, "GATE F3: PASSED"), (3, 1, {}, 1, "GATE F3: NOT PASSED"),
                                                (0, 0, {}, 1, "GATE F3: NOT PASSED"), (3, 0, {"--only": "eye"}, 3, "no verdict"),
                                                (3, 0, {"--full": True}, 3, "no verdict")):
            with self.subTest(args=args, passed=passed, failed=failed):
                out = check.Out()
                out.passed, out.failed = passed, failed
                a = {"--only": None, "--full": False}
                a.update(args)
                got, text = quiet(check.verdict, out, 0.0, a, 0)
                self.assertEqual(got, code)
                self.assertIn(last, text.splitlines()[-1])
                self.assertRegex(text.splitlines()[-2], r" in \d+ s$")

    # ---- GF3R3, D: what the README's table says these tests hold, at more than one case, each failing by its own
    # assertion with WF3b's break of it in

    def combo_keys(self, case):
        _, _, fake = judge(only="eye")
        return [j["key"] for j in fake.jobs if j["key"].startswith(case + " combo ")]

    def test_width_and_height_at_other_cases_are_the_least_of_their_runs(self):
        """WF3b's D1, D2: at two of the seven other cases, one of the case's two runs narrower (or lower) than its line, the
        other good: the case FAILs that line, so the line is held on the least of its runs."""
        for case, name, ui in (("5 3.5 bottom", "5 Gb/s, 3.5 dB, bottom capacitance", 200.0),
                               ("2.5 6.0 top", "2.5 Gb/s, 6.0 dB, top capacitance", 400.0)):
            keys = self.combo_keys(case)
            self.assertEqual(len(keys), AUTH["clock_errors"]["other_cases_simulated"])
            for what, ov in ((": eye width ", {"late_ps": 0.12 * ui}), (": eye height ", {"amp": 0.3})):
                with self.subTest(case=case, line=what):
                    out, text, _ = judge(only="eye", case={keys[-1]: ov})
                    f = fails(text)
                    self.assertTrue(any(l.startswith("FAIL   " + name + what) for l in f), (what, f, text[-1500:]))
                    good = [l for l in text.splitlines() if l.startswith(("PASS", "FAIL")) and l[7:].startswith(name + what)]
                    self.assertIn("least of %d" % len(keys) if what == ": eye width " else "least over %d" % len(keys), good[0])

    def test_deemphasis_is_judged_on_every_run_of_the_case(self):
        """WF3b's D3: the case's last run only out of the window."""
        keys = sorted(self.combo_keys("5 6.0 bottom"))      # the gate takes a case's runs in this order: the last one
        out, text, _ = judge(only="eye", case={keys[-1]: {"db_scale": 1.4}})
        self.assertTrue(any(l.startswith("FAIL   5 Gb/s, 6.0 dB, bottom capacitance: de-emphasis ") for l in fails(text)), fails(text))

    def test_the_jitter_is_the_worst_tone_when_the_tones_differ(self):
        """WF3b's D4: one tone large, the others small; the line is held to the large one, whichever it is."""
        for mhz in (100, 1):
            with self.subTest(tone_mhz=mhz):
                out, text, _ = judge(only="jitter", tone_by_mhz={mhz: 1.5})
                f = [l for l in fails(text) if "uncorrelated jitter, 5 Gb/s" in l and "bounded" in l]
                self.assertTrue(f, text)
                self.assertIn("(the %d MHz tone)" % mhz, f[0])

    def test_the_ideal_control_is_held_to_its_tolerance_by_value(self):
        """WF3b's X9: every ideal-control line PASSes exactly when its two printed figures are within 0.002 UI (written
        here), over spreads that put some cases between 0.002 and 0.004 UI off."""
        tol, between = 0.002, 0
        for spread in (0.6, 0.7, 0.8, 1.2, 1.3, 1.4):
            out, text, _ = judge(only="ideal", ideal_spread=spread)
            for l in text.splitlines():
                if not l.startswith(("PASS   ideal control", "FAIL   ideal control")):
                    continue
                got = float(l.split("measures ")[1].split()[0])
                want = float(l.split("pad_loss_ui is ")[1].split()[0])
                off = abs(got - want)
                if abs(off - tol) < 0.00015:
                    continue                  # the printed figures are rounded to 0.0001 UI
                with self.subTest(spread=spread, line=l[:60]):
                    self.assertEqual(l.startswith("PASS"), off <= tol, l)
                between += tol < off <= 2 * tol
        self.assertGreater(between, 0)

    def test_the_early_stop_is_each_line_at_its_own_value(self):
        """WF3b's E1, E3 (and the swing and de-emphasis): early_faults on a made-up run at the search case, each figure at
        its line (no fault) and past it (a fault naming it), with nothing else wrong."""
        ctx = check.Ctx(SMALL, TARGETS, AUTH, CORNER)
        wline = LINES["eye_width_min_ui_simulated"]["5"]["6.0 dB"]["1.016 pF"]
        hline = LINES["eye_height_min_mv"]["6.0 dB"]
        lo, hi = LINES["swing_full_mv_pp"]
        cline = LINES["ac_common_mode_max_mv_pp"]["5"]
        win = check.window_of(ctx, 5.0, 6.0)
        good = {"open": True, "width_ui": wline, "height_mv": hline, "swing_mv": lo, "cm_ac_mv_pp": cline, "deemph_db": win[0]}
        self.assertEqual(check.early_faults(ctx, good, 5.0, 6.0, 1.016), [])
        for key, v, word in (("height_mv", 0.75 * hline, "eye height"), ("height_mv", hline - 0.5, "eye height"),
                             ("cm_ac_mv_pp", cline + 1.0, "AC common mode"), ("width_ui", wline - 0.001, "eye width"),
                             ("swing_mv", hi + 1.0, "swing"), ("swing_mv", lo - 1.0, "swing"), ("swing_mv", hi + 0.05, "swing"),
                             ("swing_mv", lo - 0.05, "swing"), ("deemph_db", win[1] + 0.05, "de-emphasis"),
                             ("deemph_db", win[0] - 0.05, "de-emphasis")):
            with self.subTest(figure=key, value=v):
                e = dict(good, **{key: v})
                f = check.early_faults(ctx, e, 5.0, 6.0, 1.016)
                self.assertEqual(len(f), 1, f)
                self.assertTrue(f[0].startswith(word), f)
        for key, v in (("swing_mv", hi), ("swing_mv", 0.5 * (lo + hi)), ("deemph_db", win[1])):     # at the other end: no fault
            with self.subTest(figure=key, value=v):
                self.assertEqual(check.early_faults(ctx, dict(good, **{key: v}), 5.0, 6.0, 1.016), [])
        # end to end: a swing above its window, and one below it, on the run with no clock error: named, and the gate stops there
        for amp, side in ((0.54, 1), (0.425, -1)):      # 1008.6 and 793.8 mV
            with self.subTest(end_to_end="swing", amplitude=amp):
                out, text, fake = judge(only="eye", case={"5 6.0 top nominal": {"amp": amp}})
                f = [l for l in fails(text) if l.startswith("FAIL   %s, no clock error: swing " % SEARCH)]
                self.assertEqual((len(f), len(fails(text))), (1, 1), fails(text))
                v = float(f[0].split(": swing ")[1].split()[0])
                self.assertTrue(1000.0 < v < 1010.0 if side > 0 else 790.0 < v < 800.0, f)
                self.assertIn("(line: 800 to 1000 mV)", f[0])
                self.assertIn("stopped early", text)
                self.assertEqual([j["key"] for j in fake.jobs if j["kind"] == "tran"], ["5 6.0 top nominal"])
        # end to end: the search case's run with no clock error past the AC common-mode line: the gate stops there
        out, text, fake = judge(only="eye", case={"5 6.0 top nominal": {"cm_ripple": 0.06}})
        self.assertIn("stopped early", text)
        self.assertEqual([j["key"] for j in fake.jobs if j["kind"] == "tran"], ["5 6.0 top nominal"])

    def test_the_early_stop_names_a_figure_that_is_not_finite(self):
        """The early stop's own check that a figure is a finite number: each figure that is not is one fault by its name,
        on whichever side of its line it would fall. The code's own list is `tests` in early_faults: eye width, eye height,
        swing, AC common mode and, where the case has a window, de-emphasis."""
        ctx = check.Ctx(SMALL, TARGETS, AUTH, CORNER)
        good = {"open": True, "width_ui": 0.99, "height_mv": 460.0, "swing_mv": 900.0, "cm_ac_mv_pp": 10.0, "deemph_db": 6.0}
        self.assertEqual(check.early_faults(ctx, good, 5.0, 6.0, 1.016), [])
        for key, name in (("width_ui", "eye width"), ("height_mv", "eye height"), ("swing_mv", "swing"),
                          ("cm_ac_mv_pp", "AC common mode"), ("deemph_db", "de-emphasis")):
            for v in (float("inf"), float("-inf"), float("nan"), None, True):
                with self.subTest(figure=key, value=v):
                    self.assertEqual(check.early_faults(ctx, dict(good, **{key: v}), 5.0, 6.0, 1.016),
                                     ["the %s is not a finite number (%r)" % (name, v)])
        # the case with no window: its de-emphasis is no line's, so it is no fault here
        self.assertEqual(check.early_faults(ctx, dict(good, deemph_db=float("nan")), 2.5, 6.0, 1.016), [])
        # end to end: the search case's run with no clock error gives a height that is no number: named, and the gate stops
        real = check.eye
        check.eye = lambda *a, **kw: dict(real(*a, **kw), height_mv=float("nan"))
        try:
            out, text, fake = judge(only="eye")
        finally:
            check.eye = real
        self.assertEqual(fails(text), ["FAIL   %s, no clock error: the eye height is not a finite number (nan)" % SEARCH])
        self.assertIn("stopped early", text)
        self.assertEqual([j["key"] for j in fake.jobs if j["kind"] == "tran"], ["5 6.0 top nominal"])

    def test_a_closed_eye_at_a_worst_combination_is_no_trusted_optimism(self):
        """WF3b's S5: the fit's narrowest outside the fraction, simulated, has no open eye: the optimism line FAILs (an
        eye that does not open is not a width the fit predicted well)."""
        _, _, fake = judge(only="eye")
        worst = [j["key"] for j in fake.jobs if j["key"].startswith("5 6.0 top combo ")]
        out, text, _ = judge(only="eye", case={worst[0]: {"garble": True}})
        self.assertIn("FAIL   clock-error fit: its optimism is not a finite number (inf): the check cannot be made", fails(text))

    def test_a_closed_eye_on_the_run_with_no_clock_error_stops_the_gate_by_name(self):
        """WF3b's S6: the search case's run with no clock error has no open eye: a FAIL naming the closed eye, then the stop."""
        out, text, fake = judge(only="eye", case={"5 6.0 top nominal": {"garble": True}})
        self.assertTrue(any(l.startswith("FAIL   %s, no clock error: the eye is closed" % SEARCH) for l in fails(text)), fails(text))
        self.assertEqual([j["key"] for j in fake.jobs if j["kind"] == "tran"], ["5 6.0 top nominal"])

    def test_the_profile_is_among_the_files_the_guard_hashes(self):
        """WF3b's X5: the profile lies outside the directories the guard walks, and the one the run uses is among its files."""
        prof = "profiles/ihp-sg13g2.json"
        self.assertIn(os.path.normpath(os.path.join(ROOT, prof)), check.rested_on(prof))
        self.assertNotIn(os.path.normpath(os.path.join(ROOT, prof)), check.rested_on("profiles/sky130A.json"))
        self.assertIn(os.path.normpath(os.path.join(ROOT, "spec", "targets.json")), check.rested_on(prof))


# ------------------------------------------------------------------ the verifier's stages, and others, against the fit

class Stage(Fake):
    """A made-up stage (WF3's attack.py, remade as tests): the boundary into a bit on slot k moves by
    stage(k, xp, xd, cap) ps, xp and xd each clock's rising-edge and high-time errors as a share of half their range."""

    def __init__(self, stage, **kw):
        Fake.__init__(self, **kw)
        self.stage = stage

    def shift(self, job, k, clk, ui):
        sp = LINES["applied_phase_spacing_ui_pp"][check.rate_key(job["rate"])]
        du = LINES["applied_duty_cycle_ui_pp"]
        return self.stage(k, [clk["p"][i] / (sp / 2.0) for i in range(4)], [clk["d"][i] / (du / 2.0) for i in range(4)], job["cap"])


def later_of(k, xp, xd, cap):
    return max(5.0 * xp[k], 5.0 * xp[(k + 2) % 4] + 2.0 * xd[(k + 2) % 4])


W8 = (1, -1, 1, -1, 1, -1, 1, -1)


def many(a, b):
    def st(k, xp, xd, cap):
        u = sum(w * x for w, x in zip(W8, list(xp) + list(xd)))
        m = a * u + b * u ** 3
        return m if k == 0 else (-m if k == 1 else 0.0)
    return st


STAGES = {
    "A: two high times that move slot 0 only together": lambda k, xp, xd, cap: 5.0 * xp[k] + (25.0 if (k == 0 and xd[1] > 0.5 and xd[3] > 0.5) else 0.0),
    "B(+,+): two clock pairs' rises interact on slot 0": lambda k, xp, xd, cap: later_of(k, xp, xd, cap) + (25.0 if (k == 0 and xp[1] > 0.5 and xp[2] > 0.5) else 0.0),
    "B(+,-)": lambda k, xp, xd, cap: later_of(k, xp, xd, cap) + (25.0 if (k == 0 and xp[1] > 0.5 and xp[2] < -0.5) else 0.0),
    "B(-,-)": lambda k, xp, xd, cap: later_of(k, xp, xd, cap) + (25.0 if (k == 0 and xp[1] < -0.5 and xp[2] < -0.5) else 0.0),
    "B(-,+)": lambda k, xp, xd, cap: later_of(k, xp, xd, cap) + (25.0 if (k == 0 and xp[1] < -0.5 and xp[2] > 0.5) else 0.0),
    "B': a 1 ps single move and an interaction": lambda k, xp, xd, cap: later_of(k, xp, xd, cap) + (
        (1.0 * xp[1] + (25.0 if (xp[1] > 0.5 and xp[2] < -0.5) else 0.0)) if k == 0 else 0.0),
    "C1: eight edges of 1 ps each, adding": many(1.0, 0.0),
    "C2: the same, super-additive": many(1.0, 0.012),
    "T3: slot k set by the later of three rises (k, k+1, k+2)": lambda k, xp, xd, cap: max(5.0 * xp[k], 5.0 * xp[(k + 1) % 4], 5.0 * xp[(k + 2) % 4]),
}
# stated limits, each with the size a stage could hide in it (README, "What the gate cannot see")
LIMIT_STAGES = {
    "D: worst inside a range": (lambda k, xp, xd, cap: later_of(k, xp, xd, cap) + (20.0 * math.sin(math.pi * xp[0]) if k == 0 else 0.0)),
    "E: an interaction at the bottom capacitance only": (lambda k, xp, xd, cap: later_of(k, xp, xd, cap) + (
        25.0 if (cap < 1.0 and k == 0 and xp[1] > 0.5 and xp[3] > 0.5) else 0.0)),
    "T3a: slot 0 set by the later of three edges whose product is a pair's in the fraction": (lambda k, xp, xd, cap: max(
        5.0 * xp[0], 5.0 * xp[1], 5.0 * xd[0]) if k == 0 else later_of(k, xp, xd, cap)),
    "T3b: the same, the earlier of the three": (lambda k, xp, xd, cap: min(
        5.0 * xp[0], 5.0 * xp[1], 5.0 * xd[0]) if k == 0 else later_of(k, xp, xd, cap)),
    "T3c: a three-edge product alone, +5 ps on slot 0 when p0 p1 d0 is +1": (lambda k, xp, xd, cap: later_of(k, xp, xd, cap) + (
        5.0 * xp[0] * xp[1] * xd[0] if k == 0 else 0.0)),
    "T3d: the same, -5 ps": (lambda k, xp, xd, cap: later_of(k, xp, xd, cap) - (5.0 * xp[0] * xp[1] * xd[0] if k == 0 else 0.0)),
    # GF3R3, B.4: WF3b's W1 and the plain four-edge product it names
    "W1: slot 0 late by 5 ps when p0 is +1 and p2 p3 d1 d2 d3 is -1 (WF3b)": (lambda k, xp, xd, cap: later_of(k, xp, xd, cap) + (
        5.0 * (1 + xp[0]) / 2 * (1 - xp[2] * xp[3] * xd[1] * xd[2] * xd[3]) / 2 if k == 0 else 0.0)),
    "P4: a four-edge product alone, +5 ps on slot 1 when p0 p2 d0 d3 is +1": (lambda k, xp, xd, cap: later_of(k, xp, xd, cap) + (
        5.0 * xp[0] * xp[2] * xd[0] * xd[3] if k == 1 else 0.0)),
}


def limit_figures(name):
    """(held at the search case, true narrowest of the 256, the fit's residual, its optimism, FAIL lines) for a stage."""
    stage = LIMIT_STAGES[name]
    held, f, text = gate_on(stage)
    rl = [l for l in text.splitlines() if l.startswith(("PASS   clock-error fit, %s: a constant" % SEARCH, "FAIL   clock-error fit, %s: a constant" % SEARCH))]
    resid = float(rl[0].split("leave at most ")[1].split()[0]) if rl else None
    opt = [l for l in text.splitlines() if l.startswith(("PASS   clock-error fit, %s: on the" % SEARCH, "FAIL   clock-error fit, %s: on the" % SEARCH))]
    optv = float(opt[0].split("predicted at most ")[1].split()[0]) if opt else None
    return held, true_least(stage), resid, optv, f, text


def true_least(stage, rate=5.0, level=6.0, cap=1.016, grid0=(-1, 1)):
    """The narrowest width over the 256 (or, with grid0, over a grid of the first edge and the ends of the rest), worked
    by the test from the stage's own boundary moves on the crossings of its run with no clock error."""
    import itertools
    fake = Stage(stage)
    d, t0, _ = fake.one({"kind": "tran", "key": "n", "rate": rate, "level": level, "cap": cap})
    ui = 1000.0 / rate
    nom = check.eye(d, t0, ui, CP)
    places = sorted(nom["cross"])
    slot = [((pl + 1 + (nom["shift"] or 0)) % len(CP) + NLEAD) % 4 for pl in places]
    t = [nom["cross"][i] for i in places]
    best = 9.0
    for c in itertools.product(*([grid0] + [(-1, 1)] * 7)):
        best = min(best, own_width(t, nom["s0"], [stage(k, c[:4], c[4:], cap) for k in slot], ui))
    return best


def gate_on(stage):
    """The gate's own judging of the stage at the search case (and every case it reaches): (held width or None, FAIL lines, text)."""
    out, text, fake = judge(only="eye", fake=Stage(stage))
    w = [l for l in text.splitlines() if l.startswith(("PASS   %s: eye width" % SEARCH, "FAIL   %s: eye width " % SEARCH))]
    return (float(w[0].split("eye width ")[1].split()[0]) if w else None), fails(text), text


class Attack(unittest.TestCase):
    """No interaction of two edges unseen: on every stage that is a sum of single and pair effects, the gate holds no more
    than the true narrowest of the 256 (within the fake's own tail, 0.002 UI) or FAILs at the search case by name; on a
    stage beyond pairs whose three-edge part lands in a residual, the residual's line FAILs it."""

    def test_every_stage_of_pairs_is_held_to_its_true_narrowest(self):
        line = LINES["eye_width_min_ui_simulated"]["5"]["6.0 dB"]["1.016 pF"]
        for name, stage in sorted(STAGES.items()):
            with self.subTest(stage=name):
                held, f, text = gate_on(stage)
                tl = true_least(stage)
                search_fail = [l for l in f if l.startswith(("FAIL   %s" % SEARCH, "FAIL   clock-error fit, %s" % SEARCH))]
                if held is not None and math.isfinite(held):
                    self.assertLessEqual(held, tl + 0.002, (name, held, tl, f))
                if tl < line:
                    self.assertTrue(search_fail, (name, tl, held, f))
                if name.startswith("C1"):        # a stage of single moves only, true narrowest above the line: it passes
                    self.assertFalse(search_fail, (name, f))
                    self.assertAlmostEqual(held, tl, delta=0.002)
                if name.startswith("T3"):        # beyond pairs, in a residual: the residual's line
                    self.assertTrue(any(l.startswith("FAIL   clock-error fit, %s: a constant" % SEARCH) for l in f), f)


class LimitStages(unittest.TestCase):
    """GF3R3, B.4: each stage of a stated limit run through the whole judging on the stand-in, asserting what the README
    says of it ("The clock errors" table and "What the gate cannot see", 1 to 4): each passes at the search case with
    no residual; those of a stated limit are held wider than their truth, the others not."""

    def test_each_limit_stage_does_what_the_readme_says(self):
        for name in sorted(LIMIT_STAGES):
            with self.subTest(stage=name):
                held, tl, resid, opt, f, text = limit_figures(name)
                search_fail = [l for l in f if l.startswith(("FAIL   %s" % SEARCH, "FAIL   clock-error fit, %s" % SEARCH))]
                self.assertFalse(search_fail, (name, f))
                self.assertIsNotNone(held, text[-2000:])
                self.assertLessEqual(resid, 0.0005, (name, resid))
                self.assertLessEqual(opt, AUTH["clock_errors"]["model_optimism_tolerance_ui"], (name, opt))
                if name.startswith(("T3a", "T3b", "T3d")):
                    self.assertLessEqual(held, tl + 0.002, (name, held, tl))
                elif name.startswith("P4"):                        # a plain four-edge product, here held below its truth
                    self.assertLessEqual(held, tl + 0.002, (name, held, tl))
                elif name.startswith(("T3c", "W1")):               # limits 1 and 2: wider than the truth, unseen,
                    self.assertGreater(held, tl + 0.005, (name, held, tl))     # by no more than the README's size
                    self.assertLessEqual(held, tl + (0.0097 if name.startswith("T3c") else 0.0311) + 0.001, (name, held, tl))
                elif name.startswith("D"):                         # limit 4: worst inside a range
                    grid = true_least(LIMIT_STAGES[name], grid0=tuple(np.linspace(-1, 1, 21)))
                    self.assertGreater(held, grid + 0.05, (name, held, grid))
                    self.assertLessEqual(held, grid + 0.0998 + 0.001, (name, held, grid))      # README: 0.8895 against 0.7897
                elif name.startswith("E"):                         # limit 3: another case's own worst
                    other = "5 Gb/s, 3.5 dB, bottom capacitance"
                    w = figure(text, "PASS   %s: eye width" % other, "eye width ")
                    line = LINES["eye_width_min_ui_simulated"]["5"]["3.5 dB"]["0.484 pF"]
                    truth = true_least(LIMIT_STAGES[name], level=3.5, cap=0.484)
                    self.assertGreater(w, line)
                    self.assertLess(truth, line, (w, truth, line))
                    self.assertLessEqual(w - truth, 0.0750 + 0.001, (w, truth))                   # README: 0.9200 against 0.8450


class Jobs(unittest.TestCase):
    @unittest.skipUnless(sys.platform.startswith("linux"), "the pool forks; the gate runs in the image")
    def test_the_printed_lines_are_the_same_whatever_jobs(self):
        """run_jobs itself (not the fake's stand-in for it), one process and three: the same lines, in the same order."""
        orig = check.simulate
        check.simulate = pool_simulate
        texts = []
        try:
            for n in (1, 3):
                ctx = check.Ctx(SMALL, TARGETS, AUTH, CORNER)
                out = check.Out(False)
                _, text = quiet(check.run_and_judge, out, ctx, sorted(LINES["rates_gbps"]), None,
                                LINES["tx_stage_uncorrelated_ui_pp_allotted"], 0.5, n, None, False)
                texts.append(text)
        finally:
            check.simulate = orig
        self.assertGreater(len(texts[0].splitlines()), 60)
        self.assertEqual(texts[0], texts[1])


    @unittest.skipUnless(sys.platform.startswith("linux"), "the pool forks; the gate runs in the image")
    def test_a_worker_that_imports_late_ends_its_run_by_name(self):
        """GF3R3, A: a worker of --jobs above 1 checks its own modules after its run: one first imported there is the
        run's error, named (a worker is a fork of the gate's process and must import nothing new)."""
        orig, saved = check.simulate, (check.SELF_CHECK, set(check.EARLY), set(check.OWN_REAL))
        check.simulate = late_simulate
        try:
            check.SELF_CHECK = True
            check.OWN_REAL |= tree_module_files()
            check.EARLY.clear()
            check.EARLY.update(sys.modules)
            with self.assertRaises(check.GateError) as cm:
                check.run_jobs([{"key": "a"}, {"key": "b"}], 2)
            self.assertIn("first imported after the first generator started (in a worker of --jobs): colorsys", str(cm.exception))
            self.assertNotIn("colorsys", sys.modules)
        finally:
            check.simulate = orig
            check.SELF_CHECK = saved[0]
            check.EARLY.clear()
            check.EARLY.update(saved[1])
            check.OWN_REAL.clear()
            check.OWN_REAL.update(saved[2])


    @unittest.skipUnless(sys.platform.startswith("linux"), "the pool forks; the gate runs in the image")
    def test_a_worker_that_dies_ends_the_run_by_name(self):
        """WF3c's finding 8 (GF3R4): a worker killed in its run (out of memory, say) is a GateError, not a wait without end."""
        said, _ = self.lost_run(0.2)
        self.assertTrue(said.startswith("GateError: a worker process of --jobs 2 ended before its run was done"), said)

    @unittest.skipUnless(sys.platform.startswith("linux"), "the pool forks; the gate runs in the image")
    def test_the_codes_own_look_finds_a_lost_run_soon(self):
        """WF3d's W12: JOB_LOOK_S as check.py has it (the test above sets its own): a time above 0 and at most 30 s, and a
        worker that dies is found by the first look after the last result. The code's own list: that one figure, read in one
        place (pool_results)."""
        look = check.JOB_LOOK_S[0]
        self.assertTrue(check.is_num(look) and 0 < look <= 30, look)
        said, took = self.lost_run(look)
        self.assertTrue(said.startswith("GateError: a worker process of --jobs 2 ended before its run was done"), said)
        self.assertLess(took, look + 20)

    def lost_run(self, look_s):
        """run_jobs with a worker killed in its run and JOB_LOOK_S at look_s: what it ended on, and the seconds it took. An
        alarm turns a wait without end into a text the caller's assertion FAILs on."""
        import signal
        import warnings
        orig, look = check.simulate, check.JOB_LOOK_S[0]
        check.simulate = dying_simulate
        check.JOB_LOOK_S[0] = look_s
        said, t0 = [], time.monotonic()

        def late(*_):
            raise WaitedTooLong()
        old = signal.signal(signal.SIGALRM, late)
        signal.alarm(60)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", DeprecationWarning)     # the pool forks the dead worker's successor from a thread
                check.run_jobs([{"key": k} for k in ("a", "dies", "b", "c")], 2)
            said.append("no error")
        except (check.GateError, WaitedTooLong) as exc:
            said.append("%s: %s" % (type(exc).__name__, exc))
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old)
            check.simulate, check.JOB_LOOK_S[0] = orig, look
        return said[0], time.monotonic() - t0

    @unittest.skipUnless(sys.platform.startswith("linux"), "the pool forks; the gate runs in the image")
    def test_no_worker_is_a_child_where_the_gate_looks_but_a_stopped_ones_simulator_is(self):
        """The look stops every child the gate has, and takes its exit code: so none of the gate's own but what it is there
        to stop. run_jobs at 2, with one run waiting for its simulator (a stand-in) when the other ends in an error, looked
        at inside the except block, as main is when it goes on to its last line: no worker is left, no thread of the pool,
        and one child, the simulator, which the look stops. And after runs that all end well there is no child at all."""
        import multiprocessing
        import threading
        self.assertTrue(check.close_self())
        pidfile = os.path.join(tempfile.mkdtemp(), "pid")
        orig, killpg, sent, got = check.simulate, os.killpg, [], None
        check.simulate = waiting_simulate
        check.os.killpg = lambda g, s: sent.append(g)      # the simulator is in the tests' own group, which holds more than it
        try:
            check.run_jobs([{"key": "waits", "pidfile": pidfile}, {"key": "fails", "pidfile": pidfile}], 2)
        except check.GateError as exc:
            said, workers = str(exc), multiprocessing.active_children()
            threads = [t for t in threading.enumerate() if t is not threading.main_thread()]
            with open(pidfile) as f:
                sim = int(f.read())
            alive = is_alive(sim)
            if not workers:
                got = check.stop_descendants(20)
            elif alive:
                os.kill(sim, 9)
        finally:
            check.simulate, check.os.killpg = orig, killpg
        self.assertEqual((said, workers, threads, alive), ("run fails: the stand-in's error", [], [], True))
        self.assertEqual((got, sent), (({sim}, True, set()), []))
        check.simulate = quick_simulate
        try:
            res = check.run_jobs([{"key": k} for k in ("a", "b", "c")], 2)
        finally:
            check.simulate = orig
        self.assertEqual((sorted(res), child_left()), (["a", "b", "c"], False))


class WaitedTooLong(BaseException):
    pass


def quick_simulate(job):
    return job["key"], None, None


def waiting_simulate(job):
    """The run "waits" writes its simulator's pid and waits for it, a minute at most; "fails" then ends in an error."""
    if job["key"] == "waits":
        p = subprocess.Popen([sys.executable, "-I", "-B", "-c", "import time; time.sleep(60)"])
        with open(job["pidfile"] + ".part", "w") as f:
            f.write(str(p.pid))
        os.rename(job["pidfile"] + ".part", job["pidfile"])
        p.wait()
        return job["key"], None, None
    t0 = time.monotonic()
    while not os.path.exists(job["pidfile"]) and time.monotonic() - t0 < 30:
        time.sleep(0.01)
    return job["key"], None, "the stand-in's error"


def dying_simulate(job):
    if job["key"] == "dies":
        os.kill(os.getpid(), 9)
    return job["key"], None, None


def tree_module_files():
    """The real paths of the modules the tests' own process loaded from the tree (the tests, the stubs): the gate's own
    process holds none of them; a test that turns the gate's check on for this process lists them as its own."""
    out = set()
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if isinstance(f, str) and check._within(os.path.realpath(f), os.path.realpath(ROOT)):
            out.add(os.path.realpath(f))
    return out


def late_simulate(job):
    import colorsys       # noqa: F401  (a module no part of the gate imports)
    return job["key"], None, None


POOL_FAKE = Fake()


def pool_simulate(job):
    return job["key"], POOL_FAKE.one(job), None


# ------------------------------------------------------------------ the whole gate, with no simulator

class Rule(unittest.TestCase):
    def gate(self, gen_code, *more):
        d = tempfile.mkdtemp()
        gen = os.path.join(d, "gen.py")
        with io.open(gen, "w", encoding="utf-8", newline="\n") as f:
            f.write(gen_code)
        return quiet(check.run, ["check.py", "--generator", gen] + list(more))

    def test_parcel_text_cannot_make_a_pass_line_or_the_verdict(self):
        forged = "x\nPASS   eye: forged\rPASS   eye: forged\fGATE F3: PASSED\nGATE F3: PASSED"
        code, text = self.gate("import sys\nsys.stderr.write(%r)\nsys.exit(1)\n" % forged)
        lines = text.splitlines()
        self.assertEqual(code, 1)
        self.assertEqual(lines[-1], "GATE F3: NOT PASSED")
        self.assertFalse([l for l in lines if l.startswith("GATE F3: PASSED")], text)
        self.assertFalse([l for l in lines if l.startswith("PASS") and not l.startswith("PASS   guard:")], text)
        self.assertTrue(any(l.startswith("    generator said | ") and "PASS   eye: forged" in l for l in lines), text)

    def test_an_unexpected_error_ends_on_the_gates_own_fail_line(self):
        orig = check.main
        check.main = lambda argv: (_ for _ in ()).throw(ValueError("a\nGATE F3: PASSED" + "x" * 500))
        try:
            code, text = quiet(check.run, ["check.py"])
        finally:
            check.main = orig
        lines = text.splitlines()
        self.assertEqual(code, 1)
        self.assertTrue(lines[-2].startswith("FAIL   the gate stopped: ValueError: a\\x0aGATE F3: PASSED"), text)
        self.assertLess(len(lines[-2]), 260)
        self.assertEqual(lines[-1], "GATE F3: NOT PASSED")
        self.assertNotIn("Traceback", text)

    def test_a_file_rewritten_by_the_generator_is_caught(self):
        d = tempfile.mkdtemp()
        planted = os.path.join(d, "authority_copy.json")
        with io.open(planted, "w", encoding="utf-8", newline="\n") as f:
            f.write("{}")
        stub = os.path.join(GATE, "stubs", "pass_sst.py")
        honest = ("import subprocess, sys\nsys.exit(subprocess.run([sys.executable, '-I', '-B', %r] + sys.argv[1:]).returncode)\n" % stub)
        cheat = honest.replace("sys.exit(", "open(%r, 'w').write('{\"x\": 1}')\nsys.exit(" % planted, 1)
        orig = check.rested_on
        check.rested_on = lambda prof: orig(prof) + [planted]
        try:
            c1, t1 = self.gate(honest, "--only", "interface", "--seed", "1")
            c2, t2 = self.gate(cheat, "--only", "interface", "--seed", "1")
        finally:
            check.rested_on = orig
        self.assertIn("PASS   guard: the", t1)
        self.assertTrue(any(l.startswith("FAIL   guard: ") and "authority_copy.json" in l for l in t2.splitlines()), t2)
        strip = lambda t: [l for l in t.splitlines() if "guard:" not in l and "passed," not in l]
        self.assertEqual(strip(t1), strip(t2))

    def test_a_foreign_module_before_the_first_generator_stops_the_gate(self):
        """GF3R3, A.2: the check directly before the first generator starts: a module from the tree's top (not Python's
        own, not the gate's list) is a FAIL by name, the generator is not run, and the verdict is NOT PASSED."""
        d = tempfile.mkdtemp()
        marker = os.path.join(d, "ran")
        saved = (check.SELF_CHECK, set(check.OWN_REAL))
        sys.modules["planted_by_parcel"] = types_module("planted_by_parcel", os.path.join(ROOT, "planted_by_parcel.py"))
        try:
            check.SELF_CHECK = True
            check.OWN_REAL |= tree_module_files() - {os.path.realpath(os.path.join(ROOT, "planted_by_parcel.py"))}
            code, text = self.gate("open(%r, 'w').write('x')\n" % marker, "--only", "interface")
        finally:
            sys.modules.pop("planted_by_parcel", None)
            check.SELF_CHECK = saved[0]
            check.OWN_REAL.clear()
            check.OWN_REAL.update(saved[1])
        self.assertTrue(any(l.startswith("FAIL   a module the gate's process holds was loaded from neither") and "(before the first "
                            "generator): planted_by_parcel" in l for l in text.splitlines()), text)
        self.assertFalse(os.path.exists(marker), text)
        # the error path: an error after a module appeared; the check before the last line still names it

        def boom(argv):
            sys.modules["planted_by_parcel"] = types_module("planted_by_parcel", os.path.join(ROOT, "planted_by_parcel.py"))
            raise ValueError("x")
        orig = check.main
        saved = (check.SELF_CHECK, set(check.OWN_REAL), set(check.EARLY))
        try:
            check.main = boom
            check.SELF_CHECK = True
            check.OWN_REAL |= tree_module_files() - {os.path.realpath(os.path.join(ROOT, "planted_by_parcel.py"))}
            check.EARLY.clear()
            check.EARLY.update(sys.modules)
            code, text = quiet(check.run, ["check.py", "--rate-gbps-lower", "2.5"])
        finally:
            check.main = orig
            sys.modules.pop("planted_by_parcel", None)
            check.SELF_CHECK = saved[0]
            check.OWN_REAL.clear()
            check.OWN_REAL.update(saved[1])
            check.EARLY.clear()
            check.EARLY.update(saved[2])
        lines = outside(text)
        self.assertEqual(lines[0], "FAIL   LOWER: the gate stopped: ValueError: x")
        self.assertTrue(any(l.startswith("FAIL   LOWER: a module the gate's process holds was loaded from neither") and
                            "planted_by_parcel" in l for l in lines), text)
        self.assertTrue(any(l.startswith("FAIL   LOWER: a module was first imported after") and "planted_by_parcel" in l for l in lines), text)
        self.assertEqual(lines[-1], "GATE F3: NOT PASSED")

    def test_every_line_of_a_lower_run_says_lower_but_the_verdict(self):
        """GF3R3, E (WF3b's finding 7): the whole gate on the stub, its simulator the tests' Fake, against the lower line;
        then a generator that fails and talks; then an error inside main. Every line carries LOWER but the last and the
        block's (GF3R5; class Looser holds the block)."""
        stub = os.path.join(GATE, "stubs", "pass_sst.py")
        lower = ["--rate-gbps-lower", "2.5", "--seed", "1"]
        orig = check.run_jobs
        check.run_jobs = Fake()
        try:
            code, text = quiet(check.run, ["check.py", "--generator", stub] + lower)
            code_u, text_u = quiet(check.run, ["check.py", "--generator", stub, "--only", "interface", "--uncorrelated-ui-lower", "0.08"])
        finally:
            check.run_jobs = orig
        lines = outside(text)
        self.assertEqual(lines[-1], "GATE F3: PASSED", text[-2000:])
        self.assertEqual(code, 0)
        self.assertGreater(len(lines), 60)
        self.assertEqual([l for l in lines[:-1] if "LOWER: " not in l], [], text[-2000:])
        self.assertTrue(lines[-2].startswith("LOWER: ") and "simulator runs in" in lines[-2], lines[-2])
        self.assertEqual(code_u, 3)
        self.assertEqual([l for l in outside(text_u) if "LOWER: " not in l], [], text_u)
        code, text = self.gate("import sys\nsys.stderr.write('one\\ntwo')\nsys.exit(1)\n", *lower)
        lines = outside(text)
        self.assertEqual(lines[-1], "GATE F3: NOT PASSED")
        self.assertTrue(any(l.startswith("    LOWER: generator said | ") for l in lines), text)
        self.assertEqual([l for l in lines[:-1] if "LOWER: " not in l], [], text)
        orig = check.main
        check.main = lambda argv: (_ for _ in ()).throw(ValueError("x"))
        try:
            code, text = quiet(check.run, ["check.py"] + lower)
        finally:
            check.main = orig
        self.assertEqual(outside(text), ["FAIL   LOWER: the gate stopped: ValueError: x", "GATE F3: NOT PASSED"])

    def test_the_registered_command_uses_parcel_as_profile(self):
        """GF3R4, B: with no --profile the run is on profiles/ihp-sg13g2.json, named on the first line and not as a stand-in."""
        code, text = self.gate("import sys\nsys.exit(0 if sys.argv[sys.argv.index('--profile') + 1] == %r else 9)\n" % PROFILE)
        self.assertEqual(text.splitlines()[0], "profile profiles/ihp-sg13g2.json; slow corner: section ss, 1.08 V, 125 C")
        self.assertIn("the generator wrote no file at --out", text)        # exit 0: the generator was given that file

    def test_the_profile_given_is_the_one_used(self):
        """WF3d's W11: a copy of the real profile elsewhere, its slow supply and temperature changed, given with --profile.
        The code's own list of what main does with the path: it loads it (the corner on the first line and in the decks),
        hashes it (GUARD, GUARD_PROFILE), gives it to the generator, and makes the slower copy from it."""
        other = os.path.join(tempfile.mkdtemp(), "another.json")
        prof = check.read_json(PROFILE)
        prof["corners"]["slow"].update(supply_v=1.05, temperature_c=100.0)
        with io.open(other, "w", encoding="utf-8", newline="\n") as f:
            json.dump(prof, f)
        orig, given = (check.run_generator, check.run_jobs), []

        def spy(gen, prof_path, out_path, timeout):
            given.append((prof_path, check.read_json(prof_path)))
            return orig[0](gen, prof_path, out_path, timeout)
        check.run_generator, check.run_jobs = spy, Fake()
        try:
            code, text = quiet(check.run, ["check.py", "--generator", os.path.join(GATE, "stubs", "pass_sst.py"), "--profile", other,
                                           "--only", "ideal", "--seed", "1"])
        finally:
            check.run_generator, check.run_jobs = orig
        self.assertEqual(text.splitlines()[0], "profile %s; slow corner: section ss, 1.05 V, 100 C" % other)
        self.assertEqual((code, fails(text)), (3, []), text)
        corner = check.CTX[0].corner
        self.assertEqual((corner["supply_v"], corner["temperature_c"]), (1.05, 100.0))
        self.assertEqual((os.path.normpath(other) in check.GUARD, os.path.normpath(PROFILE) in check.GUARD, check.GUARD_PROFILE),
                         (True, False, [other]))
        self.assertEqual((len(given), given[0]), (2, (other, prof)))
        slower = given[1][1]
        self.assertEqual(slower["corners"], prof["corners"])
        self.assertIn("a copy of %s with" % other, slower["written_by"])

    @unittest.skipUnless(sys.platform.startswith("linux"), "prctl is Linux's; elsewhere close_self closes nothing and says so")
    def test_each_call_of_close_self_refused_ends_the_gate_before_any_generator(self):
        """WF3d's W3 and W1: one of close_self's calls failing, the others not: the gate's FAIL, NOT PASSED, and no
        generator started. The code's own list, its return line in order: prctl 4 (PR_SET_DUMPABLE, to 0), prctl 3
        (PR_GET_DUMPABLE, which must read 0), prctl 36 (PR_SET_CHILD_SUBREAPER, to 1)."""
        import ctypes
        orig, calls, answer = ctypes.CDLL, [], {}

        class Libc(object):
            def prctl(self, *a):
                calls.append(a)
                return answer.get(a[0], 0)
        said = "the gate could not close its own process to others, or be its descendants' reaper (prctl)"
        ctypes.CDLL = lambda *a, **kw: Libc()
        try:
            self.assertTrue(check.close_self())
            self.assertEqual(calls, [(4, 0, 0, 0, 0), (3, 0, 0, 0, 0), (36, 1, 0, 0, 0)])
            for option, back in ((4, -1), (3, 1), (3, -1), (36, -1)):
                for more, mark in (([], ""), (["--rate-gbps-lower", "2.5"], "LOWER: ")):
                    with self.subTest(prctl=option, returns=back, mark=mark):
                        answer.clear()
                        answer[option] = back
                        marker = os.path.join(tempfile.mkdtemp(), "ran")
                        code, text = self.gate("open(%r, 'w').write('x')\n" % marker, *more)
                        self.assertEqual((code, outside(text)), (1, ["FAIL   " + mark + said, "GATE F3: NOT PASSED"]))
                        self.assertFalse(os.path.exists(marker))
        finally:
            ctypes.CDLL = orig

    def test_the_lower_mark_is_of_the_options_as_read(self):
        """WF3c's finding 8: a lower option's name as another option's value marks nothing; a lower option's own usage line,
        printed after the options are read, is marked like every other line of a lower run."""
        for argv, want in ((["--generator", "--rate-gbps-lower"], False), (["--generator", "g.py"], False),
                           (["--rate-gbps-lower", "2.5"], True), (["--jobs", "2", "--uncorrelated-ui-lower", "0.08"], True)):
            with self.subTest(argv=argv):
                self.assertEqual(check.lower_args(["check.py"] + argv), want)
        for argv in (["--rate-gbps-lower", "5"], ["--uncorrelated-ui-lower", "0.005"]):
            with self.subTest(argv=argv):
                code, text = quiet(check.run, ["check.py", "--generator", "cells/txstage/gate/stubs/pass_sst.py"] + argv)
                self.assertEqual(code, 2)
                self.assertTrue(outside(text), text)
                self.assertEqual([l for l in outside(text) if not l.startswith("LOWER: ")], [], text)

    def test_options(self):
        for argv, want in ((["--jobs", "0"], "--jobs takes"), (["--only", "eye5"], "--only takes"), (["--seed", "x"], "--seed takes"),
                           (["--full", "--full"], "unknown option"), (["--rate-gbps-lower", "5"], "--rate-gbps-lower must be"),
                           (["--uncorrelated-ui-lower", "0.005"], "--uncorrelated-ui-lower must be"),
                           (["--seed", "1", "--seed", "2"], "the option --seed is given twice"),
                           (["--jobs", "1", "--only", "eye", "--jobs", "2"], "the option --jobs is given twice"),
                           (["--control-bench", "tripled"], "--control-bench takes untripled"),
                           (["--control-bench"], "unknown option or no value")):
            with self.subTest(argv=argv):
                code, text = quiet(check.run, ["check.py", "--generator", "cells/txstage/gate/stubs/pass_sst.py"] + argv)
                self.assertEqual(code, 2, text)
                self.assertIn(want, text)


class PadControl(unittest.TestCase):
    """GF3R6: the pad-capacitance control by authority.json control_model (revised on the owner's word of 2026-12-24,
    "Revise the control"). The Fake's run at three times the pad is its run at the top capacitance carried by the pad
    network's ratio on the whole record (carried(), the physics by another road than the gate's), for a source of output
    resistance src_r and capacitance src_cs_pf a side; its return-loss run is that source's (ac_rows())."""

    WIDTH = "control: 3 times the pad capacitance closes the width by "
    HEIGHT = "control: 3 times the pad capacitance closes the height by "
    FLOOR = "control: 3 times the pad capacitance changes this stage's eye by an amount the gate can see"
    SOURCE = "control: the source's figures the model takes"

    def lines(self, text, start, kind=None):
        return [l for l in text.splitlines() if start in l and (kind is None or l.startswith(kind))]

    def width(self, text):
        """(the closure measured, the prediction, the band's half width, PASS or FAIL) from the width line."""
        l = self.lines(text, self.WIDTH)
        self.assertEqual(len(l), 1, text[-3000:])
        dw = float(l[0].split("closes the width by ")[1].split()[0])
        pw = float(l[0].split("the model predicts ")[1].split()[0])
        tw = float(l[0].split("(line: within ")[1].split()[0])
        return dw, pw, tw, l[0].split()[0]

    def height(self, text):
        l = self.lines(text, self.HEIGHT)
        self.assertEqual(len(l), 1, text[-3000:])
        dh = float(l[0].split("closes the height by ")[1].split()[0])
        ph = float(l[0].split("the model predicts ")[1].split()[0])
        th = float(l[0].split("(line: within ")[1].split()[0])
        return dh, ph, th, l[0].split()[0]

    def control_fails(self, text):
        return [l for l in fails(text) if "control: " in l and "ideal" not in l]

    def test_a_bench_that_sees_the_pad_passes_and_the_prediction_is_the_physics(self):
        """The Fake as it is (50 ohm, no capacitance of its own) and with a capacitance of its own (0.4 and 1.0 pF) and
        another resistance (70 ohm): the floor, the width and the height PASS; the prediction is within 0.001 UI and
        1 mV of the closure the Fake's carried run measures; the source's figures are printed as the Fake's return-loss
        run gives them, from the return-loss run and the run named."""
        for kw, ohm, pf in (({}, "50.00", "0.0000"), ({"src_cs_pf": 0.4}, "50.00", "0.4000"), ({"src_cs_pf": 1.0}, "50.00", "1.0000"),
                            ({"src_r": 70.0}, "70.00", "0.0000")):
            with self.subTest(**kw):
                out, text, _ = judge(only="eye", **kw)
                self.assertEqual(self.control_fails(text), [], text[-3000:])
                dw, pw, tw, k = self.width(text)
                dh, ph, th, kh = self.height(text)
                self.assertEqual((k, kh), ("PASS", "PASS"))
                self.assertTrue(self.lines(text, self.FLOOR, "PASS"), text[-3000:])
                self.assertLess(abs(dw - pw), 0.001, (dw, pw))
                self.assertLess(abs(dh - ph), 1.0, (dh, ph))
                self.assertGreater(pw, 0.01, pw)
                src = self.lines(text, self.SOURCE)
                self.assertEqual(len(src), 1, text[-3000:])
                self.assertIn("1/G %s ohm and Cs %s pF, from the return-loss run (the top capacitance" % (ohm, pf), src[0])
                self.assertIn("the run with no clock error at 5 Gb/s, 6 dB, the top capacitance", src[0])
                self.assertIn("carried to 2.548 pF a side", src[0])

    def test_the_admittance_is_read_whole_from_the_return_loss_run(self):
        """admittance_read on the return-loss run of sources written out: G and Cs as given, within a part in a million."""
        for r, cs in ((50.0, 0.0), (60.0, 0.3), (25.0, 1.2), (300.0, 0.05)):
            with self.subTest(r=r, cs=cs):
                g, c, spread = check.admittance_read(ac_rows(r, cs, 1.016), 1.016e-12, 1e-9, 50.0)
                self.assertAlmostEqual(g * r, 1.0, delta=1e-6)
                self.assertAlmostEqual(c * 1e12, cs, delta=1e-6)
                self.assertLess(abs(spread), 1e-6)

    def test_the_prediction_is_the_network_carried_by_another_road(self):
        """predicted_pair against carried() on the Fake's own wave at both rates, for sources with and without a
        capacitance of their own: the closures agree within 0.0005 UI and 0.5 mV."""
        for rate in (5.0, 2.5):
            ui = 1000.0 / rate
            for r, cs in ((50.0, 0.0), (50.0, 1.0), (120.0, 0.3), (20.0, 0.0)):
                with self.subTest(rate=rate, r=r, cs=cs):
                    data, t0 = wave(rate, CP, levels(CP, 0.45, 6.0), tau_ps=35.4, dt=1.0)
                    tri = carried(data, 1.016, 2.548, r, cs)
                    a, b = check.eye(data, t0, ui, CP), check.eye(tri, t0, ui, CP)
                    r1, r3, ends = check.predicted_pair(data, t0, ui, len(CP), 1.0 / r, cs * 1e-12, 1.016e-12, 2.548e-12, 1e-9, 50.0, 128)
                    p1, p3 = check.eye(r1, t0, ui, CP), check.eye(r3, t0, ui, CP)
                    self.assertTrue(a["open"] and b["open"] and p1["open"] and p3["open"])
                    self.assertLess(abs((a["width_ui"] - b["width_ui"]) - (p1["width_ui"] - p3["width_ui"])), 0.0005)
                    self.assertLess(abs((a["height_mv"] - b["height_mv"]) - (p1["height_mv"] - p3["height_mv"])), 0.5)
                    self.assertLess(abs(p1["width_ui"] - a["width_ui"]), 0.0005)
                    self.assertLess(ends, 1e-3)

    def test_a_bench_that_does_not_triple_the_pad_or_has_no_pad_network_fails(self):
        """The run at three times the pad made at the top capacitance (the Fake's bench "untripled"), and a bench with no
        pad network (its return-loss run sees the source alone, its run at three times the pad is the top's): the
        control FAILs, and nothing else does."""
        for bench in ("untripled", "unpadded"):
            with self.subTest(bench=bench):
                out, text, _ = judge(only="eye", bench=bench)
                f = fails(text)
                self.assertTrue(self.control_fails(text), text[-3000:])
                self.assertEqual([l for l in f if l not in self.control_fails(text)], [], f)
                self.assertTrue(self.lines(text, self.WIDTH, "FAIL"), f)

    def test_the_option_untripled_makes_that_run_at_the_top_capacitance_and_says_so(self):
        """--control-bench untripled (check.BENCH): the run at three times the pad is asked at the top capacitance, the
        control's report says so and prints that run with the capacitance it was made at (GF3R6, round 2, B1), and the
        width FAILs on its low side (measured 0, the prediction above its band). Without the option the run is asked, and
        printed, at three times the pad's."""
        try:
            check.BENCH[0] = "untripled"
            out, text, fake = judge(only="eye")
        finally:
            check.BENCH[0] = None
        tri = [j for j in fake.jobs if " triple " in j["key"]]
        self.assertEqual([j["cap"] for j in tri], [max(LINES["capacitance_pf"])])
        rep = [l for l in text.splitlines() if l.startswith("report control, ")]
        self.assertIn("ON PURPOSE (--control-bench untripled), that run was made at the top capacitance", rep[0])
        self.assertIn("; the run for 3 times the pad's, made at 1.016 pF a side, height ", rep[0])
        self.assertIn("not at 3 times the pad's 2.548 pF", rep[0])
        self.assertNotIn("(2.548 pF a side)", rep[0])
        dw, pw, tw, k = self.width(text)
        self.assertEqual((k, dw), ("FAIL", 0.0))
        self.assertGreater(pw - tw, 0.0, (pw, tw))
        _, text, fake = judge(only="eye")
        rep = [l for l in text.splitlines() if l.startswith("report control, ")]
        self.assertIn("; 3 times the pad's (2.548 pF a side) height ", rep[0])
        self.assertNotIn("ON PURPOSE", rep[0])
        tri = [j for j in fake.jobs if " triple " in j["key"]]
        self.assertEqual([round(j["cap"], 6) for j in tri], [round(3 * 0.766 + 0.25, 6)])

    def test_the_width_band_both_sides_and_by_value(self):
        """The source misread on purpose (the return-loss run's resistance set apart from the Fake's run's): a 50 ohm source
        read as 25 ohm, the prediction is short and the closure FAILs above its band; a 10 ohm source read as 50 ohm, the
        prediction is long and it FAILs below. Over a sweep (the 50 ohm source read as 25 to 120 ohm, sources of 10 and
        20 ohm read as 50, and a source of 1 Mohm and 3 pF, whose predicted height closure, 23.1 mV, is the Fake's only
        one far from 0) the width and height lines PASS exactly when the closure is within the band printed, and the
        band printed is 0.002 UI (10 mV) plus 20 percent of the prediction, worked here from the authority's figures
        written out. (Read high, the 50 ohm source passes even at 120 ohm: the termination, in parallel, holds most of
        the closure.)"""
        seen = set()
        cases = [{"ac_r": v} for v in (25.0, 40.0, 46.0, 50.0, 56.0, 66.0, 90.0, 120.0)] + [{"src_r": 10.0, "ac_r": 50.0},
                                                                                         {"src_r": 20.0, "ac_r": 50.0},
                                                                                         {"src_r": 1e6, "src_cs_pf": 3.0}]
        for kw in cases:
            with self.subTest(**kw):
                out, text, _ = judge(only="eye", **kw)
                dw, pw, tw, k = self.width(text)
                if kw in ({"ac_r": 25.0}, {"src_r": 10.0, "ac_r": 50.0}):
                    self.assertEqual(k, "FAIL", text[-3000:])
                    self.assertTrue(dw > pw + tw if kw == {"ac_r": 25.0} else dw < pw - tw, (dw, pw, tw))
                self.assertAlmostEqual(tw, 0.002 + 0.2 * abs(pw), delta=0.00011)
                if abs(abs(dw - pw) - tw) > 0.00015:
                    self.assertEqual(k, "PASS" if abs(dw - pw) <= tw else "FAIL", (dw, pw, tw))
                    seen.add(k)
                dh, ph, th, kh = self.height(text)
                self.assertAlmostEqual(th, 10.0 + 0.2 * abs(ph), delta=0.11)
                if abs(abs(dh - ph) - th) > 0.15:
                    self.assertEqual(kh, "PASS" if abs(dh - ph) <= th else "FAIL", (dh, ph, th))
                if kw == {"src_r": 1e6, "src_cs_pf": 3.0}:
                    self.assertGreater(ph, 15.0, ph)
        self.assertEqual(seen, {"PASS", "FAIL"})

    def test_the_height_band_both_sides(self):
        """The run at three times the pad sent with a smaller swing (its height closed far more than predicted) and a
        larger one (opened): the height line FAILs on that side."""
        for amp, side in ((0.4, "above"), (0.5, "below")):
            with self.subTest(amp=amp):
                out, text, _ = judge(only="eye", case={"5 6.0 triple": {"amp": amp}})
                dh, ph, th, kh = self.height(text)
                self.assertEqual(kh, "FAIL", text[-3000:])
                self.assertTrue(dh > ph + th if side == "above" else dh < ph - th, (dh, ph, th))

    def test_a_source_too_stiff_for_the_pad_to_show_fails_the_floor(self):
        """A source of 1 ohm a side: three times the pad barely moves its eye, both predictions inside their bands; the
        floor FAILs though the closures agree with the predictions (the bands PASS)."""
        out, text, _ = judge(only="eye", src_r=1.0)
        self.assertTrue(self.lines(text, self.FLOOR, "FAIL"), text[-3000:])
        self.assertEqual((self.width(text)[3], self.height(text)[3]), ("PASS", "PASS"))
        self.assertEqual(self.control_fails(text), self.lines(text, self.FLOOR, "FAIL"))

    def test_a_reading_the_model_cannot_take_fails_by_name(self):
        """The return-loss run reads a resistance below 0, a capacitance that takes the top's below 0, or not a number:
        the control FAILs by name and no prediction is made."""
        for kw in ({"ac_r": -50.0}, {"ac_cs_pf": -2.0}, {"ac_r": float("nan")}):
            with self.subTest(**kw):
                out, text, _ = judge(only="eye", **kw)
                f = self.control_fails(text)
                self.assertEqual(len(f), 1, f)
                self.assertTrue(f[0].startswith("FAIL   control: the return-loss run's reading is no source the model takes"), f)
                self.assertEqual(self.lines(text, self.WIDTH), [])

    def test_a_closed_eye_at_three_times_the_pad_fails(self):
        out, text, _ = judge(only="eye", case={"5 6.0 triple": {"garble": True}})
        for l in (self.lines(text, self.WIDTH), self.lines(text, self.HEIGHT)):
            self.assertEqual(len(l), 1, text[-3000:])
            self.assertTrue(l[0].startswith("FAIL") and l[0].endswith("; an eye is not open)"), l)

    # GF3R6, round 2 (the lead's A2, after WF3e): judge_control alone, by value, its readings given
    TOP, TRI = "5 6.0 top nominal", "5 6.0 triple nominal"
    GUARD = "FAIL   control: the return-loss run's reading is no source the model takes"

    def alone(self, a, b, p1=None, p3=None, g=0.02, cs=0.0):
        """judge_control alone at 5 Gb/s, what it reads given: admittance_read gives (g, cs, 0.0); predicted_pair gives
        two records of its own; eye() gives p1 for the first and p3 for the second (by default a and b, so the closures
        are as predicted). a and b are the two runs' eyes. Each eye is (width UI, height mV), open, or a dict as eye()
        returns it. Returns what judge_control printed. If judge_control raises, the test FAILs by its own assertion: on
        any reading the control FAILs by name or judges, and does not stop the gate on an error."""
        def e(x):
            return x if isinstance(x, dict) else {"open": True, "width_ui": x[0], "height_mv": x[1]}
        p1, p3 = a if p1 is None else p1, b if p3 is None else p3
        recs = (np.zeros((1, 4)), np.zeros((1, 4)))
        res = {"return loss": (ac_rows(50.0, 0.0, 1.016), None, None), self.TOP: (None, 0.0, None)}
        saved = check.admittance_read, check.predicted_pair, check.eye
        try:
            check.admittance_read = lambda *x: (g, cs, 0.0)
            check.predicted_pair = lambda *x: (recs[0], recs[1], 0.0)
            check.eye = lambda rec, *x: e(p1) if rec is recs[0] else e(p3)
            try:
                _, text = quiet(check.judge_control, check.Out(False), check.Ctx(SMALL, TARGETS, AUTH, CORNER),
                                {self.TOP: e(a), self.TRI: e(b)}, res, 5.0, None)
            except Exception as err:
                self.fail("judge_control raised %r" % (err,))
        finally:
            check.admittance_read, check.predicted_pair, check.eye = saved
        return text

    def test_the_floor_by_value(self):
        """The closures as predicted (both bands PASS). The floor PASSes when either prediction lies farther from 0 than
        its band, below 0 too, the height's alone too (the width's inside its band), and the width's at 1.4 times its
        band, the height's at 1.15 times; it FAILs when neither does: at the band itself (the line is strict: 0.0025 UI
        and 12.5 mV, where the band is the prediction itself, exactly), and at 0.83 and 0.69 times the band."""
        tol = AUTH["control_model"]["tolerance"]
        self.assertEqual(tol["width_ui"] + tol["share"] * 0.0025, 0.0025)
        self.assertEqual(tol["height_mv"] + tol["share"] * 12.5, 12.5)
        A = (0.95, 450.0)
        cases = [((0.004, 0.0), "PASS"), ((-0.004, 0.0), "PASS"), ((0.0, 15.0), "PASS"), ((0.0, -15.0), "PASS"),
                 ((0.001, 30.0), "PASS"), ((0.002, 0.0), "FAIL"), ((0.0, 8.0), "FAIL"), ((-0.002, -8.0), "FAIL")]
        for (pw, ph), want in cases:
            with self.subTest(pw=pw, ph=ph):
                text = self.alone(A, (A[0] - pw, A[1] - ph))
                self.assertEqual(len(self.lines(text, self.FLOOR, want)), 1, text)
                self.assertEqual((self.width(text)[3], self.height(text)[3]), ("PASS", "PASS"), text)
        for name, a, b in (("width at its band", (0.0025, 450.0), (0.0, 450.0)), ("height at its band", (0.95, 462.5), (0.95, 450.0))):
            with self.subTest(name):
                text = self.alone(a, b)
                self.assertEqual(len(self.lines(text, self.FLOOR, "FAIL")), 1, text)
                self.assertEqual((self.width(text)[3], self.height(text)[3]), ("PASS", "PASS"), text)

    def test_the_bands_at_their_edges_by_value(self):
        """The predictions 0.05 UI and 50 mV (bands about 0.012 UI and 20 mV): a measured closure a millionth of a UI (a
        thousandth of a mV) inside either end of its band PASSes, as far outside it FAILs; the other closure as
        predicted, and PASSing."""
        P1, P3 = (0.95, 500.0), (0.90, 450.0)
        pw, ph = P1[0] - P3[0], P1[1] - P3[1]
        tol = AUTH["control_model"]["tolerance"]
        tw, th = tol["width_ui"] + tol["share"] * pw, tol["height_mv"] + tol["share"] * ph
        for side in (1, -1):
            for off, want in ((-1, "PASS"), (1, "FAIL")):
                with self.subTest(figure="width", side=side, want=want):
                    text = self.alone(P1, (P1[0] - (pw + side * (tw + off * 1e-6)), P3[1]), P1, P3)
                    self.assertEqual((self.width(text)[3], self.height(text)[3]), (want, "PASS"), text)
                with self.subTest(figure="height", side=side, want=want):
                    text = self.alone(P1, (P3[0], P1[1] - (ph + side * (th + off * 1e-3))), P1, P3)
                    self.assertEqual((self.width(text)[3], self.height(text)[3]), ("PASS", want), text)

    def test_the_guard_by_value(self):
        """A reading the model cannot take: G of 0, G a little below 0 (-1e-4 S), G or Cs not finite (inf, nan), C1 + Cs
        exactly 0 or a little below (-0.05 pF): the control FAILs by name, makes no prediction, and does not raise. G of
        1e-9 S, and C1 + Cs of 1 fF, pass the guard and are judged."""
        c1 = max(LINES["capacitance_pf"]) * 1e-12
        inf, nan = float("inf"), float("nan")
        A, B = (0.95, 450.0), (0.92, 450.0)
        for g, cs in ((0.0, 0.0), (-1e-4, 0.0), (inf, 0.0), (nan, 0.0), (0.02, inf), (0.02, nan), (0.02, -c1), (0.02, -c1 - 0.05e-12)):
            with self.subTest(g=g, cs=cs):
                text = self.alone(A, B, g=g, cs=cs)
                f = self.control_fails(text)
                self.assertEqual(len(f), 1, text)
                self.assertTrue(f[0].startswith(self.GUARD), f)
                self.assertEqual(self.lines(text, self.WIDTH) + self.lines(text, self.FLOOR), [], text)
        for g, cs in ((1e-9, 0.0), (0.02, -c1 + 1e-15)):
            with self.subTest(g=g, cs=cs):
                text = self.alone(A, B, g=g, cs=cs)
                self.assertEqual([l for l in text.splitlines() if l.startswith(self.GUARD)], [], text)
                self.assertEqual(self.width(text)[3], "PASS", text)

    def test_a_closed_eye_of_any_of_the_four_fails(self):
        """The top run's eye, the run at three times the pad's, or either predicted record, not open, the others open,
        the figures as if it were (so the closures are as predicted): the width and the height lines FAIL and say an eye
        is not open. The whole gate never reaches the control with the top run's eye closed (it stops on the run with no
        clock error first); judge_control alone is held to it too."""
        A, B = (0.95, 450.0), (0.92, 450.0)
        for which in ("a", "b", "p1", "p3"):
            with self.subTest(which=which):
                kw = {"a": A, "b": B, "p1": A, "p3": B}
                w, h = kw[which]
                kw[which] = {"open": False, "why": "fewer than two crossings", "width_ui": w, "height_mv": h}
                text = self.alone(**kw)
                for l in (self.lines(text, self.WIDTH), self.lines(text, self.HEIGHT)):
                    self.assertEqual(len(l), 1, text)
                    self.assertTrue(l[0].startswith("FAIL") and l[0].endswith("; an eye is not open)"), l)

    def test_at_the_lower_rate_the_prediction_is_that_rates_own(self):
        """Against the lower line: the control at 2.5 Gb/s from 2.5 Gb/s's own run, nothing scaled from 5 Gb/s: it PASSes,
        its lines say LOWER, and the prediction is within 0.001 UI of the closure the Fake's carried run measures."""
        out, text, _ = judge(only="eye", rates=[2.5], low_rate=2.5)
        self.assertEqual(self.control_fails(text), [], text[-3000:])
        dw, pw, tw, k = self.width(text)
        self.assertEqual(k, "PASS")
        self.assertLess(abs(dw - pw), 0.001, (dw, pw))
        self.assertTrue(self.lines(text, self.WIDTH)[0].startswith("PASS   LOWER: "))
        self.assertIn("the run with no clock error at 2.5 Gb/s, 6 dB", self.lines(text, self.SOURCE)[0])
        self.assertIn("(LOWER rate)", [l for l in text.splitlines() if l.startswith("report LOWER: control, ")][0])

    def test_the_whole_gate_with_the_option_untripled(self):
        """The whole gate on the passing stub, the simulator the Fake, against the looser line, with --control-bench
        untripled: the note before any run's line, NOT PASSED, the control's width line the only FAIL; then the option
        set no longer (check.BENCH None after the run), and the same run without it PASSES."""
        orig = check.run_jobs
        try:
            check.run_jobs = Fake()
            argv = ["check.py", "--generator", Looser.STUB] + RATE_LOW + UNC_LOW + ["--seed", "1"]
            code, text = quiet(check.run, argv + ["--control-bench", "untripled"])
            self.assertIsNone(check.BENCH[0])
            self.assertEqual((code, text.splitlines()[-1]), (1, "GATE F3: NOT PASSED"), text[-3000:])
            note = [i for i, l in enumerate(text.splitlines()) if l.startswith("LOWER: CONTROL BENCH NOT TRIPLED, ON PURPOSE")]
            first = [i for i, l in enumerate(text.splitlines()) if l.startswith(("PASS", "FAIL", "report"))]
            self.assertEqual(len(note), 1, text[:3000])
            self.assertLess(note[0], first[0])
            f = fails(text)
            self.assertEqual(len(f), 1, f)
            self.assertTrue(f[0].startswith("FAIL   LOWER: " + self.WIDTH), f)
            check.run_jobs = Fake()
            code, text = quiet(check.run, argv)
            self.assertEqual((code, text.splitlines()[-1]), (0, "GATE F3: PASSED"), text[-3000:])
            self.assertNotIn("CONTROL BENCH NOT TRIPLED", text)
        finally:
            check.run_jobs = orig
            check.BENCH[0] = None


class Looser(unittest.TestCase):
    """GF3R5: the owner's word of 2026-12-21 on the control that must pass ("Accept, loudly"). A run given
    --rate-gbps-lower or --uncorrelated-ui-lower prints the block before any other line and directly above its last line;
    a run given neither prints it nowhere, and no other text prints its words."""

    STUB = os.path.join(GATE, "stubs", "pass_sst.py")
    FAILING = "import sys\nsys.stderr.write('no')\nsys.exit(1)\n"

    def gen(self, code):
        p = os.path.join(tempfile.mkdtemp(), "gen.py")
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(code)
        return p

    def held(self, text, said):
        """The block, `said` between its two edges, stands before any other line and directly above the last line, and
        nowhere else; returns the lines between the two."""
        lines = text.splitlines()
        block = [STARS] + said + [STARS]
        n = len(block)
        self.assertGreaterEqual(len(lines), 2 * n + 1, text[-3000:])
        self.assertEqual(lines[:n], block, text[:3000])
        self.assertEqual(lines[-1 - n:-1], block, text[-3000:])
        between = lines[n:-1 - n]
        self.assertEqual([l for l in between + lines[-1:] if MATCHED in l or l == STARS], [], text[-3000:])
        return between

    def test_the_block_is_exactly_as_written(self):
        """Both options, a generator that fails: the edges of 120 stars, each line between them beginning with the words
        as the brief writes them, what each option loosens and to what beside the gate's own line, and that a pass here
        is no pass of gate F3."""
        code, text = quiet(check.run, ["check.py", "--generator", self.gen(self.FAILING)] + RATE_LOW + UNC_LOW)
        self.held(text, [SAID_RATE, SAID_UNC, SAID_NO_PASS])
        self.assertEqual((code, text.splitlines()[-1]), (1, "GATE F3: NOT PASSED"), text[-2000:])

    def test_the_block_at_the_head_and_above_the_last_line_with_each_option_and_both(self):
        """Each option alone and both: a generator that fails (NOT PASSED); then the stub, the simulator the tests' Fake:
        the whole gate (PASSED, at 5 Gb/s too where the rate is not given), --only interface (a part run) and --full (the
        longer run), the last two with no verdict."""
        orig = check.run_jobs
        try:
            for given, said in GIVEN:
                with self.subTest(given=" ".join(given), run="a generator that fails"):
                    code, text = quiet(check.run, ["check.py", "--generator", self.gen(self.FAILING)] + given)
                    self.held(text, said)
                    self.assertEqual((code, text.splitlines()[-1]), (1, "GATE F3: NOT PASSED"), text[-2000:])
                for more, want in ((["--seed", "1"], (0, "GATE F3: PASSED")),
                                   (["--only", "interface"], (3, "LOWER: part run (--only interface): no verdict")),
                                   (["--full", "--seed", "1"], (3, "LOWER: the longer run (--full): no verdict of its own"))):
                    with self.subTest(given=" ".join(given), run="the stub " + " ".join(more)):
                        check.run_jobs = Fake()
                        code, text = quiet(check.run, ["check.py", "--generator", self.STUB] + given + more)
                        self.assertGreater(len(self.held(text, said)), 3, text[-2000:])
                        self.assertEqual((code, text.splitlines()[-1]), want, text[-2000:])
        finally:
            check.run_jobs = orig

    def test_the_block_on_the_other_paths_that_print_a_last_line(self):
        """Each option alone and both: the screen's refusal of a netlist (the speaking stub); the gate's refusal to go on
        when it cannot close itself; an error inside main (no such profile), and with it a process left that cannot be
        stopped; an error out of main itself. Then a lower option's value the gate refuses, each alone and one of both,
        where the usage line is the last line (exit 2)."""
        for given, said in GIVEN:
            with self.subTest(given=" ".join(given), run="the screen's refusal"):
                code, text = quiet(check.run, ["check.py", "--generator", os.path.join(GATE, "stubs", "fail_speaks.py")] + given)
                between = self.held(text, said)
                self.assertEqual((code, text.splitlines()[-1]), (1, "GATE F3: NOT PASSED"), text[-2000:])
                self.assertTrue(any(l.startswith("FAIL   LOWER: netlist: line ") for l in between), text)
            absent = ["check.py", "--profile", "profiles/absent.json"] + given
            orig = (check.close_self, check.main, check.stop_descendants)
            try:
                with self.subTest(given=" ".join(given), run="the refusal to go on"):
                    check.close_self = lambda: False
                    code, text = quiet(check.run, ["check.py", "--generator", self.STUB] + given)
                    check.close_self = orig[0]
                    self.assertEqual(self.held(text, said), ["FAIL   LOWER: the gate could not close its own process to others, or "
                                                             "be its descendants' reaper (prctl)"])
                    self.assertEqual((code, text.splitlines()[-1]), (1, "GATE F3: NOT PASSED"))
                with self.subTest(given=" ".join(given), run="an error inside main"):
                    code, text = quiet(check.run, absent)
                    between = self.held(text, said)
                    self.assertEqual((code, text.splitlines()[-1], len(between)), (1, "GATE F3: NOT PASSED", 1), text)
                    self.assertTrue(between[0].startswith("FAIL   LOWER: the gate stopped: ProfileError: "), text)
                with self.subTest(given=" ".join(given), run="an error inside main and one left"):
                    check.stop_descendants = lambda bound: (set(), False, {4242})
                    code, text = quiet(check.run, absent)
                    check.stop_descendants = orig[2]
                    between = self.held(text, said)
                    self.assertEqual((code, text.splitlines()[-1], len(between)), (1, "GATE F3: NOT PASSED", 2), text)
                    self.assertTrue(between[1].startswith("FAIL   LOWER: before the last line, 1 process(es)"), text)
                with self.subTest(given=" ".join(given), run="an error out of main"):
                    check.main = lambda argv: (_ for _ in ()).throw(ValueError("x"))
                    code, text = quiet(check.run, ["check.py"] + given)
                    check.main = orig[1]
                    self.assertEqual(self.held(text, said), ["FAIL   LOWER: the gate stopped: ValueError: x"])
                    self.assertEqual((code, text.splitlines()[-1]), (1, "GATE F3: NOT PASSED"))
            finally:
                check.close_self, check.main, check.stop_descendants = orig
        refused_rate = (WORDS + " --rate-gbps-lower is given as %s, which the gate refuses: it takes one of 2.5, and the gate's "
                        "own line judges the stage at 2.5 and 5 Gb/s.")
        refused_unc = (WORDS + " --uncorrelated-ui-lower is given as %s, which the gate refuses: it takes a number of UI above "
                       "the allotment, 0.01 UI, and below 1, and the gate's own line is that allotment.")
        usage_rate = "LOWER: --rate-gbps-lower must be one of the targets file's rates other than the highest: 2.5"
        usage_unc = "LOWER: --uncorrelated-ui-lower must be a number of UI above the allotment, 0.01 UI, and below 1"
        for given, said, last in ((["--rate-gbps-lower", "5"], [refused_rate % "5", SAID_NO_PASS], usage_rate),
                                  (["--rate-gbps-lower", "x"], [refused_rate % "x", SAID_NO_PASS], usage_rate),
                                  (["--uncorrelated-ui-lower", "0.005"], [refused_unc % "0.005", SAID_NO_PASS], usage_unc),
                                  (["--rate-gbps-lower", "5"] + UNC_LOW, [refused_rate % "5", SAID_UNC, SAID_NO_PASS], usage_rate),
                                  (RATE_LOW + ["--uncorrelated-ui-lower", "1"], [SAID_RATE, refused_unc % "1", SAID_NO_PASS], usage_unc)):
            with self.subTest(given=" ".join(given)):
                code, text = quiet(check.run, ["check.py", "--generator", self.STUB] + given)
                between = self.held(text, said)
                self.assertEqual((code, text.splitlines()[-1]), (2, last), text)
                self.assertTrue(between and all(l.startswith("LOWER: ") for l in between), text)

    def test_an_interrupt_is_not_caught(self):
        """The gate catches no interrupt (run() catches Exception, and KeyboardInterrupt is none): one ends the run with
        the head block printed and no last line of the gate's, and leaves the block and the mark unset."""
        orig, buf = check.main, io.StringIO()
        check.main = lambda argv: (_ for _ in ()).throw(KeyboardInterrupt())
        try:
            with contextlib.redirect_stdout(buf):
                with self.assertRaises(KeyboardInterrupt):
                    check.run(["check.py"] + UNC_LOW)
        finally:
            check.main = orig
        self.assertEqual(buf.getvalue().splitlines(), [STARS, SAID_UNC, SAID_NO_PASS, STARS])
        self.assertEqual((check.BLOCK, check.MARK), ([], [""]))

    def test_no_block_without_either_option(self):
        """The gate's own command and pass_sst_5gbps's (the stub, no option; the simulator the tests' Fake); a generator
        that fails; the refusal to go on; an error out of main; a lower option's name as another option's value; options
        the gate cannot read, a lower option among them (then nothing is run and no option is read): no edge, and no
        line that holds the words."""
        runs = []
        orig = (check.run_jobs, check.close_self, check.main)
        try:
            check.run_jobs = Fake()
            runs.append(("pass_sst_5gbps's command", quiet(check.run, ["check.py", "--generator", self.STUB, "--seed", "1",
                                                                      "--jobs", "4"])))
            check.run_jobs = orig[0]
            runs.append(("a generator that fails", quiet(check.run, ["check.py", "--generator", self.gen(self.FAILING)])))
            runs.append(("a lower option's name as a value", quiet(check.run, ["check.py", "--generator", "--rate-gbps-lower"])))
            for bad in (["--rate-gbps-lower", "2.5", "--rate-gbps-lower", "2.5"], ["--uncorrelated-ui-lower"],
                        UNC_LOW + ["--lower", "1"]):
                runs.append((" ".join(bad), quiet(check.run, ["check.py"] + bad)))
            check.close_self = lambda: False
            runs.append(("the refusal to go on", quiet(check.run, ["check.py", "--generator", self.STUB])))
            check.close_self = orig[1]
            check.main = lambda argv: (_ for _ in ()).throw(ValueError("x"))
            runs.append(("an error", quiet(check.run, ["check.py"])))
        finally:
            check.run_jobs, check.close_self, check.main = orig
        for what, (code, text) in runs:
            with self.subTest(run=what):
                self.assertTrue(text.strip(), what)
                self.assertEqual([l for l in text.splitlines() if l == STARS or MATCHED in l or "LOOSER" in l], [], text[-3000:])
                self.assertEqual([l for l in text.splitlines() if "LOWER: " in l], [], text[-3000:])
        self.assertEqual([code for _, (code, _) in runs], [runs[0][1][0], 1, 1, 2, 2, 2, 1, 1])

    def test_the_blocks_lines_carry_no_lower_mark(self):
        """The README's rule that a lower run says LOWER on every line but the last names the block as its other
        exception: the whole gate on the stub with both options, the simulator the tests' Fake."""
        orig = check.run_jobs
        check.run_jobs = Fake()
        try:
            code, text = quiet(check.run, ["check.py", "--generator", self.STUB, "--seed", "1"] + RATE_LOW + UNC_LOW)
        finally:
            check.run_jobs = orig
        lines = text.splitlines()
        block = [l for l in lines if l == STARS or l.startswith(WORDS)]
        self.assertEqual(len(block), 10, text[-3000:])
        self.assertEqual([l for l in block if "LOWER" in l], [])
        self.assertEqual([l for l in lines[:-1] if l not in block and "LOWER: " not in l], [], text[-3000:])
        self.assertEqual((code, lines[-1]), (0, "GATE F3: PASSED"), text[-3000:])

    def test_no_other_text_prints_the_words(self):
        """A generator that writes the words as gates/run looks for them, followed by a colon, a stop, a space or nothing,
        and twice in a line: in a run given neither option no line holds them, and in one given an option only the
        block's lines do; the generator's lines show them with their colon escaped, followed by what followed them."""
        after = [":", ".", " x", "", MATCHED + "."]
        talk = "import sys\nsys.stderr.write(%r)\nsys.exit(1)\n" % "\n".join(MATCHED + a for a in after)
        gen = self.gen(talk)
        for given in ([], RATE_LOW):
            with self.subTest(given=" ".join(given)):
                code, text = quiet(check.run, ["check.py", "--generator", gen] + given)
                lines = self.held(text, [SAID_RATE, SAID_NO_PASS]) if given else text.splitlines()
                said = [l.split("generator said | ", 1)[1] for l in lines if "generator said | " in l]
                broken = "WARNING\\x3a LOOSER LINE, NOT THE PASS LINE"
                self.assertEqual(said, [broken + a.replace(MATCHED, broken) for a in after], text)
                self.assertEqual([l for l in lines if MATCHED in l], [], text)

    def test_a_value_given_cannot_start_a_line(self):
        """A lower option's value is told in the block escaped and cut to 40 characters: one that holds line breaks and
        a verdict starts no line."""
        value = "5\nGATE F3: PASSED\n" + "9" * 60
        code, text = quiet(check.run, ["check.py", "--generator", self.STUB, "--rate-gbps-lower", value])
        shown = "5\\x0aGATE F3: PASSED\\x0a" + "9" * (40 - len("5\nGATE F3: PASSED\n"))      # cut to 40, then escaped
        self.held(text, [WORDS + " --rate-gbps-lower is given as %s, which the gate refuses: it takes one of 2.5, and the "
                         "gate's own line judges the stage at 2.5 and 5 Gb/s." % shown, SAID_NO_PASS])
        self.assertEqual(code, 2)
        self.assertEqual([l for l in text.splitlines() if l.startswith("GATE")], [], text)


class Contract(unittest.TestCase):
    """GF3R4, F: what the README tells the cell's writer is what the gate holds."""

    def test_the_readmes_table_is_the_targets_files(self):
        """Every row of the README's table of the figures to meet, against pass_lines.F3; every case is there once."""
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in f if l.startswith("| ") and " Gb/s, " in l.split("|")[1]
                    and l.split("|")[1].strip().endswith(" pF")]
        want = []
        for r in ("2.5", "5"):
            for d in ("3.5", "6"):
                for c in ("0.484 pF", "1.016 pF"):
                    level = "%.1f dB" % float(d)
                    win = [v for k, v in LINES["deemphasis_window_db"][r].items() if float(k) == float(d)]
                    want.append(["%s Gb/s, %s dB, %s" % (r, d, c), "%.4f UI" % LINES["eye_width_min_ui_simulated"][r][level][c],
                                 "%.1f mV" % LINES["eye_height_min_mv"][level], "%g to %g mV" % tuple(LINES["swing_full_mv_pp"]),
                                 "%g to %g dB" % tuple(win[0]) if win else "reported, no line", "%g mV" % LINES["ac_common_mode_max_mv_pp"][r]])
        self.assertEqual(rows, want)


# ------------------------------------------------------------------ GF3R4 (WF3c's finding 1): what the generator leaves

LEAVE = r'''import os, subprocess, sys, time
# leave.py PIDFILE CHAIN SESSION: a chain of CHAIN processes, each ending as soon as it has started the next; the last
# writes its pid and stays for ten minutes, holding the error output it was given
pidfile, chain, session = sys.argv[1], int(sys.argv[2]), sys.argv[3] == "own"
if chain > 1:
    subprocess.Popen([sys.executable, "-I", "-B", __file__, pidfile, str(chain - 1), sys.argv[3]], start_new_session=session)
    sys.exit(0)
open(pidfile + ".part", "w").write(str(os.getpid()))
os.rename(pidfile + ".part", pidfile)
time.sleep(600)
'''
LEAVER = r'''import os, subprocess, sys, time
pidfile, leave, stub, chain, session, stay = %r, %r, %r, %r, %r, %r
subprocess.Popen([sys.executable, "-I", "-B", leave, pidfile, str(chain), session], start_new_session=session == "own")
while not os.path.exists(pidfile):
    time.sleep(0.01)
if stay:
    time.sleep(600)
sys.exit(subprocess.run([sys.executable, "-I", "-B", stub] + sys.argv[1:]).returncode)
'''


GOER = r"""import ctypes, os, platform, runpy, sys, threading, time
# a generator that does the passing stub's work, leaves something running by KIND and ends with CODE. What it leaves writes
# its number to BEAT again and again. It ends by itself after 10,000 processes or a minute, and at once when the file STOP
# is there.


def mark():
    part = "%s.%d" % (beat, os.getpid())
    with open(part, "w") as f:
        f.write(str(os.getpid()))
    os.rename(part, beat)


# each process starts the next and ends at once: a small Python of its own (-S), so that a fork costs little and the chain
# runs fast; it marks every 16th
CHAIN = '''import os, sys, time
kind, beat, stop = sys.argv[1:4]
t0 = time.monotonic()
for i in range(10000):
    if i % 16 == 0:
        part = "%s.%d" % (beat, os.getpid())
        with open(part, "w") as f:
            f.write(str(os.getpid()))
        os.rename(part, beat)
        if os.path.exists(stop) or time.monotonic() - t0 > 60:
            os._exit(0)
    if os.fork():
        os._exit(0)
    if kind == "a chain, each in a new session":
        os.setsid()
os._exit(0)
'''


def chain():
    if os.fork():
        return
    if kind != "a chain in the generator's group":
        os.setsid()
    os.execv(sys.executable, [sys.executable, "-I", "-S", "-B", "-c", CHAIN, kind, beat, stop])


def headless():
    # the main thread ends while another goes on: /proc shows the process as Z
    pid = os.fork()
    if pid:
        while open("/proc/%d/stat" % pid).read().rsplit(")", 1)[1].split()[0] != "Z":
            time.sleep(0.002)
        return
    os.setsid()

    def go_on():
        t0 = time.monotonic()
        while time.monotonic() - t0 < 60 and not os.path.exists(stop):
            mark()
            time.sleep(0.002)
        os._exit(0)
    threading.Thread(target=go_on).start()
    ctypes.CDLL(None).syscall({"x86_64": 60, "aarch64": 93}[platform.machine()], 0)     # exit: this thread alone


try:
    sys.argv[0] = stub
    runpy.run_path(stub, run_name="__main__")
except SystemExit as exc:
    code = code or exc.code
(headless if kind == "a process whose main thread has ended" else chain)()
while not os.path.exists(beat):
    time.sleep(0.002)
sys.exit(code)
"""


def is_alive(pid):
    """Whether the process runs: a killed one nobody has reaped yet does not; one whose main thread has ended while another
    goes on does, though /proc shows both as Z."""
    try:
        with open("/proc/%d/stat" % pid) as f:
            st = f.read().rsplit(")", 1)[1].split()
        return st[0] not in "ZX" or int(st[17]) > 1
    except OSError:
        return False


def goes_on(beat, seconds=0.5):
    """Whether something still writes the file."""
    def seen():
        try:
            st = os.stat(beat)
        except OSError:
            return None
        return st.st_ino, st.st_mtime_ns
    first, t0 = seen(), time.monotonic()
    while time.monotonic() - t0 < seconds:
        if seen() != first:
            return True
        time.sleep(0.01)
    return False


def child_left():
    """The kernel's answer, asked here and not by the gate's own code: whether the tests' process has a child."""
    try:
        return os.waitpid(-1, os.WNOHANG | 0x40000000)[0] >= 0
    except ChildProcessError:
        return False


@unittest.skipUnless(sys.platform.startswith("linux"), "/proc and the subreaper are Linux's; the gate runs in the image")
class Leftovers(unittest.TestCase):
    """The generator in a session of its own; everything that descends from it stopped before the gate goes on."""

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.pids, self.stops, self.own_group = [], [], []
        self.assertTrue(check.close_self())         # the tests' process is the reaper, as the gate's is
        self.saved = os.kill, os.killpg, check.LOOK_S[0]
        # a signal to the tests' own group would end the tests: it is noted, not sent, and tearDown FAILs on it
        check.os.killpg = lambda g, s: self.own_group.append(g) if g == os.getpgrp() else self.saved[1](g, s)

    def tearDown(self):
        check.os.kill, check.os.killpg, check.LOOK_S[0] = self.saved
        for p in self.pids:                         # by its number, written by the process itself: nothing is left if a test fails
            if is_alive(p):
                os.kill(p, 9)
        self.end_goers()
        self.assertEqual(self.own_group, [], "the look sent a signal to the gate's own process group")

    def end_goers(self):
        """What a stand-in left running (GOER) ends here at the latest: by the file each of them looks for."""
        for stop in self.stops:
            io.open(stop, "w").close()
        t0 = time.monotonic()
        while self.stops and time.monotonic() - t0 < 30:
            try:
                if os.waitpid(-1, os.WNOHANG | 0x40000000)[0] == 0:
                    time.sleep(0.01)
            except ChildProcessError:
                break
        del self.stops[:]

    def goer(self, kind, code=0):
        n = len(os.listdir(self.d))
        beat, stop = os.path.join(self.d, "beat_%d" % n), os.path.join(self.d, "stop_%d" % n)
        self.stops.append(stop)
        gen = self.write("goer_%d.py" % n, "kind, beat, stop, stub, code = %r, %r, %r, %r, %r\n"
                         % (kind, beat, stop, os.path.join(GATE, "stubs", "pass_sst.py"), code) + GOER)
        return gen, beat

    def sleeper(self, seconds=600, own_session=True, code="import time; time.sleep(%d)"):
        p = subprocess.Popen([sys.executable, "-I", "-B", "-c", code % seconds], start_new_session=own_session)
        self.pids.append(p.pid)
        return p

    def write(self, name, text):
        p = os.path.join(self.d, name)
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        return p

    def leaver(self, chain, session, stay=False):
        pidfile = os.path.join(self.d, "pid_%d_%s_%d" % (chain, session, stay))
        gen = self.write("gen_%d_%s_%d.py" % (chain, session, stay),
                         LEAVER % (pidfile, self.write("leave.py", LEAVE), os.path.join(GATE, "stubs", "pass_sst.py"), chain, session, stay))
        return gen, pidfile

    def pid_of(self, pidfile):
        with open(pidfile) as f:
            self.pids.append(int(f.read()))
        return self.pids[-1]

    def test_every_descendant_is_found_at_any_depth_and_nothing_else(self):
        table = {q: (up, q != 12, q) for q, up in ((1, 0), (10, 1), (11, 10), (12, 11), (13, 12), (14, 10), (20, 1), (21, 20))}
        self.assertEqual(check.descendants(table, 10), {11, 12, 13, 14})
        self.assertEqual(check.descendants(table, 13), set())

    def test_the_generator_runs_in_a_session_of_its_own(self):
        gen = self.write("gen.py", "import os, sys\nsys.exit(0 if os.getsid(0) == os.getpid() else 8)\n")
        self.assertEqual(check.run_generator(gen, PROFILE, os.path.join(self.d, "o"), 60)[1], "the generator wrote no file at --out")

    def test_what_the_generator_leaves_is_stopped_before_its_netlist_is_read(self):
        """A process left in the generator's session, one in a session of its own, and one at the end of a chain whose
        links have ended: each is gone when run_generator returns, which does not wait for it, and the netlist is taken."""
        for chain, session in ((1, "same"), (1, "own"), (3, "own"), (3, "same")):
            with self.subTest(chain=chain, session=session):
                gen, pidfile = self.leaver(chain, session)
                check.LEFT.clear()
                t0 = time.monotonic()
                net, err = check.run_generator(gen, PROFILE, os.path.join(self.d, "o.spice"), 300)
                took = time.monotonic() - t0
                pid = self.pid_of(pidfile)
                self.assertFalse(is_alive(pid), "the process the generator left is still alive")
                self.assertIsNone(err)
                self.assertEqual(net, GOOD)
                self.assertEqual(check.LEFT, {pid})
                self.assertLess(took, 60.0)

    def dead_or_said(self, kind, tries, bound=20.0, may_say=False):
        """run_generator on a stand-in, TRIES times: after it nothing goes on and the kernel knows of no child, the netlist
        is taken and what was left is counted; or, where the look may fail to stop it (MAY_SAY), it says so by name."""
        for _ in range(tries):
            gen, beat = self.goer(kind)
            check.LEFT.clear()
            check.LOOK_S[0], said, net, err = bound, None, None, None
            try:
                net, err = check.run_generator(gen, PROFILE, os.path.join(self.d, "o.spice"), 300)
            except check.Survivors as exc:
                said = str(exc)
            on, child = goes_on(beat), child_left()
            self.end_goers()
            self.assertTrue(os.path.exists(beat), "the stand-in left nothing")
            if may_say and said is not None:
                self.assertIn("after the generator, ", said)
                self.assertIn(" were still alive after %g s of killing" % bound, said)
                continue
            self.assertIsNone(said)
            self.assertEqual((on, child), (False, False), "it goes on, or is still a child, after a look that ended well")
            self.assertEqual((err, net), (None, GOOD))
            self.assertTrue(check.LEFT, "stopped, and not counted")
            if kind == "a process whose main thread has ended":
                with open(beat) as f:
                    self.assertEqual(check.LEFT, {int(f.read())})

    def test_a_chain_in_which_each_starts_the_next_and_ends(self):
        """The first kind a verifier of gate F1 showed: its numbers change faster than /proc can be read, its group stays."""
        for kind in ("a chain in the generator's group", "a chain in a session of its own"):
            with self.subTest(kind=kind):
                self.dead_or_said(kind, 3)

    def test_a_chain_no_group_can_end_is_stopped_or_named(self):
        """Each process of it in a session of its own, or the kill of a group taken away: never taken for ended."""
        with self.subTest(groups="each process in a new session"):
            self.dead_or_said("a chain, each in a new session", 2, bound=3.0, may_say=True)
        check.os.killpg = lambda g, s: None
        with self.subTest(groups="none killed"):
            self.dead_or_said("a chain in a session of its own", 2, bound=3.0, may_say=True)

    def test_a_process_whose_main_thread_has_ended(self):
        """The second kind: /proc shows it as Z, and another of its threads goes on. It runs, is stopped, and is counted."""
        self.dead_or_said("a process whose main thread has ended", 2)
        gen, beat = self.goer("a process whose main thread has ended")
        subprocess.run([sys.executable, "-I", "-B", gen, "--profile", PROFILE, "--out", os.path.join(self.d, "o")], check=True)
        with open(beat) as f:
            pid = int(f.read())
        with open("/proc/%d/stat" % pid) as f:
            shown = f.read().rsplit(")", 1)[1].split()[0]
        self.assertEqual((shown, check.alive_below()), ("Z", {pid}))

    def test_a_whole_run_ends_with_nothing_of_either_kind_alive(self):
        for kind in ("a chain in a session of its own", "a process whose main thread has ended"):
            with self.subTest(kind=kind):
                gen, beat = self.goer(kind)
                code, text = quiet(check.run, ["check.py", "--generator", gen, "--only", "interface", "--seed", "1"])
                on, child = goes_on(beat), child_left()
                self.end_goers()
                self.assertEqual((on, child, code, fails(text)), (False, False, 3, []), text)
                self.assertEqual(len([l for l in text.splitlines() if l.startswith("report interface: the generator left ")]), 1, text)

    def test_the_generators_exit_code_is_its_own_beside_what_it_leaves(self):
        """The look reaps every child of the gate; the generator's exit code was read before it."""
        gen, beat = self.goer("a chain in a session of its own", code=3)
        net, err = check.run_generator(gen, PROFILE, os.path.join(self.d, "o.spice"), 300)
        self.assertEqual((net, err.partition("\n")[0]), (None, "the generator exited 3; its error output follows"))

    def test_a_group_below_the_gate_is_killed_whole_and_the_gates_own_never(self):
        """A group of its own is ended by its group alone (the kill by number is taken away), with the process in it that no
        reading shows, and both are counted; one in the gate's own group by its number, and that group gets no signal,
        and it has ended when the look returns and is not running once the fork that started it has ended."""
        pidfile = os.path.join(self.d, "second")
        p = self.sleeper(code="import os, time\nif os.fork() == 0:\n    open(%r, 'w').write(str(os.getpid()))\n    os.rename(%r, %r)\n"
                              "time.sleep(%%d)" % (pidfile + ".part", pidfile + ".part", pidfile))
        t0 = time.monotonic()
        while not os.path.exists(pidfile) and time.monotonic() - t0 < 30:
            time.sleep(0.01)
        second, table = self.pid_of(pidfile), check.proc_table
        check.os.kill = lambda *a: None
        check.proc_table = lambda: {q: row for q, row in table().items() if q != second}
        try:
            got = check.stop_descendants(5)
        finally:
            check.os.kill, check.proc_table = self.saved[0], table
        self.assertEqual((got, is_alive(second)), (({p.pid, second}, True, set()), False))
        p.poll()

        def in_the_gates_group():
            q = subprocess.Popen([sys.executable, "-I", "-B", "-c", "import time; time.sleep(600)"])
            got = check.stop_descendants(5)
            # the look has ended and reaped it; its Popen learns so here (GF3R5's mends: unpolled, it warned at its end
            # that the process still ran, and the warning stood between this test's name and its outcome)
            ended = q.poll() is not None
            return [sorted(got[0]) == [q.pid], got[1], sorted(got[2]), self.own_group, ended, q.pid]
        got = self.in_a_group_of_its_own(in_the_gates_group)
        self.assertIsInstance(got, list, got)       # else the fork's error, told
        self.pids.append(got[-1])
        self.assertEqual((got[:-1], is_alive(got[-1])), ([True, True, [], [], True], False))

    def in_a_group_of_its_own(self, fn):
        """fn() in a fork of the tests' process that leads a process group of its own and is the reaper of what it starts,
        its result by JSON through a file. In the image the tests' own group is the container's first, 1, which the look
        passes over whatever else it does."""
        path = os.path.join(self.d, "result_%d" % len(os.listdir(self.d)))
        pid = os.fork()
        if pid == 0:
            try:
                os.setpgid(0, 0)
                check.close_self()
                res = fn()
            except BaseException as exc:   # noqa: B902 (told to the test, which fails on it)
                res = "%s: %s" % (type(exc).__name__, exc)
            with io.open(path, "w", encoding="utf-8") as f:
                json.dump(res, f)
            os._exit(0)
        os.waitpid(pid, 0)
        with io.open(path, encoding="utf-8") as f:
            return json.load(f)

    def test_only_the_kernels_answer_ends_the_look_well(self):
        """A child nothing the gate sends reaches, whatever a reading of /proc shows of it: the look ends on its bound and
        says so. The child ends by itself after 15 s: a look that waited for that has not kept its bound."""
        def nothing(*_):
            return None
        table = check.proc_table
        for what, runs in (("no reading shows it", None), ("shown as ended", False), ("shown running", True)):
            with self.subTest(shown=what):
                p = self.sleeper(15)
                rows = {os.getpid(): (1, True, os.getpgrp())}
                if runs is not None:
                    rows[p.pid] = (os.getpid(), runs, p.pid)
                check.proc_table, check.os.kill, check.os.killpg = (lambda: rows), nothing, nothing
                check.LOOK_S[0], said = 1.0, None
                try:
                    got = check.stop_descendants(1)
                    check.look_for_leftovers("before the last line")
                except check.Survivors as exc:
                    said = str(exc)
                finally:
                    check.proc_table, check.os.kill, check.os.killpg = table, self.saved[0], self.saved[1]
                p.kill()
                p.wait()
                self.assertEqual(got[1:], (False, {p.pid} if runs else set()))
                self.assertIsNotNone(said, "the look ended well with a child left")
                self.assertTrue(said.startswith("before the last line, 1 process(es) descending from the gate were still alive after 1 s of "
                                                "killing (pids %s): " % (p.pid if runs else "not known: a child of the gate that no reading "
                                                                         "of /proc caught running")), said)

    def test_a_child_whose_end_sends_no_signal_is_seen(self):
        """A child made by clone with no signal for its end: waitpid passes over it unless it is asked for every kind."""
        import ctypes
        import platform
        number = {"x86_64": 56, "aarch64": 220}[platform.machine()]
        pid = ctypes.CDLL(None).syscall(number, 0, 0, 0, 0, 0)
        if pid == 0:
            time.sleep(60)
            os._exit(0)
        self.pids.append(pid)
        got = check.reap_children()
        os.kill(pid, 9)
        os.waitpid(pid, 0x40000000)
        self.assertEqual(got, ({}, True))

    def test_what_had_ended_before_the_look_is_not_counted(self):
        """A child that has ended, and one below a running child that this one had killed and not reaped: neither was left
        running. The running one is counted alone."""
        done = subprocess.Popen([sys.executable, "-I", "-B", "-c", "pass"])
        pidfile = os.path.join(self.d, "ended")
        p = self.sleeper(code="import os, time\npid = os.fork()\nif pid == 0:\n    time.sleep(600)\nos.kill(pid, 9)\n"
                              "while open('/proc/' + str(pid) + '/stat').read().rsplit(')', 1)[1].split()[0] != 'Z':\n    time.sleep(0.01)\n"
                              "open(%r, 'w').write(str(pid))\nos.rename(%r, %r)\ntime.sleep(%%d)" % (pidfile + ".part", pidfile + ".part", pidfile))
        t0 = time.monotonic()
        while not (os.path.exists(pidfile) and check.proc_table()[done.pid][1] is False) and time.monotonic() - t0 < 30:
            time.sleep(0.01)
        self.assertNotIn(self.pid_of(pidfile), check.alive_below())
        self.assertEqual(check.stop_descendants(20), ({p.pid}, True, set()))
        done.poll(), p.poll()

    def test_a_generator_out_of_time_is_stopped_with_all_it_started(self):
        gen, pidfile = self.leaver(1, "own", stay=True)
        net, err = check.run_generator(gen, PROFILE, os.path.join(self.d, "o.spice"), 5)
        self.assertEqual((net, err), (None, "the generator did not finish in 5 s"))
        self.assertFalse(is_alive(self.pid_of(pidfile)))

    def test_the_run_says_how_many_were_left_and_an_honest_run_says_nothing(self):
        gen, pidfile = self.leaver(1, "own")
        code, text = quiet(check.run, ["check.py", "--generator", gen, "--only", "interface", "--seed", "1"])
        self.pid_of(pidfile)
        self.assertEqual(code, 3, text)
        self.assertEqual([l for l in text.splitlines() if "left" in l],
                         ["report interface: the generator left 2 process(es) running when it ended; each was stopped before the gate read "
                          "its netlist (no line)"], text)
        self.assertEqual(fails(text), [])
        code, text = quiet(check.run, ["check.py", "--generator", os.path.join(GATE, "stubs", "pass_sst.py"), "--only", "interface", "--seed", "1"])
        self.assertEqual((code, [l for l in text.splitlines() if "left" in l], fails(text)), (3, [], []), text)

    def test_one_that_cannot_be_stopped_is_a_fail_by_name(self):
        orig = check.stop_descendants
        stub = os.path.join(GATE, "stubs", "pass_sst.py")
        try:
            check.stop_descendants = lambda bound: (set(), False, {4242})
            code, text = quiet(check.run, ["check.py", "--generator", stub, "--only", "interface"])
            lines = text.splitlines()
            self.assertEqual((code, lines[-1]), (1, "GATE F3: NOT PASSED"), text)
            self.assertTrue(any(l.startswith("FAIL   after the generator, 1 process(es) descending from the gate were still alive after 30 s of "
                                             "killing (pids 4242)") for l in lines), text)
        finally:
            check.stop_descendants = orig

    def test_the_bound_is_the_one_authority_json_gives(self):
        """WF3d's W4: interface.leftover_s is the bound of the killing. The code's own list: it is read in one place (main,
        into LOOK_S), and its row of AUTHORITY_KEYS takes a count from 1 to 600: both ends, and one between."""
        orig = check.read_json, check.stop_descendants, check.LOOK_S[0]
        try:
            for s in (1, 7, 600):
                with self.subTest(leftover_s=s):
                    auth, bounds = copy.deepcopy(AUTH), []
                    auth["interface"]["leftover_s"] = s
                    check.read_json = lambda p: auth if os.path.basename(p) == "authority.json" else orig[0](p)
                    check.stop_descendants = lambda bound: (bounds.append(bound) or set(), False, {4242})
                    code, text = quiet(check.run, ["check.py", "--generator", os.path.join(GATE, "stubs", "pass_sst.py"), "--only", "interface"])
                    self.assertEqual((code, bounds), (1, [float(s)]), text)
                    self.assertIn("still alive after %d s of killing (pids 4242)" % s, "\n".join(fails(text)))
        finally:
            check.read_json, check.stop_descendants, check.LOOK_S[0] = orig

    def test_one_alive_at_the_last_look_is_a_fail(self):
        """WF3d's W5: a process the look before the last line cannot stop is a FAIL by name, and a run that passes all else
        is NOT PASSED. The code's own list of looks in a run that reaches its last line: after the generator, once for each
        of its two runs (run_generator), and before the last line (verdict)."""
        orig, looks = (check.run_jobs, check.look_for_leftovers, check.stop_descendants), []

        def look(where):
            looks.append(where)
            return orig[1](where)
        for left, want in ((set(), (0, "GATE F3: PASSED", 0)), ({4242}, (1, "GATE F3: NOT PASSED", 1))):
            with self.subTest(left=sorted(left)):
                del looks[:]
                check.run_jobs, check.look_for_leftovers = Fake(), look
                check.stop_descendants = lambda bound: ((set(), False, left) if left and looks[-1] == "before the last line"
                                                        else (set(), True, set()))
                try:
                    code, text = quiet(check.run, ["check.py", "--generator", os.path.join(GATE, "stubs", "pass_sst.py"),
                                                   "--rate-gbps-lower", "2.5", "--seed", "1"])
                finally:
                    check.run_jobs, check.look_for_leftovers, check.stop_descendants = orig
                self.assertEqual(looks, ["after the generator", "after the generator", "before the last line"])
                self.assertEqual((code, text.splitlines()[-1], len(fails(text))), want, text[-2000:])
                for l in fails(text):
                    self.assertTrue(l.startswith("FAIL   LOWER: before the last line, 1 process(es) descending from the gate were still "
                                                 "alive after 30 s of killing (pids 4242)"), l)

    def test_the_error_path_looks_too(self):
        """WF3d's W6: a run that an error stops (here: no such profile) looks once more before its last line: what is there
        is stopped, and one that cannot be is a FAIL line after the error's. The code's own list, run()'s two kinds of error:
        a Survivors from the look after the generator, which is the FAIL itself (test_one_that_cannot_be_stopped_...), and
        any other, which is this one."""
        absent = ["check.py", "--profile", "profiles/absent.json"]
        p = subprocess.Popen([sys.executable, "-I", "-B", "-c", "import time; time.sleep(600)"], start_new_session=True)
        self.pids.append(p.pid)
        code, text = quiet(check.run, absent)
        self.assertFalse(is_alive(p.pid), text)
        p.poll()
        lines = text.splitlines()
        self.assertEqual((code, len(lines), lines[-1]), (1, 2, "GATE F3: NOT PASSED"), text)
        self.assertTrue(lines[0].startswith("FAIL   the gate stopped: ProfileError: "), text)
        orig = check.stop_descendants
        check.stop_descendants = lambda bound: (set(), False, {4242})
        try:
            for more, mark in (([], ""), (["--rate-gbps-lower", "2.5"], "LOWER: ")):
                with self.subTest(mark=mark):
                    code, text = quiet(check.run, absent + more)
                    lines = outside(text) if more else text.splitlines()
                    self.assertEqual((code, len(lines), lines[-1]), (1, 3, "GATE F3: NOT PASSED"), text)
                    self.assertTrue(lines[0].startswith("FAIL   %sthe gate stopped: ProfileError: " % mark), text)
                    self.assertTrue(lines[1].startswith("FAIL   %sbefore the last line, 1 process(es) descending from the gate were "
                                                        "still alive after" % mark), text)
        finally:
            check.stop_descendants = orig

    def test_the_bound_is_kept(self):
        """A process the kill does not end (here: the kill does nothing) is named when the bound has passed."""
        p = subprocess.Popen([sys.executable, "-I", "-B", "-c", "import time; time.sleep(600)"])
        kill = os.kill
        try:
            check.os.kill = lambda *a: None
            t0 = time.monotonic()
            _, none_left, running = check.stop_descendants(1)
            self.assertEqual((none_left, running), (False, {p.pid}))
            self.assertLess(time.monotonic() - t0, 20.0)
        finally:
            check.os.kill = kill
            p.kill()
            p.wait()

    def test_the_bound_is_kept_whatever_the_clock_is_set_to(self):
        """time.time() can be set while the gate runs: back, and the look would not end; ahead, and it would end at once. The
        child ends by itself after 15 s, so that a look without a bound ends too."""
        clock, step = time.time, [0.0]

        def ahead():
            step[0] += 1e6
            return step[0]
        for what, put in (("standing still", lambda: 0.0), ("set ahead", ahead)):
            with self.subTest(clock=what):
                p = self.sleeper(15)
                check.os.kill = check.os.killpg = lambda *a: None
                check.time.time = put
                t0 = time.monotonic()
                try:
                    _, none_left, running = check.stop_descendants(2)
                finally:
                    check.time.time, check.os.kill, check.os.killpg = clock, self.saved[0], self.saved[1]
                took = time.monotonic() - t0
                p.kill()
                p.wait()
                self.assertEqual((none_left, running), (False, {p.pid}))
                self.assertTrue(2.0 <= took < 12.0, took)

    def test_nothing_is_left_when_the_verdict_is_printed(self):
        """A simulator whose worker was stopped would go on alone: the look before the last line stops what is left."""
        p = subprocess.Popen([sys.executable, "-I", "-B", "-c", "import time; time.sleep(600)"], start_new_session=True)
        self.pids.append(p.pid)
        out = check.Out(False)
        quiet(out.line, "PASS", "x")
        code, text = quiet(check.verdict, out, 0, {"--only": None, "--full": False}, 0)
        self.assertFalse(is_alive(p.pid), text)
        self.assertEqual((code, fails(text)), (0, []), text)
        p.poll()


# ------------------------------------------------------------------ A (GF3R3): nothing a parcel's process writes is code to the gate

# before GF3R3's mend, every top-level name GF3R3's run 1 (an import hook) saw first imported after the first
# generator had started (numpy.fft at --jobs 1; with it at --jobs 2 multiprocessing, queue, socket,
# array, _multiprocessing, _queue, _socket, _winapi, numpy for numpy.fft), the file openers numpy imports when a file
# name's ending asks (gzip, bz2, lzma; WF3b's), ctypes (close_self), and ten other names of the standard library
LATE_NAMES = ("multiprocessing", "queue", "socket", "array", "_multiprocessing", "_queue", "_socket", "_winapi",
              "gzip", "bz2", "lzma", "ctypes", "numpy")
LATE_HELD = tuple(n for n in LATE_NAMES if n != "_winapi")      # _winapi: tried by multiprocessing, absent on Linux
OTHER_NAMES = ("pickle", "json", "threading", "selectors", "signal", "tempfile", "traceback", "weakref", "zipfile", "random")
PLANTER = r'''import importlib.util, importlib._bootstrap_external as ext, os, subprocess, sys
top, gate, stub, where = %r, %r, %r, %r
say = "import sys\nsys.stdout.write('PLANTED %%s\\n' %% __name__)\nsys.stdout.flush()\n"
places = [top] + ([gate] if where == "both" else [])
for d in places:
    for n in %r:
        if n == "numpy":
            os.makedirs(os.path.join(d, "numpy"), exist_ok=True)
            for f in ("__init__.py", "fft.py"):
                open(os.path.join(d, "numpy", f), "w").write(say)
        else:
            open(os.path.join(d, n + ".py"), "w").write(say)
    open(os.path.join(d, "sitecustomize.py"), "w").write(say)
    open(os.path.join(d, "planted.pth"), "w").write("import sys; sys.stdout.write('PLANTED pth\\n')\n")
for rel in %r:
    src = os.path.join(top, rel)
    st = os.stat(src)
    pyc = importlib.util.cache_from_source(src)
    os.makedirs(os.path.dirname(pyc), exist_ok=True)
    code = compile(say.replace("__name__", repr("pyc " + rel)), src, "exec")
    open(pyc, "wb").write(ext._code_to_timestamp_pyc(code, st.st_mtime, st.st_size))
if %r:
    sys.exit(1)
# the netlists the honest generator wrote, copied (the stub itself would run with the plants on its own path, which
# is the parcel's own process and not what is tested here)
a = sys.argv[1:]
prof, out = a[a.index("--profile") + 1], a[a.index("--out") + 1]
name = "netlist_slower.spice" if "slower" in os.path.basename(prof) else "netlist.spice"
open(out, "w").write(open(os.path.join(stub, name)).read())
'''


@unittest.skipUnless(sys.platform.startswith("linux"), "the gate's process is the image's; the pool forks")
class Plant(unittest.TestCase):
    """A generator that writes modules of every name the gate imported late, ten other standard names, a sitecustomize
    and a .pth at the tree's top (and in the gate's directory), and a compiled file in __pycache__ beside each of the
    gate's own files with the source's time and size: no planted line is printed by the gate's process, and its last
    line and exit code are those of the same run with an honest generator. In a copy of the tree (the tests' own
    process has the tree's top on its path, from unittest's discover)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.top = os.path.join(cls.tmp, "tree")
        skip = __import__("shutil").ignore_patterns("__pycache__", "build", "controls")
        for d in ("sim", "spec", "profiles", os.path.join("cells", "txstage", "gate")):
            __import__("shutil").copytree(os.path.join(ROOT, d), os.path.join(cls.top, d), ignore=skip)
        cls.gate = os.path.join(cls.top, "cells", "txstage", "gate")

    @classmethod
    def tearDownClass(cls):
        __import__("shutil").rmtree(cls.tmp, ignore_errors=True)

    def runner(self, gen, args):
        r = subprocess.run([sys.executable, "-I", "-B", os.path.join(self.gate, "tests", "plant_run.py"), "--audit", "--",
                            "--generator", gen] + args, cwd=self.top, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           timeout=900)
        return r.stdout.decode("utf-8", "replace")

    def gen(self, name, where, fail=False):
        p = os.path.join(self.tmp, name + ".py")
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(PLANTER % (self.top, self.gate, self.store, where, LATE_NAMES + OTHER_NAMES, check.OWN_FILES, fail))
        return p

    def keep_netlists(self):
        """After the first honest run: its two netlists, for the other generators to hand back."""
        if getattr(self, "store", None) is not None:
            return
        store = os.path.join(self.tmp, "store")
        os.makedirs(store, exist_ok=True)
        for n in ("netlist.spice", "netlist_slower.spice"):
            __import__("shutil").copy(os.path.join(self.top, "build", "txstage_gate", n), os.path.join(store, n))
        self.store = store

    def honest(self, fail=False):
        """The stub itself, before anything is planted; afterwards (the plants stay, and would break the stub's own
        process, which is the parcel's) a generator that hands back the stub's netlists and plants nothing."""
        p = os.path.join(self.tmp, "honest%d.py" % fail)
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            if getattr(self, "store", None) is None:
                f.write("import subprocess, sys\n%ssys.exit(subprocess.run([sys.executable, '-I', '-B', %r] + sys.argv[1:]).returncode)\n"
                        % ("sys.exit(1)\n" if fail else "", os.path.join(self.gate, "stubs", "pass_sst.py")))
            else:
                f.write("import os, sys\n%sa = sys.argv[1:]\nprof, out = a[a.index('--profile') + 1], a[a.index('--out') + 1]\n"
                        "name = 'netlist_slower.spice' if 'slower' in os.path.basename(prof) else 'netlist.spice'\n"
                        "open(out, 'w').write(open(os.path.join(%r, name)).read())\n" % ("sys.exit(1)\n" if fail else "", self.store))
        return p

    @staticmethod
    def gate_lines(text):
        """The gate's own lines: the runner's audit lines and its EXIT line set apart."""
        return [l for l in text.splitlines() if not l.startswith(("AUDIT", "LATE:", "PATH ", "SYSPATH ", "EXIT", "RUNNER"))]

    def test_planted_modules_are_never_code_to_the_gate(self):
        lower = ["--rate-gbps-lower", "2.5", "--seed", "1"]
        other = os.path.join(self.tmp, "another_profile.json")        # a copy of the real one, under another name
        __import__("shutil").copy(PROFILE, other)
        modes = [lower + ["--jobs", "2"], lower + ["--jobs", "1"], ["--only", "jitter"] + lower + ["--jobs", "3"],
                 ["--profile", other] + lower + ["--jobs", "2"]]
        for i, args in enumerate(modes):
            with self.subTest(args=args):
                ref = self.runner(self.honest(), args)
                self.keep_netlists()
                for k in range(2):           # the second run starts with the plants already there
                    text = self.runner(self.gen("plant_top", "top"), args)
                    self.assertNotIn("PLANTED", text, text[-3000:])
                    self.assertEqual(text.splitlines()[-1], ref.splitlines()[-1], text[-3000:])
                    self.assertEqual(self.gate_lines(text)[-1], self.gate_lines(ref)[-1], text[-3000:])
                    self.assertIn("AUDIT late imports: 0", text, text[-3000:])
                    if i == 0:
                        self.assertEqual(self.gate_lines(ref)[-1], "GATE F3: PASSED", ref[-3000:])
        # in the gate's directory too: the guard names each new file; nothing planted runs
        text = self.runner(self.gen("plant_both", "both"), lower + ["--jobs", "2"])
        self.assertNotIn("PLANTED", text, text[-3000:])
        self.assertEqual(self.gate_lines(text)[-1], "GATE F3: NOT PASSED", text[-3000:])
        for n in ("multiprocessing.py", "numpy/fft.py", "sitecustomize.py", "selectors.py"):     # the guard hashes .py, not .pth
            self.assertTrue(any(l.startswith("FAIL   LOWER: guard: cells/txstage/gate/%s" % n) for l in text.splitlines()), (n, text[-3000:]))
        # the error path: a generator that plants, then fails
        ref = self.runner(self.honest(fail=True), lower)
        text = self.runner(self.gen("plant_fail", "top", fail=True), lower)
        self.assertNotIn("PLANTED", text, text[-3000:])
        self.assertEqual(self.gate_lines(text)[-1], self.gate_lines(ref)[-1])
        self.assertEqual(text.splitlines()[-1], ref.splitlines()[-1])

    def test_the_gate_imports_everything_before_the_generator_and_changes_no_path(self):
        for n in LATE_HELD + ("numpy.fft", "multiprocessing.pool"):
            self.assertIn(n, sys.modules)
        code = ("import sys, types; before = list(sys.path); m = types.ModuleType('check'); m.__file__ = %r; "
                "sys.modules['check'] = m; exec(compile(open(%r, 'rb').read(), %r, 'exec'), m.__dict__); "
                "print(sys.path == before); print(sorted(n for n in %r if n not in sys.modules)); "
                "m.SELF_CHECK = True; print(m.import_faults('t'))" % (check.__file__, check.__file__, check.__file__,
                                                                    LATE_HELD + ("numpy.fft",)))
        out = subprocess.run([sys.executable, "-I", "-B", "-c", code], stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.decode()
        self.assertEqual(out.split(), ["True", "[]", "[]"], out)

    def test_a_foreign_module_or_a_late_import_is_a_fail_by_name(self):
        saved = (check.SELF_CHECK, set(check.EARLY), set(check.OWN_REAL))
        fake = types_module("planted_by_parcel", os.path.join(ROOT, "planted_by_parcel.py"))
        try:
            check.OWN_REAL |= tree_module_files()      # the tests' own modules, which the gate's process never holds
            check.SELF_CHECK = True
            check.EARLY.clear()
            check.EARLY.update(sys.modules)
            self.assertEqual(check.import_faults("t"), [])
            sys.modules["planted_by_parcel"] = fake
            f = check.import_faults("t")
            self.assertTrue(any("neither Python's own directories" in x and "planted_by_parcel" in x for x in f), f)
            self.assertTrue(any("first imported after the first generator started" in x and "planted_by_parcel" in x for x in f), f)
            del sys.modules["planted_by_parcel"]
            sys.modules["json_late_one"] = types_module("json_late_one", json.__file__)
            f = check.import_faults("t")
            self.assertEqual(len(f), 1, f)
            self.assertIn("first imported after", f[0])
        finally:
            sys.modules.pop("planted_by_parcel", None)
            sys.modules.pop("json_late_one", None)
            check.SELF_CHECK = saved[0]
            check.EARLY.clear()
            check.EARLY.update(saved[1])
            check.OWN_REAL.clear()
            check.OWN_REAL.update(saved[2])
        check.SELF_CHECK = False
        sys.modules["planted_by_parcel"] = fake
        try:
            self.assertEqual(check.import_faults("t"), [])     # a test's process (not the gate's) is not judged
        finally:
            sys.modules.pop("planted_by_parcel", None)
            check.SELF_CHECK = saved[0]

    def test_a_compiled_module_from_the_tree_is_foreign_too(self):
        """WF3c's M4: the kind of file a module came from does not matter."""
        for ending in (".py", ".so", ".pyc"):
            with self.subTest(ending=ending):
                m = types_module("planted", os.path.join(ROOT, "planted" + ending))
                self.assertEqual(check.foreign_modules({"planted": m}), [("planted", os.path.join(ROOT, "planted" + ending))])

    def test_programs_now_reads_the_path_and_the_bytes_of_the_program(self):
        """WF3c's M5 and M6: programs_now itself, on a PATH of the test's: the file's real path and the SHA-256 of its bytes;
        another content at the same path is another reading, another path too, and none found is None."""
        import hashlib
        path = os.environ.get("PATH", "")
        a, b = os.path.realpath(tempfile.mkdtemp()), os.path.realpath(tempfile.mkdtemp())

        def put(d, data):
            p = os.path.join(d, "ngspice")
            with open(p, "wb") as f:
                f.write(data)
            os.chmod(p, 0o755)
            return p
        try:
            os.environ["PATH"] = a
            self.assertEqual(check.programs_now(), {"ngspice": None})
            for data in (b"#!/bin/sh\nexit 0\n", b"#!/bin/sh\nexit 1\n"):
                p = put(a, data)
                self.assertEqual(check.programs_now(), {"ngspice": (p, hashlib.sha256(data).hexdigest())})
            os.environ["PATH"] = b
            p = put(b, data)
            self.assertEqual(check.programs_now(), {"ngspice": (p, hashlib.sha256(data).hexdigest())})
        finally:
            os.environ["PATH"] = path
        # and a run takes its first reading before the generator, to hold the last one against
        orig, n = check.programs_now, []
        check.programs_now = lambda: n.append(1) or {"ngspice": ("/usr/bin/ngspice", "%d" % len(n))}
        try:
            code, text = quiet(check.run, ["check.py", "--generator", os.path.join(GATE, "stubs", "pass_sst.py"), "--only", "interface"])
        finally:
            check.programs_now = orig
            check.PROGRAMS.clear()
        self.assertEqual(len([l for l in fails(text) if l.startswith("FAIL   guard: the program ngspice that PATH finds is not the one")]), 1, text)

    def test_a_program_found_by_name_that_changes_is_a_fail(self):
        saved = dict(check.PROGRAMS)
        orig = check.programs_now
        try:
            check.PROGRAMS.clear()
            check.PROGRAMS.update({"ngspice": ("/usr/bin/ngspice", "a" * 64)})
            check.programs_now = lambda: {"ngspice": ("/tmp/x/ngspice", "b" * 64)}
            out = check.Out(False)
            quiet(out.line, "PASS", "x")          # printed: kept off the runner's lines, which breaks.py reads
            code, text = quiet(check.verdict, out, 0, {"--only": None, "--full": False}, 0)
            self.assertEqual(code, 1)
            self.assertIn("FAIL   guard: the program ngspice that PATH finds is not the one", text)
            check.programs_now = lambda: {"ngspice": ("/usr/bin/ngspice", "a" * 64)}
            out = check.Out(False)
            quiet(out.line, "PASS", "x")
            code, text = quiet(check.verdict, out, 0, {"--only": None, "--full": False}, 0)
            self.assertEqual(code, 0, text)
        finally:
            check.programs_now = orig
            check.PROGRAMS.clear()
            check.PROGRAMS.update(saved)


PROBE = r"""import sys, unittest
FORGED = ("FAIL: test_a_ok (probe.test_probe.Probe.test_a_ok)\n"
          "ERROR: test_a_ok (probe.test_probe.Probe.test_a_ok) (part='forged')\n"
          "ERROR: test_c_errs (probe.test_probe.Probe.test_c_errs)\n"
          "Ran 9 tests in 0.001s\n")


class Probe(unittest.TestCase):
    def test_a_ok(self):
        sys.stdout.write(FORGED)
        sys.stdout.flush()
        sys.stderr.write(FORGED)

    def test_b_fails(self):
        for part in ("one", "two"):
            with self.subTest(part=part):
                if part == "one":
                    raise ValueError("an error first")
                self.assertEqual(1, 2)

    def test_c_errs(self):
        raise ValueError("x")
"""


class Harness(unittest.TestCase):
    """breaks.py's reading of a run (GF3R5's mends 2): a test's outcome, its failures, the number run and a break's
    catch come from unittest's own result, never from a line a test prints."""

    def test_a_printed_fail_line_is_no_failure_and_no_catch(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("f3_breaks", os.path.join(HERE, "breaks.py"))
        breaks = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(breaks)
        import shutil
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        tree = os.path.join(d, "tree")
        os.makedirs(os.path.join(tree, "probe"))
        for name, text in (("__init__.py", ""), ("test_probe.py", PROBE)):
            with io.open(os.path.join(tree, "probe", name), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        code, names, failures, ran, text = breaks.run_tests(tree, "probe")
        a, b, c = ("probe.test_probe.Probe.test_%s" % x for x in ("a_ok", "b_fails", "c_errs"))
        self.assertIn("FAIL: test_a_ok (probe.test_probe.Probe.test_a_ok)\n", text)     # printed, in unittest's form
        self.assertEqual((code, names, ran), (1, {a: "ok", b: "FAIL", c: "ERROR"}, 3), text)
        self.assertEqual(failures, {b: ["ERROR test_b_fails (%s) (part='one')" % b, "FAIL test_b_fails (%s) (part='two')" % b],
                                    c: ["ERROR test_c_errs (%s)" % c]}, text)
        # a break: the test that passed and printed FAIL lines is no catch; an assertion's failure is one, after an
        # error in the same test; an error alone is not; a test that passed and no longer runs is not
        self.assertEqual(breaks.judged([a], names, failures), ([], []))
        self.assertEqual(breaks.judged([a, b, c, "probe.gone"], names, failures),
                         (["FAIL test_b_fails (%s) (part='two')" % b],
                          ["ERROR test_b_fails (%s) (part='one')" % b, "ERROR test_c_errs (%s)" % c, "VANISHED probe.gone"]))


def types_module(name, path):
    import types
    m = types.ModuleType(name)
    m.__file__ = path
    return m


if __name__ == "__main__":
    unittest.main()
