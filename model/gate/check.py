#!/usr/bin/env python3
"""The gate of parcel M: the loop and link model.

    python -I model/gate/check.py                      the parcel's model and setting
    python -I model/gate/check.py --model FILE --setting FILE
    python -I model/gate/check.py --only 1a,2          some checks only (no pass is given for a part run)

The gate drives the model itself. It never asks the model for a result: it gives it a phase to follow and
measures what comes back. model/gate/README.md states the one call the model must offer and what each
check does. The pass lines come from spec/targets.json; the paper's figures and the two readings of its
Fig. 17 come from model/gate/authority.json, and so do the gate's own choices of stimulus (which offsets, which
ramp, what counts as lock, the control loop's gains), under "gate_choices", marked there as the lead's.

Exit code 0 only if every check ran and none failed.
"""
import argparse
import codecs
import io
import json
import math
import os
import select
import signal
import struct
import subprocess
import sys
import threading
import time
import warnings

import numpy as np
import numpy.ma

# Every module the gate uses is imported here, before the model's process exists (GM8, the lead's section F1):
# no module is loaded once a model has run, so nothing a model's process writes can be loaded as the gate's.
# keep_out() imports ctypes, before the first child. The codec shown() uses is looked up now for the same reason.
codecs.lookup("unicode_escape")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ORDER = ["1a", "1b", "1c", "2", "3a", "3b", "3c"]

LINES = []


def say(mark, name, text):
    """The one place the gate prints a line, of any kind. With a mark, the line is a result and is counted;
    with mark and name None it is a line that is not (the head, what the model said, the counts, the verdict).
    Either way the whole line is escaped: no text of any origin can start a line of its own."""
    if mark is None:
        line = text
    else:
        LINES.append((mark, name))
        line = "%-7s %-3s %s" % (mark, name, text)
    print(shown(line))
    sys.stdout.flush()


def warned(message, category, filename, lineno, file=None, line=None):
    """A warning raised outside a check, as the gate prints it: through say(), never by Python's own printer
    (which writes to stderr past the escaping, and with a line of the gate's source under it)."""
    say(None, None, "        warning: %s: %s" % (category.__name__, message))


def hear_warnings():
    """Every warning the gate's process raises goes through say(). Inside a check it is also a line of the gate
    (heard_in); this catches the rest."""
    warnings.showwarning = warned


def heard_in(name, fn, *args):
    """Run one check, keeping the warnings its arithmetic raises (each kind once, with a count) and saying them as
    lines of that check. A floating-point warning there comes of what the model returned (the gate's own
    stimuli and figures raise none: the passing stub's runs show none) and means a measurement was taken on
    numbers it cannot read, such as the logarithm of a gain of zero: it is a FAIL. Any other warning is
    reported. Until 2026-12-10 numpy printed such a warning itself, past say(): the verifier WM3 found that."""
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        with np.errstate(divide="warn", over="warn", invalid="warn", under="ignore"):
            fn(*args)
    kinds = []
    for w in seen:
        key = (w.category.__name__, str(w.message), issubclass(w.category, RuntimeWarning))
        if key not in kinds:
            kinds.append(key)
    for cat, text, arithmetic in kinds:
        times = sum(1 for w in seen if (w.category.__name__, str(w.message)) == (cat, text))
        if arithmetic:
            say("FAIL", name, "the gate's arithmetic on what the model returned raised a %s, '%s' (%d time%s): a measurement of this check "
                "was taken on numbers it cannot read, so its line says nothing" % (cat, text, times, "" if times == 1 else "s"))
        else:
            say("report", name, "a %s was raised in this check, '%s' (%d time%s)" % (cat, text, times, "" if times == 1 else "s"))


def unread(name, what, figures):
    """The figures a line is about to judge, by name: (name, value) pairs. If any is not a finite number (a
    not-a-number or an infinity, which numpy can make without a warning, as in an overflow inside a complex dot
    product), the line is a FAIL saying which figure could not be read, and True is returned: the caller then
    gives no verdict of its own on those figures. Added 2026-12-10 (GM5) after the verifier WM4 had check 1c print
    PASS on a peaking of inf dB and a bandwidth of nan."""
    bad = [n for n, v in figures if not np.all(np.isfinite(v))]
    if bad:
        say("FAIL", name, "%s: the gate could not read %s (not a finite number), so this line is failed and never passed"
            % (what, ", ".join(bad)))
    return bool(bad)


