"""The gate of parcel F3: the 4-to-1 last stage and its driver.

    python -I -B env/run -- python3 -I -B cells/txstage/gate/check.py [--generator PATH] [--profile PATH] [--seed N]
                                     [--rate-gbps-lower R] [--uncorrelated-ui-lower X] [--jobs N] [--only NAME] [--full]
                                     [--control-bench untripled]

Runs inside the pinned image. See README.md here. The pass lines are spec/targets.json's pass_lines.F3 (read whole),
pad_model, frame.q and assumed.tx_stage_supply_tone; the gate's own choices are authority.json's. The last line is
"GATE F3: PASSED" or "GATE F3: NOT PASSED"; --only (interface, ideal, eye, jitter) gives no verdict, nor does --full (the uncorrelated
jitter at every rate, not only the highest).
--rate-gbps-lower R runs only the lower rate R, with the controls and the reports at R; --uncorrelated-ui-lower X
holds the uncorrelated jitter to X UI in place of the allotment. Either says LOWER on every line it prints but the
verdict and the looser line's block, and exists for the gate's own passing control (README, "The lower line").
--control-bench untripled makes the pad-capacitance control's run at three times the pad's capacitance at the top
capacitance, a bench that does not triple the pad, which the control must FAIL; it says so on its own line and on the
control's, and exists for the gate's own failing control (README, "The pad-capacitance control").
"""
import hashlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

# GF3R3, A: nothing a parcel's process can write is code to the gate. The gate changes sys.path nowhere: a module is
# found by name only on the interpreter's own path (python3 -I: the standard library and the image's site directories;
# with -I the script's directory is not on it). The tree's files the gate needs are loaded below by their paths, read
# and compiled here from source (never a compiled file from __pycache__). Every module the gate will import is
# imported now, before any generator runs (EARLY_IMPORTS; the list was read from runs with an import hook in every
# mode, README "What the gate does about the thing under test speaking in its voice"), and foreign_modules() is
# checked directly before the first generator starts and again before the last line.


def _within(path, top):
    return path == top or path.startswith(top.rstrip(os.sep) + os.sep)


def _python_dirs():
    """sys.path's absolute entries that are not in the tree, each as given and as its real path."""
    top, real_top = os.path.normpath(ROOT), os.path.realpath(ROOT)
    keep = [p for p in sys.path if p and os.path.isabs(p) and not _within(os.path.normpath(p), top)
            and not _within(os.path.realpath(p), real_top)]
    return tuple(sorted({os.path.realpath(p) for p in keep} | {os.path.normpath(p) for p in keep}))


PYTHON_DIRS = _python_dirs()
# the tree's files the gate loads, in order (a later one imports an earlier one by its name, from sys.modules)
LOAD_FROM = (("sim", "sim/__init__.py"), ("sim.kits", "sim/kits.py"), ("sim.phases", "sim/phases.py"),
             ("sim.spice", "sim/spice.py"), ("spec", "spec/__init__.py"), ("spec.pad", "spec/pad.py"),
             ("spec.profile", "spec/profile.py"))
OWN_FILES = ["cells/txstage/gate/check.py"] + [rel for _, rel in LOAD_FROM]
OWN_REAL = {os.path.realpath(os.path.join(ROOT, rel)) for rel in OWN_FILES}


def load_file(name, rel):
    """One module from one named file of the tree, by its path, as `name` in sys.modules: the source read and compiled
    here, no search and no compiled file. A package gets an empty search path, so nothing under it is found by name."""
    path = os.path.join(ROOT, rel)
    m = types.ModuleType(name)
    m.__file__ = path
    if os.path.basename(rel) == "__init__.py":
        m.__path__ = []
    sys.modules[name] = m
    try:
        with io.open(path, "rb") as f:
            code = compile(f.read(), path, "exec", dont_inherit=True)
        exec(code, m.__dict__)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    if "." in name:
        parent, _, leaf = name.rpartition(".")
        setattr(sys.modules[parent], leaf, m)
    return m


for _name, _rel in LOAD_FROM:
    if _name not in sys.modules or os.path.realpath(getattr(sys.modules[_name], "__file__", "") or "") != \
            os.path.realpath(os.path.join(ROOT, _rel)):
        load_file(_name, _rel)

# every module the gate's process uses later, imported now (numpy's lazy submodules, the file openers np.loadtxt
# reaches, the pool of --jobs N and its parts, prctl's ctypes); the worker processes of --jobs above 1 are forked from
# this process (multiprocessing's "fork" context, below) and start with these modules and this sys.path
EARLY_IMPORTS = ("numpy", "numpy.fft", "numpy.linalg", "numpy.random", "numpy.lib", "gzip", "bz2", "lzma", "zipfile",
                 "ctypes", "ctypes.util", "multiprocessing", "multiprocessing.pool", "multiprocessing.context",
                 "multiprocessing.popen_fork", "multiprocessing.queues", "multiprocessing.synchronize",
                 "multiprocessing.connection", "multiprocessing.reduction", "multiprocessing.util", "queue",
                 "threading", "pickle", "signal", "selectors", "weakref", "traceback", "tempfile")
for _name in EARLY_IMPORTS:
    __import__(_name)
del _name, _rel

import numpy as np                       # noqa: E402
import multiprocessing                   # noqa: E402
phases, spice = sys.modules["sim.phases"], sys.modules["sim.spice"]
pad_mod, profile_mod = sys.modules["spec.pad"], sys.modules["spec.profile"]

SELF_CHECK = __name__ == "__main__"      # the gate's own process; a test that loads check sets it itself
EARLY = set()                            # the modules held directly before the first generator started


def foreign_modules(modules=None):
    """Every module the process holds that has a file and was loaded neither from Python's own directories
    (PYTHON_DIRS) nor from one of OWN_FILES: [(name, file)]. A built-in or frozen module, or a namespace package, has
    no file and is not listed."""
    found = []
    for name, m in sorted(list((modules if modules is not None else sys.modules).items()), key=lambda kv: str(kv[0])):
        f = getattr(m, "__file__", None)
        if not f or not isinstance(f, str):
            continue
        real, given = os.path.realpath(f), os.path.normpath(os.path.abspath(f))
        if real in OWN_REAL or any(_within(real, d) or _within(given, d) for d in PYTHON_DIRS):
            continue
        found.append((str(name), f))
    return found


def import_faults(when):
    """The gate's own process only: a module from a place a parcel's process can write, or one first imported after
    the first generator started. Each is a FAIL by name."""
    if not SELF_CHECK:
        return []
    out = ["a module the gate's process holds was loaded from neither Python's own directories nor the gate's list of "
           "files (%s): %s from %s" % (when, n[:100], f[:300]) for n, f in foreign_modules()]
    if EARLY:
        out += ["a module was first imported after the first generator started (%s): %s" % (when, n[:100])
                for n in sorted(set(sys.modules) - EARLY)]
    return out

GATE = "F3"
PROFILE = "profiles/ihp-sg13g2.json"     # parcel A's; --profile names another
KIT = "ihp-sg13g2"
WORK = os.path.join(ROOT, "build", "txstage_gate")
START = 0.5                              # periods before clock 0's first rising crossing
ONLY = ("interface", "ideal", "eye", "jitter")
LEVEL_PINS = {0.0: (0, 0), 3.5: (1, 0), 6.0: (0, 1)}     # de-emphasis asked -> (dem0, dem1)


class GateError(Exception):
    """Something the gate cannot judge."""


def read_json(path):
    def no_dup(pairs):
        seen = {}
        for k, v in pairs:
            if k in seen:
                raise GateError("%s: the key '%s' appears twice" % (path, k))
            seen[k] = v
        return seen
    with io.open(path, encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=no_dup)


# ------------------------------------------------------------------ the pass lines, read whole

def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def rate_key(r):
    return "%g" % r


def level_key(d):
    return "%.1f dB" % d


def cap_key(c):
    return "%.3f pF" % c


# every key of pass_lines.F3 this gate takes; each is checked for its shape before anything runs
USED_KEYS = ("rates_gbps", "deemphasis_db", "capacitance_pf", "eye_width_min_ui_simulated", "eye_height_min_mv",
             "applied_phase_spacing_ui_pp", "applied_duty_cycle_ui_pp", "edge_band_ui_pp", "clock_error_combinations",
             "deemphasis_window_db", "swing_full_mv_pp", "ac_common_mode_max_mv_pp", "tx_stage_uncorrelated_ui_pp_allotted",
             "tx_stage_uncorrelated_ui_pp_line", "pad_loss_and_band_by_case", "tx_stage_data_dependent_ui_pp",
             "swing_min_v_reported_against", "tx_bounded_ui_pp", "rests_on")
# keys this gate knows and does not judge by: notes and reports of the budget's, with why
KNOWN_UNUSED = {
    "about": "a description", "eye_width_note": "a note", "deemphasis_note": "a note (followed, README)",
    "edge_band_note": "a note (followed)", "swing_note": "a note (followed)", "tx_stage_data_dependent_note": "a note (followed)",
    "tx_stage_uncorrelated_note": "a note (followed)", "tx_bounded_note": "a note", "transmit_clock_note": "a note",
    "tx_stage_uncorrelated_sensitivity_note": "a note", "eye_with_shift_counted_head": "a report of the budget's",
    "eye_with_shift_counted_report": "a report of the budget's", "band_static_part_report": "a report of the budget's",
    "pulse_width_reading_2g5_report": "a report of the budget's", "tx_stage_uncorrelated_binds": "a report of the budget's",
    "tx_stage_uncorrelated_leaves_ui": "a report of the budget's", "tx_stage_uncorrelated_sensitivity_ui_pp": "a report of the budget's",
    "swing_low_mv_pp": "the optional low swing: the interface has no low-swing setting",
    "transmit_clock_random_ps_rms_at_5g": "the clock's allotment, not the stage's", "tx_adjacent_edge_random_ps_rms": "the ring's figure (F1)",
}
# every number of pass_lines.F3 the gate takes, by key and by what its table is keyed by (a case, a level, a rate, or
# nothing), each held above its low bound and below its high bound; the fault's text says both
LINE_NUMBERS = (
    ("eye_width_min_ui_simulated", "case", 0.0, 1.0),
    ("pad_loss_and_band_by_case", "case pad_loss_ui", 0.0, 1.0),
    ("eye_height_min_mv", "level", 0.0, 5000.0),
    ("applied_phase_spacing_ui_pp", "rate", 0.0, 1.0),
    ("edge_band_ui_pp", "rate", 0.0, 1.0),
    ("ac_common_mode_max_mv_pp", "rate", 0.0, 1000.0),
    ("tx_stage_uncorrelated_ui_pp_line", "rate", 0.0, 1.0),
    ("tx_stage_data_dependent_ui_pp", "rate", 0.0, 1.0),
    ("applied_duty_cycle_ui_pp", "", 0.0, 1.0),
    ("tx_stage_uncorrelated_ui_pp_allotted", "", 0.0, 1.0),
    ("tx_bounded_ui_pp", "", 0.0, 1.0),
    ("swing_min_v_reported_against", "", 0.0, 10.0),
)
# the windows [low, high]: each end above the first bound and below the second, low below high
LINE_WINDOWS = (("swing_full_mv_pp", 0.0, 5000.0), ("deemphasis_window_db", 0.0, 20.0))
# the numbers of spec/targets.json outside pass_lines.F3 the gate takes; the pad model's bond wire and termination are
# held here since the control's prediction takes them in its arithmetic (GF3R6), not only in the decks
OTHER_NUMBERS = ((("frame", "q"), 0.0, 20.0), (("assumed", "tx_stage_supply_tone", "value", "supply_share_pp"), 0.0, 1.0),
                 (("pad_model", "bond_inductance_nh", "value"), 0.0, 100.0), (("pad_model", "termination_ohm", "value"), 0.0, 1000.0))
TONE_MHZ = (0.0, 1.0e5)


def is_ascending(v):
    return isinstance(v, list) and bool(v) and all(is_num(x) for x in v) and all(a < b for a, b in zip(v, v[1:]))


def line_faults(lines, targets, auth):
    """pass_lines.F3 read whole, against authority.json lines_read (the cases the plan asks). Returns a list of texts, each
    naming a key; empty if every key the gate takes is there and of its shape, every table has exactly the cases the
    interface asks, every number is inside its bounds, and no key is one the gate does not know."""
    if not isinstance(lines, dict):
        return ["pass_lines.F3 is not a table"]
    bad = []
    for key in sorted(set(lines) - set(USED_KEYS) - set(KNOWN_UNUSED)):
        bad.append("%s is a key this gate does not know" % key)
    for key in USED_KEYS:
        if key not in lines:
            bad.append("%s is absent" % key)
    if bad:
        return bad
    asked = auth["lines_read"]

    def same_list(key, want):
        v = lines[key]
        if not (is_ascending(v) and len(v) == len(want) and all(abs(a - b) < 1e-12 for a, b in zip(v, want))):
            bad.append("%s is %r, not %r in that order (authority.json lines_read: the cases the plan asks)" % (key, v, want))
            return False
        return True
    ok_lists = same_list("rates_gbps", asked["rates_gbps"]) & same_list("deemphasis_db", asked["deemphasis_db"])
    padm = targets["pad_model"]
    want_caps = [round(c + padm["protection_capacitance_pf"]["value"], 6) for c in padm["pad_capacitance_pf"]["range"]]
    ok_lists &= same_list("capacitance_pf", want_caps)
    if not ok_lists:
        return bad
    rates, levels, caps = lines["rates_gbps"], lines["deemphasis_db"], lines["capacitance_pf"]
    for r in rates:
        if not any(abs(r / 4.0 - f) < 1e-12 for f in targets["stand_ins"]["ideal_phase_source"]["frequencies_ghz"]):
            bad.append("rates_gbps holds %g, whose quarter is not a frequency of the ideal phase source" % r)
    rkeys = [rate_key(r) for r in rates]
    lkeys = [level_key(d) for d in levels]
    ckeys = [cap_key(c) for c in caps]

    def exactly(path, v, keys):
        """v must be a table of exactly these keys; returns False (and says which) if not."""
        if not isinstance(v, dict):
            bad.append("%s is not a table" % path)
            return False
        for k in keys:
            if k not in v:
                bad.append("%s[%s] is absent" % (path, k))
        for k in sorted(set(v) - set(keys)):
            bad.append("%s[%s] is a case the interface cannot ask" % (path, k))
        return all(k in v for k in keys)

    def num(path, v, lo, hi):
        if not is_num(v) or not lo < v < hi:
            bad.append("%s is %r, not a number above %g and below %g" % (path, v, lo, hi))
            return False
        return True

    def window(path, v, lo, hi):
        if not (isinstance(v, list) and len(v) == 2 and all(is_num(x) for x in v) and lo < v[0] < v[1] < hi):
            bad.append("%s is %r, not a window [low, high] with %g < low < high < %g" % (path, v, lo, hi))

    for key, by, lo, hi in LINE_NUMBERS:
        if by == "":
            num(key, lines[key], lo, hi)
        elif by == "rate":
            if exactly(key, lines[key], rkeys):
                for rk in rkeys:
                    num("%s[%s]" % (key, rk), lines[key][rk], lo, hi)
        elif by == "level":
            if exactly(key, lines[key], lkeys):
                for lk in lkeys:
                    num("%s[%s]" % (key, lk), lines[key][lk], lo, hi)
        else:
            leaf = by.split(" ")[1] if " " in by else None
            v = lines[key]
            if not exactly(key, v, rkeys):
                continue
            for rk in rkeys:
                if not exactly("%s[%s]" % (key, rk), v[rk], lkeys):
                    continue
                for lk in lkeys:
                    if not exactly("%s[%s][%s]" % (key, rk, lk), v[rk][lk], ckeys):
                        continue
                    for ck in ckeys:
                        x, path = v[rk][lk][ck], "%s[%s][%s][%s]" % (key, rk, lk, ck)
                        if leaf:
                            if not (isinstance(x, dict) and leaf in x):
                                bad.append("%s.%s is absent" % (path, leaf))
                                continue
                            x, path = x[leaf], path + "." + leaf
                        num(path, x, lo, hi)
    # the width line is 1 less the pad's loss less the stage's bounded allotment, case by case, and the budget's own copy
    # of it says the same: a line edited alone is refused
    for rk in rkeys:
        for lk in lkeys:
            for ck in ckeys:
                try:
                    w = lines["eye_width_min_ui_simulated"][rk][lk][ck]
                    leaf = lines["pad_loss_and_band_by_case"][rk][lk][ck]
                    pl, w2, tb = leaf["pad_loss_ui"], leaf.get("eye_width_min_ui_simulated"), lines["tx_bounded_ui_pp"]
                except (KeyError, TypeError):
                    continue
                if all(is_num(x) for x in (w, pl, w2, tb)):
                    if abs(w - (1.0 - pl - tb)) > 6e-5 or abs(w - w2) > 1e-12:
                        bad.append("eye_width_min_ui_simulated[%s][%s][%s] is %r; 1 less pad_loss_ui (%r) less tx_bounded_ui_pp (%r) is "
                                   "%.4f, and pad_loss_and_band_by_case says %r" % (rk, lk, ck, w, pl, tb, 1.0 - pl - tb, w2))
                else:
                    bad.append("pad_loss_and_band_by_case[%s][%s][%s].eye_width_min_ui_simulated is %r, not a number" % (rk, lk, ck, w2))
    for rk in rkeys:
        try:
            if abs(lines["applied_phase_spacing_ui_pp"][rk] + lines["applied_duty_cycle_ui_pp"] - lines["edge_band_ui_pp"][rk]) > 1e-9:
                bad.append("edge_band_ui_pp[%s] is not applied_phase_spacing_ui_pp[%s] plus applied_duty_cycle_ui_pp" % (rk, rk))
        except (KeyError, TypeError):
            pass
    # the de-emphasis windows: one for every case but those authority.json names as having none, and no other
    key, lo, hi = LINE_WINDOWS[1]
    win = lines[key]
    if exactly(key, win, rkeys):
        for r, rk in zip(rates, rkeys):
            want = ["%.1f" % d for d in levels if [rk, "%g" % d] not in asked["deemphasis_without_window"]]
            if exactly("%s[%s]" % (key, rk), win[rk], want):
                for wk in want:
                    window("%s[%s][%s]" % (key, rk, wk), win[rk][wk], lo, hi)
    key, lo, hi = LINE_WINDOWS[0]
    window(key, lines[key], lo, hi)
    cc = lines["clock_error_combinations"]
    if not (isinstance(cc, dict) and type(cc.get("all")) is int and cc["all"] == 256 and set(cc) <= {"all", "with_one_phase_as_reference"}
            and type(cc.get("with_one_phase_as_reference", 128)) is int and cc.get("with_one_phase_as_reference", 128) == 128):
        bad.append("clock_error_combinations is %r, not {all: 256, with_one_phase_as_reference: 128}; the gate applies four phases "
                   "and four duties at either end, 256" % (cc,))
    rests = lines["rests_on"]
    for key in USED_KEYS:
        if key != "rests_on" and not (isinstance(rests, dict) and isinstance(rests.get(key), str) and rests.get(key)):
            bad.append("%s has no reason under rests_on" % key)
    for path, lo, hi in OTHER_NUMBERS:
        v = targets
        for k in path:
            v = v.get(k) if isinstance(v, dict) else None
        num("%s (spec/targets.json)" % ".".join(path), v, lo, hi)
    tone = targets.get("assumed", {}).get("tx_stage_supply_tone", {}).get("value") if isinstance(targets.get("assumed"), dict) else None
    if not isinstance(tone, dict):
        bad.append("assumed.tx_stage_supply_tone.value (spec/targets.json) is not a table")
    else:
        m = tone.get("mhz")
        if not (is_ascending(m) and TONE_MHZ[0] < m[0] and m[-1] < TONE_MHZ[1]):
            bad.append("assumed.tx_stage_supply_tone.value.mhz (spec/targets.json) is %r, not distinct ascending numbers above %g and "
                       "below %g" % (m, TONE_MHZ[0], TONE_MHZ[1]))
        if not isinstance(tone.get("and_half_the_bit_rate"), bool):
            bad.append("assumed.tx_stage_supply_tone.value.and_half_the_bit_rate (spec/targets.json) is %r, not true or false"
                       % (tone.get("and_half_the_bit_rate"),))
    return bad