def read_json(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def read_object(path):
    """A file the gate reads, which must be a JSON object. Returns (the object, None), or (None, what is wrong with
    the file, in words). Never raises: a file that is missing, unreadable, not JSON, too deep to read, or JSON of
    another kind (null, a number, a list, a string) is a fault the gate names, not an error it did not expect.
    Added 2026-12-10 (GM6) after the verifier WM5 had a setting of null reported as "no setting" and one of
    a number, or not JSON at all, stop the gate."""
    if not os.path.isfile(path):
        return None, "there is no file there"
    try:
        with io.open(path, encoding="utf-8") as f:
            value = json.load(f)
    except (OSError, UnicodeDecodeError) as e:
        return None, "it cannot be read (%s)" % type(e).__name__
    except ValueError as e:
        return None, "it is not JSON (%s)" % shown(str(e))[:120]
    except RecursionError:
        return None, "it is nested too deep to read"
    if not isinstance(value, dict):
        return None, "it holds %s, not a JSON object" % ("null" if value is None else "a list" if isinstance(value, list)
                                                         else "a string" if isinstance(value, str) else "a number" if isinstance(value, (int, float)) else type(value).__name__)
    return value, None


def named(path):
    return shown(os.path.relpath(path, ROOT).replace(os.sep, "/"))


def lines_number(v, least=0.0, above=True, most=None):
    return number(v, least, above) and (most is None or v <= most)


# Every key of pass_lines.M the gate reads, with what it must be (the lead's decision E2 of 2026-12-10, after the
# verifier WM5 found a missing key stopped the gate on a KeyError and a line of inf was used as given). A tolerance
# is a finite number above 0; a factor at least 1; the control's offsets above 0 with the one to lose above the one
# to hold. 'rests_on' says where each figure comes from and is not read. Any other key is refused by name.
LINE_KEYS = {
    "transfer_peaking_within_db": ("a finite number above 0", lambda v: lines_number(v)),
    "transfer_bandwidth_within_percent": ("a finite number above 0", lambda v: lines_number(v)),
    "jitter_tolerance_within_factor": ("a finite number of at least 1", lambda v: lines_number(v, 1.0, above=False)),
    "integral_path_saturates_ppm": ("a finite number above 0", lambda v: lines_number(v)),
    "integral_path_within_percent": ("a finite number above 0", lambda v: lines_number(v)),
    "steady_error_within_percent": ("a finite number above 0", lambda v: lines_number(v)),
    "ramp_error_within_percent": ("a finite number above 0", lambda v: lines_number(v)),
    "tracking_error_ui_peak": ("a finite number above 0", lambda v: lines_number(v)),
    "loop_dither_ui_pp": ("a finite number above 0", lambda v: lines_number(v)),
    "control_step_per_word": ("an object (below)", lambda v: isinstance(v, dict)),
    "rests_on": ("an object", lambda v: isinstance(v, dict)),
}
CONTROL_KEYS = {
    "limit_ppm": ("a finite number above 0", lambda v: lines_number(v)),
    "must_hold_ppm": ("a finite number above 0", lambda v: lines_number(v)),
    "must_lose_ppm": ("a finite number above 0", lambda v: lines_number(v)),
    "step_ui": ("a finite number above 0 and under 1", lambda v: lines_number(v) and v < 1),
    "word_ui": ("a whole number of bit times, at least 1", lambda v: whole(v)),
}


def check_lines(lines):
    """pass_lines.M read whole, before anything is run. Returns a list of refusals, each naming the key."""
    if not isinstance(lines, dict):
        return ["pass_lines.M of spec/targets.json is %s, not an object" % shown(json.dumps(lines))[:40]]
    bad = []
    for key in sorted(set(lines) - set(LINE_KEYS)):
        bad.append("pass_lines.M has a key the gate does not know, '%s'" % shown(key)[:60])
    for key, (kind, test) in LINE_KEYS.items():
        if key not in lines:
            bad.append("pass_lines.M has no '%s'" % key)
        elif not test(lines[key]):
            bad.append("pass_lines.M's '%s' is %s; it must be %s" % (key, shown(json.dumps(lines[key]))[:60], kind))
    c = lines.get("control_step_per_word")
    if isinstance(c, dict):
        for key in sorted(set(c) - set(CONTROL_KEYS)):
            bad.append("pass_lines.M.control_step_per_word has a key the gate does not know, '%s'" % shown(key)[:60])
        for key, (kind, test) in CONTROL_KEYS.items():
            if key not in c:
                bad.append("pass_lines.M.control_step_per_word has no '%s'" % key)
            elif not test(c[key]):
                bad.append("pass_lines.M.control_step_per_word's '%s' is %s; it must be %s" % (key, shown(json.dumps(c[key]))[:60], kind))
        if not bad and not c["must_lose_ppm"] > c["must_hold_ppm"]:
            bad.append("pass_lines.M.control_step_per_word's must_lose_ppm is not above its must_hold_ppm")
    return bad


# ------------------------------------------------------------------ the gate's own files, read whole

# What a result of the model may be (GM7, the lead's section C, 2026-12-10, after the verifier WM6). numpy gives
# every array one of the kinds b i u f c m M O S U V T; the gate takes the real ones (i u f) and refuses the rest
# by name, here and in child.py; a test holds that numpy has no kind outside these two strings. A masked array
# is refused too (its hidden values would be judged), and so is a whole number past 2^53 (a float cannot hold it).
REFUSED_KINDS = "bcmMOSUVT"


def refusal(key, got):
    """Why the gate takes no result of this kind (None if it takes it): the same words as child.py's."""
    if isinstance(got, np.ma.MaskedArray):
        return "the model's '%s' is a masked array; the gate does not judge one (it would read the values the mask hides)" % key
    got = np.asarray(got)
    if got.dtype.kind in REFUSED_KINDS:
        return ("the model's '%s' is not an array of real numbers (numpy calls it %s); the gate takes no other kind, and casts "
                "none" % (key, shown(str(got.dtype))[:40]))
    if got.dtype.kind in "iu" and got.size and (int(got.max()) > 2 ** 53 or int(got.min()) < -2 ** 53):
        return ("the model's '%s' holds a whole number past 2^53, which a float cannot hold exactly; the gate takes none, and "
                "rounds none" % key)
    return None


MISSING = object()


def finite_number(v):
    return number(v, -math.inf)


def share(v):
    return number(v, 0.0, above=False) and v < 1


def is_name(v):
    return isinstance(v, str) and v != ""


def has_kind(v):
    return isinstance(v, dict) and is_name(v.get("kind"))


def a_list(item):
    return lambda v: isinstance(v, list) and len(v) >= 1 and all(item(x) for x in v)


def paper_setting(v):
    return (isinstance(v, dict) and is_name(v.get("name")) and number(v.get("freq_gain")) and finite_number(v.get("peaking_db"))
            and number(v.get("bandwidth_mhz")))


# The longest run the gate gives a model, in bit times (GM8, the lead's section C): 13 times its longest today (1.5
# million UI), so that the arrays of a run (8 bytes a bit time, about 160 MB each at this length) fit in memory.
MOST_UI = 20000000


def one_call_detector(v):
    """A detector of the one call's (README, "The entries of config"), with no key the call does not name."""
    if not isinstance(v, dict):
        return False
    if v.get("kind") == "bang-bang":
        return set(v) == {"kind"}
    if v.get("kind") == "linear":
        return set(v) == {"kind", "gain_per_ui"} and number(v["gain_per_ui"])
    return False


def one_call_decimation(v):
    """A decimation of the one call's, with no key the call does not name."""
    if not isinstance(v, dict):
        return False
    if v.get("kind") == "boxcar":
        return set(v) == {"kind"}
    if v.get("kind") == "vote":
        return set(v) == {"kind", "group_ui"} and whole(v["group_ui"])
    if v.get("kind") == "gain":
        return set(v) == {"kind", "gain"} and number(v["gain"])
    return False


def two_readings(v):
    """Two file names in model/gate, not the same file (compared without case, as some file systems do)."""
    return (isinstance(v, list) and len(v) == 2 and all(is_name(x) and x == os.path.basename(x) and x not in (".", "..") for x in v)
            and v[0].casefold() != v[1].casefold())


ABOVE_0 = ("a finite number above 0", lambda v: number(v))
COUNT = ("a whole number, at least 1", lambda v: whole(v))
SEED = ("a whole number, at least 0", lambda v: whole(v, 0))
RUN = ("a whole number of bit times, at least 1 and at most %d" % MOST_UI, lambda v: whole(v, 1, MOST_UI))
SETTLE = ("a whole number of bit times, at least 0 and at most %d" % MOST_UI, lambda v: whole(v, 0, MOST_UI))
BINS = ("a whole number, at least 1 and at most %d" % MOST_UI, lambda v: whole(v, 1, MOST_UI))
NAME = ("a string that is not empty", is_name)
DETECTOR = ("a detector of the one call's, with no other key: {\"kind\": \"bang-bang\"}, or {\"kind\": \"linear\", \"gain_per_ui\": a number above 0}",
            one_call_detector)
DECIMATION = ("a decimation of the one call's, with no other key: {\"kind\": \"boxcar\"}, {\"kind\": \"vote\", \"group_ui\": a whole number}, "
              "or {\"kind\": \"gain\", \"gain\": a number above 0}", one_call_decimation)
DENSITY = ("a number above 0 and at most 1", lambda v: number(v) and v <= 1)
NONE_OR_ABOVE_0 = ("null or a finite number above 0", lambda v: v is None or number(v))

# Every key of authority.json the gate uses, with what it must be (GM7, the lead's section B, 2026-12-10, after
# the verifier WM6 had an empty list of offsets leave check 2 with no line and the gate PASSED, and a slack of
# true or Infinity used as a number). A list the gate loops over has at least one entry; a number is finite and
# not true or false; a count is a whole number of at least 1. Keys the gate does not use (the notes) are not read.
AUTH_KEYS = [
    ("paper_loop.ui_ps", ABOVE_0),
    ("paper_loop.config.word_ui", COUNT),
    ("paper_loop.config.latency_words", COUNT),
    ("paper_loop.config.dpc_steps_per_ui", ("a whole number, at least 2", lambda v: whole(v, 2))),
    ("paper_loop.config.phase_gain", ABOVE_0),
    ("paper_loop.config.freq_limit_steps_per_word", ABOVE_0),
    ("paper_loop.config.max_steps_per_update", ("null or a whole number, at least 1", lambda v: v is None or whole(v))),
    ("paper_loop.config.detector", ("{\"kind\": \"bang-bang\"}, with no other key", lambda v: v == {"kind": "bang-bang"})),
    ("paper_loop.config.decimation", ("a vote with a whole group_ui, with no other key",
                                      lambda v: one_call_decimation(v) and v["kind"] == "vote")),
    ("paper_loop.config.random_jitter_ui_rms", ABOVE_0),
    ("paper_loop.config.transition_density", DENSITY),
    ("paper_loop.linear.detector", DETECTOR),
    ("paper_loop.linear.decimation", DECIMATION),
    ("paper_loop.linear.loop_gain_per_word", ABOVE_0),
    ("paper_loop.settings", ("a list of at least one setting, each an object with a name, a freq_gain above 0, a finite peaking_db "
                             "and a bandwidth_mhz above 0", a_list(paper_setting))),
    ("jitter_tolerance.bit_error_ratio", ("a number above 0 and under 1", lambda v: number(v) and v < 1)),
    ("jitter_tolerance.readings", ("a list of two different file names in model/gate (the plan's two readings)", two_readings)),
    ("gate_choices.offsets_ppm", ("a list of at least one finite number other than 0", a_list(lambda x: finite_number(x) and x != 0))),
    ("gate_choices.held_if_worst_error_under_ui", ABOVE_0),
    ("gate_choices.lost_if_worst_error_over_ui", ABOVE_0),
    ("gate_choices.ramp_ppm_per_us", ABOVE_0),
    ("gate_choices.control_loop.latency_words", COUNT),
    ("gate_choices.control_loop.phase_gain", ABOVE_0),
    ("gate_choices.control_loop.freq_gain", ABOVE_0),
    ("gate_choices.control_loop.freq_limit_steps_per_word", NONE_OR_ABOVE_0),
    ("gate_choices.control_loop.detector", DETECTOR),
    ("gate_choices.control_loop.decimation", DECIMATION),
    ("gate_choices.transition_density", DENSITY),
    ("gate_choices.counted_from_share_of_run", ("a number at least 0 and under 1", share)),
    ("gate_choices.step_limit_slack_steps", ("a number at least 0 and under 1", share)),
    ("gate_choices.declared_steps_tolerance_steps", ("a number at least 0 and under 0.5", lambda v: share(v) and v < 0.5)),
    ("gate_choices.transfer.from_hz", ABOVE_0),
    ("gate_choices.transfer.to_hz", ABOVE_0),
    ("gate_choices.transfer.points", ("a whole number, at least 3 and at most %d" % MOST_UI, lambda v: whole(v, 3, MOST_UI))),
    ("gate_choices.transfer.tone_ui_peak", ABOVE_0),
    ("gate_choices.transfer.ui_a_run", RUN),
    ("gate_choices.transfer.settle_ui", SETTLE),
    ("gate_choices.transfer.seed_1a.first", SEED),
    ("gate_choices.transfer.seed_1a.per_setting", SEED),
    ("gate_choices.transfer.seed_1c", SEED),
    ("gate_choices.check_1c.setting", NAME),
    ("gate_choices.check_1c.latency_times", COUNT),
    ("gate_choices.tolerance.search_ui_pp", ("a list of two numbers above 0, the first under the second",
                                             lambda v: isinstance(v, list) and len(v) == 2 and all(number(x) for x in v) and v[0] < v[1])),
    # (past about 60 halvings the middle of a search between two doubles no longer moves)
    ("gate_choices.tolerance.halvings", ("a whole number, at least 1 and at most 64", lambda v: whole(v, 1, 64))),
    ("gate_choices.tolerance.settle_ui_at_least", SETTLE),
    ("gate_choices.tolerance.settle_periods", ABOVE_0),
    ("gate_choices.tolerance.periods_measured", ABOVE_0),
    ("gate_choices.tolerance.ui_measured_at_least", RUN),
    ("gate_choices.tolerance.seed", SEED),
    ("gate_choices.tolerance.histogram_bins", BINS),
    ("gate_choices.check_2.ui_a_run", RUN),
    ("gate_choices.check_2.seed", SEED),
    ("gate_choices.check_2.window_words", COUNT),
    ("gate_choices.check_2.setting", NAME),
    ("gate_choices.check_3a.ui_a_run", RUN),
    ("gate_choices.check_3a.seed", SEED),
    ("gate_choices.check_3a.settings", ("a list of at least one setting's name", a_list(is_name))),
    ("gate_choices.check_3b.rate", NAME),
    ("gate_choices.check_3b.ui_a_run", RUN),
    ("gate_choices.check_3b.seeds", ("a list of at least one whole number, at least 0", a_list(lambda x: whole(x, 0)))),
    ("gate_choices.check_3b.still_phase_steps", ("a number at least 0 and under 1", share)),
    ("gate_choices.check_3b.skip_periods", ("a finite number at least 0", lambda v: number(v, 0.0, above=False))),
    ("gate_choices.check_3b.bins", BINS),
    ("gate_choices.check_3c.ui_a_run", RUN),
    ("gate_choices.check_3c.seed", SEED),
]

CONFIG_ROWS = [p.split(".")[-1] for p, _ in AUTH_KEYS if p.startswith("paper_loop.config.")]

READING_POINT = ("a list of at least one point, each an object with an f_khz and a jtol_ui_pp above 0 (and an 'unclear' of true or false, if any)",
                 a_list(lambda p: isinstance(p, dict) and number(p.get("f_khz")) and number(p.get("jtol_ui_pp"))
                        and isinstance(p.get("unclear", False), bool)))


def walk(obj, path):
    """The value at a dotted path, or (MISSING, the part of the path that is missing or not an object)."""
    parts = path.split(".")
    for i, k in enumerate(parts):
        if not isinstance(obj, dict):
            return MISSING, ".".join(parts[:i]), True
        if k not in obj:
            return MISSING, ".".join(parts[:i + 1]), False
        obj = obj[k]
    return obj, path, False


def held_to(obj, keys, where):
    """obj read against keys [(path, (kind, test))]: a list of refusals, each naming the file (where) and the key."""
    bad, told_of = [], set()
    for path, (kind, test) in keys:
        v, part, not_object = walk(obj, path)
        if v is MISSING:
            if part in told_of:
                continue
            told_of.add(part)
            if not_object:
                v2, _, _ = walk(obj, part)
                bad.append("the gate's file %s: '%s' is %s; it must be an object" % (where, part, shown(json.dumps(v2))[:60]))
            else:
                bad.append("the gate's file %s has no '%s'" % (where, part))
        elif not test(v):
            bad.append("the gate's file %s: '%s' is %s; it must be %s" % (where, path, shown(json.dumps(v))[:60], kind))
    return bad


def check_authority(auth, targets):
    """authority.json read whole, before anything is run (GM7, the lead's section B). Returns a list of refusals."""
    where = "model/gate/authority.json"
    bad = held_to(auth, AUTH_KEYS, where)
    if bad:
        return bad
    g, loop = auth["gate_choices"], auth["paper_loop"]
    # paper_loop.config is handed whole to the model (with freq_gain set), so it holds the rows' keys and no other:
    # a key the gate does not read would reach the model unread (GM8, the lead's section C, after WM7's update_ui of "x").
    for key in sorted(set(loop["config"]) - set(CONFIG_ROWS)):
        bad.append("the gate's file %s: 'paper_loop.config' holds '%s', a key the gate does not read; that block is handed whole to "
                   "the model, so it may hold only the keys the gate reads" % (where, shown(key)[:60]))
    names = [s["name"] for s in loop["settings"]]
    if len(set(names)) != len(names):
        bad.append("the gate's file %s: 'paper_loop.settings' names a setting twice" % where)
    for path in ("gate_choices.check_1c.setting", "gate_choices.check_2.setting"):
        if walk(auth, path)[0] not in names:
            bad.append("the gate's file %s: '%s' is %s, which is not one of paper_loop.settings" % (where, path, shown(json.dumps(walk(auth, path)[0]))[:60]))
    for name in g["check_3a"]["settings"]:
        if name not in names:
            bad.append("the gate's file %s: 'gate_choices.check_3a.settings' names %s, which is not one of paper_loop.settings" % (where, shown(json.dumps(name))[:60]))
    if not g["lost_if_worst_error_over_ui"] >= g["held_if_worst_error_under_ui"]:
        bad.append("the gate's file %s: 'gate_choices.lost_if_worst_error_over_ui' is under its held_if_worst_error_under_ui" % where)
    if not g["transfer"]["to_hz"] > g["transfer"]["from_hz"]:
        bad.append("the gate's file %s: 'gate_choices.transfer.to_hz' is not above its from_hz" % where)
    ui_s = loop["ui_ps"] * 1e-12
    tr = g["transfer"]
    if not tr["settle_ui"] < tr["ui_a_run"]:
        bad.append("the gate's file %s: 'gate_choices.transfer.settle_ui' is not under its ui_a_run" % where)
    elif whole_periods(tr["ui_a_run"], tr["settle_ui"], tr["from_hz"], ui_s) < 1:
        bad.append("the gate's file %s: 'gate_choices.transfer.ui_a_run' less its settle_ui holds no whole period of the sweep's lowest "
                   "tone (%g Hz): checks 1a and 1c would measure a gain on no tone" % (where, tr["from_hz"]))
    word = loop["config"]["word_ui"]
    if word % loop["config"]["decimation"]["group_ui"]:
        bad.append("the gate's file %s: 'paper_loop.config.decimation', a vote over %d UI, does not divide its word of %d UI"
                   % (where, loop["config"]["decimation"]["group_ui"], word))
    lin = loop["linear"]["decimation"]
    if lin["kind"] == "vote" and word % lin["group_ui"]:
        bad.append("the gate's file %s: 'paper_loop.linear.decimation', a vote over %d UI, does not divide the paper's word of %d UI"
                   % (where, lin["group_ui"], word))
    n2 = g["check_2"]["ui_a_run"]
    if g["check_2"]["window_words"] * word < 2:
        bad.append("the gate's file %s: 'gate_choices.check_2.window_words' gives a window of %d UI; check 2 reads a slope across each "
                   "window, which needs two bit times at least" % (where, g["check_2"]["window_words"] * word))
    elif (n2 - counted_from(n2, auth)) // (g["check_2"]["window_words"] * word) < 1:
        bad.append("the gate's file %s: 'gate_choices.check_2.window_words' gives a window longer than the part of a run check 2 counts" % where)
    rates = targets.get("rates")
    if not (isinstance(rates, dict) and g["check_3b"]["rate"] in rates):
        bad.append("the gate's file %s: 'gate_choices.check_3b.rate' is %s, which is not a rate of spec/targets.json" % (where, shown(json.dumps(g["check_3b"]["rate"]))[:60]))
    else:
        spread_bad = check_targets(targets, g["check_3b"]["rate"], g["check_3b"]["ui_a_run"])
        bad += spread_bad
        longest = None if spread_bad else longest_spread_period(targets, g["check_3b"]["rate"])
        b = g["check_3b"]
        if longest is not None and b["skip_periods"] * longest >= b["ui_a_run"]:
            bad.append("the gate's file %s: 'gate_choices.check_3b.skip_periods', %g periods of the spread (%.0f UI at its lower rate), "
                       "reaches past its runs of %d UI: check 3b would read no error" % (where, b["skip_periods"], longest, b["ui_a_run"]))
    return bad + check_arithmetic(auth, where)


SMALLEST = 1e-290      # the least tone the gate makes: its samples, the tone times a sine, stay normal floats (GM8b)


def check_arithmetic(auth, where):
    """What the checks' own arithmetic needs of the figures, each where the check divides by it or makes a stimulus of
    it (GM8b, after a ramp of 5e-324 stopped check 3a on a division by 0). Returns a list of refusals."""
    bad = []
    g, loop = auth["gate_choices"], auth["paper_loop"]
    ui_s = loop["ui_ps"] * 1e-12
    tr = g["transfer"]
    if not tr["to_hz"] * ui_s < 0.5:              # 1a and 1c: a tone is sampled once a bit time
        bad.append("the gate's file %s: 'gate_choices.transfer.to_hz', %g Hz, is not under half the bit rate of paper_loop.ui_ps "
                   "(%g Hz): bit times cannot carry such a tone" % (where, tr["to_hz"], 0.5 / ui_s))
    amp = tr["tone_ui_peak"]
    if not (amp >= SMALLEST and math.isfinite(2.0 * amp * tr["ui_a_run"])):     # 1a and 1c divide by the tone's own sum
        bad.append("the gate's file %s: 'gate_choices.transfer.tone_ui_peak', %g UI, is outside %g to %g UI: checks 1a and 1c divide by "
                   "the tone's sum over a run, which must be a finite number above 0" % (where, amp, SMALLEST, 0.5 * sys.float_info.max / tr["ui_a_run"]))
    lo, hi = g["tolerance"]["search_ui_pp"]
    if not (math.isfinite(lo * hi) and lo * hi > 0):        # 1b halves its search at the geometric mean
        bad.append("the gate's file %s: 'gate_choices.tolerance.search_ui_pp', %s, has a product that is not a finite number above 0: "
                   "check 1b halves its search at the square root of that product" % (where, shown(json.dumps([lo, hi]))[:60]))
    n2 = g["check_2"]["ui_a_run"]
    for ppm in g["offsets_ppm"]:                  # check 2's stimulus: a phase of ppm * 1e-6 a bit time
        if not math.isfinite(abs(ppm) * 1e-6 * n2):
            bad.append("the gate's file %s: 'gate_choices.offsets_ppm' holds %g ppm, which over check 2's runs of %d UI makes a phase "
                       "that is not a finite number" % (where, ppm, n2))
    slope = g["ramp_ppm_per_us"]
    a_ui = slope * 1e-6 * ui_s / 1e-6             # check 3a's change of offset per UI, in UI per UI, as check_3a makes it
    n3 = g["check_3a"]["ui_a_run"]
    if not math.isfinite(0.5 * a_ui * n3 * n3):
        bad.append("the gate's file %s: 'gate_choices.ramp_ppm_per_us', %g ppm per microsecond, over check 3a's runs of %d UI makes a "
                   "phase that is not a finite number" % (where, slope, n3))
    else:
        W, K = loop["config"]["word_ui"], loop["linear"]["loop_gain_per_word"]
        for st in loop["settings"]:
            if st["name"] not in g["check_3a"]["settings"]:
                continue
            den = K * st["freq_gain"]                 # (GM9, after the verifier WM8: a product of two figures taken one by one
            if not (math.isfinite(den) and den > 0):  # underflowed to 0, and check_arithmetic itself divided by it)
                bad.append("the gate's file %s: 'paper_loop.linear.loop_gain_per_word', %g, times the freq_gain of %s, %g, is %g: check 3a's "
                           "closed form divides by that product, so it must be a finite number above 0"
                           % (where, K, shown(st["name"]), st["freq_gain"], den))
                continue
            want = a_ui * W * W / den
            if not (math.isfinite(want) and want > 0):
                bad.append("the gate's file %s: 'gate_choices.ramp_ppm_per_us', %g ppm per microsecond, gives check 3a a closed-form error "
                           "of %g UI at %s (with paper_loop.linear.loop_gain_per_word and that setting's freq_gain): check 3a divides by it, "
                           "so it must be a finite number above 0" % (where, slope, want, shown(st["name"])))
    return bad


def whole_periods(n, settle, f_hz, ui_s):
    """The whole periods of a tone at f_hz that the part of a run of n UI after settle holds: what gain_at reads."""
    rate = f_hz * ui_s
    return int((n - settle) / (1.0 / rate)) if 0 < rate < 0.5 else 0      # (GM8b: a rate past half a cycle a UI is refused)


def longest_spread_period(targets, rate):
    """The spread's longer period, in bit times at the rate check 3b runs at, from spec/targets.json; None where that
    file does not give it in numbers (the rest of that file is guarded by the registry's hash: README)."""
    try:
        gbps = targets["rates"][rate]["line_rate_gbps"]
        khz = targets["spread"]["rate_khz"][:2]
    except (KeyError, TypeError, IndexError):
        return None
    if not (number(gbps) and len(khz) == 2 and all(number(k) for k in khz)):
        return None
    rates = [k * 1e3 * 1e-9 / gbps for k in khz]
    return max(1.0 / r if r > 0 else math.inf for r in rates)


AT_LEAST_0 = ("a finite number at least 0", lambda v: number(v, 0.0, above=False))
TARGET_KEYS = [
    ("frame.rotator_bits", ("a whole number, at least 1 and at most 64", lambda v: whole(v, 1, 64))),
    ("frame.n_interleave", COUNT),
    ("spread.depth_ppm", ABOVE_0),
    ("spread.max_slope_ppm_per_us", ABOVE_0),
    ("spread.rate_khz", ("a list of two numbers above 0", lambda v: isinstance(v, list) and len(v) == 2 and all(number(x) for x in v))),
    ("read.usb_rx_random_jitter_ps_rms.value", AT_LEAST_0),
]
RATE_KEYS = [
    ("line_rate_gbps", ABOVE_0),
    ("receiver.rotator_step_ui", ABOVE_0),
    ("receiver.random_ui_rms", AT_LEAST_0),
]


def check_targets(targets, rate, run):
    """What check 3b and the setting's check read of spec/targets.json, read whole, before anything is run (GM9, the
    lead's section C, after the verifier WM8 found that a figure there of the right kind and 0 stopped check 3b on a
    division by 0): each figure of its kind and range, and what 3b's arithmetic makes of them finite and inside
    its range. rate is gate_choices.check_3b.rate, a rate of the file; run is check 3b's runs. Returns refusals."""
    where = "spec/targets.json"
    bad = held_to(targets, TARGET_KEYS, where)
    r = targets["rates"][rate]
    if not isinstance(r, dict):
        return bad + ["the gate's file %s: rate '%s' is %s; it must be an object" % (where, shown(rate)[:40], shown(json.dumps(r))[:60])]
    bad += [b.replace("the gate's file %s" % where, "the gate's file %s, rate '%s'" % (where, shown(rate)[:40]), 1)
            for b in held_to(r, RATE_KEYS, where)]
    if bad:
        return bad
    sp = targets["spread"]
    ui_ps = 1000.0 / r["line_rate_gbps"]
    ui_s = ui_ps * 1e-12
    w = "the gate's file %s:" % where
    if not (math.isfinite(ui_ps) and ui_s > 0):
        return ["%s rate '%s' has a line_rate_gbps of %g, whose bit time is not a finite number of seconds above 0" % (w, shown(rate)[:40], r["line_rate_gbps"])]
    for khz in sp["rate_khz"]:
        cycles = khz * 1e3 * ui_s                 # (a spread's cycles a bit time)
        if not cycles < 0.5:
            bad.append("%s 'spread.rate_khz' holds %g kHz, not under half the bit rate of rate '%s': bit times cannot carry such a spread"
                       % (w, khz, shown(rate)[:40]))
        elif not (cycles > 0 and math.isfinite(1.0 / cycles)):
            bad.append("%s 'spread.rate_khz' holds %g kHz, whose period at rate '%s' is not a finite number of bit times: check 3b "
                       "folds its error over that period" % (w, khz, shown(rate)[:40]))
    ramp = sp["depth_ppm"] / sp["max_slope_ppm_per_us"] * 1e-6 * sp["rate_khz"][1] * 1e3
    if not 0 < ramp < 0.5:
        bad.append("%s 'spread.depth_ppm' over 'spread.max_slope_ppm_per_us' gives a ramp of %g of a period at %g kHz; check 3b's ramps "
                   "need one above 0 and under half a period" % (w, ramp, sp["rate_khz"][1]))
    if not math.isfinite(sp["depth_ppm"] * run):        # (3b sums the spread in ppm over a run, then scales it)
        bad.append("%s 'spread.depth_ppm', %g ppm, over check 3b's runs of %d UI makes a phase that is not a finite number" % (w, sp["depth_ppm"], run))
    incoming_ui = targets["read"]["usb_rx_random_jitter_ps_rms"]["value"] / ui_ps
    assumed = math.hypot(incoming_ui, r["receiver"]["random_ui_rms"])
    if not (math.isfinite(assumed) and assumed > 0):
        bad.append("%s the incoming jitter in UI at rate '%s' with the receiver's own is %g; check 3b gives it to the model and "
                   "divides by it, so it must be a finite number above 0" % (w, shown(rate)[:40], assumed))
    return bad


def tolerance_run(f_hz, ui_s, ch):
    """The length of check 1b's run at f_hz (as tolerance() makes it), in bit times, as a float."""
    if not f_hz * ui_s > 0:
        return math.inf
    per = 1.0 / (f_hz * ui_s)
    settle = ch["settle_periods"] * per
    settle = max(ch["settle_ui_at_least"], math.ceil(settle) if math.isfinite(settle) else math.inf)
    return settle + max(ch["periods_measured"] * per, ch["ui_measured_at_least"])


def check_together(auth, lines, targets=None):
    """authority.json with pass_lines.M (GM8, the lead's section C): what check 3c's arithmetic needs of the two; with
    targets (spec/targets.json, read by check_targets), what check 3b's lines need of the two (GM9)."""
    c, g = lines["control_step_per_word"], auth["gate_choices"]
    where = "the gate's files model/gate/authority.json and spec/targets.json together"
    bad = []
    if g["check_3c"]["ui_a_run"] <= c["word_ui"]:
        bad.append("%s: 'gate_choices.check_3c.ui_a_run', %d UI, holds no whole span of check 3c's update of %d UI "
                   "(pass_lines.M.control_step_per_word.word_ui): the step limit reads such spans" % (where, g["check_3c"]["ui_a_run"], c["word_ui"]))
    for key in ("must_hold_ppm", "must_lose_ppm"):            # check 3c's stimulus (GM8b)
        if not math.isfinite(abs(c[key]) * 1e-6 * g["check_3c"]["ui_a_run"]):
            bad.append("%s: pass_lines.M.control_step_per_word.%s, %g ppm, over check 3c's runs of %d UI makes a phase that is not a "
                       "finite number" % (where, key, c[key], g["check_3c"]["ui_a_run"]))
    dec = g["control_loop"]["decimation"]
    if dec["kind"] == "vote" and c["word_ui"] % dec["group_ui"]:
        bad.append("%s: 'gate_choices.control_loop.decimation', a vote over %d UI, does not divide check 3c's word of %d UI "
                   "(pass_lines.M.control_step_per_word.word_ui)" % (where, dec["group_ui"], c["word_ui"]))
    if targets is not None:                   # check 3b's two lines composed of the budget's allotments (GM9)
        step = targets["rates"][g["check_3b"]["rate"]]["receiver"]["rotator_step_ui"]
        worst = 0.5 * (step + 2 * lines["tracking_error_ui_peak"] + lines["loop_dither_ui_pp"])
        if not math.isfinite(worst):
            bad.append("%s: check 3b's line for the worst error, half of the rotator step of rate '%s', twice "
                       "pass_lines.M.tracking_error_ui_peak and pass_lines.M.loop_dither_ui_pp, is not a finite number"
                       % (where, shown(g["check_3b"]["rate"])[:40]))
    return bad


def check_reading(reading, name, auth):
    """One reading of the paper's Fig. 17, read whole: a curve, with points, for each of the paper's settings."""
    where = "model/gate/%s" % shown(name)
    keys = [("curves.%s.points" % s["name"], READING_POINT) for s in auth["paper_loop"]["settings"]]
    bad = held_to(reading, keys, where)
    if bad:
        return bad
    ui_s, ch = auth["paper_loop"]["ui_ps"] * 1e-12, auth["gate_choices"]["tolerance"]
    for s in auth["paper_loop"]["settings"]:          # check 1b runs at each point's frequency (GM8, the lead's section C)
        for p in reading["curves"][s["name"]]["points"]:
            if not p["f_khz"] * 1e3 * ui_s < 0.5:          # (GM8b)
                bad.append("the gate's file %s: 'curves.%s.points' has a point at %g kHz, not under half the bit rate of paper_loop.ui_ps: "
                           "bit times cannot carry such a tone" % (where, shown(s["name"]), p["f_khz"]))
            elif not tolerance_run(p["f_khz"] * 1e3, ui_s, ch) <= MOST_UI:
                bad.append("the gate's file %s: 'curves.%s.points' has a point at %g kHz, where check 1b's run would be longer than the "
                           "%d UI the gate gives a model" % (where, shown(s["name"]), p["f_khz"], MOST_UI))
    return bad


def plain(value):
    """numpy's own number types, for JSON."""
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError("the gate's config holds a %s, which cannot be sent to the model" % type(value).__name__)


def keep_out():
    """Close this process to other processes of the same user, where the system has a way to: on Linux,
    prctl(PR_SET_DUMPABLE, 0), after which another process that is not root can no longer open this one's files
    under /proc or read its memory. Without it a model's process opened /proc/<the gate>/fd/1 and wrote a line
    into the gate's own output with no mark in front (measured in the image, 2026-12-09). Elsewhere there is
    no /proc and nothing is done. A gate that cannot do this on Linux does not run."""
    if not sys.platform.startswith("linux"):
        return "not Linux: there is no /proc to close"
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(4, 0, 0, 0, 0) != 0:       # 4 is PR_SET_DUMPABLE
        raise SystemExit("the gate could not close its own process to others (prctl failed, errno %d)" % ctypes.get_errno())
    return "closed to other processes (prctl)"


NOT_AN_ANSWER = "the model's process wrote something that is not an answer on the gate's pipe for answers (%s)"


def returned(got):
    """What the gate says of a model whose simulate() returned something other than a dict (GM8, the lead's section E:
    until then None was told as "the model raised TypeError", and the model had raised nothing)."""
    return ("the model's simulate() returned %s; it must return a dict holding 'phase_out_ui' and 'freq_ppm'"
            % ("nothing (None)" if got == "NoneType" else "a %s" % shown(str(got))[:40]))


def told(head):
    """The error a model's process reports, as it may be printed: the text is the model's, so it is escaped and cut.
    (head_fault() has held that it is text.)"""
    return shown(head["error"])[:400]


def head_fault(head):
    """What is wrong with the head of an answer, as the gate says it, or None. The heads child.py sends are
    {"ok": true} (loaded), {"ok": true, "shapes": {...}} (a result), and {"ok": false} with exactly one of "error",
    "returned" or "refused", which is text. Anything else did not come from child.py as written, and is not an
    answer (GM9, after the verifier WM8: a head {} or {"ok": false} was told "the model raised None")."""
    if not isinstance(head, dict):
        return "a head that is not an object"
    if not isinstance(head.get("ok"), bool):
        return "a head with no 'ok' of true or false"
    if head["ok"]:
        return None
    causes = [k for k in ("error", "returned", "refused") if k in head]
    if len(causes) != 1:
        return "a head that says the call failed and gives %s" % ("no cause" if not causes else "more than one cause")
    if not isinstance(head[causes[0]], str):
        return "a head whose '%s' is not text" % causes[0]
    return None


def shape_fault(shape):
    """What is wrong with a shape an answer gives, as the gate says it, or None. Each side is a whole number from 0 to
    2 * MOST_UI, and so is the count of all its entries (GM9, after the verifier WM8: a shape of [40000000,
    40000000] passed side by side and stopped the gate on a MemoryError)."""
    if not (isinstance(shape, list) and all(isinstance(s, int) and not isinstance(s, bool) and 0 <= s <= 2 * MOST_UI for s in shape)):
        return "a shape that is not one"
    count = 1
    for s in shape:
        count *= s
    if count > 2 * MOST_UI:
        return "a shape of %d entries, more than the %d the gate reads" % (count, 2 * MOST_UI)
    return None


# Every model process the gate has started, so that the group of each is ended on every way out of the gate
# (GM9, after the verifier WM8: an error no handler of Child caught ended the gate with a model's process alive).
STARTED = []


def end_groups():
    """Kill (SIGKILL) the process group of every model process the gate started: the model's process and whatever
    it started and left in its group. Called once, by guarded(), on every way out of the gate Python sees."""
    for child in STARTED:
        child.end_group()


class Stopped(BaseException):
    """A signal the gate catches, as an exception (not an Exception: no handler of the gate's may take it)."""

    def __init__(self, signum):
        BaseException.__init__(self, signum)
        self.signum = signum


# The signals whose default is to end a process, and which a process can catch. SIGKILL and SIGSTOP cannot be
# caught; SIGSEGV, SIGBUS, SIGILL and SIGFPE are left to their default, because one raised by a fault of the gate's
# own process cannot be handled in Python (README).
CAUGHT_NAMES = ("SIGHUP", "SIGINT", "SIGQUIT", "SIGTRAP", "SIGABRT", "SIGUSR1", "SIGUSR2", "SIGALRM", "SIGTERM", "SIGSTKFLT",
                "SIGXCPU", "SIGXFSZ", "SIGVTALRM", "SIGPROF", "SIGIO", "SIGPWR", "SIGSYS")
CAUGHT = []


def on_signal(signum, frame):
    """The first signal caught: every caught signal is ignored from now on, so that the ending is not cut short."""
    for s in CAUGHT:
        signal.signal(s, signal.SIG_IGN)
    raise Stopped(signum)


def catch_signals():
    """Turn each signal the gate can catch into Stopped, on Linux. Returns the signals caught."""
    if not sys.platform.startswith("linux"):
        return []
    sigs = [getattr(signal, n) for n in CAUGHT_NAMES if hasattr(signal, n)]
    sigs += list(range(signal.SIGRTMIN, signal.SIGRTMAX + 1))
    for s in sorted(set(sigs)):
        try:
            signal.signal(s, on_signal)
        except (OSError, ValueError, RuntimeError):
            continue
        CAUGHT.append(s)
    return CAUGHT


def signal_name(signum):
    try:
        return signal.Signals(signum).name
    except ValueError:
        return "signal %d" % signum


def shown(line):
    """A line a model printed, as it is shown: every character that is not printable, and every character that
    some reader takes for the end of a line, written out as an escape. A carriage return or a line separator
    inside the line would otherwise put what follows it at the start of a line of its own, without the mark."""
    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in line)


class Child(object):
    """The model under test, in a process of its own (model/gate/child.py says why and how they talk).
    Nothing the model's process prints is read as a result: its two arrays come back on a pipe of their own,
    and whatever it prints is shown with 'model said:' in front."""

    SHOWN = 8       # lines of the model's own printing that are shown
    LONGEST = 1 << 20          # the longest head of an answer the gate reads, in bytes (child.py's are under 200)

    def __init__(self, path):
        self.path = path
        self.said = []
        # (GM8, the lead's section F3: the child leads a process group of its own, and the whole group is killed at
        # close(), so a process the model starts and leaves behind ends with the gate; one that leaves the group on
        # purpose does not: README)
        self.more = 0
        # (GM9: the signals the gate catches are blocked from the start of the process to its being recorded, so that
        # no way out falls between; child.py unblocks them in its own process at once)
        mask = signal.pthread_sigmask(signal.SIG_BLOCK, CAUGHT) if CAUGHT else None
        try:
            self.proc = subprocess.Popen([sys.executable, "-I", "-B", os.path.join(HERE, "child.py"), os.path.abspath(path)],
                                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                         **({"start_new_session": True} if hasattr(os, "killpg") else {}))
            STARTED.append(self)
        finally:
            if mask is not None:
                signal.pthread_sigmask(signal.SIG_SETMASK, mask)
        self.listener = threading.Thread(target=self.listen, daemon=True)
        self.listener.start()
        head = self.answer()
        if not head["ok"] and "error" not in head:
            self.close()
            raise SystemExit(NOT_AN_ANSWER % "a head that child.py does not send at loading")
        if not head["ok"]:
            self.close()
            raise SystemExit("%s did not load as a model: %s" % (shown(path), told(head)))

    WIDEST = 4096       # the longest piece of a line the model prints that is kept; a longer line is kept in pieces

    def listen(self):
        """The model's printing: its first SHOWN lines kept, each cut at WIDEST bytes, and the rest counted (GM9,
        after the verifier WM8: until then every line was kept, without bound)."""
        while True:
            line = self.proc.stderr.readline(self.WIDEST)
            if not line:
                return
            if len(self.said) < self.SHOWN:
                self.said.append(line.decode("utf-8", "replace").rstrip())
            else:
                self.more += 1

    def end_group(self):
        """Kill the model's process group (SIGKILL): the model's process and whatever it started and left in it."""
        if hasattr(os, "killpg"):
            try:
                os.killpg(self.proc.pid, 9)        # (SIGKILL)
            except OSError:
                pass                               # (none is left)

    def ended(self):
        """Why the answer pipe closed before an answer, as far as the gate can see: the process's end, if it ends
        within 2 s, or that it closed the pipe and lives on (GM9, after the verifier WM8: until then always "it
        exited, or it crashed")."""
        try:
            code = self.proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            return "the model's process closed the gate's pipe for answers before it answered, and did not end"
        how = "it exited with code %d" % code if code >= 0 else "it was ended by %s" % signal_name(-code)
        return "the model's process ended before it answered (%s)" % how

    def take(self, n):
        """n bytes from the answer pipe. On Linux the pipe is read as it fills, and once the model's process has ended
        a second passes with nothing more on it is the end (GM9, after the verifier WM8: a process the model left
        behind held the pipe open, and the gate waited on it after the model's process had ended)."""
        if not sys.platform.startswith("linux"):
            data = self.proc.stdout.read(n)
        else:
            fd, data, got = self.proc.stdout.fileno(), bytearray(n), 0
            view = memoryview(data)
            while got < n:
                if not select.select([fd], [], [], 1.0)[0]:
                    if self.proc.poll() is not None:
                        break
                    continue
                part = os.readv(fd, [view[got:got + min(n - got, 1 << 20)]])
                if not part:
                    break
                got += part
            view.release()
            if got != n:
                data = data[:got]
        if len(data) != n:
            why = self.ended()
            self.close()
            raise SystemExit(why)
        return data

    def answer(self):
        size = struct.unpack("<I", self.take(4))[0]
        if size > self.LONGEST:
            self.close()
            raise SystemExit(NOT_AN_ANSWER % ("a head of %d bytes" % size))
        try:
            head = json.loads(self.take(size).decode("utf-8"))
        except RecursionError:
            self.close()
            raise SystemExit(NOT_AN_ANSWER % "a head nested too deeply to read")
        except ValueError as e:
            self.close()
            raise SystemExit(NOT_AN_ANSWER % ("%s" % type(e).__name__))
        why = head_fault(head)
        if why:
            self.close()
            raise SystemExit(NOT_AN_ANSWER % why)
        return head

    def simulate(self, config, phase_in, seed):
        x = np.ascontiguousarray(phase_in, dtype="<f8")
        if x.ndim != 1:
            raise SystemExit("the gate gives the model a phase of one dimension")
        head = json.dumps({"config": config, "seed": int(seed), "n": int(x.size)}, default=plain).encode("utf-8")
        try:
            self.proc.stdin.write(struct.pack("<I", len(head)) + head + x.tobytes())
            self.proc.stdin.flush()
        except (OSError, ValueError):
            why = self.ended()
            self.close()
            raise SystemExit(why)
        head = self.answer()
        if "refused" in head:
            self.close()
            raise SystemExit("the gate refused the model's result: %s" % shown(head["refused"])[:300])
        if "returned" in head:
            self.close()
            raise SystemExit(returned(head["returned"]))
        if not head["ok"]:
            self.close()
            raise SystemExit("the model raised %s" % told(head))
        out = {}
        shapes = head.get("shapes")
        if not isinstance(shapes, dict):
            self.close()
            raise SystemExit(NOT_AN_ANSWER % "no shapes")
        for key in ("phase_out_ui", "freq_ppm"):
            shape = shapes.get(key)
            if shape is None:
                continue
            why = shape_fault(shape)
            if why:
                self.close()
                raise SystemExit(NOT_AN_ANSWER % why)
            count = 1
            for s in shape:
                count *= s
            out[key] = np.frombuffer(self.take(8 * count), dtype="<f8").astype(np.float64).reshape(shape)
        return out

    def close(self):
        """End the model's process and show what it printed. Called before the verdict, so that the verdict is last.
        The model's process is given up to 10 s to end once its requests are closed, and is then killed; its group
        is killed by end_groups() alone, on every way out of the gate (GM9). What the model printed is read for up
        to 1 s more: a process left in its group may hold the pipe it prints on open."""
        if self.proc.poll() is None:
            try:
                self.proc.stdin.close()
            except OSError:
                pass
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
        self.listener.join(timeout=1)
        said, self.said = self.said, []
        more, self.more = self.more, 0
        for line in said[:self.SHOWN]:
            say(None, None, "        model said: %s" % line)
        if more:
            say(None, None, "        model said: (%d more lines)" % more)