# every key of authority.json the gate reads, with its kind and range: "count" a whole number (not true or false) from
# low to high; "number" a finite number (not true or false) above low and below high; "window" two numbers, low < a < b
# < high; "even" ascending numbers above low and below high, evenly spaced; "names" a list of low to high distinct
# texts; "name" a text; "bits" a text of 0s and 1s whose length is a multiple of 4; "level" a de-emphasis level the
# interface asks (3.5 or 6.0); "end" top or bottom; "choice" one of the values given; "design" the fraction
# (design_faults); "ranges" a table of [low, high] pairs above 0; "pairs" a list of [rate, level] texts
AUTHORITY_KEYS = (
    (("interface", "generator_timeout_s"), "count", 1, 3600),
    (("interface", "leftover_s"), "count", 1, 600),
    (("interface", "subcircuit"), "name", None, None),
    (("interface", "pins"), "names", 14, 14),
    (("interface", "allowed_kit_devices", "names"), "names", 1, 64),
    (("interface", "allowed_kit_devices", "parameters"), "names", 1, 64),
    (("interface", "ideal_elements", "r_ohm"), "window", 0.0, 1.0e9),
    (("interface", "ideal_elements", "c_f"), "window", 0.0, 1.0e-6),
    (("interface", "kit_device_limits", "limits"), "ranges", None, None),
    (("interface", "kit_device_nodes", "counts"), "nodecounts", 2, 8),
    (("interface", "second_profile_factor"), "number", 1.0, 10.0),
    (("stimulus", "pattern_bits"), "bits", None, None),
    (("stimulus", "lead_in_bits"), "count", 4, 400),
    (("stimulus", "tail_bits"), "count", 1, 100),
    (("stimulus", "max_step_of_ui"), "number", 0.0, 0.1),
    (("eye", "common_mode_band_mhz"), "window", 0.0, 1.0e5),
    (("eye", "common_mode_points_per_ui"), "count", 8, 1024),
    (("eye", "common_node_pf"), "number", 0.0, 1.0e4),
    (("clock_errors", "search_level_db"), "level", None, None),
    (("clock_errors", "search_capacitance"), "end", None, None),
    (("clock_errors", "design"), "design", None, None),
    (("clock_errors", "worst_simulated"), "count", 1, 16),
    (("clock_errors", "other_cases_simulated"), "count", 1, 16),
    (("clock_errors", "showing_print_ps"), "number", 0.0, 100.0),
    (("clock_errors", "model_optimism_tolerance_ui"), "number", 0.0, 0.05),
    (("clock_errors", "fit_residual_tolerance_ui"), "number", 0.0, 0.05),
    (("uncorrelated", "tone_phases"), "count", 8, 64),
    (("uncorrelated", "tone_level_db"), "level", None, None),
    (("uncorrelated", "tone_capacitance"), "end", None, None),
    (("uncorrelated", "noise_band_hz"), "window", 0.0, 1.0e12),
    (("uncorrelated", "noise_points_per_decade"), "count", 1, 1000),
    (("ideal_control", "pad_order"), "count", 3, 12),
    (("ideal_control", "ideal_rise_ps"), "number", 0.0, 10.0),
    (("ideal_control", "ideal_lead_in_bits"), "count", 1, 1000),
    (("ideal_control", "tolerance_ui"), "number", 0.0, 0.05),
    (("control_model", "level_db"), "choice", (6.0,), None),
    (("control_model", "capacitance"), "choice", ("top",), None),
    (("control_model", "pad_multiple"), "count", 2, 10),
    (("control_model", "resample_points_per_ui"), "count", 16, 1024),
    (("control_model", "tolerance", "width_ui"), "number", 0.0, 0.05),
    (("control_model", "tolerance", "height_mv"), "number", 0.0, 1000.0),
    (("control_model", "tolerance", "share"), "number", 0.0, 1.0),
    (("reports", "return_loss_ghz"), "even", 0.0, 1000.0),
    (("runs", "jobs_default"), "count", 1, 64),
    (("runs", "simulator_timeout_s"), "count", 1, 36000),
    (("lines_read", "rates_gbps"), "even", 0.0, 100.0),
    (("lines_read", "deemphasis_db"), "even", 0.0, 20.0),
    (("lines_read", "deemphasis_without_window"), "pairs", None, None),
)


def kind_fault(v, kind, lo, hi):
    """What is wrong with v as a value of this kind and range, or None."""
    def number(x):
        return is_num(x)
    if kind == "count":
        return None if type(v) is int and lo <= v <= hi else "a whole number from %d to %d" % (lo, hi)
    if kind == "number":
        return None if number(v) and lo < v < hi else "a number above %g and below %g" % (lo, hi)
    if kind == "window":
        return None if isinstance(v, list) and len(v) == 2 and all(map(number, v)) and lo < v[0] < v[1] < hi else \
            "[a, b] with %g < a < b < %g" % (lo, hi)
    if kind == "even":
        ok = is_ascending(v) and lo < v[0] and v[-1] < hi and all(abs((b - a) - (v[1] - v[0])) < 1e-9 for a, b in zip(v, v[1:]))
        return None if ok else "evenly spaced ascending numbers above %g and below %g" % (lo, hi)
    if kind == "names":
        return None if isinstance(v, list) and lo <= len(v) <= hi and all(isinstance(x, str) and x for x in v) and len(set(v)) == len(v) \
            else "a list of %d to %d distinct names" % (lo, hi)
    if kind == "name":
        return None if isinstance(v, str) and re.match(r"^[a-z][a-z0-9_]*$", v) else "a lower-case name"
    if kind == "bits":
        return None if isinstance(v, str) and v and set(v) <= {"0", "1"} and len(v) % 4 == 0 else \
            "a string of 0s and 1s whose length is a multiple of 4"
    if kind == "level":
        return None if number(v) and v in LEVEL_PINS and v != 0 else \
            "a level the interface asks (%s)" % ", ".join("%g" % x for x in sorted(LEVEL_PINS) if x)
    if kind == "end":
        return None if v in ("top", "bottom") else "top or bottom"
    if kind == "choice":
        return None if any(type(v) is type(c) and v == c for c in lo) else "one of %s" % ", ".join(repr(c) for c in lo)
    if kind == "design":
        f = design_faults(v)
        return f[0] if f else None
    if kind == "ranges":
        ok = isinstance(v, dict) and bool(v) and all(isinstance(t, dict) and t and all(
            isinstance(r, list) and len(r) == 2 and all(map(number, r)) and 0 <= r[0] <= r[1] for r in t.values()) for t in v.values())
        return None if ok else "a table of devices, each a table of parameters, each [low, high] with 0 <= low <= high"
    if kind == "nodecounts":
        ok = isinstance(v, dict) and bool(v) and all(type(n) is int and lo <= n <= hi for n in v.values())
        return None if ok else "a table of devices, each a whole number of nodes from %d to %d" % (lo, hi)
    if kind == "pairs":
        return None if isinstance(v, list) and all(isinstance(p, list) and len(p) == 2 and all(isinstance(x, str) for x in p) for p in v) \
            else "a list of [rate, level] pairs of texts"
    return "of an unknown kind %s" % kind


def authority_faults(auth):
    """Every key the gate reads, present and of its kind and range; a wrong one is named, never left to fail later."""
    bad = []
    for path, kind, lo, hi in AUTHORITY_KEYS:
        v = auth
        for k in path:
            if not isinstance(v, dict) or k not in v:
                bad.append("authority.json has no %s" % ".".join(path))
                break
            v = v[k]
        else:
            f = kind_fault(v, kind, lo, hi)
            if f:
                bad.append("authority.json %s is %s, not %s" % (".".join(path), repr(v)[:60], f))
    if not bad:
        lim = auth["interface"]["kit_device_limits"]["limits"]
        for name in auth["interface"]["allowed_kit_devices"]["names"]:
            if name not in lim:
                bad.append("authority.json interface.kit_device_limits.limits has no entry for the allowed device %s" % name)
            elif any(p not in auth["interface"]["allowed_kit_devices"]["parameters"] and p != "w_per_ng" for p in lim[name]):
                bad.append("authority.json interface.kit_device_limits.limits.%s bounds a parameter that is not allowed" % name)
            if name not in auth["interface"]["kit_device_nodes"]["counts"]:
                bad.append("authority.json interface.kit_device_nodes.counts has no entry for the allowed device %s" % name)
        if [d for d in auth["lines_read"]["deemphasis_db"] if d not in LEVEL_PINS or d == 0]:
            bad.append("authority.json lines_read.deemphasis_db holds a level the interface cannot ask")
    return bad


# ------------------------------------------------------------------ the parcel's netlist, screened