class Model(object):
    """The model under test, with the contract checked on every call."""

    def __init__(self, mod):
        self.mod = mod
        self.ui_run = 0

    def run(self, config, phase_in, seed):
        out = self.mod.simulate(dict(config), phase_in, seed)
        self.ui_run += phase_in.size
        if not isinstance(out, dict):
            raise SystemExit(returned(type(out).__name__))
        for key in ("phase_out_ui", "freq_ppm"):
            if key not in out:
                raise SystemExit("the model's result has no '%s'" % key)
            why = refusal(key, out[key])
            if why:
                raise SystemExit(why)
            arr = np.asarray(out[key], dtype=np.float64)
            if arr.shape != phase_in.shape:
                raise SystemExit("the model's '%s' has %s entries for %s UI" % (key, arr.shape, phase_in.shape))
            if not np.all(np.isfinite(arr)):
                raise SystemExit("the model's '%s' is not finite everywhere" % key)
        return np.asarray(out["phase_out_ui"], dtype=np.float64), np.asarray(out["freq_ppm"], dtype=np.float64)


# ------------------------------------------------------------------ measurements

def gain_at(model, config, f_hz, ui_s, amp_ui, n_ui, seed, settle):
    """|recovered / incoming| at one frequency, from a run with the tone and a run with it inverted."""
    per = 1.0 / (f_hz * ui_s)
    cycles = whole_periods(n_ui, settle, f_hz, ui_s)
    m = int(round(cycles * per))
    k = np.arange(settle + m)
    x = amp_ui * np.sin(2 * np.pi * f_hz * ui_s * k)
    w = np.exp(-2j * np.pi * f_hz * ui_s * k[settle:])
    yp, _ = model.run(config, x, seed)
    ym, _ = model.run(config, -x, seed)
    return abs(np.dot((yp - ym)[settle:], w)) / abs(np.dot(2 * x[settle:], w))


def peak_and_bandwidth(freqs, mag):
    """Peaking in dB (a parabola through the top three points) and the first -3.01 dB crossing above the peak."""
    return peak_and_bandwidth_db(freqs, 20 * np.log10(mag))


def peak_and_bandwidth_db(freqs, db):
    """peak_and_bandwidth on gains already in dB (GM9: so that a test can give a gain of exactly -3.0103 dB)."""
    lf = np.log10(freqs)
    i = int(np.argmax(db))
    if 0 < i < len(db) - 1:
        a, b, c = db[i - 1], db[i], db[i + 1]
        den = a - 2 * b + c
        off = 0.5 * (a - c) / den if den != 0 else 0.0
        peak = b - 0.25 * (a - c) * off
    else:
        peak = db[i]
    if not np.all(np.isfinite(db)):
        return float(peak), float("nan")
    for j in range(i, len(db) - 1):
        if db[j] >= -3.0103 > db[j + 1]:
            t = (db[j] + 3.0103) / (db[j] - db[j + 1])
            return float(peak), float(10 ** (lf[j] + t * (lf[j + 1] - lf[j])))
    # No crossing: either the gain never falls under -3 dB above its highest point inside the sweep, or it is under
    # -3 dB at every point of the sweep, its first too, and no bandwidth lies inside it (GM7, after the verifier WM6:
    # until then both were said to be the first). above_sweep() says which; the verdict is a FAIL either way.
    return float(peak), NoCrossing("under" if db.max() < -3.0103 else "above", float(db.max()), float(freqs[0]))


class NoCrossing(float):
    """A bandwidth that is not a number because the sweep has no 3 dB crossing, with why: 'above' (the gain never
    falls 3 dB inside the sweep) or 'under' (it is 3 dB down at every point). A plain not-a-number has no cause."""

    def __new__(cls, cause, top_db, first_hz):
        self = float.__new__(cls, "nan")
        self.cause, self.top_db, self.first_hz = cause, top_db, first_hz
        return self


def transfer(model, config, ui_s, seed, ch):
    """Peaking and bandwidth from a swept tone; ch is gate_choices.transfer of authority.json."""
    freqs = np.geomspace(ch["from_hz"], ch["to_hz"], ch["points"])
    mag = np.array([gain_at(model, config, f, ui_s, ch["tone_ui_peak"], ch["ui_a_run"], seed + i, ch["settle_ui"]) for i, f in enumerate(freqs)])
    return peak_and_bandwidth(freqs, mag)


def ber_of(err_ui, sigma, dens, bins):
    """Bit error ratio of a sampler half a UI from the tracked edge. The tracking error comes from the run;
    the random jitter of each edge is put on top as the Gaussian it is, so 1e-10 needs no 1e10 bits."""
    lo, hi = float(err_ui.min()), float(err_ui.max())
    if hi - lo < 1e-12:
        hi = lo + 1e-12
    h, edges = np.histogram(err_ui, bins=bins, range=(lo, hi))
    c = 0.5 * (edges[:-1] + edges[1:])
    tot = 0.0
    r2 = math.sqrt(2.0)
    for n, e in zip(h, c):
        if n:
            tot += n * (0.5 * math.erfc((0.5 - e) / sigma / r2) + 0.5 * math.erfc((0.5 + e) / sigma / r2))
    return dens * tot / err_ui.size


def tolerance(model, config, f_hz, ui_s, target, ch):
    """The largest peak-to-peak sinusoidal jitter at f that keeps the bit error ratio at or under the target.
    ch is gate_choices.tolerance of authority.json. The tone is brought in smoothly over the settling time,
    which is at least a stated number of its periods, so that the gate's own start is not what is counted.
    A result at either edge of the search is not a measurement."""
    per = 1.0 / (f_hz * ui_s)
    settle = int(max(ch["settle_ui_at_least"], math.ceil(ch["settle_periods"] * per)))     # (check_reading holds the run under MOST_UI)
    n = settle + int(max(ch["periods_measured"] * per, ch["ui_measured_at_least"]))
    k = np.arange(n)
    rise = np.where(k < settle, 0.5 - 0.5 * np.cos(np.pi * k / settle), 1.0)
    s = rise * np.sin(2 * np.pi * f_hz * ui_s * k)
    sigma, dens = config["random_jitter_ui_rms"], config["transition_density"]

    def bad(pp):
        x = 0.5 * pp * s
        y, _ = model.run(config, x, ch["seed"])
        return ber_of((x - y)[settle:], sigma, dens, ch["histogram_bins"]) > target
    lo, hi = ch["search_ui_pp"]
    if bad(lo):
        return lo
    if not bad(hi):
        return hi
    for _ in range(ch["halvings"]):
        mid = math.sqrt(lo * hi)
        if bad(mid):
            hi = mid
        else:
            lo = mid
    return math.sqrt(lo * hi)


def spread_ppm(n_ui, ui_s, depth_ppm, rate_hz, slope_ppm_per_us=None):
    """Down-spread, 0 to -depth and back once a period: a triangle, or ramps at the given slope with flats between."""
    ph = (np.arange(n_ui) * ui_s * rate_hz) % 1.0
    tri = np.where(ph < 0.5, 2 * ph, 2 * (1 - ph))
    if slope_ppm_per_us is None:
        return -depth_ppm * tri
    ramp = (depth_ppm / slope_ppm_per_us) * 1e-6 * rate_hz        # the share of a period one ramp takes
    if ramp >= 0.5:
        raise SystemExit("the slope limit cannot reach the depth in half a period")
    return -depth_ppm * np.clip((tri - (0.5 - ramp)) / (2 * ramp) + 0.5, 0.0, 1.0)


def follow(x, y, ui_s, rate_hz, skip_periods, bins):
    """Split the error into the part that repeats with the spread and the rest. With nothing of the run left after
    the skipped periods, every figure is not a number, and 3b's line says it could not read the error (GM9: the
    reading refuses such a skip first; until then numpy stopped the gate on an empty array)."""
    per = 1.0 / (rate_hz * ui_s)
    k0 = skip_periods * per
    if not (math.isfinite(k0) and int(k0) < x.size):
        return {"systematic": math.nan, "worst": math.nan, "pp": math.nan}
    k0 = int(k0)
    e = (x - y)[k0:]
    idx = ((np.arange(k0, x.size) % per) / per * bins).astype(int) % bins
    s = np.bincount(idx, weights=e, minlength=bins) / np.maximum(np.bincount(idx, minlength=bins), 1)
    return {"systematic": float(np.abs(s).max()), "worst": float(np.abs(e).max()), "pp": float(e.max() - e.min())}


def counted_from(n, auth):
    """Where the part of a run that checks 2, 3a and 3c count begins: gate_choices.counted_from_share_of_run."""
    return int(n * auth["gate_choices"]["counted_from_share_of_run"])


def readable(figures):
    """True if every figure follow() gave is a finite number. A line of 3b is failed on any that is not."""
    return all(math.isfinite(v) for v in figures.values())


def setting_named(auth, name):
    """One of the paper's settings, by the name gate_choices gives. A name that is not exactly one setting stops the gate."""
    found = [s for s in auth["paper_loop"]["settings"] if s["name"] == name]
    if len(found) != 1:
        raise SystemExit("gate_choices names the setting '%s', which is not one of the paper's" % shown(str(name)))
    return found[0]


def steps_moved(y, upd, steps_per_ui):
    """The most the recovered phase moves over any span of upd UI, every move counted whatever its sign, in
    rotator steps: max over i of the sum of |y[j + 1] - y[j]| for j from i to i + upd - 1, times the steps per
    UI. A code that changes at most once in any upd UI makes one move in each such span, wherever on the grid
    its updates fall, and the sum is that move; a code that changes more often is held to all its moves, so
    one that steps up and back down inside a span is not taken for one that stood still. (Until 2026-12-10 this
    was the net move |y[i + upd] - y[i]|, in which an up and a down cancelled: the verifier WM3 found that.)"""
    if y.size <= upd:
        return 0.0
    d = np.abs(np.diff(y))
    m = d.size - upd + 1                     # the spans of upd moves
    span = d[0:m].copy()
    for k in range(1, upd):
        span += d[k:k + m]
    return float(span.max()) * steps_per_ui


def step_line(moved, limit, upd, steps_per_ui, runs, auth, where):
    """The step limit's verdict and its words. moved is steps_moved's largest over the runs."""
    slack = auth["gate_choices"]["step_limit_slack_steps"]
    good = moved <= limit + slack          # (a sum that is not a number is never at most the limit)
    return good, ("the code's step limit: over any %d UI (one update) the recovered phase's moves, each counted whatever its sign, came to at most %.6f steps of 1/%g UI in the %d runs of this check%s; "
                  "the setting allows %g (max_steps_per_update), and %g of a step for the arithmetic"
                  % (upd, moved, steps_per_ui, runs, where, limit, slack))


# ------------------------------------------------------------------ the checks

def check_1a(model, auth, lines):
    """Peaking and bandwidth of the paper's loop, measured by a swept tone, against the paper's three pairs."""
    loop = auth["paper_loop"]
    ch = auth["gate_choices"]["transfer"]
    ui_s = loop["ui_ps"] * 1e-12
    for i, st in enumerate(loop["settings"]):
        cfg = dict(loop["config"], freq_gain=st["freq_gain"])
        pk, bw = transfer(model, cfg, ui_s, ch["seed_1a"]["first"] + ch["seed_1a"]["per_setting"] * i, ch)
        if above_sweep("1a", st["name"], pk, bw, ch, "a match of the paper's"):
            continue
        if unread("1a", st["name"], [("the peaking", pk), ("the bandwidth", bw)]):
            continue
        d_db = pk - st["peaking_db"]
        d_bw = 100.0 * (bw / 1e6 / st["bandwidth_mhz"] - 1.0)
        good = abs(d_db) <= lines["transfer_peaking_within_db"] and abs(d_bw) <= lines["transfer_bandwidth_within_percent"]
        say("PASS" if good else "FAIL", "1a", "%s: peaking %.2f dB (paper %.1f, off %+.2f, line %.1f); bandwidth %.3f MHz (paper %.1f, off %+.1f %%, line %.0f %%)"
            % (st["name"], pk, st["peaking_db"], d_db, lines["transfer_peaking_within_db"], bw / 1e6, st["bandwidth_mhz"], d_bw,
               lines["transfer_bandwidth_within_percent"]))