CARD_OK = (".subckt", ".ends")
ELEMENT_OK = ("x", "r", "c")
SAFE = re.compile(r"^[A-Za-z0-9_.=+-]+( [A-Za-z0-9_.=+-]+)*$")
NUMBER = re.compile(r"^[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?(t|g|meg|k|m|u|n|p|f|mil)?(ohm|f|h)?$", re.I)
VALUE = re.compile(r"^([-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?)(t|g|meg|k|m|u|n|p|f|mil)?(?:ohm|f|h)?$", re.I)
SCALE = {"t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12, "f": 1e-15, "mil": 25.4e-6}
TRANSISTORS = ("sg13_lv_nmos", "sg13_lv_pmos", "sg13_hv_nmos", "sg13_hv_pmos")


def spice_value(text):
    """A plain SPICE number as ngspice reads it (scale letters case-blind, 'm' milli, 'meg' mega, a unit after it ignored)."""
    m = VALUE.match(text)
    if not m:
        raise GateError("not a plain number: %s" % text)
    return float(m.group(1)) * SCALE.get((m.group(2) or "").lower(), 1.0)


WHOLE_PARAMS = ("ng", "m", "mm_ok", "b")     # counts and a flag: a whole number or refused (GF3R3, C.2)


def within(x, bounds):
    """x inside [low, high], ends included, with room for the last digit of a decimal written in SPICE's scale letters."""
    return bounds[0] * (1 - 1e-9) <= x <= bounds[1] * (1 + 1e-9)


def stage_totals(text, top="txstage"):
    """What the netlist holds, totalled for the report through the hierarchy from the subcircuit `top` (a subcircuit
    used three times counts three times): kit transistors, their count and drawn gate width (w times m, by kind; a
    transistor with no w given is counted apart, as the third figure, and adds no width), every other kit device by
    name, and the ideal resistors and capacitors (each value once per instance). Runs after the screen has taken the
    netlist (no cycle of subcircuits)."""
    own, inside = {}, None
    for line in text.split("\n"):
        tok = line.split()
        if not tok or tok[0].startswith("*"):
            continue
        if tok[0].lower() == ".subckt" and len(tok) > 1:
            inside = tok[1].lower()
            own[inside] = []
            continue
        if tok[0].lower() == ".ends":
            inside = None
            continue
        if inside is not None and not tok[0].startswith("."):
            own[inside].append(tok)

    def total(name, depth):
        tr, other, ideal = {}, {}, {"r": [], "c": []}
        if depth > 50 or name not in own:
            return tr, other, ideal
        for tok in own[name]:
            head = tok[0][0].lower()
            if head in "rc" and len(tok) == 4 and VALUE.match(tok[3]):
                ideal[head].append(spice_value(tok[3]))
            elif head == "x":
                bare = [t for t in tok[1:] if "=" not in t]
                if not bare:
                    continue
                model = bare[-1].lower()
                par = dict((t.split("=", 1)[0].lower(), t.split("=", 1)[1]) for t in tok[1:] if "=" in t)
                mult = spice_value(par["m"]) if "m" in par and VALUE.match(par["m"]) else 1.0
                if model in TRANSISTORS:
                    n, s, nw = tr.get(model, (0, 0.0, 0))
                    if "w" in par and VALUE.match(par["w"]):
                        tr[model] = (n + 1, s + spice_value(par["w"]) * mult, nw)
                    else:
                        tr[model] = (n + 1, s, nw + 1)
                elif model in own:
                    t2, o2, i2 = total(model, depth + 1)
                    for k, (n2, s2, w2) in t2.items():
                        n, s, nw = tr.get(k, (0, 0.0, 0))
                        tr[k] = (n + n2, s + s2, nw + w2)
                    for k, n2 in o2.items():
                        other[k] = other.get(k, 0) + n2
                    ideal["r"] += i2["r"]
                    ideal["c"] += i2["c"]
                else:
                    other[model] = other.get(model, 0) + 1
        return tr, other, ideal
    return total(top.lower(), 0)


def screen(text, auth):
    """Return (subcircuits, refusals). Refusals name the line and what is wrong. The allow-list is authority.json's."""
    dev = auth["interface"]["allowed_kit_devices"]
    kit_devices = set(n.lower() for n in dev["names"])
    params_ok = set(p.lower() for p in dev["parameters"])
    limits = dict((k.lower(), dict((p.lower(), r) for p, r in v.items())) for k, v in auth["interface"]["kit_device_limits"]["limits"].items())
    node_counts = dict((k.lower(), v) for k, v in auth["interface"]["kit_device_nodes"]["counts"].items())
    refusals, subckts, uses = [], {}, []
    inside = None
    for no, raw in enumerate(text.split("\n"), 1):
        line = raw.strip()
        if "\r" in raw:
            refusals.append("line %d: a carriage return" % no)
            continue
        if not line:
            continue
        if raw.startswith("*"):
            # a comment: '*' alone or '* ' then printable ASCII. ngspice gives some '*' lines meaning ('*ng_script',
            # '*#'), so only this form is taken as a comment, and nothing else is
            if not (raw == "*" or (raw.startswith("* ") and all(32 <= ord(ch) < 127 for ch in raw))):
                refusals.append("line %d: a comment must be '*' or '* ' followed by printable ASCII" % no)
            continue
        if raw != raw.lstrip():
            refusals.append("line %d: leading blanks (a line must start at its first column)" % no)
            continue
        if line.startswith("+"):
            refusals.append("line %d: a continuation line; write each element on one line" % no)
            continue
        tok = line.split()
        head = tok[0].lower()
        if head.startswith(".") and head not in CARD_OK:
            # first, so that a card is refused by its name whatever else is on its line
            refusals.append("line %d: the card %s is not allowed (subcircuits only; the gate writes models, options, "
                            "sources, analyses and measurements)" % (no, tok[0]))
            continue
        if any(ch in line for ch in "{}'\"`;$"):
            refusals.append("line %d: braces, quotes, ';' or '$' (expressions and inline comments are not taken): %s" % (no, line[:60]))
            continue
        if not SAFE.match(raw):
            refusals.append("line %d: a character outside letters, digits, '_', '.', '=', '+', '-' and single spaces "
                            "(tabs, slashes, '#', backslashes, '!' and the rest are not taken): %s" % (no, raw[:60]))
            continue
        if head.startswith("."):
            if head == ".subckt":
                if inside is not None:
                    refusals.append("line %d: a .subckt inside .subckt %s" % (no, inside))
                    continue
                if len(tok) < 2:
                    refusals.append("line %d: a .subckt with no name" % no)
                    continue
                name = tok[1].lower()
                if name in subckts or name in kit_devices:
                    refusals.append("line %d: a second subcircuit named %s" % (no, tok[1]))
                    continue
                pins = [p.lower() for p in tok[2:]]
                if any("=" in p for p in pins):
                    refusals.append("line %d: parameters on a .subckt line" % no)
                    continue
                subckts[name] = pins
                inside = name
            else:
                if inside is None:
                    refusals.append("line %d: .ends with no .subckt open" % no)
                    continue
                if len(tok) > 1 and tok[1].lower() != inside:
                    refusals.append("line %d: .ends %s closes .subckt %s" % (no, tok[1], inside))
                inside = None
            continue
        if inside is None:
            refusals.append("line %d: an element outside any .subckt: %s" % (no, tok[0]))
            continue
        if head[0] not in ELEMENT_OK:
            refusals.append("line %d: the element %s is not allowed (letters allowed: X, R, C)" % (no, tok[0]))
            continue
        bare = [t for t in tok[1:] if "=" not in t]
        named = [t for t in tok[1:] if "=" in t]
        if head[0] in "rc":
            if len(tok) != 4 or named:
                refusals.append("line %d: %s must be 'name node node value'" % (no, tok[0]))
                continue
            nodes, value = tok[1:3], tok[3]
            if not NUMBER.match(value):
                refusals.append("line %d: %s's value '%s' is not a plain number" % (no, tok[0], value))
                continue
            kind = "r_ohm" if head[0] == "r" else "c_f"
            lo, hi = auth["interface"]["ideal_elements"][kind]
            x = spice_value(value)
            if not within(x, (lo, hi)):
                refusals.append("line %d: %s's value %s (%g %s) is outside %g to %g, what the gate takes as a %s in a stage "
                                "(authority.json interface.ideal_elements.%s)" % (no, tok[0], value, x, "ohm" if kind == "r_ohm" else "F",
                                                                                lo, hi, "resistor" if kind == "r_ohm" else "capacitor", kind))
                continue
        else:
            if len(bare) < 2:
                refusals.append("line %d: %s names no subcircuit" % (no, tok[0]))
                continue
            nodes, model = bare[:-1], bare[-1].lower()
            uses.append((no, tok[0], model, len(nodes), inside))
            if model in kit_devices:
                lim = limits.get(model, {})
                want_nodes = node_counts.get(model)
                if want_nodes is not None and len(nodes) != want_nodes:
                    refusals.append("line %d: %s gives %d nodes to %s, whose subcircuit in the kit has %d (authority.json "
                                    "interface.kit_device_nodes)" % (no, tok[0], len(nodes), model, want_nodes))
                given = set()
                for p in named:
                    k, _, v = p.partition("=")
                    if k.lower() in given:
                        refusals.append("line %d: %s: the parameter '%s' is given twice" % (no, tok[0], k))
                        continue
                    given.add(k.lower())
                    if k.lower() not in params_ok:
                        refusals.append("line %d: %s: the parameter '%s' is not allowed on a kit device" % (no, tok[0], k))
                    elif not NUMBER.match(v):
                        refusals.append("line %d: %s: %s is not a plain number" % (no, tok[0], p))
                    elif k.lower() in WHOLE_PARAMS and spice_value(v) != round(spice_value(v)):
                        refusals.append("line %d: %s: %s is not a whole number (%s is a count)" % (no, tok[0], p, k))
                    elif k.lower() not in lim:
                        refusals.append("line %d: %s: the parameter '%s' has no bound for %s in authority.json "
                                        "interface.kit_device_limits, so it is not taken" % (no, tok[0], k, model))
                    elif not within(spice_value(v), lim[k.lower()]):
                        refusals.append("line %d: %s: %s is outside %g to %g, what %s's model card takes (authority.json "
                                        "interface.kit_device_limits)" % (no, tok[0], p, lim[k.lower()][0], lim[k.lower()][1], model))
                if "w_per_ng" in lim:
                    # the card's width range is a finger's: w over ng, the kit's own defaults where a value is not given
                    par = dict((t.split("=", 1)[0].lower(), t.split("=", 1)[1]) for t in named)
                    try:
                        wf = spice_value(par.get("w", "0.35u")) / spice_value(par.get("ng", "1"))
                    except (GateError, ZeroDivisionError):
                        wf = float("nan")
                    if not within(wf, lim["w_per_ng"]):
                        refusals.append("line %d: %s: a finger %g m wide (w over ng) is outside %g to %g, what %s's model card takes "
                                        "(authority.json interface.kit_device_limits)" % (no, tok[0], wf, lim["w_per_ng"][0],
                                                                                         lim["w_per_ng"][1], model))
            elif named:
                refusals.append("line %d: %s passes parameters to a subcircuit of the netlist" % (no, tok[0]))
        for n in nodes:
            if n.lower() in ("0", "gnd"):
                refusals.append("line %d: %s uses the node %s (the global ground); use the pin vss" % (no, tok[0], n))
    if inside is not None:
        refusals.append("the netlist ends inside .subckt %s" % inside)
    children = {}
    for no, name, model, count, parent in uses:
        if model in kit_devices:
            continue
        if model not in subckts:
            refusals.append("line %d: %s uses %s, which is neither a subcircuit of the netlist nor an allowed kit device" % (no, name, model))
            continue
        if len(subckts[model]) != count:
            refusals.append("line %d: %s gives %d nodes to %s, which has %d pins" % (no, name, count, model, len(subckts[model])))
        if model == parent:
            refusals.append("line %d: %s: the subcircuit %s instantiates itself" % (no, name, model))
        children.setdefault(parent, set()).add(model)
    # a cycle of subcircuits (a uses b, b uses a): the simulator would not end it
    state = {}

    def visit(s, path):
        state[s] = 1
        for c in sorted(children.get(s, ())):
            if c == s:
                continue
            if state.get(c) == 1:
                refusals.append("the subcircuits %s instantiate each other (a cycle)" % " -> ".join(path + [c]))
            elif c not in state:
                visit(c, path + [c])
        state[s] = 2
    for s in sorted(subckts):
        if s not in state:
            visit(s, [s])
    want = [p.lower() for p in auth["interface"]["pins"]]
    top = auth["interface"]["subcircuit"].lower()
    if top not in subckts:
        refusals.append("no .subckt %s" % top)
    elif subckts[top] != want:
        refusals.append(".subckt %s has pins %s; the interface's are %s" % (top, " ".join(subckts[top]), " ".join(want)))
    return subckts, refusals


def widths(text):
    """Every kit transistor's w= value in the netlist, in order."""
    out = []
    for line in text.split("\n"):
        tok = line.split()
        if tok and tok[0][:1].lower() == "x" and any(t.lower() in ("sg13_lv_nmos", "sg13_lv_pmos", "sg13_hv_nmos", "sg13_hv_pmos") for t in tok):
            for t in tok:
                if t.lower().startswith("w="):
                    out.append(t[2:].lower())
    return out


def generator_command(gen, prof_path, out_path):
    """The generator's command: its own Python process, isolated and writing no bytecode."""
    return [sys.executable, "-I", "-B", gen, "--profile", prof_path, "--out", out_path]


# GF3R4 (WF3c's finding 1; as gate F1 does it, mended after what a verifier of gate F1 found): nothing the generator
# started is alive when the gate goes on. The gate is its descendants' subreaper (close_self), so a process that left the
# generator's session, or whose parent ended, still descends from the gate. A look kills what a walk of /proc shows of
# them and ends well only when the kernel says that the gate has no child left.
# A look cannot tell the gate's own children from the generator's, and its waitpid(-1) takes any child's exit code from
# whoever waits for that child (subprocess then reads 0). So no process of the gate's own runs where it looks, but for one
# kind. After a generator: run_generator has the generator's exit code already, and nothing else is started before the
# second generator run has ended. Before the last line: run_jobs has ended its pool (terminate() waits for the pool's
# threads, then for every worker), and at --jobs 1 sim/spice.py waits for each simulator before it returns. The one kind
# is a simulator whose worker was stopped with the pool: an orphan handed to the gate, for which nothing waits. The look
# before the last line is there to stop it too.
LOOK_S = [30.0]        # set from authority.json interface.leftover_s before the first generator
LEFT = set()           # the processes a generator left running when it ended, stopped by the gate


class Survivors(Exception):
    """Processes that descend from the gate were still alive when it had to go on. Not a GateError: run() ends on it."""


def proc_table():
    """{pid: (parent pid, whether it runs, its process group)} of every process /proc shows; one that ends while it is
    read is left out. A process runs unless it has ended: shown as Z or X with one thread counted. One whose main thread
    has ended while another goes on is shown as Z too, with more than one, and runs."""
    table = {}
    try:
        names = os.listdir("/proc")
    except OSError:
        return table
    for name in names:
        if not name.isdigit():
            continue
        try:
            with open("/proc/%s/stat" % name, "rb") as f:
                st = f.read().decode("ascii", "replace")
            rest = st[st.rindex(")") + 2:].split()
            table[int(name)] = (int(rest[1]), rest[0] not in "ZX" or int(rest[17]) > 1, int(rest[2]))
        except (OSError, ValueError, IndexError):
            continue
    return table


def descendants(table, root):
    """Every pid in table whose line of parents leads to root (root itself left out), at any depth."""
    kids = {}
    for pid, row in table.items():
        kids.setdefault(row[0], []).append(pid)
    found, todo = set(), [root]
    while todo:
        for c in kids.get(todo.pop(), []):
            if c not in found and c != root:
                found.add(c)
                todo.append(c)
    return found


def alive_below():
    """The gate's descendants that one reading of /proc shows running (proc_table). Linux; elsewhere none is seen."""
    if not sys.platform.startswith("linux"):
        return set()
    table = proc_table()
    return set(q for q in descendants(table, os.getpid()) if table[q][1])


WALL = 0x40000000      # Linux's __WALL: every child is waited for, whatever signal its end sends


def reap_children():
    """Reap every child of the gate that has ended: ({pid: its wait status}, whether the gate has a child left). The second
    is False only on waitpid's own answer that there is none (ECHILD). While the gate is the subreaper, a process that
    descends from it always hangs from a child of the gate that has not been reaped (an orphan is handed to the gate, or to
    a subreaper below it, before its parent's end can be reaped), and the kernel holds back the end of a process with a
    thread still running. So when it says that no child is left, nothing that descends from the gate is alive, and only the
    gate can start anything more. A reading of /proc cannot say that: a process born while it is read can be missing."""
    gone = {}
    for _ in range(10000):     # processes that end as fast as they are reaped do not hold the look past its time
        try:
            pid, status = os.waitpid(-1, os.WNOHANG | WALL)
        except ChildProcessError:
            return gone, False
        if pid == 0:
            return gone, True
        gone[pid] = status
    return gone, True


def stop_descendants(bound_s):
    """Kill every process that descends from the gate and reap it, until the kernel says that the gate has no child left
    (reap_children), or bound_s seconds have passed on a clock that cannot be set. Each round reads /proc anew and sends
    SIGKILL to every process group that holds only processes below the gate (a chain in which each process starts the next
    and ends at once is caught by its group, which stays the same, and not by its numbers) and to every process found
    running below the gate. Returns (the pids stopped, whether the kernel said that no child is left, the pids the last
    reading found running). Stopped: each one a reading found running, and each one reaped after the first kill that
    SIGKILL ended and the first reading had not shown as ended. Outside Linux it looks at nothing."""
    if not sys.platform.startswith("linux"):
        return set(), True, set()
    me = os.getpid()
    stopped, ended, t0 = set(), None, time.monotonic()
    _, left = reap_children()                  # what had ended before the look was not stopped by it
    while left:
        table = proc_table()
        below = descendants(table, me)
        running = set(q for q in below if table[q][1])
        if ended is None:
            ended = below - running
        if time.monotonic() - t0 > bound_s:
            return stopped, False, running
        stopped |= running
        for g in set(table[q][2] for q in below) - set(row[2] for q, row in table.items() if q not in below):
            if g > 1:
                try:
                    os.killpg(g, 9)
                except OSError:
                    pass
        for q in running:
            try:
                os.kill(q, 9)
            except OSError:
                pass
        gone, left = reap_children()
        stopped.update(q for q, st in gone.items() if os.WIFSIGNALED(st) and os.WTERMSIG(st) == 9 and q not in ended)
    return stopped, True, set()


def look_for_leftovers(where):
    """Stop everything that descends from the gate; Survivors, a FAIL by name, unless the kernel says that nothing is left.
    Returns the pids stopped."""
    stopped, none_left, running = stop_descendants(LOOK_S[0])
    if not none_left:
        raise Survivors("%s, %d process(es) descending from the gate were still alive after %g s of killing (pids %s): the gate "
                        "cannot say that nothing of the generator's acts on what it reads"
                        % (where, max(1, len(running)), LOOK_S[0], ", ".join(map(str, sorted(running)[:8]))
                           or "not known: a child of the gate that no reading of /proc caught running"))
    return stopped


def run_generator(gen, prof_path, out_path, timeout):
    """The parcel's generator in a session of its own. When it has ended, or its time is up, whatever it started and left
    running is stopped before anything it wrote is read. Its error output goes to a file, not a pipe: a process it left
    could hold a pipe open and the gate would wait for it."""
    if os.path.exists(out_path):
        os.remove(out_path)
    late, left = False, set()
    with tempfile.TemporaryFile() as err:
        p = subprocess.Popen(generator_command(gen, prof_path, out_path), cwd=ROOT, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=err, start_new_session=True)
        try:
            p.wait(timeout=timeout)
            left = alive_below()
        except subprocess.TimeoutExpired:
            late = True
        finally:
            if p.returncode is None:               # past its time, or an interrupt: the generator itself, by its own waiter
                p.kill()
                try:
                    p.wait(timeout=LOOK_S[0])
                except subprocess.TimeoutExpired:
                    pass                           # not even SIGKILL ended it: the look says so
            if hasattr(os, "killpg") and not sys.platform.startswith("linux"):
                try:                               # its session is all the gate can stop where the look sees nothing
                    os.killpg(p.pid, 9)
                except OSError:
                    pass
            left |= look_for_leftovers("after the generator")
        err.seek(0, 2)
        err.seek(max(0, err.tell() - 4000))
        said = err.read().decode("utf-8", "replace").strip()
    if late:
        return None, "the generator did not finish in %d s" % timeout
    LEFT.update(left)
    if p.returncode != 0:
        return None, "the generator exited %d; its error output follows\n%s" % (p.returncode, said)
    if not os.path.isfile(out_path):
        return None, "the generator wrote no file at --out"
    with io.open(out_path, encoding="utf-8", newline="") as f:
        return f.read(), None


# ------------------------------------------------------------------ the decks

class Ctx(object):
    """What every deck needs: the netlist, the files read, the corner."""

    def __init__(self, netlist, targets, auth, corner):
        self.netlist, self.targets, self.auth, self.corner = netlist, targets, auth, corner
        self.lines = targets["pass_lines"][GATE]
        self.padm = targets["pad_model"]
        self.pat = [int(b) for b in auth["stimulus"]["pattern_bits"]]


def clock_lines(targets, freq, ui, clk):
    """The four clocks, each written by sim/phases.netlist with its own rising-edge error p[k] and high-time error d[k]
    (both in UI): its falling edge moves by p[k] + d[k]."""
    period = 4 * ui
    out = []
    for k in range(4):
        p = clk["p"][k] if clk else 0.0
        d = clk["d"][k] if clk else 0.0
        src = phases.netlist(targets, freq, late_ps={2 * k: p * ui}, duty=0.5 + d * ui / period, node="ph", start_periods=START)
        mine = [l for l in src if l.startswith("Vph%d " % (2 * k))]
        if len(mine) != 1:
            raise GateError("sim/phases.netlist wrote no single line for phase %d" % (2 * k))
        out.append(mine[0])
    return out


def data_lines(ctx, freq, ui, n_total):
    targets = ctx.targets
    pat = ctx.pat
    n = len(pat)
    n_lead = ctx.auth["stimulus"]["lead_in_bits"]
    edge = phases.spec(targets)["edge_time_of_period"] * 4 * ui
    out = []
    for k in range(4):
        # bit g = 4m + k goes on input k; it changes 1 UI before clock k's nominal rising crossing in cycle m
        def bit(g):
            return pat[(g - n_lead) % n]
        pts = [(0.0, bit(k - 4))]
        for m in range(n_total // 4):
            t = phases.crossing_ps(targets, freq, 2 * k, cycle=m, start_periods=START) - ui
            if t - edge / 2 <= pts[-1][0]:
                raise GateError("the data edge of input %d in cycle %d would start before time zero" % (k, m))
            pts.append((t - edge / 2, bit(4 * m + k - 4)))
            pts.append((t + edge / 2, bit(4 * m + k)))
        out.append("Vd%d d%d 0 pwl(%s)" % (k, k, " ".join("%.4fp %s" % (t, "{vdd}" if v else "0") for t, v in pts)))
    return out


def network_lines(ctx, cap_pf, port=False, noiseless=False):
    lnh = ctx.padm["bond_inductance_nh"]["value"]
    rt = ctx.padm["termination_ohm"]["value"]
    ccm = "Ccm cm 0 %.6gp" % ctx.auth["eye"]["common_node_pf"]
    out = ["Cpp outp 0 %.6gp" % cap_pf, "Cpn outn 0 %.6gp" % cap_pf, "Lp outp fp %.6gn" % lnh, "Ln outn fn %.6gn" % lnh]
    if port:
        out += ["Rtp fp xp %.6g" % rt, "Rtn fn xn %.6g" % rt, "Vpp xp cm dc 0 ac 0.5", "Vpn xn cm dc 0 ac -0.5", ccm]
    else:
        nz = " noisy=0" if noiseless else ""
        out += ["Rtp fp cm %.6g%s" % (rt, nz), "Rtn fn cm %.6g%s" % (rt, nz), ccm]
    return out


def tran_control(ui, t_stop, wave, vectors, step_of_ui):
    step = ui * step_of_ui
    return [".control", "set num_threads=1", "set wr_singlescale", "option numdgt=8",
            "tran %.4fp %.4fp 0 %.4fp" % (step / 2, t_stop, step), "wrdata %s %s" % (wave, vectors), ".endc"]


def tran_deck(ctx, job, nonce):
    """The stage on the pattern: one case, one clock-error combination, a clean supply or one tone."""
    st = ctx.auth["stimulus"]
    rate, level, cap = job["rate"], job["level"], job["cap"]
    ui = 1000.0 / rate
    freq = rate / 4.0
    n_meas = len(ctx.pat)
    n_total = st["lead_in_bits"] + n_meas + st["tail_bits"]
    lines = ["* F3 gate deck %s" % nonce]
    tone = job.get("tone")
    if tone:
        f_hz, phase_deg = tone
        amp = 0.5 * ctx.targets["assumed"]["tx_stage_supply_tone"]["value"]["supply_share_pp"] * ctx.corner["supply_v"]
        lines.append("Vdd vdd 0 dc {vdd} sin({vdd} %.6g %.9g 0 0 %.6f)" % (amp, f_hz, phase_deg))
    else:
        lines.append("Vdd vdd 0 {vdd}")
    lines += clock_lines(ctx.targets, freq, ui, job.get("clk"))
    d0, d1 = LEVEL_PINS[level]
    lines += ["Vdem0 dem0 0 %s" % ("{vdd}" if d0 else "0"), "Vdem1 dem1 0 %s" % ("{vdd}" if d1 else "0")]
    lines += data_lines(ctx, freq, ui, n_total)
    lines += [ctx.netlist.strip("\n"), "Xdut d0 d1 d2 d3 ph0 ph2 ph4 ph6 dem0 dem1 outp outn vdd 0 txstage"]
    lines += network_lines(ctx, cap)
    t_start = phases.crossing_ps(ctx.targets, freq, 0, cycle=0, start_periods=START) + st["lead_in_bits"] * ui
    t_stop = t_start + (n_meas + 2) * ui
    wave = "gate_wave_%s.txt" % nonce
    lines += tran_control(ui, t_stop, wave, "v(fp) v(fn) i(Vdd) v(outp) v(outn)", st["max_step_of_ui"])
    return "\n".join(lines), wave, t_start


def tone_phase_deg(f_hz, t_start_ps, phase_frac):
    """The sine's phase at time zero so that its phase at the window's start is phase_frac of a cycle, in degrees."""
    return (360.0 * (phase_frac - f_hz * t_start_ps * 1e-12)) % 360.0


def still_lines(ctx, level, ac_supply=False):
    """Held still in bit 0's window: ck0 and ck3 at vdd, ck1 and ck2 at 0, every data input at vdd."""
    d0, d1 = LEVEL_PINS[level]
    return ["Vdd vdd 0 dc {vdd}%s" % (" ac 1" if ac_supply else ""),
            "Vph0 ph0 0 {vdd}", "Vph2 ph2 0 0", "Vph4 ph4 0 0", "Vph6 ph6 0 {vdd}",
            "Vdem0 dem0 0 %s" % ("{vdd}" if d0 else "0"), "Vdem1 dem1 0 %s" % ("{vdd}" if d1 else "0")] + \
           ["Vd%d d%d 0 {vdd}" % (k, k) for k in range(4)] + \
           [ctx.netlist.strip("\n"), "Xdut d0 d1 d2 d3 ph0 ph2 ph4 ph6 dem0 dem1 outp outn vdd 0 txstage"]


def noise_deck(ctx, job, nonce):
    u = ctx.auth["uncorrelated"]
    lo, hi = u["noise_band_hz"]
    lines = ["* F3 gate noise deck %s" % nonce] + still_lines(ctx, u["tone_level_db"], ac_supply=True)
    lines += network_lines(ctx, job["cap"], noiseless=True)
    wave = "gate_noise_%s.txt" % nonce
    lines += [".control", "set num_threads=1", "set wr_singlescale", "option numdgt=8", "op",
              "wrdata gate_op_%s.txt v(fp) v(fn) v(fp)" % nonce,
              "noise v(fp,fn) Vdd dec %d %.6g %.6g" % (u["noise_points_per_decade"], lo, hi),
              "setplot noise1", "wrdata %s onoise_spectrum" % wave, ".endc"]
    return "\n".join(lines), wave, None


def ac_deck(ctx, job, nonce):
    lines = ["* F3 gate return-loss deck %s" % nonce] + still_lines(ctx, ctx.auth["uncorrelated"]["tone_level_db"])
    lines += network_lines(ctx, job["cap"], port=True)
    fs = ctx.auth["reports"]["return_loss_ghz"]
    wave = "gate_ac_%s.txt" % nonce
    step = fs[1] - fs[0] if len(fs) > 1 else 1.0
    lines += [".control", "set num_threads=1", "set wr_singlescale", "ac lin %d %.6gg %.6gg" % (len(fs), fs[0], fs[0] + step * (len(fs) - 1)),
              "wrdata %s vr(fp) vi(fp) vr(fn) vi(fn)" % wave, ".endc"]
    return "\n".join(lines), wave, None


def ideal_pattern(ctx, kind):
    if kind == "pad":
        unit = pad_mod.debruijn(ctx.auth["ideal_control"]["pad_order"])
        return unit + [0] if len(unit) % 2 == 0 else unit
    return list(ctx.pat)


def ideal_deck(ctx, job, nonce):
    """An ideal source per side behind the termination's resistance, into the same network, measured the same way."""
    ic = ctx.auth["ideal_control"]
    pat = ideal_pattern(ctx, job["pattern"])
    n = len(pat)
    ui = 1000.0 / job["rate"]
    r = 10 ** (-job["level"] / 20.0)
    a, c = (1 + r) / 2, (1 - r) / 2
    n_lead = ic["ideal_lead_in_bits"]
    rise = ic["ideal_rise_ps"]
    t0 = 2 * ui
    bits = [2 * pat[(g - n_lead) % n] - 1 for g in range(-1, n_lead + n + 3)]
    lv = [a * bits[i + 1] - c * bits[i] for i in range(len(bits) - 1)]      # level of bit g = i - 1 + ... (g from 0)
    pts = [(0.0, lv[0])]
    for g in range(1, len(lv)):
        tb = t0 + g * ui
        pts.append((tb - rise / 2, lv[g - 1]))
        pts.append((tb + rise / 2, lv[g]))
    rt = ctx.padm["termination_ohm"]["value"]
    lines = ["* F3 gate ideal-source deck %s" % nonce,
             "Vip ip 0 pwl(%s)" % " ".join("%.4fp %.6f" % (t, 0.25 * v) for t, v in pts),
             "Vin in 0 pwl(%s)" % " ".join("%.4fp %.6f" % (t, -0.25 * v) for t, v in pts),
             "Rsp ip outp %.6g" % rt, "Rsn in outn %.6g" % rt]
    lines += network_lines(ctx, job["cap"])
    t_start = t0 + n_lead * ui
    t_stop = t_start + (n + 2) * ui
    wave = "gate_ideal_%s.txt" % nonce
    lines += tran_control(ui, t_stop, wave, "v(fp) v(fn) v(fp) v(outp) v(outn)", ctx.auth["stimulus"]["max_step_of_ui"])
    return "\n".join(lines), wave, t_start


DECKS = {"tran": tran_deck, "noise": noise_deck, "ac": ac_deck, "ideal": ideal_deck}
CTX = []


def read_wave(path):
    """A file the simulator's wrdata wrote, as a 2-D array."""
    return np.atleast_2d(np.loadtxt(path))


def simulate(job):
    """One simulator run. Returns (key, result, error)."""
    ctx = CTX[0]
    nonce = os.urandom(6).hex()
    body, wave, t_start = DECKS[job["kind"]](ctx, job, nonce)
    name = "f3_%s" % re.sub(r"[^A-Za-z0-9]", "_", job["key"])[:80]
    t0 = time.time()
    try:
        r = spice.run(KIT, ctx.corner, body, name, cells=False, timeout=ctx.auth["runs"]["simulator_timeout_s"])
    except spice.SpiceError as exc:
        return job["key"], None, "the simulator stopped\n" + str(exc)[-4000:]
    path = os.path.join(r.workdir, wave)
    if not os.path.isfile(path) or os.path.getmtime(path) < t0 - 1:
        return job["key"], None, "the simulator wrote no waveform"
    data = read_wave(path)
    extra = None
    if job["kind"] == "noise":
        extra = read_wave(os.path.join(r.workdir, "gate_op_%s.txt" % nonce))
    shutil.rmtree(r.workdir, ignore_errors=True)
    return job["key"], (data, t_start, extra), None


# ------------------------------------------------------------------ the eye

def crossings(t, v, lo, hi):
    """Every 0 V crossing of v in [lo, hi), by linear interpolation, with its slope."""
    s = np.signbit(v)
    i = np.where(s[1:] != s[:-1])[0]
    tc = t[i] - v[i] * (t[i + 1] - t[i]) / (v[i + 1] - v[i])
    slope = (v[i + 1] - v[i]) / (t[i + 1] - t[i])
    keep = (tc >= lo) & (tc < hi)
    return tc[keep], slope[keep]


def eye(data, t_start, ui, pat, s0=None, band_mhz=(0.03, 500.0), cm_points=64):
    """Everything the gate takes from one transient over one repetition of the pattern. s0: the time of the first
    centre sample, from another run (so that crossings are matched by place); None finds it from this run."""
    t = data[:, 0] * 1e12
    vd = data[:, 1] - data[:, 2]
    n = len(pat)
    if len(t) < 10 or not np.all(np.diff(t) > 0):
        raise GateError("the waveform's times do not increase")
    if t[-1] < t_start + (n + 1) * ui:
        raise GateError("the waveform ends before the measured window does")
    if s0 is None:
        tc, _ = crossings(t, vd, t_start, t_start + n * ui)
        if len(tc) < 2:
            return {"open": False, "why": "fewer than two crossings", "width_ui": 0.0, "height_mv": 0.0, "crossings": len(tc)}
        ph = np.sort(np.mod(tc - t_start, ui))
        gaps = np.diff(np.concatenate([ph, [ph[0] + ui]]))
        j = int(np.argmax(gaps))
        s0 = t_start + float(np.mod(ph[j] + gaps[j] / 2.0, ui))
    tc, slope = crossings(t, vd, s0, s0 + n * ui)
    out = {"s0": s0, "crossings": len(tc)}
    if len(tc) < 2:
        out.update(open=False, why="fewer than two crossings", width_ui=0.0, height_mv=0.0)
        return out
    ph = np.sort(np.mod(tc - s0, ui))
    gaps = np.diff(np.concatenate([ph, [ph[0] + ui]]))
    width = float(gaps.max()) / ui
    idx = np.floor((tc - s0) / ui).astype(int)
    cross = {}
    multi = False
    for i, tci in zip(idx, tc):
        if int(i) in cross:
            multi = True
        cross[int(i)] = float(tci)
    ts = s0 + np.arange(n) * ui
    samp = np.interp(ts, t, vd)
    got = [1 if x > 0 else 0 for x in samp]
    shifts = [k for k in range(n) if all(got[i] == pat[(i + k) % n] for i in range(n))]
    sent = np.array([pat[(i + (shifts[0] if shifts else 0)) % n] for i in range(n)])
    prev = np.roll(sent, 1)
    nxt = np.roll(sent, -1)
    trans = sent != prev
    a_tr = float(np.mean(np.abs(samp[trans]))) if trans.any() else float("nan")
    a_nt = float(np.mean(np.abs(samp[~trans]))) if (~trans).any() else float("nan")
    ok = bool(shifts)
    height = 1e3 * (float(samp[sent == 1].min()) - float(samp[sent == 0].max())) if (sent == 1).any() and (sent == 0).any() else float("nan")
    # the common mode over one repetition, its Fourier series kept over the band
    m = n * cm_points
    tu = s0 + np.arange(m) * (n * ui / m)
    vcm = np.interp(tu, t, 0.5 * (data[:, 1] + data[:, 2]))
    spec_ = np.fft.rfft(vcm)
    f_mhz = np.arange(len(spec_)) / (n * ui * 1e-12) / 1e6
    spec_[(f_mhz < band_mhz[0]) | (f_mhz > band_mhz[1])] = 0.0
    kept = np.fft.irfft(spec_, m)
    # the lone pulses: a bit unlike both neighbours, from the crossing into it to the crossing out of it
    lone, lone_pad = [], []
    tp = data[:, 4] - data[:, 5] if data.shape[1] >= 6 else None
    for i in range(n):
        if ok and sent[i] != prev[i] and sent[i] != nxt[i] and (i - 1) in cross and i in cross and i >= 1:
            lone.append((cross[i] - cross[i - 1]) / ui)
    if tp is not None and ok:
        tcp, _ = crossings(t, tp, s0 - ui, s0 + (n + 1) * ui)
        for i in range(1, n - 1):
            if sent[i] != prev[i] and sent[i] != nxt[i]:
                # the die pad leads the far side: take the pad's crossings nearest each far-side crossing, before it
                if (i - 1) in cross and i in cross:
                    a = tcp[tcp <= cross[i - 1]]
                    b = tcp[tcp <= cross[i]]
                    if len(a) and len(b) and b[-1] > a[-1]:
                        lone_pad.append((b[-1] - a[-1]) / ui)
    sel = (t >= s0) & (t <= s0 + n * ui)
    idd = -data[:, 3]
    tt = t[sel]
    out.update(
        open=ok and not multi,
        why="" if ok and not multi else ("the signs at the eye's centre are not the pattern sent under any shift" if not ok
                                          else "the output crosses 0 V more than once in a bit time"),
        width_ui=width if ok else 0.0, width_raw_ui=width,
        height_mv=height if ok else 0.0, height_raw_mv=height,
        cross=cross, multi=multi, shift=shifts[0] if shifts else None,
        deemph_db=20 * math.log10(a_tr / a_nt) if a_nt > 0 and a_tr > 0 else float("nan"),
        swing_mv=2e3 * a_tr, level_nt_mv=2e3 * a_nt,
        cm_mean_mv=1e3 * float(np.mean(vcm)), cm_ac_mv_pp=1e3 * float(kept.max() - kept.min()),
        idd_ma=1e3 * float(np.sum(0.5 * (idd[sel][1:] + idd[sel][:-1]) * np.diff(tt)) / (tt[-1] - tt[0])) if len(tt) > 2 else float("nan"),
        slew_min_v_per_ps=float(np.min(np.abs(slope))),
        lone_ui=min(lone) if lone else float("nan"), lone_pad_ui=min(lone_pad) if lone_pad else float("nan"),
    )
    return out


def matched(a, b):
    """Displacements b - a of crossings matched by place, or None if they do not match one for one."""
    if a.get("multi") or b.get("multi") or set(a["cross"]) != set(b["cross"]):
        return None
    return np.array([b["cross"][i] - a["cross"][i] for i in sorted(a["cross"])])


def return_loss(data):
    f = data[:, 0]
    vp = data[:, 1] + 1j * data[:, 2]
    vn = data[:, 3] + 1j * data[:, 4]
    gamma = 2.0 * (vp - vn) / 1.0 - 1.0
    return [(fi / 1e9, -20 * math.log10(max(abs(g), 1e-12))) for fi, g in zip(f, gamma)]


def op_differential(op):
    """v(fp) - v(fn) from the operating point's file, written as 'v(fp) v(fn) v(fp)' after whatever scale ngspice puts
    first: the last three columns, the first and third of which must agree (else not a number, which FAILs by name)."""
    row = op[0]
    if len(row) < 3 or abs(row[-3] - row[-1]) > 1e-9:
        return float("nan")
    return float(row[-3] - row[-2])


def noise_rms(data, band):
    f, s = data[:, 0], data[:, 1]
    sel = (f >= band[0] * (1 - 1e-9)) & (f <= band[1] * (1 + 1e-9))
    if sel.sum() < 2:
        raise GateError("the noise analysis gave fewer than two points in its band")
    return float(math.sqrt(np.trapezoid(s[sel] ** 2, f[sel])))


# ------------------------------------------------------------------ the clock errors

VARS = [("p", k) for k in range(4)] + [("d", k) for k in range(4)]
VAR_NAMES = ["%s%d" % v for v in VARS]
# the fit's terms: a constant, the eight edges, and the 28 pairs of edges (37 numbers a crossing)
TERMS = [()] + [(v,) for v in range(8)] + [(u, v) for u in range(8) for v in range(u + 1, 8)]


def design_runs(design):
    """The combinations of the fraction: every sign of the free edges, each generated edge the product of its word's
    signs (authority.json clock_errors.design)."""
    free = [VAR_NAMES.index(x) for x in design["free"]]
    gen = sorted((VAR_NAMES.index(k), [VAR_NAMES.index(x) for x in w]) for k, w in design["generated"].items())
    m = len(free)
    out = []
    for c in range(2 ** m):
        s = [0] * 8
        for i, v in enumerate(free):
            s[v] = 1 if (c >> (m - 1 - i)) & 1 else -1
        for v, word in gen:
            p = 1
            for x in word:
                p *= s[x]
            s[v] = p
        out.append(tuple(s))
    return out


def term_matrix(combos):
    c = np.array(combos, dtype=float).reshape(len(combos), 8)
    return np.column_stack([np.prod(c[:, list(t)], axis=1) if t else np.ones(len(combos)) for t in TERMS])


def design_faults(design):
    """The fraction must set each of the eight edges once, from free edges only, in 64 distinct runs whose 37 columns
    (constant, edges, pairs) are orthogonal: then nothing of first or second order is confounded with anything of first
    or second order (resolution V)."""
    if not (isinstance(design, dict) and isinstance(design.get("free"), list) and isinstance(design.get("generated"), dict)):
        return ["clock_errors.design is not {free: [...], generated: {...}}"]
    free, gen = design["free"], design["generated"]
    names = list(free) + list(gen)
    if sorted(names, key=str) != sorted(VAR_NAMES) or len(set(map(str, names))) != 8:
        return ["clock_errors.design does not set each of %s once" % ", ".join(VAR_NAMES)]
    for k, w in gen.items():
        if not (isinstance(w, list) and w and all(x in free for x in w) and len(set(w)) == len(w)):
            return ["clock_errors.design.generated.%s is not a word of distinct free edges" % k]
    runs = design_runs(design)
    if len(runs) != 64 or len(set(runs)) != 64:
        return ["clock_errors.design gives %d distinct runs, not 64" % len(set(runs))]
    x = term_matrix(runs)
    if not np.allclose(x.T @ x, 64 * np.eye(len(TERMS))):
        return ["clock_errors.design confounds an edge or a pair of edges with another (its 37 columns are not orthogonal: not resolution V)"]
    # the multiplexer's own three-edge effect on slot k (ck k's rise, ck k+2's rise and its high time) must fall on a
    # residual column, where the residual's line sees it, and not onto a fitted term (README, "The clock errors")
    for k in range(4):
        tri = (VAR_NAMES.index("p%d" % k), VAR_NAMES.index("p%d" % ((k + 2) % 4)), VAR_NAMES.index("d%d" % ((k + 2) % 4)))
        col = np.array([float(r[tri[0]] * r[tri[1]] * r[tri[2]]) for r in runs])
        if np.any(np.abs(x.T @ col) > 63.5):
            return ["clock_errors.design puts the multiplexer's three-edge product of slot %d (p%d p%d d%d) onto a fitted term, "
                    "where no residual shows it" % (k, k, (k + 2) % 4, (k + 2) % 4)]
    return []


def aliased_triples(runs):
    """The three-edge products whose column in the fraction is a pair's (or its negative): what a three-edge effect of
    theirs does is taken for that pair's and shows in no residual."""
    x = term_matrix(runs)
    c = np.array(runs, dtype=float)
    out = []
    for a in range(8):
        for b in range(a + 1, 8):
            for e in range(b + 1, 8):
                col = c[:, a] * c[:, b] * c[:, e]
                for j, t in enumerate(TERMS):
                    if len(t) == 2 and abs(abs(float(col @ x[:, j])) - len(runs)) < 1e-9:
                        out.append(((a, b, e), t))
    return out


def fit_moves(moves, runs):
    """moves: each run's crossing displacements (rows in the order of runs). Returns (coef, residual): coef[j, i] the term
    TERMS[j]'s part of crossing i's move, residual[r, i] the run's move less the fit's."""
    y = np.array(moves, dtype=float)
    x = term_matrix(runs)
    coef = np.linalg.lstsq(x, y, rcond=None)[0]
    return coef, y - x @ coef


def clk_of(signs, sp_ui, du_ui):
    """A combination of signs (+1, -1 or 0 for each of the eight variables) as clock errors in UI."""
    return {"p": [signs[k] * sp_ui / 2.0 for k in range(4)], "d": [signs[4 + k] * du_ui / 2.0 for k in range(4)]}


def combo_name(signs):
    def ch(s):
        return "+" if s > 0 else "-" if s < 0 else "0"
    return "p%s d%s" % ("".join(ch(s) for s in signs[:4]), "".join(ch(s) for s in signs[4:]))


def all_combos():
    return [tuple(1 if (c >> (7 - i)) & 1 else -1 for i in range(8)) for c in range(256)]


def run_moves(nominal, eyes_in_order, runs):
    """Each run's crossing displacements against the run with no clock error, matched by place. Returns (moves, error)."""
    if nominal.get("multi") or not nominal.get("cross"):
        return None, "the run with no clock error does not cross 0 V once a bit time"
    moves = []
    for c, e in zip(runs, eyes_in_order):
        d = matched(nominal, e)
        if d is None:
            return None, "with %s the crossings do not match those of the run with no clock error" % combo_name(c)
        moves.append(d)
    return moves, None


def showing(nominal, coef, n, n_lead, floor_ps):
    """From the fit: for each data input k, the edges whose term moves the boundary into the bits it carries by more than
    floor_ps from one end of its range to the other (twice the term, the largest over those boundaries), and the pairs
    whose term changes it by more than floor_ps (twice the term), as [(k, [(edge, ps), ...], [(pair, ps), ...])]. The
    boundary at crossing place i is the one into the centre sample i + 1, which shows pattern bit (i + 1 + shift) mod n,
    sent on input (that + n_lead) mod 4 (bit g of the stream goes on input g mod 4; pattern bit j is stream bit j + n_lead)."""
    slot_of = slots_of(nominal, n, n_lead)
    out = []
    for k in range(4):
        idx = [i for i in range(len(slot_of)) if slot_of[i] == k]
        movers, pairs = [], []
        for j, t in enumerate(TERMS):
            if not t or not idx:
                continue
            mv = 2.0 * float(np.max(np.abs(coef[j, idx])))
            if mv > floor_ps:
                (movers if len(t) == 1 else pairs).append((" with ".join(edge_name(v) for v in t), mv))
        out.append((k, movers, sorted(pairs, key=lambda p: -p[1])))
    return out


def edge_name(v):
    return "%s of ck%d" % ("rising edge" if VARS[v][0] == "p" else "falling edge (high time)", VARS[v][1])


def slots_of(nominal, n, n_lead):
    """The data input whose bit each crossing (in place order) leads into: see showing()."""
    shift = nominal.get("shift") or 0
    return [((pl + 1 + shift) % n + n_lead) % 4 for pl in sorted(nominal["cross"])]


def widths_of(nominal, moves, ui):
    """The eye width of each row of crossing moves, the crossings matched by place to the run with no clock error."""
    places = sorted(nominal["cross"])
    t0 = np.array([nominal["cross"][i] for i in places])
    out = []
    for mv in np.atleast_2d(moves):
        ph = np.sort(np.mod(t0 + mv - nominal["s0"], ui))
        gaps = np.diff(np.concatenate([ph, [ph[0] + ui]]))
        out.append(float(gaps.max()) / ui)
    return out


def predicted_widths(nominal, coef, ui, combos):
    """Each combination's width as the fit predicts it: every crossing moved by the fit's constant, edge and pair terms."""
    return widths_of(nominal, term_matrix(combos) @ coef, ui)


# ------------------------------------------------------------------ the gate's output

def escaped(text):
    """Printable ASCII as it is; anything else (line breaks of any kind, carriage returns, form feeds, control
    characters, U+0085, U+2028, ...) as an escape, so no string of any origin can start a line of the output."""
    return "".join(ch if 32 <= ord(ch) < 127 else ("\\x%02x" % ord(ch) if ord(ch) < 256 else "\\u%04x" % ord(ch) if ord(ch) < 65536
                   else "\\U%08x" % ord(ch)) for ch in str(text))


# GF3R5: the owner's word of 2026-12-21 on the control that must pass. Asked "May the output stage gate use a circuit at
# looser limits as its must-pass control?", the owner answered "Accept, loudly". A run given --rate-gbps-lower or
# --uncorrelated-ui-lower, as parse() reads them, prints the block (looser_block) before any other line and again
# directly above its last line (last_line), on every path that prints one. Each line between the block's two edges
# begins with LOOSER and carries no LOWER mark. A run given neither prints it nowhere. No other line the gate writes
# holds WORDS, the words as gates/run looks for them (no colon after): say() writes them as WORDS_BROKEN wherever they
# stand, as gate F4 does with its stand-in's. Standard error, which the gate does not write to (Python may: a warning, a
# traceback), is neither marked nor broken.
WORDS = "WARNING: LOOSER LINE, NOT THE PASS LINE"
LOOSER = WORDS + ":"
WORDS_BROKEN = WORDS.replace(":", "\\x3a")
EDGE = "*" * 120
BLOCK = []           # the block of this run (run() sets it from the options, once), or nothing


def say(text=""):
    """The only place the gate prints but the block (block_line): one line, escaped, the block's words broken."""
    sys.stdout.write(escaped(text).replace(WORDS, WORDS_BROKEN) + "\n")
    sys.stdout.flush()


def block_line(text):
    """One line of the block: escaped, and its words left whole."""
    sys.stdout.write(escaped(text) + "\n")
    sys.stdout.flush()


TOLD_LINES, TOLD_CHARS, PARCEL_CHARS = 20, 200, 200
# "LOWER: " once a run with --rate-gbps-lower or --uncorrelated-ui-lower has been parsed: every line the gate prints
# after that carries it but the verdict and the block's (GF3R3, E; GF3R5; README "The lower line")
MARK = [""]
# GF3R6: "untripled" once a run with --control-bench untripled has been parsed (the gate's own failing control: the
# pad control's run at three times the pad made at the top capacitance, a bench that does not triple the pad); else None
BENCH = [None]
BENCHES = ("untripled",)


def lower_args(argv):
    """Whether argv, read as parse() reads it, gives a lower option (its name as another option's value does not)."""
    args, _ = parse(argv)
    return args is not None and (args["--rate-gbps-lower"] is not None or args["--uncorrelated-ui-lower"] is not None)


def rate_lower(given, rates):
    """--rate-gbps-lower's value as the gate takes it: one of rates other than the highest, or None."""
    try:
        r = float(given)
    except ValueError:
        return None
    return r if r in rates and r != max(rates) else None


def jitter_lower(given, allot):
    """--uncorrelated-ui-lower's value as the gate takes it: a number of UI above allot and below 1, or None."""
    try:
        x = float(given)
    except ValueError:
        return None
    return x if math.isfinite(x) and allot < x < 1.0 else None


def looser_block(args):
    """The block's lines for a run given either lower option (args as parse() gives them; None when it refused them), or
    [] for any other. What each option loosens, to what, beside the gate's own line, read here from the targets file
    before any process of a parcel's has run; and that a pass here is no pass of gate F3."""
    if args is None or (args["--rate-gbps-lower"] is None and args["--uncorrelated-ui-lower"] is None):
        return []
    words, rates, allot = [], None, None
    try:
        own = read_json(os.path.join(ROOT, "spec", "targets.json"))["pass_lines"][GATE]
        rates = sorted(float(r) for r in own["rates_gbps"]) or None
        allot = float(own["tx_stage_uncorrelated_ui_pp_allotted"])
    except Exception:   # noqa: BLE001 (main reads the file again, and says what is wrong with it)
        words.append("the gate's own lines could not be read from spec/targets.json before the run, so they are not told here.")
        rates = allot = None
    given = args["--rate-gbps-lower"]
    if given is not None:
        r = rate_lower(given, rates) if rates else None
        if r is not None:
            words.append("the rate is loosened: the stage is run and judged at %g Gb/s only (--rate-gbps-lower %s), where the "
                        "gate's own line judges it at %s Gb/s; here it is not run at %s Gb/s (the ideal source alone is)."
                        % (r, given[:40], " and ".join("%g" % x for x in rates), " and ".join("%g" % x for x in rates if x != r)))
        elif rates:
            words.append("--rate-gbps-lower is given as %s, which the gate refuses: it takes one of %s, and the gate's own line "
                        "judges the stage at %s Gb/s." % (given[:40], ", ".join("%g" % x for x in rates if x != max(rates)),
                                                          " and ".join("%g" % x for x in rates)))
        else:
            words.append("--rate-gbps-lower is given as %s: the stage would be judged at that rate only, not at every rate of "
                        "the gate's own line." % given[:40])
    given = args["--uncorrelated-ui-lower"]
    if given is not None:
        x = jitter_lower(given, allot) if allot is not None else None
        if x is not None:
            words.append("the uncorrelated jitter is loosened: it is held to %g UI (--uncorrelated-ui-lower %s), where the gate's "
                        "own line is the allotment, %g UI (pass_lines.F3 tx_stage_uncorrelated_ui_pp_allotted)."
                        % (x, given[:40], allot))
        elif allot is not None:
            words.append("--uncorrelated-ui-lower is given as %s, which the gate refuses: it takes a number of UI above the "
                        "allotment, %g UI, and below 1, and the gate's own line is that allotment." % (given[:40], allot))
        else:
            words.append("--uncorrelated-ui-lower is given as %s: the uncorrelated jitter would be held to that, not to the "
                        "gate's own line." % given[:40])
    words.append("a pass here is no pass of gate F3: its own lines are judged only in a run given neither --rate-gbps-lower "
                "nor --uncorrelated-ui-lower.")
    return [EDGE] + ["%s %s" % (LOOSER, x) for x in words] + [EDGE]


def last_line(text):
    """The run's last line, with the block of a run given either lower option directly above it."""
    for line in BLOCK:
        block_line(line)
    say(text)


def told(who, text):
    """Text of another process's, shown line by line with a mark in front, at most TOLD_LINES lines of TOLD_CHARS."""
    lines = text.split("\n")
    if len(lines) > TOLD_LINES:
        say("    %s%s said (its last %d lines of %d):" % (MARK[0], who, TOLD_LINES, len(lines)))
        lines = lines[-TOLD_LINES:]
    for line in lines:
        say("    %s%s said | %s" % (MARK[0], who, line[:TOLD_CHARS]))


def close_self():
    """Close this process to other processes of the same user (prctl PR_SET_DUMPABLE 0), so the parcel's generator
    cannot open /proc/<this>/fd/1 and write into the gate's output; and make it its descendants' subreaper, so a process
    the generator leaves behind stays the gate's to find and stop. Linux only: the gate runs in the image."""
    if not sys.platform.startswith("linux"):
        say("not on Linux: nothing is closed (prctl is Linux's; the gate's runs are made in the image)")
        return True
    import ctypes                         # imported at the start (EARLY_IMPORTS); this finds it in sys.modules
    libc = ctypes.CDLL(None, use_errno=True)
    # PR_SET_DUMPABLE 0, then PR_GET_DUMPABLE is 0; PR_SET_CHILD_SUBREAPER 1
    return libc.prctl(4, 0, 0, 0, 0) == 0 and libc.prctl(3, 0, 0, 0, 0) == 0 and libc.prctl(36, 1, 0, 0, 0) == 0


class Out(object):
    def __init__(self, lower=False):
        self.passed = self.failed = self.reported = 0
        self.lower = lower

    def line(self, kind, text):
        if kind == "PASS":
            self.passed += 1
        elif kind == "FAIL":
            self.failed += 1
        else:
            self.reported += 1
        say("%-6s %s%s" % (kind, "LOWER: " if self.lower else "", text))

    def check(self, ok, text):
        self.line("PASS" if ok else "FAIL", text)

    def finite(self, name, *values):
        """Every judged figure passes here first: one that is not finite FAILs by its name, and the caller skips it."""
        if all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in values):
            return True
        self.line("FAIL", "%s is not a finite number (%s): the check cannot be made" % (name, ", ".join(repr(v) for v in values)))
        return False

    def note(self, text):
        say("%s%s" % ("LOWER: " if self.lower else "", text))


# ------------------------------------------------------------------ the gate

def parse(argv):
    args = {"--generator": "cells/txstage/generate.py", "--profile": None, "--seed": None, "--rate-gbps-lower": None,
            "--uncorrelated-ui-lower": None, "--jobs": None, "--only": None, "--control-bench": None}
    args["--full"] = False
    i = 1
    seen = set()
    while i < len(argv):
        if argv[i] == "--full" and "--full" not in seen:
            seen.add("--full")
            args["--full"] = True
            i += 1
            continue
        if argv[i] not in args or argv[i] == "--full" or i + 1 >= len(argv):
            return None, "unknown option or no value: %s" % argv[i]
        if argv[i] in seen:
            return None, "the option %s is given twice" % argv[i]
        seen.add(argv[i])
        args[argv[i]] = argv[i + 1]
        i += 2
    if args["--only"] is not None and args["--only"] not in ONLY:
        return None, "--only takes one of %s" % ", ".join(ONLY)
    if args["--control-bench"] is not None and args["--control-bench"] not in BENCHES:
        return None, "--control-bench takes %s" % ", ".join(BENCHES)
    for k in ("--seed", "--jobs"):
        if args[k] is not None and not re.match(r"^[0-9]{1,9}$", args[k]):
            return None, "%s takes a whole number" % k
    if args["--jobs"] is not None and int(args["--jobs"]) < 1:
        return None, "--jobs takes a whole number from 1"
    return args, None


def main(argv):
    args, err = parse(argv)
    if args is None:
        say(err)
        for doc_line in __doc__.splitlines():
            say(doc_line)
        return 2
    lower = lower_args(argv)
    MARK[0] = "LOWER: " if lower else ""
    BENCH[0] = args["--control-bench"]
    if not close_self():
        say("FAIL   %sthe gate could not close its own process to others, or be its descendants' reaper (prctl)" % MARK[0])
        last_line("GATE F3: NOT PASSED")
        return 1
    t_begin = time.time()
    targets = read_json(os.path.join(ROOT, "spec", "targets.json"))
    auth = read_json(os.path.join(HERE, "authority.json"))
    lines = targets.get("pass_lines", {}).get(GATE) if isinstance(targets.get("pass_lines"), dict) else None
    # authority.json first: line_faults reads its lines_read
    faults = authority_faults(auth)
    if not faults:
        faults = line_faults(lines, targets, auth)
    out = Out(lower)
    if faults:
        for f in faults:
            out.line("FAIL", "spec/targets.json pass_lines.F3 or authority.json: %s" % f)
        return verdict(out, t_begin, args, 0)
    padm = targets["pad_model"]

    prof_path = args["--profile"] or PROFILE
    prof = profile_mod.load(os.path.join(ROOT, prof_path))
    corner = prof.corner("slow")
    out.note("profile %s; slow corner: section %s, %.3g V, %.4g C" % (prof_path, corner["process_section"], corner["supply_v"],
                                                                      corner["temperature_c"]))
    rates = sorted(lines["rates_gbps"])
    low_rate = None
    if args["--rate-gbps-lower"] is not None:
        low_rate = rate_lower(args["--rate-gbps-lower"], rates)
        if low_rate is None:
            last_line("%s--rate-gbps-lower must be one of the targets file's rates other than the highest: %s"
                      % (MARK[0], ", ".join("%g" % r for r in rates if r != max(rates))))
            return 2
        out.note("LOWER LINE: only %g Gb/s is run, not %s Gb/s; the controls and the reports are at %g Gb/s; a pass here is a "
                 "pass against the lower line only" % (low_rate, " and ".join("%g" % r for r in rates), low_rate))
        rates = [low_rate]
    allot = lines["tx_stage_uncorrelated_ui_pp_allotted"]
    unc_line = allot
    if args["--uncorrelated-ui-lower"] is not None:
        unc_line = jitter_lower(args["--uncorrelated-ui-lower"], allot)
        if unc_line is None:
            last_line("%s--uncorrelated-ui-lower must be a number of UI above the allotment, %g UI, and below 1" % (MARK[0], allot))
            return 2
        out.note("LOWER LINE: the uncorrelated jitter is held to %.4f UI, not the allotment of %.4f UI (pass_lines.F3 "
                 "tx_stage_uncorrelated_ui_pp_allotted); a pass here is a pass against the lower line only" % (unc_line, allot))
    if BENCH[0] == "untripled":
        out.note("CONTROL BENCH NOT TRIPLED, ON PURPOSE (--control-bench untripled): the pad-capacitance control's run at three "
                 "times the pad's capacitance is made at the top capacitance, a bench that does not triple the pad; the control "
                 "must FAIL. This run is the gate's own failing control (README, \"The pad-capacitance control\")")
    seed = int(args["--seed"]) if args["--seed"] is not None else int.from_bytes(os.urandom(3), "big")
    rng = np.random.RandomState(seed)
    tone_offset = float(rng.uniform(0.0, 1.0))
    out.note("seed %d: the tones' phases are offset by %.4f of one step of 1/%d cycle (give --seed %d to repeat)"
             % (seed, tone_offset, auth["uncorrelated"]["tone_phases"], seed))
    jobs_n = int(args["--jobs"]) if args["--jobs"] is not None else int(auth["runs"]["jobs_default"])

    GUARD.clear()
    GUARD.update(hashes(rested_on(prof_path)))
    GUARD_PROFILE[:] = [prof_path]

    # ---- interface
    os.makedirs(WORK, exist_ok=True)
    gen = args["--generator"]
    gto = auth["interface"]["generator_timeout_s"]
    LOOK_S[0] = float(auth["interface"]["leftover_s"])
    LEFT.clear()
    if not os.path.isfile(os.path.join(ROOT, gen)):
        out.line("FAIL", "interface: no generator at %s" % gen[:PARCEL_CHARS])
        return verdict(out, t_begin, args, 0)
    # A: directly before the first generator starts
    EARLY.clear()
    EARLY.update(sys.modules)
    PROGRAMS.clear()
    PROGRAMS.update(programs_now())
    faults = import_faults("before the first generator")
    if faults:
        for f in faults:
            out.line("FAIL", f)
        return verdict(out, t_begin, args, 0)
    netlist, err = run_generator(gen, os.path.join(ROOT, prof_path), os.path.join(WORK, "netlist.spice"), gto)
    if netlist is None:
        first, _, rest = err.partition("\n")
        out.line("FAIL", "interface: %s" % first)
        if rest:
            told("generator", rest)
        return verdict(out, t_begin, args, 0)
    subs, refused = screen(netlist, auth)
    if refused:
        refused = [r[:PARCEL_CHARS] for r in refused]
        for r in refused[:12]:
            out.line("FAIL", "netlist: %s" % r)
        if len(refused) > 12:
            out.line("FAIL", "netlist: and %d more refusals" % (len(refused) - 12))
        return verdict(out, t_begin, args, 0)
    nfet = len(widths(netlist))
    out.check(nfet > 0, "interface: the generator wrote .subckt txstage with the interface's 14 pins; %d subcircuits, %d kit "
              "transistors, and nothing the allow-list refuses (line: at least one kit transistor)" % (len(subs), nfet))
    tr, other, ideal = stage_totals(netlist, auth["interface"]["subcircuit"])

    def spread(xs, unit):
        return ("%d, %g to %g %s, %g %s in all" % (len(xs), min(xs), max(xs), unit, sum(xs), unit)) if xs else "none"
    out.line("report", "interface: what the netlist holds (no line; a stage out of proportion is seen here): drawn gate width, w "
             "times m, %s; other kit devices %s; ideal resistors %s; ideal capacitors %s"
             % ("; ".join("%s %d, %.2f um%s" % (k, n, w * 1e6, (" (%d with no w given, not in the width)" % nw) if nw else "")
                          for k, (n, w, nw) in sorted(tr.items())) or "none",
                ", ".join("%s %d" % kv for kv in sorted(other.items())) or "none", spread(ideal["r"], "ohm"), spread(ideal["c"], "F")))
    factor = auth["interface"]["second_profile_factor"]
    slower = dict(prof.data)
    for key in ("gate_delay_ps", "chain_delay_ps"):
        if key in prof.data:
            slower[key] = {k: dict(v, **({"value": v["value"] * factor} if "value" in v else {"range": [x * factor for x in v["range"]]}))
                           for k, v in prof.data[key].items()}
    slower["written_by"] = "the F3 gate: a copy of %s with every gate and chain delay times %g" % (prof_path, factor)
    sp = os.path.join(WORK, "profile_slower.json")
    with io.open(sp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(slower, f, indent=1)
    profile_mod.load(sp)
    net2, err = run_generator(gen, sp, os.path.join(WORK, "netlist_slower.spice"), gto)
    if net2 is None:
        first, _, rest = err.partition("\n")
        out.line("FAIL", "generator on a profile with every gate and chain delay times %g: %s" % (factor, first))
        if rest:
            told("generator", rest)
    else:
        w1, w2 = widths(netlist), widths(net2)
        changed = sum(1 for a, b in zip(w1, w2) if a != b) + abs(len(w1) - len(w2))
        out.check(changed > 0, "generator on a profile with every gate and chain delay times %g: %d of %d transistor widths "
                  "change (line: at least one)" % (factor, changed, len(w1)))
    if LEFT:
        out.line("report", "interface: the generator left %d process(es) running when it ended; each was stopped before the gate "
                 "read its netlist (no line)" % len(LEFT))
    if args["--only"] == "interface":
        return verdict(out, t_begin, args, 0)

    CTX[:] = [Ctx(netlist, targets, auth, corner)]
    try:
        sims = run_and_judge(out, CTX[0], rates, low_rate, unc_line, tone_offset, jobs_n, args["--only"], args["--full"])
    except GateError as exc:
        first, _, rest = str(exc).partition("\n")
        out.line("FAIL", "the gate could not judge: %s" % first[:TOLD_CHARS])
        if rest:
            told("simulator", rest)
        return verdict(out, t_begin, args, 0)
    return verdict(out, t_begin, args, sims)


def pool_job(job):
    """One run in a worker of --jobs above 1 (a fork of the gate's process): the run, then the worker's own import
    check, which turns into the run's error."""
    key, val, err = simulate(job)
    faults = import_faults("in a worker of --jobs")
    if faults and not err:
        return key, None, "; ".join(faults)[:2000]
    return key, val, err


JOB_LOOK_S = [5.0]       # how often a pool that has nothing ready is looked at for a worker that ended


def pool_results(pool, jobs, jobs_n):
    """The pool's results as they come. A worker that ends before its run is done (killed, out of memory) is replaced by
    the pool, but its run is lost and the pool would be waited for without end: a GateError by name instead."""
    born = set(p.pid for p in multiprocessing.active_children())
    it = pool.imap_unordered(pool_job, jobs)
    while True:
        try:
            got = it.next(timeout=JOB_LOOK_S[0])
        except StopIteration:
            return
        except multiprocessing.TimeoutError:
            if set(p.pid for p in multiprocessing.active_children()) != born:
                raise GateError("a worker process of --jobs %d ended before its run was done (killed from outside, or out of "
                                "memory): the run is lost" % jobs_n)
            continue
        yield got


def run_jobs(jobs, jobs_n):
    res = {}
    if jobs_n <= 1:
        it = map(simulate, jobs)
    else:
        # forked, so each worker holds the modules the gate imported at its start and the same sys.path; nothing is
        # imported by name in a worker that the gate's process had not imported before the generator ran
        pool = multiprocessing.get_context("fork").Pool(jobs_n)
        it = pool_results(pool, jobs, jobs_n)
    try:
        for key, val, err in it:
            if err:
                raise GateError("run %s: %s" % (key, err))
            res[key] = val
    finally:
        if jobs_n > 1:
            pool.terminate()
    return res


def case_name(r, d, cname):
    return "%g Gb/s, %.1f dB, %s capacitance" % (r, d, cname)


def run_and_judge(out, ctx, rates, low_rate, unc_line, tone_offset, jobs_n, only, full=False):
    lines, auth = ctx.lines, ctx.auth
    caps = {"bottom": min(lines["capacitance_pf"]), "top": max(lines["capacitance_pf"])}
    levels = sorted(lines["deemphasis_db"])
    ce, unc, hm = auth["clock_errors"], auth["uncorrelated"], auth["control_model"]
    srate = max(rates)
    slevel, scap = ce["search_level_db"], ce["search_capacitance"]
    du = lines["applied_duty_cycle_ui_pp"]
    design = design_runs(ce["design"])
    combos = all_combos()

    def sp(r):
        return lines["applied_phase_spacing_ui_pp"][rate_key(r)]

    def tjob(key, r, d, cname, signs=None, tone=None):
        j = {"kind": "tran", "key": key, "rate": r, "level": d, "cap": caps[cname] if cname in caps else cname}
        if signs is not None:
            j["clk"] = clk_of(signs, sp(r), du)
        if tone is not None:
            j["tone"] = tone
        return j

    def ckey(r, d, cname, what):
        return "%g %.1f %s %s" % (r, d, cname, what)
    sims = 0
    want_eye = only in (None, "eye")
    want_jit = only in (None, "jitter")
    want_ideal = only in (None, "ideal")
    # wave 1: the ideal control and the run with no clock error at the search case
    first = []
    if want_ideal:
        for r in sorted(lines["rates_gbps"]):
            for d in levels:
                for cname in ("bottom", "top"):
                    for kind in ("pad", "cp"):
                        first.append({"kind": "ideal", "key": "ideal %s %g %.1f %s" % (kind, r, d, cname), "rate": r, "level": d,
                                      "cap": caps[cname], "pattern": kind})
    first_key = ckey(srate, slevel, scap, "nominal")
    if want_eye:
        first.append(tjob(first_key, srate, slevel, scap))
    # the uncorrelated jitter at the highest rate run; at every rate with --full (no verdict) or at the lower rate alone
    jit_rates = rates if (full or low_rate is not None) else [srate]
    res = dict(run_jobs(first, jobs_n))
    sims += len(first)

    def eye_of(key, r, s0=None, pat=None):
        data, t_start, _ = res[key]
        return eye(data, t_start, 1000.0 / r, pat or ctx.pat, s0, auth["eye"]["common_mode_band_mhz"], auth["eye"]["common_mode_points_per_ui"])

    # ---- the ideal control
    if want_ideal:
        for r in sorted(lines["rates_gbps"]):
            for d in levels:
                for cname in ("bottom", "top"):
                    e = eye_of("ideal pad %g %.1f %s" % (r, d, cname), r, pat=ideal_pattern(ctx, "pad"))
                    ec = eye_of("ideal cp %g %.1f %s" % (r, d, cname), r, pat=ideal_pattern(ctx, "cp"))
                    judge_ideal(out, ctx, e, ec, r, d, cname, caps[cname])
        if only == "ideal":
            return sims
    eyes = {}
    search = {"case": (srate, slevel, scap), "pred": {}, "charge": None, "worst": [], "n_design": len(design)}
    others = []
    if want_eye:
        nominal = eyes[first_key] = eye_of(first_key, srate)
        faults = early_faults(ctx, nominal, srate, slevel, caps[scap])
        for f in faults:
            out.line("FAIL", "%s, no clock error: %s" % (case_name(srate, slevel, scap), f))
        if faults:
            out.line("report", "stopped early: the run with no clock error at the search case already fails, and every later run "
                     "could only confirm it (the width and height held are the least over runs that include it, a window is judged "
                     "on every run, the common mode held is the most); the clock-error fraction and every later run were not made")
            return sims
        # wave 2: the fraction of the 256 at the search case, then the fit's narrowest outside it
        dkeys = [ckey(srate, slevel, scap, "design %s" % combo_name(c)) for c in design]
        res.update(run_jobs([tjob(k, srate, slevel, scap, c) for k, c in zip(dkeys, design)], jobs_n))
        sims += len(design)
        others = clock_search(out, ctx, eyes, res, eye_of, search, design, dkeys, combos, jobs_n, tjob, ckey)
        sims += len(search["worst"])
        held, _ = held_at_search([eyes[k] for k in eyes if k.startswith(ckey(srate, slevel, scap, ""))], search)
        wline = lines["eye_width_min_ui_simulated"][rate_key(srate)][level_key(slevel)][cap_key(caps[scap])]
        if not (math.isfinite(held) and held >= wline):
            judge_eyes(out, ctx, eyes, [(srate, slevel, scap)], caps, search)
            out.line("report", "stopped early: with the clock errors applied, the search case's width already fails, and no later "
                     "run can mend it (the width held is the least over runs that include these); the other cases, the pad control, "
                     "the return loss and the uncorrelated jitter were not run")
            return sims
    # wave 3: everything else
    later = []
    need_nominal = set()
    if want_eye:
        need_nominal.add((srate, hm["level_db"], hm["capacitance"]))
    if want_jit:
        need_nominal.update((r, unc["tone_level_db"], unc["tone_capacitance"]) for r in jit_rates)
    for (r, d, cname) in sorted(need_nominal):
        if ckey(r, d, cname, "nominal") != first_key or not want_eye:
            later.append(tjob(ckey(r, d, cname, "nominal"), r, d, cname))
    if want_eye:
        for r in rates:
            for d in levels:
                for cname in ("bottom", "top"):
                    if (r, d, cname) != (srate, slevel, scap):
                        for c in others:
                            later.append(tjob(ckey(r, d, cname, "combo %s" % combo_name(c)), r, d, cname, c))
        # GF3R6: --control-bench untripled (the gate's own failing control) makes this run at the top capacitance
        later.append(tjob("%g %.1f triple nominal" % (srate, hm["level_db"]), srate, hm["level_db"],
                          caps["top"] if BENCH[0] == "untripled" else triple_pf(ctx)))
        later.append({"kind": "ac", "key": "return loss", "cap": caps["top"]})
    if want_jit:
        later.append({"kind": "noise", "key": "noise", "cap": caps[unc["tone_capacitance"]]})
        tone = ctx.targets["assumed"]["tx_stage_supply_tone"]["value"]
        n_ph = unc["tone_phases"]
        st = auth["stimulus"]
        for r in jit_rates:
            ui = 1000.0 / r
            t_start = phases.crossing_ps(ctx.targets, r / 4.0, 0, cycle=0, start_periods=START) + st["lead_in_bits"] * ui
            freqs = [m * 1e6 for m in tone["mhz"]] + ([r * 1e9 / 2.0] if tone["and_half_the_bit_rate"] else [])
            for f_hz in freqs:
                for j in range(n_ph):
                    frac = (j + tone_offset) / n_ph
                    later.append(tjob("%g tone %.6g %d" % (r, f_hz, j), r, unc["tone_level_db"], unc["tone_capacitance"],
                                      tone=(f_hz, tone_phase_deg(f_hz, t_start, frac))))
    res.update(run_jobs(later, jobs_n))
    sims += len(later)
    for key in sorted(res):
        if key.startswith(("ideal", "return", "noise")) or " tone " in key or key in eyes:
            continue
        eyes[key] = eye_of(key, float(key.split()[0]))

    # ---- the eyes
    if want_eye:
        judge_eyes(out, ctx, eyes, [(r, d, cname) for r in rates for d in levels for cname in ("bottom", "top")], caps, search)
        judge_control(out, ctx, eyes, res, srate, low_rate)
        rl = return_loss(res["return loss"][0])
        out.line("report", "return loss, differential, at the far side of the bond wires, held still in bit 0's window: %s; least %.1f dB "
                 "(no line)" % (", ".join("%.1f dB at %.1f GHz" % (v, f) for f, v in rl), min(v for f, v in rl)))
        for r in rates:
            e = eyes.get(ckey(r, unc["tone_level_db"], unc["tone_capacitance"], "nominal"))
            if e is None:
                continue
            out.line("report", "%g Gb/s, %.1f dB: common mode while sending %.1f mV (the interface has no idle state: no idle common mode "
                     "to report); supply current %.2f mA from %.3g V" % (r, unc["tone_level_db"], e.get("cm_mean_mv", float("nan")),
                                                                      e.get("idd_ma", float("nan")), ctx.corner["supply_v"]))

    # ---- the jitter that is not data-dependent
    if want_jit:
        if not full and low_rate is None and len(rates) > 1:
            out.line("report", "uncorrelated jitter: run at %g Gb/s only, to keep the gate's run short (README, 'Time'); --full runs it "
                     "at %s Gb/s too and gives no verdict" % (srate, ", ".join("%g" % r for r in rates if r != srate)))
        judge_jitter(out, ctx, res, eyes, jit_rates, unc_line, tone_offset, eye_of)
    return sims


def clock_search(out, ctx, eyes, res, eye_of, search, design, dkeys, combos, jobs_n, tjob, ckey):
    """The fit of the fraction at the search case, its showing, its residual's line, its prediction of the 256, and the
    run of its narrowest outside the fraction with the line on its optimism. Fills search (pred, charge, worst); returns
    the combinations to run at the other cases."""
    ce = ctx.auth["clock_errors"]
    srate, slevel, scap = search["case"]
    ui_s = 1000.0 / srate
    sname = case_name(srate, slevel, scap)
    nominal = eyes[ckey(srate, slevel, scap, "nominal")]
    merr = None
    if not nominal.get("open"):
        merr = "the run with no clock error has no open eye"
    else:
        for k in dkeys:
            eyes[k] = eye_of(k, srate, s0=nominal["s0"])
        moves, merr = run_moves(nominal, [eyes[k] for k in dkeys], design)
    if merr is not None:
        out.line("FAIL", "clock-error fit, %s: %s; the 256 combinations cannot be predicted and the width cannot pass" % (sname, merr))
        return []
    coef, resid = fit_moves(moves, design)
    n_lead = ctx.auth["stimulus"]["lead_in_bits"]
    for slot_k, movers, pairs in showing(nominal, coef, len(ctx.pat), n_lead, ce["showing_print_ps"]):
        out.line("report", "clock-error showing, %s: the boundary into a bit on d%d is moved, end to end, by %s; pairs of edges that "
                 "change it: %s" % (sname, slot_k, ", ".join("%s %.2f ps" % m for m in movers) if movers
                                    else "no edge by more than %.2f ps" % ce["showing_print_ps"],
                                    ", ".join("%s %.2f ps" % m for m in pairs[:6]) + (" and %d more" % (len(pairs) - 6) if len(pairs) > 6 else "")
                                    if pairs else "none by more than %.2f ps" % ce["showing_print_ps"]))
    rmax = float(np.max(np.abs(resid))) / ui_s
    rtol = ce["fit_residual_tolerance_ui"]
    if out.finite("clock-error fit: its largest residual", rmax):
        out.check(rmax <= rtol, "clock-error fit, %s: a constant, the 8 edges and the 28 pairs fitted to each crossing over the %d runs of "
                  "the fraction leave at most %.4f UI (%.3f ps) unexplained (line: at most %.4f UI, authority.json clock_errors."
                  "fit_residual_tolerance_ui; beyond it something beyond pairs of edges is at work and the fit's ranking of the 256 is "
                  "not trusted)" % (sname, len(design), rmax, rmax * ui_s, rtol))
    pw = predicted_widths(nominal, coef, ui_s, combos)
    search["pred"] = dict(zip(combos, pw))
    charge = 2.0 * rmax if (math.isfinite(rmax) and rmax <= rtol) else None
    ranked = [combos[i] for i in sorted(range(len(combos)), key=lambda i: (pw[i], i))]
    inset = set(design)
    worst = [c for c in ranked if c not in inset][:ce["worst_simulated"]]
    others = ranked[:ce["other_cases_simulated"]]
    out.line("report", "clock-error fit, %s: the 256 combinations' predicted widths are %.4f to %.4f UI; charged against the least, twice "
             "the largest residual: %.4f UI; simulated besides, the fit's narrowest outside the fraction: %s; at each other case: %s"
             % (sname, min(pw), max(pw), charge if charge is not None else float("nan"), "; ".join(combo_name(c) for c in worst),
                "; ".join(combo_name(c) for c in others)))
    raw = run_jobs([tjob(ckey(srate, slevel, scap, "combo %s" % combo_name(c)), srate, slevel, scap, c) for c in worst], jobs_n)
    res.update(raw)
    search["worst"] = worst
    opt = []
    for c in worst:
        k = ckey(srate, slevel, scap, "combo %s" % combo_name(c))
        e = eyes[k] = eye_of(k, srate)
        opt.append(search["pred"][c] - e["width_ui"] if e["open"] else float("inf"))
        out.line("report", "clock-error fit, %s, %s: predicted %.4f UI, simulated %.4f UI" % (sname, combo_name(c), search["pred"][c], e["width_ui"]))
    optimism = max([0.0] + opt)
    tol = ce["model_optimism_tolerance_ui"]
    if out.finite("clock-error fit: its optimism", optimism):
        out.check(optimism <= tol, "clock-error fit, %s: on the %d combinations simulated outside the fraction it predicted at most %.4f UI "
                  "wider than the simulator (line: at most %.4f UI, authority.json clock_errors.model_optimism_tolerance_ui; beyond it "
                  "the fit's ranking of the 256 is not trusted)" % (sname, len(worst), optimism, tol))
    search["charge"] = charge if (math.isfinite(optimism) and optimism <= tol) else None
    return others


def held_at_search(runs, search):
    """The width held at the search case: the least of every simulated width there and the fit's least over all 256 less
    its charge; not a number if the fit could not be made or checked."""
    wsim = min(e["width_ui"] for e in runs)
    pred, charge = search["pred"], search["charge"]
    if not (pred and charge is not None and math.isfinite(charge)):
        return float("nan"), "the clock-error fit could not be made or checked"
    wmod = min(pred.values()) - charge
    return min(wsim, wmod), ("least of %d simulated runs (no error, the %d of the fraction, the fit's %d narrowest outside it) %.4f UI and "
                             "the fit's least over all 256, %.4f UI, less the charge, %.4f UI: %.4f UI"
                             % (len(runs), search["n_design"], len(search["worst"]), wsim, min(pred.values()), charge, wmod))


def judge_eyes(out, ctx, eyes, cases, caps, search):
    lines = ctx.lines
    for (r, d, cname) in cases:
        c = caps[cname]
        name = case_name(r, d, cname)
        keys = sorted(k for k in eyes if k.startswith("%g %.1f %s " % (r, d, cname)))
        runs = [eyes[k] for k in keys]
        if not runs:
            out.line("FAIL", "%s: no run was made (the clock-error fit gave no combination to apply)" % name)
            continue
        closed = [k for k in keys if not eyes[k]["open"]]
        for k in closed[:8]:
            out.line("FAIL", "%s, %s: %s" % (name, k.split(" ", 3)[3], eyes[k]["why"]))
        if len(closed) > 8:
            out.line("FAIL", "%s: and %d more runs with the eye closed" % (name, len(closed) - 8))
        wline = lines["eye_width_min_ui_simulated"][rate_key(r)][level_key(d)][cap_key(c)]
        if (r, d, cname) == search["case"]:
            held, how = held_at_search(runs, search)
        else:
            held = min(e["width_ui"] for e in runs)
            how = "least of %d run%s (%s)" % (len(runs), "" if len(runs) == 1 else "s", "; ".join(k.split(" ", 3)[3] for k in keys))
        if out.finite("%s: the eye width" % name, held):
            out.check(held >= wline, "%s: eye width %.4f UI at 0 V, %s (line: at least %.4f UI, pass_lines.F3 "
                      "eye_width_min_ui_simulated[%s][%s][%s])" % (name, held, how, wline, rate_key(r), level_key(d), cap_key(c)))
        hline = lines["eye_height_min_mv"][level_key(d)]
        hmin = min(e["height_mv"] for e in runs)
        if out.finite("%s: the eye height" % name, hmin):
            out.check(hmin >= hline, "%s: eye height %.1f mV at the eye's centre, least over %d runs with clock errors applied "
                      "(line: at least %.1f mV, pass_lines.F3 eye_height_min_mv[%s])" % (name, hmin, len(runs), hline, level_key(d)))
        # swing, de-emphasis and common mode: every run of the case must meet them; the extremes are printed
        opened = all(e["open"] for e in runs)
        sw = [e.get("swing_mv", float("nan")) for e in runs]
        lo, hi = lines["swing_full_mv_pp"]
        if out.finite("%s: the swing" % name, *sw):
            out.check(opened and lo <= min(sw) and max(sw) <= hi, "%s: swing %.1f to %.1f mV differential peak to peak over %d runs, "
                      "the mean of the transition bits at mid-bit (line: %.0f to %.0f mV, pass_lines.F3 swing_full_mv_pp; reported "
                      "against %.0f mV)" % (name, min(sw), max(sw), len(runs), lo, hi, 1e3 * lines["swing_min_v_reported_against"]))
        de = [e.get("deemph_db", float("nan")) for e in runs]
        if out.finite("%s: the de-emphasis" % name, *de):
            win = window_of(ctx, r, d)
            if win is not None:
                a, b = win
                out.check(opened and a <= min(de) and max(de) <= b, "%s: de-emphasis %.2f to %.2f dB measured over %d runs (line: "
                          "%.1f to %.1f dB, pass_lines.F3 deemphasis_window_db[%s][%g])" % (name, min(de), max(de), len(runs), a, b,
                                                                                           rate_key(r), d))
            else:
                out.line("report", "%s: de-emphasis %.2f to %.2f dB measured; no window: authority.json "
                         "lines_read.deemphasis_without_window names this case (deemphasis_note: not a PCI Express case)"
                         % (name, min(de), max(de)))
        cline = lines["ac_common_mode_max_mv_pp"][rate_key(r)]
        cm = [e.get("cm_ac_mv_pp", float("nan")) for e in runs]
        if out.finite("%s: the AC common mode" % name, *cm):
            out.check(max(cm) <= cline, "%s: AC common mode up to %.1f mV peak to peak over %g to %g MHz, the most over %d runs "
                      "(line: at most %.0f mV, pass_lines.F3 ac_common_mode_max_mv_pp[%s])"
                      % (name, max(cm), ctx.auth["eye"]["common_mode_band_mhz"][0], ctx.auth["eye"]["common_mode_band_mhz"][1],
                         len(runs), cline, rate_key(r)))
        if r == max(lines["rates_gbps"]):
            lp = min([e.get("lone_ui", float("nan")) for e in runs if math.isfinite(e.get("lone_ui", float("nan")))] or [float("nan")])
            lpp = min([e.get("lone_pad_ui", float("nan")) for e in runs if math.isfinite(e.get("lone_pad_ui", float("nan")))] or [float("nan")])
            out.line("report", "%s: the smallest lone pulse, crossing to crossing, %.4f UI at the far side and %.4f UI at the die pad, "
                     "least over %d runs (no line)" % (name, lp, lpp, len(runs)))


def window_of(ctx, r, d):
    """The de-emphasis window of a case, or None for a case authority.json names as having none. line_faults has made sure
    that every other case has one, so a window missing here is a fault already refused before anything ran."""
    if [rate_key(r), "%g" % d] in ctx.auth["lines_read"]["deemphasis_without_window"]:
        return None
    win = ctx.lines["deemphasis_window_db"][rate_key(r)]
    return win[next(k for k in win if abs(float(k) - d) < 1e-9)]


def early_faults(ctx, e, r, d, c):
    """What the run with no clock error at the search case already fails, in a way no later run can mend: the width and
    height held are the least over runs that include it, a window is judged on every run, and the common mode held is the
    most over them. Returns [text, ...]; empty if nothing fails yet. A figure that is not finite is a fault."""
    lines = ctx.lines
    f = []
    if not e.get("open"):
        return ["the eye is closed: %s" % e.get("why", "no reason given")]
    wline = lines["eye_width_min_ui_simulated"][rate_key(r)][level_key(d)][cap_key(c)]
    hline = lines["eye_height_min_mv"][level_key(d)]
    lo, hi = lines["swing_full_mv_pp"]
    win = window_of(ctx, r, d)
    cline = lines["ac_common_mode_max_mv_pp"][rate_key(r)]
    tests = [("eye width", e.get("width_ui"), lambda v: v >= wline, "%.4f UI (line: at least %.4f UI)", wline),
             ("eye height", e.get("height_mv"), lambda v: v >= hline, "%.1f mV (line: at least %.1f mV)", hline),
             ("swing", e.get("swing_mv"), lambda v: lo <= v <= hi, "%.1f mV (line: %.0f to %.0f mV)", (lo, hi)),
             ("AC common mode", e.get("cm_ac_mv_pp"), lambda v: v <= cline, "%.1f mV (line: at most %.0f mV)", cline)]
    if win is not None:
        tests.append(("de-emphasis", e.get("deemph_db"), lambda v: win[0] <= v <= win[1], "%.2f dB (line: %.1f to %.1f dB)", tuple(win)))
    for what, v, ok, fmt, line in tests:
        if not (is_num(v) and math.isfinite(v)):
            f.append("the %s is not a finite number (%r)" % (what, v))
        elif not ok(v):
            f.append(("%s " + fmt) % ((what, v) + (line if isinstance(line, tuple) else (line,))))
    return f


def judge_ideal(out, ctx, e, ec, r, d, cname, cap):
    """The ideal control of one case: e on pad.py's pattern (judged), ec on the compliance pattern (reported)."""
    want = 1.0 - ctx.lines["pad_loss_and_band_by_case"][rate_key(r)][level_key(d)][cap_key(cap)]["pad_loss_ui"]
    tol = ctx.auth["ideal_control"]["tolerance_ui"]
    name = "ideal control, %s" % case_name(r, d, cname)
    if out.finite(name + ": the measured width", e["width_ui"]):
        out.check(e["open"] and abs(e["width_ui"] - want) <= tol,
                  "%s: an ideal source on pad.py's pattern, no clock error, measures %.4f UI; 1 less pad_loss_ui is %.4f UI (line: "
                  "within %.4f UI, authority.json ideal_control)" % (name, e["width_ui"], want, tol))
    if out.finite(name + ": the width on the compliance pattern", ec["width_ui"]):
        out.line("report", "%s: the same ideal source on the compliance pattern measures %.4f UI (%+.4f UI against pad.py's "
                 "pattern, on which the width line was computed)" % (name, ec["width_ui"], ec["width_ui"] - e["width_ui"]))


def triple_pf(ctx):
    """The pad-capacitance control's second capacitance a side, pF: pad_multiple times the pad's top plus the protection."""
    padm = ctx.padm
    return ctx.auth["control_model"]["pad_multiple"] * padm["pad_capacitance_pf"]["range"][1] + padm["protection_capacitance_pf"]["value"]


def admittance_read(ac, c_top_f, l_h, rt):
    """GF3R6, control_model.prediction_rule 2: the stage's output admittance per side, Ys = G + jw Cs, read from the
    return-loss run's columns (f, vr(fp), vi(fp), vr(fn), vi(fn)). The port's differential voltage vd gives the
    impedance into one bond wire, Zf = rt vd / (1 - vd); the bond wire and the top capacitance are taken out. G is the
    mean real part over the frequencies, Cs the least-squares fit of the imaginary part to w Cs. Returns (G in S, Cs in
    F, the spread of the real part over the frequencies as a share of G)."""
    f = ac[:, 0]
    w = 2.0 * math.pi * f
    vd = (ac[:, 1] + 1j * ac[:, 2]) - (ac[:, 3] + 1j * ac[:, 4])
    with np.errstate(all="ignore"):
        zf = rt * vd / (1.0 - vd)
        ys = 1.0 / (zf - 1j * w * l_h) - 1j * w * c_top_f
        g = float(np.mean(ys.real))
        cs = float(np.sum(w * ys.imag) / np.sum(w * w))
        spread = float((ys.real.max() - ys.real.min()) / g) if g else float("nan")
    return g, cs, spread


def predicted_pair(data, t_start, ui, n, g, cs, c_from_f, c_to_f, l_h, rt, per_ui):
    """GF3R6, control_model.prediction_rule 1, 4 and 5: the run's far-side v(fp) - v(fn) over one repetition from
    t_start, resampled at per_ui points a UI, and the same carried from c_from_f to c_to_f by the network's ratio
    D(c_from)/D(c_to), D(c) = 1 + (G + jw(c + Cs))(rt + jw l_h), at each harmonic of the repetition. Returns both as
    arrays eye() reads (time in s, the voltage in column 1, columns 2 and 3 zero), repeated from t_start to
    t_start + (n + 2) UI, and the step between the repetition's two ends, V."""
    t = data[:, 0] * 1e12
    vd = data[:, 1] - data[:, 2]
    m = n * per_ui
    step = ui / per_ui
    tu = t_start + np.arange(m) * step
    vu = np.interp(tu, t, vd)
    ends = abs(float(np.interp(t_start + n * ui, t, vd)) - float(vu[0]))
    spec_ = np.fft.rfft(vu)
    w = 2.0 * math.pi * np.arange(len(spec_)) / (n * ui * 1e-12)
    zl = rt + 1j * w * l_h

    def d(c):
        return 1.0 + (g + 1j * w * (c + cs)) * zl
    vt = np.fft.irfft(spec_ * d(c_from_f) / d(c_to_f), m)
    k = np.arange(m + 2 * per_ui + 1)
    tt = (t_start + k * step) * 1e-12
    z = np.zeros(len(k))
    return np.column_stack([tt, vu[k % m], z, z]), np.column_stack([tt, vt[k % m], z, z]), ends


def judge_control(out, ctx, eyes, res, srate, low_rate):
    """GF3R6: the pad-capacitance control by authority.json control_model (written first, committed alone): the top
    capacitance's run carried to three times the pad by the network's ratio, with the stage's output admittance read
    from the return-loss run; each closure held to its band, and at least one prediction farther from 0 than its band."""
    cm, padm = ctx.auth["control_model"], ctx.padm
    tol = cm["tolerance"]
    top_key = "%g %.1f %s nominal" % (srate, cm["level_db"], cm["capacitance"])
    a = eyes[top_key]
    b = eyes["%g %.1f triple nominal" % (srate, cm["level_db"])]
    c1 = max(ctx.lines["capacitance_pf"])
    c3 = triple_pf(ctx)
    l_h = padm["bond_inductance_nh"]["value"] * 1e-9
    rt = padm["termination_ohm"]["value"]
    ui = 1000.0 / srate
    dh, dw = a["height_mv"] - b["height_mv"], a["width_ui"] - b["width_ui"]
    # each run is printed with the capacitance it was made at (GF3R6, round 2, B1: the untripled bench's run is the top's)
    run3 = ("the run for %d times the pad's, made at %.3f pF a side," % (cm["pad_multiple"], c1) if BENCH[0] == "untripled"
            else "%d times the pad's (%.3f pF a side)" % (cm["pad_multiple"], c3))
    out.line("report", "control, %g Gb/s%s, %g dB, no clock error: %s capacitance (%.3f pF a side) height %.1f mV width %.4f UI; %s "
             "height %.1f mV width %.4f UI%s"
             % (srate, " (LOWER rate)" if low_rate else "", cm["level_db"], cm["capacitance"], c1, a["height_mv"], a["width_ui"],
                run3, b["height_mv"], b["width_ui"],
                "; ON PURPOSE (--control-bench untripled), that run was made at the top capacitance, %.3f pF, not at %d times the "
                "pad's %.3f pF: a bench that does not triple the pad, which the control must FAIL" % (c1, cm["pad_multiple"], c3)
                if BENCH[0] == "untripled" else ""))
    g, cs, spread = admittance_read(res["return loss"][0], c1 * 1e-12, l_h, rt)
    if not (math.isfinite(g) and math.isfinite(cs) and g > 0 and c1 * 1e-12 + cs > 0):
        out.line("FAIL", "control: the return-loss run's reading is no source the model takes: G %r S, Cs %r F (line: G above 0 and "
                 "the top capacitance plus Cs above 0, authority.json control_model.prediction_rule 3); no prediction is made" % (g, cs))
        return
    data, t_start, _ = res[top_key]
    per_ui = cm["resample_points_per_ui"]
    rec1, rec3, ends = predicted_pair(data, t_start, ui, len(ctx.pat), g, cs, c1 * 1e-12, c3 * 1e-12, l_h, rt, per_ui)
    band, cmp = ctx.auth["eye"]["common_mode_band_mhz"], ctx.auth["eye"]["common_mode_points_per_ui"]
    p1 = eye(rec1, t_start, ui, ctx.pat, None, band, cmp)
    p3 = eye(rec3, t_start, ui, ctx.pat, None, band, cmp)
    pw, ph = p1["width_ui"] - p3["width_ui"], p1["height_mv"] - p3["height_mv"]
    tw = tol["width_ui"] + tol["share"] * abs(pw)
    th = tol["height_mv"] + tol["share"] * abs(ph)
    opened = a["open"] and b["open"] and p1["open"] and p3["open"]
    out.line("report", "control: the source's figures the model takes, each read from this run: its output a side, G + jwCs with 1/G "
             "%.2f ohm and Cs %.4f pF, from the return-loss run (the top capacitance, held still in bit 0's window, %g dB; fitted at "
             "%s GHz, the real part spread by %.1f percent over them); its edge, whole, as the far side of the run with no clock error "
             "at %g Gb/s, %g dB, the top capacitance, one repetition resampled at %d points a UI (its two ends %.2f mV apart); "
             "predicted: the resampled record %s, carried to %.3f pF a side %s"
             % (1.0 / g, round(cs * 1e12, 4) + 0.0, ctx.auth["uncorrelated"]["tone_level_db"], ", ".join("%g" % (x / 1e9) for x in res["return loss"][0][:, 0]),
                100.0 * spread, srate, cm["level_db"], per_ui, 1e3 * ends,
                "width %.4f UI height %.1f mV" % (p1["width_ui"], p1["height_mv"]) if p1["open"] else "not open (%s)" % p1["why"], c3,
                "width %.4f UI height %.1f mV" % (p3["width_ui"], p3["height_mv"]) if p3["open"] else "not open (%s)" % p3["why"]))
    if out.finite("control: the predicted closures", pw, ph):
        out.check(abs(pw) > tw or abs(ph) > th,
                  "control: %d times the pad capacitance changes this stage's eye by an amount the gate can see: the model predicts "
                  "the width closed by %.4f UI (band %.4f UI either side) and the height by %.1f mV (band %.1f mV); a bench where the "
                  "pad is not tripled, or the pad network is not on the outputs, closes both by 0 (line: at least one prediction "
                  "farther from 0 than its band, authority.json control_model.floor)" % (cm["pad_multiple"], pw, tw, ph, th))
    if out.finite("control: the width closure", dw, pw):
        out.check(opened and abs(dw - pw) <= tw,
                  "control: %d times the pad capacitance closes the width by %.4f UI; the model predicts %.4f UI from the run and the "
                  "source's figures above (line: within %.4f UI, %.4f to %.4f UI, authority.json control_model.tolerance: %g UI plus "
                  "%g percent of the prediction%s)" % (cm["pad_multiple"], dw, pw, tw, pw - tw, pw + tw, tol["width_ui"],
                                                      100 * tol["share"], "" if opened else "; an eye is not open"))
    if out.finite("control: the height closure", dh, ph):
        out.check(opened and abs(dh - ph) <= th,
                  "control: %d times the pad capacitance closes the height by %.1f mV; the model predicts %.1f mV (line: within %.1f "
                  "mV, %.1f to %.1f mV, authority.json control_model.tolerance: %g mV plus %g percent of the prediction%s)"
                  % (cm["pad_multiple"], dh, ph, th, ph - th, ph + th, tol["height_mv"], 100 * tol["share"],
                     "" if opened else "; an eye is not open"))


def judge_jitter(out, ctx, res, eyes, rates, unc_line, tone_offset, eye_of):
    lines, unc = ctx.lines, ctx.auth["uncorrelated"]
    q = ctx.targets["frame"]["q"]
    ndata, _, opdata = res["noise"]
    vop = op_differential(opdata)
    if out.finite("polarity: the output held still", vop):
        out.check(vop > 0, "polarity: held still in bit 0's window with every data input at 1, v(fp) - v(fn) is %.1f mV (line: above 0, "
                  "the interface: positive for bit 1)" % (1e3 * vop))
    sig_v = noise_rms(ndata, unc["noise_band_hz"])
    for r in rates:
        ui = 1000.0 / r
        clean_key = "%g %.1f %s nominal" % (r, unc["tone_level_db"], unc["tone_capacitance"])
        clean = eyes[clean_key]
        name = "%g Gb/s, %.1f dB, %s capacitance" % (r, unc["tone_level_db"], unc["tone_capacitance"])
        if not clean.get("open"):
            out.line("FAIL", "uncorrelated jitter, %s: the clean run has no open eye: %s" % (name, clean.get("why")))
            continue
        tone_keys = sorted(k for k in res if k.startswith("%g tone " % r))
        freqs = sorted(set(float(k.split()[2]) for k in tone_keys))
        worst_pp, worst_f, bad = -1.0, None, False
        for f_hz in freqs:
            ks = [k for k in tone_keys if float(k.split()[2]) == f_hz]
            disp = []
            for k in ks:
                e = eye_of(k, r, s0=clean["s0"])
                d = matched(clean, e)
                if d is None:
                    out.line("FAIL", "uncorrelated jitter, %s: with the %.6g MHz tone at phase %s the crossings do not match the clean "
                             "run's one for one" % (name, f_hz / 1e6, k.split()[3]))
                    bad = True
                    continue
                disp.append(d)
            if not disp:
                continue
            allv = np.concatenate(disp)
            pp = float(allv.max() - allv.min())
            out.line("report", "uncorrelated jitter, %s: the %.6g MHz tone (%d phases) moves the crossings by %+.2f to %+.2f ps against the "
                     "clean supply: %.2f ps, %.4f UI peak to peak" % (name, f_hz / 1e6, len(disp), allv.min(), allv.max(), pp, pp / ui))
            if len(disp) < unc["tone_phases"]:
                bad = True
            if pp > worst_pp:
                worst_pp, worst_f = pp, f_hz
        slew = clean["slew_min_v_per_ps"]
        sig_t = sig_v / slew if slew > 0 else float("nan")
        rnd = 2 * q * sig_t
        out.line("report", "uncorrelated jitter, %s: output noise %.3f mV RMS over %g Hz to %g Hz (noise analysis, held still), slowest "
                 "slew at a crossing %.3f mV/ps: %.3f ps RMS, 2 x %.4f x that = %.2f ps" % (name, 1e3 * sig_v, unc["noise_band_hz"][0],
                                                                                    unc["noise_band_hz"][1], 1e3 * slew, sig_t, q, rnd))
        if not freqs or bad or len(freqs) != len(ctx.targets["assumed"]["tx_stage_supply_tone"]["value"]["mhz"]) + (
                1 if ctx.targets["assumed"]["tx_stage_supply_tone"]["value"]["and_half_the_bit_rate"] else 0):
            out.line("FAIL", "uncorrelated jitter, %s: not every tone was applied at every phase, so the check cannot pass" % name)
            continue
        total = (worst_pp + rnd) / ui
        if out.finite("uncorrelated jitter, %s: the total" % name, total):
            out.check(total <= unc_line, "uncorrelated jitter, %s: bounded %.4f UI (the %.6g MHz tone) plus random %.4f UI = %.4f UI (line: at "
                      "most %.4f UI, %s; what the protocol's limits leave, tx_stage_uncorrelated_ui_pp_line[%s]: %.4f UI, a report)"
                      % (name, worst_pp / ui, worst_f / 1e6, rnd / ui, total, unc_line,
                         "LOWER than pass_lines.F3's allotment %.4f" % lines["tx_stage_uncorrelated_ui_pp_allotted"]
                         if unc_line != lines["tx_stage_uncorrelated_ui_pp_allotted"] else "pass_lines.F3 tx_stage_uncorrelated_ui_pp_allotted",
                         rate_key(r), lines["tx_stage_uncorrelated_ui_pp_line"][rate_key(r)]))


GUARD, GUARD_PROFILE = {}, []


def rested_on(prof_path):
    """The files the gate rests on: its own directory, the targets file, the profile, and the code it imports."""
    paths = [os.path.join(ROOT, "spec", "targets.json"), os.path.join(ROOT, prof_path)]
    for d in (HERE, os.path.join(ROOT, "sim"), os.path.join(ROOT, "spec")):
        for base, dirs, files in os.walk(d):
            dirs[:] = sorted(x for x in dirs if x not in ("__pycache__", "controls"))
            paths += [os.path.join(base, f) for f in sorted(files) if f.endswith((".py", ".json"))]
    return sorted(set(os.path.normpath(x) for x in paths))


def hashes(paths):
    out = {}
    for x in paths:
        try:
            with open(x, "rb") as f:
                out[x] = hashlib.sha256(f.read()).hexdigest()
        except OSError:
            out[x] = None
    return out


PROGRAMS = {}
# the programs the gate's process starts by name through PATH, after a generator has run (sim/spice.py: ngspice)
BY_NAME = ("ngspice",)


def programs_now():
    """Each program BY_NAME as PATH finds it now: its real path and the SHA-256 of its file (None if not found)."""
    found = {}
    for p in BY_NAME:
        w = shutil.which(p)
        if w is None:
            found[p] = None
            continue
        real = os.path.realpath(w)
        try:
            with open(real, "rb") as f:
                found[p] = (real, hashlib.sha256(f.read()).hexdigest())
        except OSError:
            found[p] = (real, None)
    return found


def verdict(out, t_begin, args, sims):
    try:
        look_for_leftovers("before the last line")     # a simulator whose worker was stopped, too
    except Survivors as exc:
        out.line("FAIL", str(exc))
    if PROGRAMS:
        now = programs_now()
        for p in sorted(PROGRAMS):
            if now.get(p) != PROGRAMS[p]:
                out.line("FAIL", "guard: the program %s that PATH finds is not the one it found before the generator ran "
                         "(%s, then %s)" % (p, (PROGRAMS[p] or ("none",))[0][:200], (now.get(p) or ("none",))[0][:200]))
    for f in import_faults("before the last line"):
        out.line("FAIL", f)
    if GUARD:
        now = hashes(list(GUARD))
        changed = [x for x in GUARD if now[x] != GUARD[x]]
        gone = sorted(set(rested_on_again()) - set(GUARD))
        for x in sorted(changed) + gone:
            out.line("FAIL", "guard: %s changed during the run (the gate read it, or code it runs, before the generator ran)"
                     % os.path.relpath(x, ROOT).replace(os.sep, "/"))
        if not changed and not gone:
            out.line("PASS", "guard: the %d files the gate rests on are as they were before the generator ran" % len(GUARD))
    say("%s%d passed, %d failed, %d reported; %d simulator runs in %d s" % (MARK[0], out.passed, out.failed, out.reported, sims,
                                                                          round(time.time() - t_begin)))
    if args["--only"] is not None:
        last_line("%spart run (--only %s): no verdict" % (MARK[0], args["--only"]))
        return 3
    if args["--full"]:
        last_line("%sthe longer run (--full): no verdict of its own" % MARK[0])
        return 3
    if out.failed or not out.passed:
        last_line("GATE F3: NOT PASSED")
        return 1
    last_line("GATE F3: PASSED")
    return 0


def rested_on_again():
    """Files that appeared in the guarded directories during the run."""
    return rested_on(GUARD_PROFILE[0]) if GUARD_PROFILE else []


def run(argv):
    """main, with anything that stops it ending on the gate's own FAIL line, escaped and cut, and NOT PASSED."""
    MARK[0] = ""
    BLOCK[:] = []
    BENCH[0] = None
    try:
        BLOCK[:] = looser_block(parse(argv)[0])
        for line in BLOCK:              # GF3R5: at the head of the run, before any other line
            block_line(line)
        return main(argv)
    except Exception as exc:   # noqa: BLE001
        mark = "LOWER: " if lower_args(argv) else ""
        if isinstance(exc, Survivors):
            say("FAIL   %s%s" % (mark, exc))
        else:
            say("FAIL   %sthe gate stopped: %s: %s" % (mark, type(exc).__name__, str(exc)[:TOLD_CHARS]))
            try:
                look_for_leftovers("before the last line")
            except Survivors as left:
                say("FAIL   %s%s" % (mark, left))
        # A, on this path too: the gate's modules checked before its last line
        for f in import_faults("before the last line"):
            say("FAIL   %s%s" % (mark, f))
        last_line("GATE F3: NOT PASSED")
        return 1
    finally:
        MARK[0] = ""
        BLOCK[:] = []
        BENCH[0] = None


if __name__ == "__main__":
    sys.exit(run(sys.argv))