def read_readings(auth):
    return [(name, read_json(os.path.join(HERE, name))) for name in auth["jitter_tolerance"]["readings"]]


def check_1b(model, auth, lines, readings=None):
    """Jitter tolerance against the paper's measured figure, both readings, above the loop's bandwidth.
    The gate reads the readings before the model's process exists and hands them in."""
    loop = auth["paper_loop"]
    ui_s = loop["ui_ps"] * 1e-12
    jt = auth["jitter_tolerance"]
    ch = auth["gate_choices"]["tolerance"]
    edges = tuple(ch["search_ui_pp"])
    if readings is None:
        readings = read_readings(auth)
    factor = lines["jitter_tolerance_within_factor"]
    for st in loop["settings"]:
        cfg = dict(loop["config"], freq_gain=st["freq_gain"])
        pts = [r["curves"][st["name"]]["points"] for _, r in readings]
        n = len(pts[0])
        if any(len(p) != n for p in pts):
            say("FAIL", "1b", "%s: the readings do not have the same number of points" % st["name"])
            continue
        below = []
        gated = hidden = 0
        for j in range(n):
            f_khz = sum(p[j]["f_khz"] for p in pts) / len(pts)
            paper = [p[j]["jtol_ui_pp"] for p in pts]
            unseen = all(p[j].get("unclear") for p in pts)
            mine = tolerance(model, cfg, f_khz * 1e3, ui_s, jt["bit_error_ratio"], ch)
            ratios = [mine / v for v in paper]
            if unread("1b", "%s at %.0f kHz" % (st["name"], f_khz), [("the tolerance", mine)]):
                continue
            if f_khz * 1e-3 <= st["bandwidth_mhz"]:
                below.append("%.0f kHz %.2f" % (f_khz, ratios[0]))
                continue
            spread_r = max(paper) / min(paper)
            text = "%s at %.0f kHz: model %.3f UI; paper %s UI (two readings%s); model/paper %s; line: within a factor of %.0f" % (
                st["name"], f_khz, mine, " and ".join("%.3f" % v for v in paper),
                "; the marker is hidden under another curve in both, so each is an inference" if unseen else "",
                " and ".join("%.2f" % r for r in ratios), factor)
            if mine in edges:
                say("FAIL", "1b", text + ". The model's figure is the edge of the search (%.2f to %.0f UI), so it is not a measurement" % edges)
                continue
            hidden += 1 if unseen else 0
            gated += 1
            if spread_r > factor:
                say("NO PASS", "1b", text + ". The two readings differ by a factor of %.2f, so this point carries no pass" % spread_r)
            elif all(1.0 / factor <= r <= factor for r in ratios):
                say("PASS", "1b", text)
            else:
                say("FAIL", "1b", text)
        say("report", "1b", "%s: %d points above the bandwidth carry the line, %d of them on a marker neither reader could see. "
            "Below the bandwidth, model/paper by the first reading, no line: %s" % (st["name"], gated, hidden, "; ".join(below)))


def above_sweep(name, what, pk, bw, ch, cannot):
    """A finite peaking with a bandwidth that is not a number: peak_and_bandwidth found no fall of the gain below
    -3 dB above its peak inside the sweep, so the bandwidth lies above the sweep's top. The line is failed, since
    the gate measured no bandwidth, and says why (the lead's decision E6, 2026-12-10: in 1c the gate cannot count
    such a bandwidth as the miss it would be). Returns True when it has said so."""
    cause = getattr(bw, "cause", None)
    if not (math.isfinite(pk) and isinstance(bw, float) and math.isnan(bw)) or cause is None:
        return False
    if cause == "above":
        say("FAIL", name, "%s: peaking %.2f dB, and the gain does not fall 3 dB inside the sweep: the bandwidth lies above the sweep's top "
            "(%.1f MHz), which the gate cannot measure, so it cannot count it as %s; this line is failed"
            % (what, pk, ch["to_hz"] / 1e6, cannot))
    else:
        say("FAIL", name, "%s: the gain is 3 dB down or more at every point of the sweep, its first (%.2f MHz) too (its highest point is "
            "%.2f dB): no bandwidth lies inside the sweep, which the gate cannot measure, so it cannot count it as %s; this line is failed"
            % (what, bw.first_hz / 1e6, bw.top_db, cannot))
    return True


def check_1c(model, auth, lines):
    """Control: with the latency doubled the model must miss the paper's pair."""
    loop = auth["paper_loop"]
    own = auth["gate_choices"]["check_1c"]
    st = setting_named(auth, own["setting"])
    cfg = dict(loop["config"], freq_gain=st["freq_gain"], latency_words=own["latency_times"] * loop["config"]["latency_words"])
    ch = auth["gate_choices"]["transfer"]
    pk, bw = transfer(model, cfg, loop["ui_ps"] * 1e-12, ch["seed_1c"], ch)
    if above_sweep("1c", "control, %s" % st["name"], pk, bw, ch, "the miss it would be"):
        return
    if unread("1c", "control, %s" % st["name"], [("the peaking", pk), ("the bandwidth", bw)]):
        return
    d_db = pk - st["peaking_db"]
    d_bw = 100.0 * (bw / 1e6 / st["bandwidth_mhz"] - 1.0)
    missed = abs(d_db) > lines["transfer_peaking_within_db"] or abs(d_bw) > lines["transfer_bandwidth_within_percent"]
    times = "doubled" if own["latency_times"] == 2 else "times %g" % own["latency_times"]
    say("PASS" if missed else "FAIL", "1c", "control, %s with the latency %s: peaking %.2f dB (off %+.2f), bandwidth %.3f MHz (off %+.1f %%); it must miss the lines of 1a, and it %s"
        % (st["name"], times, pk, d_db, bw / 1e6, d_bw, "does" if missed else "does not"))


def mean_vote(err_ui, sigma, dens, group):
    """The mean of one vote (the sign of the sum of a bang-bang detector's outputs over a group of UI) at a
    steady error, by exact count over the group."""
    p = 0.5 * math.erfc(-err_ui / sigma / math.sqrt(2.0))
    dist = {0: 1.0}
    for _ in range(group):
        nxt = {}
        for s, pr in dist.items():
            for ds, q in ((1, dens * p), (-1, dens * (1.0 - p)), (0, 1.0 - dens)):
                nxt[s + ds] = nxt.get(s + ds, 0.0) + pr * q
        dist = nxt
    return sum(pr * (1 if s > 0 else -1 if s < 0 else 0) for s, pr in dist.items())


def steady_error(vote_needed, sigma, dens, group):
    """The steady error at which the mean vote is the one needed."""
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if mean_vote(mid, sigma, dens, group) < vote_needed:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def check_2(model, auth, lines):
    """A check of inputs: the integral path alone saturates at the paper's 972 ppm.

    The frequency trace is the model's own report, so each line also ties it to the recovered phase: in every
    window the phase may move faster than the trace says only by what the proportional path can add, and past
    the limit, where the proportional path carries the rest, the loop must sit at the steady error that takes."""
    loop = auth["paper_loop"]
    ch = auth["gate_choices"]
    cfg = dict(loop["config"], freq_gain=setting_named(auth, ch["check_2"]["setting"])["freq_gain"])
    limit = lines["integral_path_saturates_ppm"]
    tol = lines["integral_path_within_percent"] / 100.0
    W, S = cfg["word_ui"], cfg["dpc_steps_per_ui"]
    group = cfg["decimation"]["group_ui"]
    votes = W // group
    reach = cfg["phase_gain"] * votes / (S * W) * 1e6          # the most the proportional path can add, in ppm
    slack = tol * limit
    held_under, lost_over = ch["held_if_worst_error_under_ui"], ch["lost_if_worst_error_over_ui"]
    n = ch["check_2"]["ui_a_run"]
    k = np.arange(n)
    half = counted_from(n, auth)
    win = ch["check_2"]["window_words"] * W
    nwin = (n - half) // win
    say("report", "2", "the proportional path can add %.1f ppm at most (%d votes a word); the integral path's limit is %.1f ppm" % (reach, votes, limit))
    for ppm in ch["offsets_ppm"]:
        x = ppm * 1e-6 * k
        y, fr = model.run(cfg, x, ch["check_2"]["seed"])
        slope = (y[-1] - y[half]) / (n - 1 - half) * 1e6
        err = (x - y)[half:]
        worst = float(np.abs(err).max())
        trace = float(fr[half:].mean())
        top = float(np.abs(fr).max())
        ys = y[half:half + nwin * win].reshape(nwin, win)
        fs = fr[half:half + nwin * win].reshape(nwin, win)
        gap = (ys[:, -1] - ys[:, 0]) / (win - 1) * 1e6 - fs.mean(axis=1)
        tied = float(np.abs(gap).max()) <= reach + slack
        capped = top <= limit * (1.0 + tol)        # a saturating register never reads past its limit, locked or not
        tie = "phase against trace, window by window: apart by %.1f ppm at most (line %.1f)" % (float(np.abs(gap).max()), reach + slack)
        if unread("2", "input check, offset %+.0f ppm" % ppm, [("the recovered slope", slope), ("the worst error", worst), ("the frequency trace's mean", trace),
                                                               ("its largest", top), ("the phase against the trace", gap), ("the mean error", err.mean())]):
            continue
        if abs(ppm) < limit:
            good = worst < held_under and abs(slope / ppm - 1) <= tol and abs(trace / ppm - 1) <= tol and tied and capped
            want = "holds lock, both the recovered slope and the model's frequency trace read the offset, and the trace never passes %.1f ppm" % limit
            more = ""
        elif abs(ppm) < limit + reach:
            need = (abs(ppm) - limit) / reach          # the mean vote needed, where one is every vote the same way
            want_err = steady_error(need, cfg["random_jitter_ui_rms"], cfg["transition_density"], group)
            mean = float(err.mean())
            off = 100.0 * (abs(mean) / want_err - 1.0)
            good = (worst < held_under and abs(slope / ppm - 1) <= tol and abs(abs(trace) / limit - 1) <= tol and trace * ppm > 0 and tied
                    and capped and mean * ppm > 0 and abs(off) <= lines["steady_error_within_percent"])
            want = "holds lock on the proportional path, with the frequency trace stopped at %.1f ppm (never past it) and the steady error that path needs" % limit
            more = "; steady error %+.4f UI, by exact count %.4f, off %+.1f %% (line %.0f %%)" % (mean, want_err, off, lines["steady_error_within_percent"])
        else:
            good = (worst > lost_over and abs(top / limit - 1) <= tol and tied
                    and limit - reach - slack <= abs(slope) <= limit + reach + slack)
            want = "loses lock, the frequency trace never passes %.1f ppm, and the recovered phase moves no faster than the limit and the proportional path allow" % limit
            more = ""
        say("PASS" if good else "FAIL", "2", "input check, offset %+.0f ppm: recovered slope %.1f ppm, frequency trace mean %.1f ppm and largest %.1f, worst error %.3f UI; %s%s; must: %s"
            % (ppm, slope, trace, top, worst, tie, more, want))


def check_3a(model, auth, lines):
    """A linear loop's settled error under a ramp in frequency against its closed form."""
    loop = auth["paper_loop"]
    ui_s = loop["ui_ps"] * 1e-12
    K = loop["linear"]["loop_gain_per_word"]
    W = loop["config"]["word_ui"]
    ch = auth["gate_choices"]["check_3a"]
    n = ch["ui_a_run"]
    k = np.arange(n, dtype=np.float64)
    slope_ppm_us = auth["gate_choices"]["ramp_ppm_per_us"]
    a_ui = slope_ppm_us * 1e-6 * ui_s / 1e-6                     # change of offset per UI, in UI per UI
    x = 0.5 * a_ui * k * k
    for st in loop["settings"]:
        if st["name"] not in ch["settings"]:
            continue
        cfg = dict(loop["config"], freq_gain=st["freq_gain"], freq_limit_steps_per_word=None,
                   detector=loop["linear"]["detector"], decimation=loop["linear"]["decimation"])
        y, _ = model.run(cfg, x, ch["seed"])
        got = float((x - y)[counted_from(n, auth):].mean())
        if unread("3a", "linear detector, %s" % st["name"], [("the settled error", got)]):
            continue
        want = a_ui * W * W / (K * st["freq_gain"])
        off = 100.0 * (got / want - 1.0)
        good = abs(off) <= lines["ramp_error_within_percent"]
        say("PASS" if good else "FAIL", "3a", "linear detector, %s, ramp of %.0f ppm per microsecond: settled error %.5f UI; closed form %.5f UI; off %+.2f %% (line %.0f %%)"
            % (st["name"], slope_ppm_us, got, want, off, lines["ramp_error_within_percent"]))


BIGGEST = 2 ** 53          # a whole number past this cannot be held exactly as a float, nor tested as one (GM6, after WM5's 10^400)


def whole(v, least=1, most=BIGGEST):
    return isinstance(v, int) and not isinstance(v, bool) and least <= v <= most


def number(v, least=0.0, above=True):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return False
    if isinstance(v, int) and abs(v) > BIGGEST:
        return False
    return math.isfinite(v) and (v > least if above else v >= least)


def decimator(v):
    if not isinstance(v, dict):
        return False
    if v.get("kind") == "boxcar":
        return True
    if v.get("kind") == "vote":
        return whole(v.get("group_ui"))
    if v.get("kind") == "gain":
        return number(v.get("gain"))
    return False


# Every key of a setting that the gate or the one call reads, with what it must be (the lead's decision of
# 2026-12-10, after the verifier WM4 found that a setting without max_steps_per_update was read as one with no
# limit). update_ui may be null (then word_ui); freq_limit_steps_per_word may be null (no limit). Every key must
# be there: a key left out stops check 3b with a FAIL line, as a wrong one does.
SETTING_KEYS = {
    "word_ui": ("a whole number of bit times, at least 1", lambda v: whole(v)),
    "update_ui": ("null or a whole number of bit times, at least 1", lambda v: v is None or whole(v)),
    "latency_words": ("a whole number of words, at least 1", lambda v: whole(v, 1)),
    "dpc_steps_per_ui": ("a whole number of rotator steps a UI, at least 2", lambda v: whole(v, 2)),
    "phase_gain": ("a number above 0", lambda v: number(v)),
    "freq_gain": ("a number above 0", lambda v: number(v)),
    "freq_limit_steps_per_word": ("null or a number above 0", lambda v: v is None or number(v)),
    "max_steps_per_update": ("a whole number of steps, at least 1", lambda v: whole(v)),
    "detector": ("an object with a 'kind'", lambda v: isinstance(v, dict) and "kind" in v),
    "decimation": ("a boxcar, a vote with a whole group_ui, or a gain with a number", decimator),
}


def check_setting(setting, targets, widths, run=None):
    """What a setting may not be. Returns a list of refusals. run: the length of check 3b's runs, if it is to be held."""
    frame = targets["frame"]
    finest = 2 ** frame["rotator_bits"] / float(frame["n_interleave"])     # code steps per UI with a divider of 1
    bad = []
    for key in SETTING_KEYS:
        if key not in setting:
            bad.append("the setting has no '%s'" % key)
    if bad:
        return bad
    for key, (kind, test) in SETTING_KEYS.items():
        if not test(setting[key]):
            bad.append("the setting's '%s' is %s; it must be %s" % (key, shown(json.dumps(setting[key]))[:80], kind))
    if bad:
        return bad
    # What a rotator can be (the lead's decision E5b, 2026-12-10, after the verifier WM5's model ran at 64 steps a UI
    # under a setting that declared 1, and its step line held nothing): the most the code may move at one update is
    # at most one turn's worth of a UI, the code changes at a whole number of updates a word, and a vote's group
    # fits a whole number of times in a word. (The brief asked that the group divide the update; a vote over a
    # whole word with the code moved at every oscillator period is a design the writer can name as honest, so
    # the bound applied is the word's, and the update's is proposed to the lead instead.)
    upd0 = setting["update_ui"] or setting["word_ui"]
    if setting["max_steps_per_update"] > setting["dpc_steps_per_ui"]:
        bad.append("the setting's max_steps_per_update, %d, is more than its dpc_steps_per_ui, %d: more than a UI at one update"
                   % (setting["max_steps_per_update"], setting["dpc_steps_per_ui"]))
    if setting["word_ui"] % upd0:
        bad.append("the setting's update_ui, %d, does not divide its word_ui, %d" % (upd0, setting["word_ui"]))
    if run is not None and run <= upd0:           # (GM8, the lead's section C: the step limit reads whole spans of one update)
        bad.append("the setting's update of %d UI is not shorter than check 3b's runs of %d UI (gate_choices.check_3b.ui_a_run), "
                   "which then hold no whole span of one update for the step limit to read" % (upd0, run))
    if setting["decimation"]["kind"] == "vote" and setting["word_ui"] % setting["decimation"]["group_ui"]:
        bad.append("the setting's decimation, a vote over %d UI, does not divide its word of %d UI" % (setting["decimation"]["group_ui"], setting["word_ui"]))
    if bad:
        return bad
    if setting["detector"].get("kind") != "bang-bang":
        bad.append("the setting's detector is not bang-bang; the spread is followed with the detector the lane has")
    if setting["dpc_steps_per_ui"] > finest:
        bad.append("the setting's rotator has %g steps per UI; spec/targets.json gives the rotator %g at most" % (setting["dpc_steps_per_ui"], finest))
    if setting["word_ui"] not in widths:
        bad.append("the setting's word of %s UI is not a width in spec/interface.json (%s)" % (setting["word_ui"], widths))
    upd = setting.get("update_ui") or setting["word_ui"]
    if upd % frame["n_interleave"]:
        bad.append("the setting changes the code every %s UI; a rotator at the oscillator's frequency can change once per oscillator "
                   "period, which is %d UI here, or a multiple of it [the lead's reading of PLAN D6]" % (upd, frame["n_interleave"]))
    return bad


def seeds_named(seeds):
    if len(seeds) > 2 and list(seeds) == list(range(seeds[0], seeds[0] + len(seeds))):
        return "seeds %d to %d" % (seeds[0], seeds[-1])
    return "seeds " + ", ".join(str(s) for s in seeds)


def check_3b(model, auth, lines, targets, setting, widths):
    """The setting follows the spread stimulus inside the budget: on every seed, at the incoming signal's
    jitter and at the jitter the budget itself assumes at the detector. At the paper's jitter it is reported."""
    refusals = check_setting(setting, targets, widths, auth["gate_choices"]["check_3b"]["ui_a_run"])
    for r in refusals:
        say("FAIL", "3b", r)
    if refusals:
        return
    sp = targets["spread"]
    ch = auth["gate_choices"]["check_3b"]
    rate = targets["rates"][ch["rate"]]           # gate_choices.check_3b.rate: 5 Gb/s, USB, the protocol the stimulus comes from
    ui_ps = 1000.0 / rate["line_rate_gbps"]
    ui_s = ui_ps * 1e-12
    r5 = rate["receiver"]
    step = r5["rotator_step_ui"]
    line_sys = lines["tracking_error_ui_peak"]
    # The two lines composed of the budget's allotments (README, "What the gate rests on"): the worst error is half
    # the sum of the peak-to-peak allotments a tracking loop's error is made of (one rotator step, the tracking
    # error both ways, the dither), and with the spread off the error may span one rotator step and the dither.
    line_worst = 0.5 * (step + 2 * lines["tracking_error_ui_peak"] + lines["loop_dither_ui_pp"])
    line_off = step + lines["loop_dither_ui_pp"]
    n = ch["ui_a_run"]
    seeds = list(ch["seeds"])
    named = seeds_named(seeds)
    incoming = targets["read"]["usb_rx_random_jitter_ps_rms"]["value"] / ui_ps
    assumed = math.hypot(incoming, r5["random_ui_rms"])
    paper = auth["paper_loop"]["config"]["random_jitter_ui_rms"]
    levels = [
        (incoming, "incoming jitter alone, %.4f UI rms" % incoming, True),
        (assumed, "incoming jitter and the receiver's own, %.4f UI rms" % assumed, True),
        (paper, "the paper's jitter, %.4f UI rms, %.1f times what the budget assumes" % (paper, paper / assumed), False),
    ]
    lo_rate, hi_rate = sp["rate_khz"][0] * 1e3, sp["rate_khz"][1] * 1e3
    stimuli = [
        ("ramps at the slope limit of %.0f ppm per microsecond, %.0f kHz" % (sp["max_slope_ppm_per_us"], hi_rate / 1e3),
         np.cumsum(spread_ppm(n, ui_s, sp["depth_ppm"], hi_rate, sp["max_slope_ppm_per_us"])) * 1e-6, hi_rate),
        ("triangle, %.0f kHz" % (lo_rate / 1e3), np.cumsum(spread_ppm(n, ui_s, sp["depth_ppm"], lo_rate)) * 1e-6, lo_rate),
    ]
    still = np.full(n, ch["still_phase_steps"] / setting["dpc_steps_per_ui"])      # spread off: a phase that sits between two codes
    upd = int(setting.get("update_ui") or setting["word_ui"])
    steps = setting["dpc_steps_per_ui"]
    biggest = 0.0            # the largest change of the phase over any span of one update, in UI, in every run
    unstepped = 0.0          # the most a change from one bit time to the next is off a whole number of the declared steps

    def measured(y):         # every sample of every run (GM7, the lead's section D: until then only y[::upd], spread on)
        nonlocal biggest, unstepped
        if y.size > upd:
            biggest = float(np.maximum(biggest, np.abs(y[upd:] - y[:-upd]).max()))
        if y.size > 1:
            d = np.diff(y) * steps
            unstepped = float(np.maximum(unstepped, np.abs(d - np.round(d)).max()))
    moved, runs = 0.0, 0
    unreadable = []          # runs whose figures could not be read, at any level: a FAIL below, at the paper's jitter too

    def outside(flags):
        out = [str(s) for s, good in zip(seeds, flags) if not good]
        return "" if not out else "; outside on seed%s %s" % ("" if len(out) == 1 else "s", ", ".join(out))

    for sigma, label, held in levels:
        cfg = dict(setting, random_jitter_ui_rms=sigma, transition_density=auth["gate_choices"]["transition_density"])
        cfg.pop("about", None)
        tail = "" if held else ". Reported: no line is held at this jitter"

        def mark(good):
            return ("PASS" if good else "FAIL") if held else "report"
        offs = []
        for seed in seeds:
            y0, _ = model.run(cfg, still, seed)
            offs.append(follow(still, y0, ui_s, hi_rate, ch["skip_periods"], ch["bins"]))
            if not readable(offs[-1]):
                unreadable.append("%s, spread off, seed %d" % (label, seed))
            moved, runs = float(np.maximum(moved, steps_moved(y0, upd, steps))), runs + 1
            measured(y0)
        flags = [o["pp"] <= line_off and readable(o) for o in offs]
        say(mark(all(flags)), "3b", "%s, spread off, %s: error %.4f to %.4f UI peak to peak (line %.4f: one rotator step and the dither allotment); inside the line on %d of %d%s%s"
            % (label, named, min(o["pp"] for o in offs), max(o["pp"] for o in offs), line_off, sum(flags), len(seeds), outside(flags), tail))
        for name, x, rate in stimuli:
            ons = []
            for seed in seeds:
                y, _ = model.run(cfg, x, seed)
                ons.append(follow(x, y, ui_s, rate, ch["skip_periods"], ch["bins"]))
                if not readable(ons[-1]):
                    unreadable.append("%s, %s, seed %d" % (label, name, seed))
                moved, runs = float(np.maximum(moved, steps_moved(y, upd, steps))), runs + 1
                measured(y)
            flags = [o["systematic"] <= line_sys and o["worst"] <= line_worst and readable(o) for o in ons]
            say(mark(all(flags)), "3b", "%s, %s, %s: repeating error at most %.4f UI peak (line %.3f); worst error at most %.4f UI (line %.4f); inside both on %d of %d%s%s"
                % (label, name, named, max(o["systematic"] for o in ons), line_sys, max(o["worst"] for o in ons), line_worst,
                   sum(flags), len(seeds), outside(flags), tail))
            # The control is on the worst error. The repeating part is printed and not held: with the spread off
            # it reads only the floor of its own measurement (the loop's dither folded into the bins), and a loop
            # that follows a stimulus well has a repeating error no larger than that floor.
            flags = [f["worst"] < o["worst"] and readable(o) and readable(f) for o, f in zip(ons, offs)]
            j = min(range(len(seeds)), key=lambda i: ons[i]["worst"] - offs[i]["worst"])
            say(mark(all(flags)), "3b", "control, %s, %s: with the spread off the worst error must fall on every seed, and it does on %d of %d (where it fell least, seed %d: %.4f to %.4f UI)%s; "
                "the repeating part reads %.4f to %.4f UI with the spread off, the floor of that reading%s"
                % (label, name, sum(flags), len(seeds), seeds[j], ons[j]["worst"], offs[j]["worst"], outside(flags),
                   min(f["systematic"] for f in offs), max(f["systematic"] for f in offs), tail))
    # Not a line of the budget but the setting's own word: the code may move this much at one update and no more.
    # It is held at every level of jitter, the paper's too. (Added 2026-12-10, after results were seen: README.)
    if unreadable:
        say("FAIL", "3b", "the gate could not read the error (not a finite number) in %d run%s: %s" % (len(unreadable), "" if len(unreadable) == 1 else "s",
                                                                                                    "; ".join(unreadable[:4]) + ("; ..." if len(unreadable) > 4 else "")))
    # (check_setting has refused a setting whose max_steps_per_update is not a whole number of at least 1, null too)
    good, words = step_line(moved, setting["max_steps_per_update"], upd, steps, runs, auth, ", at all %d levels of jitter" % len(levels))
    say("PASS" if good else "FAIL", "3b", words)
    # The report to F4 gives what was measured beside what was declared (the lead's decision E5a, 2026-12-10): the
    # verifier WM5's model ran at 64 steps a UI under a setting that declared 1, and this line told F4 "1 steps of
    # 1/1 UI". The gate does not hold the phase to the grid (README); it says when the phase did not keep to it.
    tol = auth["gate_choices"]["declared_steps_tolerance_steps"]
    kept = unstepped <= tol
    say("report", "3b", "what this setting declares, for the seam with F4: a code change every %d UI (%.0f MHz), steps of 1/%d UI, at most %d "
        "steps at a change, a latency of %d words of %d UI (%.1f ns). What the model showed, read at every bit time of the %d runs of "
        "this check (the spread off and on, at every level of jitter): the largest change of its phase over any %d UI was %.6f UI, "
        "%.4f of the declared steps; %s"
        % (upd, 1e6 / (upd * ui_ps), setting["dpc_steps_per_ui"], setting["max_steps_per_update"], setting["latency_words"], setting["word_ui"],
           setting["latency_words"] * setting["word_ui"] * ui_ps * 1e-3, runs, upd, biggest, biggest * steps,
           ("every change of its phase from one bit time to the next was a whole number of the declared steps (within %g of a step)" % tol) if kept else
           ("its phase did not move in the declared steps: a change from one bit time to the next was %.4f of a step off a whole number "
            "of them (more than %g). The gate does not hold a model to the rotator its setting declares (README), and what this line "
            "declares is not what the model did" % (unstepped, tol))))


def check_3c(model, auth, lines, targets):
    """Control: a rotator that may move one step of 1/64 UI per 20-bit word holds 500 ppm and loses 5000."""
    c = lines["control_step_per_word"]
    own = auth["gate_choices"]["control_loop"]
    # One step a word is the line's own (control_step_per_word: a rotator allowed one step of step_ui per word),
    # so the code changes once a word and by one step at most; the loop it is tried in is gate_choices.control_loop.
    cfg = {"word_ui": c["word_ui"], "update_ui": c["word_ui"], "latency_words": own["latency_words"], "dpc_steps_per_ui": 1.0 / c["step_ui"],
           "phase_gain": own["phase_gain"], "freq_gain": own["freq_gain"], "freq_limit_steps_per_word": own["freq_limit_steps_per_word"], "max_steps_per_update": 1,
           "detector": own["detector"], "decimation": own["decimation"],
           "random_jitter_ui_rms": auth["paper_loop"]["config"]["random_jitter_ui_rms"], "transition_density": auth["gate_choices"]["transition_density"]}
    n = auth["gate_choices"]["check_3c"]["ui_a_run"]
    k = np.arange(n)
    moved = 0.0
    for ppm, must_hold in ((c["must_hold_ppm"], True), (c["must_lose_ppm"], False)):
        x = ppm * 1e-6 * k
        y, _ = model.run(cfg, x, auth["gate_choices"]["check_3c"]["seed"])
        moved = float(np.maximum(moved, steps_moved(y, cfg["update_ui"], cfg["dpc_steps_per_ui"])))
        worst = float(np.abs((x - y)[counted_from(n, auth):]).max())
        if unread("3c", "control, offset %.0f ppm" % ppm, [("the worst error", worst)]):
            continue
        held = worst < auth["gate_choices"]["held_if_worst_error_under_ui"]
        lost = worst > auth["gate_choices"]["lost_if_worst_error_over_ui"]
        good = held if must_hold else lost
        state = "holds" if held else ("loses lock" if lost else "does neither (its worst error lies between the two lines, %.2f and %.2f UI)"
                                      % (auth["gate_choices"]["held_if_worst_error_under_ui"], auth["gate_choices"]["lost_if_worst_error_over_ui"]))
        say("PASS" if good else "FAIL", "3c", "control, one step of 1/%.0f UI per %d-UI word (limit %.1f ppm), offset %.0f ppm: worst error %.3f UI; it must %s, and it %s"
            % (1.0 / c["step_ui"], c["word_ui"], c["limit_ppm"], ppm, worst, "hold" if must_hold else "lose lock", state))
    # The control is only a control if the loop kept to the one step it was given (added 2026-12-10: README).
    good, words = step_line(moved, cfg["max_steps_per_update"], cfg["update_ui"], cfg["dpc_steps_per_ui"], 2, auth, "")
    say("PASS" if good else "FAIL", "3c", words)


def main(argv):
    hear_warnings()
    ap = argparse.ArgumentParser(description="The gate of parcel M.")
    ap.add_argument("--model", default=os.path.join(ROOT, "model", "loop.py"))
    ap.add_argument("--setting", default=None)
    ap.add_argument("--only", default=None, help="comma-separated checks from: " + ",".join(ORDER))
    args = ap.parse_args(argv)
    setting_path = args.setting
    if setting_path is None:
        setting_path = os.path.join(os.path.dirname(os.path.abspath(args.model)), "setting.json")
    only = ORDER if args.only is None else [c.strip() for c in args.only.split(",")]
    for c in only:
        if c not in ORDER:
            raise SystemExit("no check named '%s' (there are: %s)" % (shown(c), ", ".join(ORDER)))

    say(None, None, "gate M  model: %s" % os.path.relpath(args.model, ROOT).replace(os.sep, "/"))
    say(None, None, "        python %s, numpy %s" % (sys.version.split()[0], np.__version__))
    # Everything the checker reads from the disk is read here, before the model's process exists: the model
    # runs with the rights of whoever runs the gate and could otherwise change a file between two checks. Each
    # file is read whole: one that cannot be read, or is of the wrong kind, is a FAIL line naming it, and the
    # model is not run (the lead's decisions E2 and E3, 2026-12-10, after the verifier WM5).
    faults = []
    files = {}
    for key, path in (("targets", os.path.join(ROOT, "spec", "targets.json")), ("auth", os.path.join(HERE, "authority.json")),
                      ("interface", os.path.join(ROOT, "spec", "interface.json"))):
        files[key], why = read_object(path)
        if why:
            faults.append(("M", "the gate's file %s cannot be used: %s" % (named(path), why)))
    targets, auth = files["targets"], files["auth"]
    lines = widths = readings = setting = None
    if not faults:
        widths = files["interface"].get("word_widths_bits")
        if not (isinstance(widths, list) and widths and all(whole(w) for w in widths)):
            faults.append(("M", "the gate's file spec/interface.json: 'word_widths_bits' is %s; it must be a list of at least one "
                           "whole number" % shown(json.dumps(widths))[:60]))
        pl = targets.get("pass_lines", MISSING)
        if pl is MISSING:
            faults.append(("M", "spec/targets.json has no pass_lines"))
        elif not isinstance(pl, dict):
            faults.append(("M", "spec/targets.json's pass_lines is %s, not an object" % shown(json.dumps(pl))[:40]))
        elif "M" not in pl:
            faults.append(("M", "spec/targets.json has no pass_lines.M"))
        else:
            lines = pl["M"]
            lines_bad = check_lines(lines)
            faults += [("M", r) for r in lines_bad]
        auth_bad = check_authority(auth, targets)
        faults += [("M", r) for r in auth_bad]
        if lines is not None and not check_lines(lines) and not auth_bad:
            faults += [("M", r) for r in check_together(auth, lines, targets)]
        readings = []
        if not auth_bad:
            for name in auth["jitter_tolerance"]["readings"]:
                value, why = read_object(os.path.join(HERE, name))
                if why:
                    faults.append(("M", "the gate's file %s cannot be used: %s" % (named(os.path.join(HERE, name)), why)))
                else:
                    faults += [("M", r) for r in check_reading(value, name, auth)]
                readings.append((name, value))
    setting_why = None
    if not faults and "3b" in only:          # a setting that cannot be used fails 3b and stops nothing else
        setting, setting_why = read_object(setting_path)
    if faults:
        for name, text in faults:
            say("FAIL", name, text)
        say(None, None, "        %d passed, %d failed, 0 with no pass; the model was not run" % (0, len(faults)))
        say(None, None, "GATE M: NOT PASSED")
        return 1
    keep_out()               # before the model's process exists: it must not reach this one's output or memory
    child = Child(args.model)
    try:
        return judge(Model(child), only, auth, lines, targets, widths, setting_path, setting, readings, setting_why)
    finally:
        child.close()


def spoke(name, start):
    """A check that was run and gave no line of its own that passes or fails is failed: whatever the files hold, a
    check that judged nothing cannot leave the verdict PASSED (GM7, the lead's section B, after the verifier WM6's
    empty list of offsets left check 2 with a report line only and the gate PASSED)."""
    if not any(n == name and m in ("PASS", "FAIL", "NO PASS") for m, n in LINES[start:]):
        say("FAIL", name, "this check gave no line that passes or fails, so it judged nothing; a check that is run must give at "
            "least one, and it is failed")


def judge(model, only, auth, lines, targets, widths, setting_path, setting, readings, setting_why=None):
    t0 = time.time()
    for name in ORDER:
        if name in only:
            start = len(LINES)
            judge_one(name, model, auth, lines, targets, widths, setting_path, setting, readings, setting_why)
            spoke(name, start)
    fails = sum(1 for m, _ in LINES if m == "FAIL")
    nopass = sum(1 for m, _ in LINES if m == "NO PASS")
    passes = sum(1 for m, _ in LINES if m == "PASS")
    model.mod.close()        # the model's process is ended, and what it printed shown, before the verdict
    say(None, None, "        %d passed, %d failed, %d with no pass; %.1f million UI simulated in %.0f s" % (passes, fails, nopass, model.ui_run / 1e6, time.time() - t0))
    if fails or nopass:
        say(None, None, "GATE M: NOT PASSED")
        return 1
    if only != ORDER:
        say(None, None, "GATE M: part run (%s), no pass given" % ",".join(only))
        return 1
    say(None, None, "GATE M: PASSED")
    return 0


def judge_one(name, model, auth, lines, targets, widths, setting_path, setting, readings, setting_why):
    only = [name]
    if "1a" in only:
        heard_in("1a", check_1a, model, auth, lines)
    if "1b" in only:
        heard_in("1b", check_1b, model, auth, lines, readings)
    if "1c" in only:
        heard_in("1c", check_1c, model, auth, lines)
    if "2" in only:
        heard_in("2", check_2, model, auth, lines)
    if "3a" in only:
        heard_in("3a", check_3a, model, auth, lines)
    if "3b" in only:
        if setting is None:
            say("FAIL", "3b", "the setting %s cannot be used: %s" % (named(setting_path), setting_why or "there is no file there"))
        else:
            say(None, None, "        setting: %s" % named(setting_path))
            heard_in("3b", check_3b, model, auth, lines, targets, setting, widths)
    if "3c" in only:
        heard_in("3c", check_3c, model, auth, lines, targets)


def guarded(argv):
    """main, with an error the gate did not expect. Python's own report of such an error carries the error's text
    as it is, line breaks and all, and that text may hold something a model gave. So the gate stops in its own
    words, the text escaped and cut, with no verdict (the exit code is 1, as for every stop).
    Every way out passes through the finally below, which ends the group of every model process the gate has
    started (GM9, the lead's section A, after the verifier WM8): the verdict, each stop by name (SystemExit), an
    error of any kind, an interruption (KeyboardInterrupt) and each signal the gate catches (Stopped)."""
    way = None
    catch_signals()
    try:
        return main(argv)
    except Stopped as exc:
        way = exc
        raise SystemExit("the gate was stopped by %s before it ended; it gives no verdict" % signal_name(exc.signum))
    except KeyboardInterrupt as exc:
        way = exc
        raise SystemExit("the gate was interrupted (KeyboardInterrupt) before it ended; it gives no verdict")
    except SystemExit as exc:
        way = exc
        raise
    except Exception as exc:
        way = exc
        raise SystemExit("the gate stopped on an error it did not expect (%s): %s" % (type(exc).__name__, shown(described(exc))[:400]))
    except BaseException as exc:
        way = exc
        raise
    finally:
        if CAUGHT:
            signal.pthread_sigmask(signal.SIG_BLOCK, CAUGHT)      # (nothing caught can cut the ending short)
        end_groups()


def described(exc):
    """An error's text, or what stood in its way: its __str__ is not the gate's, and may itself raise."""
    try:
        return str(exc)
    except Exception as e:
        return "(its text could not be read: %s)" % type(e).__name__


if __name__ == "__main__":
    sys.exit(guarded(sys.argv[1:]))
