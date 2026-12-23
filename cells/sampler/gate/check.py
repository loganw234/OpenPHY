#!/usr/bin/env python3
"""The gate of parcel F2: the sampler (a clocked comparator, as a generator).

    python -I env/run -- python3 -I -B cells/sampler/gate/check.py                the parcel's work
    python -I env/run -- python3 -I -B cells/sampler/gate/check.py --work DIR --profile PATH
    ... --only 0,1      some checks only: no pass
    ... --draw N        repeat a run's drawn tone phases and mismatch seeds (the number is printed by every run)
    ... --jobs N        simulators at once (default 1)
  named options, none of which can end in GATE F2: PASSED:
    ... --settling      every check at the clock of 5 Gb/s (1.25 GHz, resolve within 400 ps): LOWER on every line
    ... --tone-off      checks 1, 2, 3, 4 and 5 without the common-mode tone: no verdict

It runs inside the pinned image (it needs ngspice and the kit). It runs the parcel's generator as its own
process, reads only the two files the generator is named to write, refuses a netlist outside the allow-list in
netlist.py, and writes every other line of every deck itself. Pass lines come from spec/targets.json
(pass_lines.F2, read whole) and the clocks from its rates; the gate's own choices from authority.json here,
which must hold every entry in AUTH_KEYS. README.md says what each check does.

Exit code 0 only if every check ran and none failed.
"""
import argparse
import ctypes
import hashlib
import io
import json
import math
import os
import random
import shutil
import signal
import stat
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
os.environ["OMP_NUM_THREADS"] = "1"

from spec import profile as profile_mod  # noqa: E402
from sim import kits, spice  # noqa: E402
import bench  # noqa: E402
import netlist as nl  # noqa: E402

ORDER = ["0", "1", "2", "3", "4", "5", "6"]
PINS = ["inp", "inn", "clk", "outp", "outn", "vdd", "vss"]
LINES = []
KIT = {}           # the kit's ngspice files' hash, taken before the parcel's first process (the rule (a))
MARK = {}          # set by a named option: the note every line it touches carries, and which checks
DECL_KEYS = ["subckt", "pins", "supply", "input_common_mode_v", "clock", "output_polarity"]
PY = ["python3", "-I", "-B"]        # every Python process the gate starts

# pass_lines.F2, read whole: the keys this gate knows. A key absent, of the wrong shape, or not known is a FAIL.
LINE_NUMBERS = ("smallest_input_mv_pp", "resolve_within_ps", "offset_three_sigma_inside_mv", "metastability_final_input_max_mv",
                "metastability_error_ratio", "input_passes_ghz")
LINE_TABLES = ("common_mode_tone_line",)
LINE_TEXTS = ("about", "common_mode_tone_note", "edge_sampler_note", "metastability_note", "offset_note", "resolve_note",
              "smallest_input_note")
TONE_KEYS = ("differential_eye_mv_pp", "tone_mhz", "tone_mv_pp")

# authority.json: every entry the code reads. A file without one is refused by name.
AUTH_KEYS = [
    "interface.generator_timeout_s", "interface.left_to_end_s",
    "netlist_rules.transistor_models",
    "clock.verdict_rate", "clock.bit_periods_per_clock_period", "clock.match_within_ps", "clock.stretched.high_in_half_periods",
    "settling.rate",
    "tone.eye_rate", "tone.offsets_deg.6g0", "tone.offsets_deg.5g0", "tone.phase_gap_max_deg", "tone.locked_phases_deg",
    "resolve.valid_high_of_supply", "resolve.valid_low_of_supply", "resolve.load.count", "resolve.load.n_w_um", "resolve.load.n_l_um",
    "resolve.load.p_w_um", "resolve.load.p_l_um", "resolve.full_swing_v", "resolve.repeats", "resolve.input_step_ps",
    "resolve.hold_read_edges_before_next",
    "regeneration.ladder_mv", "regeneration.fit_grid_steps", "regeneration.fit_grid_reach", "regeneration.fit_min_points",
    "regeneration.balance_reach_mv", "regeneration.balance_ratio", "regeneration.balance_steps",
    "offset.reach_mv", "offset.ratio", "offset.steps", "offset.edge_of_search_mv", "offset.seed_count", "offset.instances_per_seed",
    "offset.chi2_p", "offset.chi2_z", "offset.chi2_0p05_39", "offset.chi2_match_within", "offset.same_within_mv",
    "bandwidth.amplitude_mv", "bandwidth.phases", "bandwidth.whole_periods_within", "bandwidth.minus_3db", "bandwidth.reach_mv",
    "bandwidth.ratio", "bandwidth.steps", "bandwidth.edge_of_search_mv",
    "control_below_smallest.agree_within", "control_below_smallest.floor_v", "control_below_smallest.taus_after_line",
    "control_below_smallest.fallback_of_smallest",
    "kickback.source_ohm", "kickback.cycles", "kickback.from_cycle",
    "noise.about", "draw.seed_range", "simulator.timeout_s",
]


class Stop(Exception):
    """A fault that ends the gate on a FAIL line of its own (never a traceback)."""


# The signals the gate catches (GF2R6's mends). Until then the handler raised wherever it ran, and each signal again: two
# that came together, or one that came as Popen started the generator, raised inside or before the `finally` that was to
# kill it, and the gate ended with the generator alive. Now the handler raises at most once in a run, and never while a
# hold is on (Held): it keeps the first signal and returns, and the end of the hold raises it. No signal is blocked for
# this: a set of blocked signals is handed on to the processes started under it, the generator's among them.
CAUGHT_SIGNALS = ("SIGINT", "SIGTERM", "SIGHUP", "SIGQUIT", "SIGUSR1", "SIGUSR2", "SIGALRM", "SIGXCPU", "SIGXFSZ",
                  "SIGVTALRM", "SIGPROF", "SIGPWR")      # SIGPIPE: Python ignores it already
SIGNALS = {"held": 0, "first": None, "raised": False}    # holds on now; the first signal that came; no more is raised


def on_signal(num, frame):
    if SIGNALS["raised"]:
        return
    if SIGNALS["first"] is None:
        SIGNALS["first"] = num
    if not SIGNALS["held"]:
        signal_taken()


def signal_taken(more=""):
    """Raise the first signal that came, if one did. Called by the handler, at the end of a hold, and before the decks and the
    verdict: Python drops an exception raised inside a __del__, and a signal dropped so must still end the gate."""
    if SIGNALS["first"] is not None:
        SIGNALS["raised"] = True
        raise Stop("the gate received signal %d (%s), so it stops here%s" % (SIGNALS["first"], signal.Signals(SIGNALS["first"]).name, more))


class Held(object):
    """While it is on, a signal the gate catches is kept, not raised; its end raises the first one kept, and says what the
    code under it was ending on by itself, if on anything."""
    def __enter__(self):
        SIGNALS["held"] += 1

    def __exit__(self, kind, exc, tb):
        SIGNALS["held"] -= 1
        signal_taken("" if exc is None else "; before that: %s" % exc)
        return False


def shown(text):
    """The rule (b): every character that is not printable is written as an escape, so no text of any origin can
    start a line of its own."""
    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in str(text))


def out(text, err=False):
    """The one place the gate prints. Every line of its output, to standard output or standard error, comes here."""
    stream = sys.stderr if err else sys.stdout
    stream.write(shown(text) + "\n")
    stream.flush()


def say(mark, name, text):
    LINES.append((mark, name))
    if MARK and (MARK["checks"] is None or name[:1] in MARK["checks"]):
        text += MARK["note"]
    out("%-7s %-3s %s" % (mark, name, text))


def finite(name, check, value):
    """Every judged figure passes here: one that is not a finite number fails by name and is returned as None."""
    if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value):
        return value
    say("FAIL", check, "%s is not a finite number (%r); no figure that is not finite is judged" % (name, value))
    return None


class NotRegular(Exception):
    """A name the gate would read that is not a regular file it can read: refused by name, never opened as one."""


# GF2R5, C (WF2d's F3): only a regular file is read. The name is looked at without following a link (lstat), opened
# without following one (O_NOFOLLOW) and without waiting (O_NONBLOCK: a FIFO opened so returns at once, where a
# plain open waits for a writer for ever), and what was opened is looked at again (fstat). As gates/run's read_bytes.
OPEN_PLAIN = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)


def kind_of(mode):
    for test, what in ((stat.S_ISDIR, "a directory"), (stat.S_ISLNK, "a symbolic link"), (stat.S_ISFIFO, "a FIFO (named pipe)"),
                       (stat.S_ISSOCK, "a socket"), (stat.S_ISCHR, "a character device"), (stat.S_ISBLK, "a block device")):
        if test(mode):
            return what
    return "a regular file" if stat.S_ISREG(mode) else "not a regular file"


def plain_opener(path, flags):
    return os.open(path, OPEN_PLAIN)


def regular_open(path, mode="rb", **kw):
    """An open file object of a regular file, or NotRegular naming what the name is or why it cannot be read."""
    try:
        st = os.lstat(path)
        if not stat.S_ISREG(st.st_mode):
            raise NotRegular("%s is %s, not a regular file: it is not opened" % (rel(path), kind_of(st.st_mode)))
        f = io.open(path, mode, opener=plain_opener, **kw)
    except OSError as exc:
        raise NotRegular("%s cannot be read (%s)" % (rel(path), exc.strerror or exc))
    if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
        f.close()
        raise NotRegular("%s is not a regular file once opened: it is not read" % rel(path))
    return f


def regular_bytes(path):
    with regular_open(path) as f:
        return f.read()


def read_json(path):
    try:
        with regular_open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except NotRegular as exc:
        raise Stop(str(exc))


def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


def cut(text, n=300):
    text = str(text)
    return text if len(text) <= n else text[:n] + "..."


# ------------------------------------------------------------------ the lines, read whole

def number(v, positive=True):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and (v > 0 or not positive)


def line_faults(L, auth):
    """spec/targets.json pass_lines.F2 read whole. Returns a list of texts, each naming a key."""
    if not isinstance(L, dict):
        return ["pass_lines.F2 is not a table"]
    bad = []
    known = set(LINE_NUMBERS) | set(LINE_TABLES) | set(LINE_TEXTS) | {"rests_on"}
    for key in sorted(set(L) - known):
        bad.append("pass_lines.F2.%s is a key this gate does not know" % key)
    for key in LINE_NUMBERS:
        if key not in L:
            bad.append("pass_lines.F2.%s is absent" % key)
        elif not number(L[key]):
            bad.append("pass_lines.F2.%s is not a number above 0 (%r)" % (key, cut(L[key], 60)))
    for key in LINE_TEXTS:
        if key not in L:
            bad.append("pass_lines.F2.%s is absent" % key)
        elif not isinstance(L[key], str) or not L[key]:
            bad.append("pass_lines.F2.%s is not a text" % key)
    t = L.get("common_mode_tone_line")
    if t is None:
        bad.append("pass_lines.F2.common_mode_tone_line is absent")
    elif not isinstance(t, dict):
        bad.append("pass_lines.F2.common_mode_tone_line is not a table")
    else:
        for key in sorted(set(t) - set(TONE_KEYS)):
            bad.append("pass_lines.F2.common_mode_tone_line.%s is a key this gate does not know" % key)
        for key in ("tone_mhz", "tone_mv_pp"):
            if key not in t:
                bad.append("pass_lines.F2.common_mode_tone_line.%s is absent" % key)
            elif not number(t[key]):
                bad.append("pass_lines.F2.common_mode_tone_line.%s is not a number above 0 (%r)" % (key, cut(t[key], 60)))
        eye = t.get("differential_eye_mv_pp")
        if not isinstance(eye, dict):
            bad.append("pass_lines.F2.common_mode_tone_line.differential_eye_mv_pp is absent or not a table of rate and height")
        else:
            for r in sorted(eye):
                if not number(eye[r]):
                    bad.append("pass_lines.F2.common_mode_tone_line.differential_eye_mv_pp.%s is not a number above 0" % r)
            if auth["tone"]["eye_rate"] not in eye:
                bad.append("pass_lines.F2.common_mode_tone_line.differential_eye_mv_pp has no entry for %s (authority.json tone.eye_rate)"
                           % auth["tone"]["eye_rate"])
    rests = L.get("rests_on")
    if not isinstance(rests, dict):
        bad.append("pass_lines.F2.rests_on is absent or not a table")
        rests = {}
    for key in LINE_NUMBERS + LINE_TABLES:
        if not (isinstance(rests.get(key), str) and rests.get(key)):
            bad.append("pass_lines.F2.%s has no reason under rests_on" % key)
    for key in sorted(set(rests) - set(LINE_NUMBERS) - set(LINE_TABLES)):
        bad.append("pass_lines.F2.rests_on.%s names no line this gate knows" % key)
    return bad


# Every entry of AUTH_KEYS held to its kind and a range (section D of brief-GF2R3.md): (kind, low, high, why).
# kind: "num" (a finite number), "int" (a whole number), "text", "texts" (a list of texts), "nums" (a list of
# numbers, each held to the range), "pair" (two whole numbers, low below high, each in the range). A bound written
# as ("(", x) is exclusive, ("[", x) inclusive, None is none. The why gives a reason for each end.
AUTH_RANGES = {
    "interface.generator_timeout_s": ("num", ("(", 0), ("[", 3600), "a generator needs some time; over an hour the gate is no longer a quick check of the parcel's text"),
    "interface.left_to_end_s": ("num", ("(", 0), ("[", 10), "at 0 a helper process that ends as the generator does is refused by chance; one still alive 10 s after it is not ending"),
    "netlist_rules.transistor_models": ("texts", None, None, "the allow-list's transistor models; an empty list admits no circuit"),
    "clock.verdict_rate": ("text", None, None, "a rate of spec/targets.json"),
    "clock.bit_periods_per_clock_period": ("int", ("[", 1), ("[", 16), "one bit per clock at least; sixteen would be a clock no sampler bank here runs"),
    "clock.match_within_ps": ("num", ("(", 0), ("[", 10), "0 matches nothing; 10 ps is three percent of the line, the most that is still 'the same clock'"),
    "clock.stretched.high_in_half_periods": ("int", ("[", 2), ("[", 16), "below 2 the clock is not stretched; above 16 the decks grow for no reading"),
    "settling.rate": ("text", None, None, "a rate of spec/targets.json"),
    "tone.eye_rate": ("text", None, None, "an entry of the tone line's eye table"),
    "tone.offsets_deg.6g0": ("nums", ("[", 0), ("(", 360), "phases of the tone, from 0 to below 360 degrees; at least one"),
    "tone.offsets_deg.5g0": ("nums", ("[", 0), ("(", 360), "phases of the tone, from 0 to below 360 degrees; at least one"),
    "tone.phase_gap_max_deg": ("num", ("(", 0), ("[", 90), "0 can never be met; above 90 degrees a peak of the tone can be met at only 0.7 of its height"),
    "tone.locked_phases_deg": ("nums", ("[", 0), ("(", 360), "held phases of the tone, from 0 to below 360 degrees; at least one"),
    "resolve.valid_high_of_supply": ("num", ("[", 0.6), ("(", 1.0), "a logic high stands well above the half-supply threshold (0.5 is the threshold itself); 1.0 is the supply, which no output reaches"),
    "resolve.valid_low_of_supply": ("num", ("(", 0.0), ("[", 0.4), "0 is the ground, which no output reaches; a logic low stands well below the half-supply threshold"),
    "resolve.load.count": ("int", ("[", 1), ("[", 16), "an output drives something; sixteen inverters is no sampler's load"),
    "resolve.load.n_w_um": ("num", ("(", 0), ("[", 100), "a transistor has a width; 100 um is no reference inverter"),
    "resolve.load.n_l_um": ("num", ("(", 0), ("[", 10), "a transistor has a length; 10 um is no reference inverter"),
    "resolve.load.p_w_um": ("num", ("(", 0), ("[", 100), "a transistor has a width; 100 um is no reference inverter"),
    "resolve.load.p_l_um": ("num", ("(", 0), ("[", 10), "a transistor has a length; 10 um is no reference inverter"),
    "resolve.full_swing_v": ("num", ("[", 0.1), ("[", 1.5), "a full-swing decision is at least four times the smallest input; above 1.5 V it is beyond any supply here"),
    "resolve.repeats": ("int", ("[", 1), ("[", 16), "the pattern runs at least once; sixteen repeats add nothing a parcel could fail"),
    "resolve.input_step_ps": ("num", ("(", 0), ("[", 100), "an ideal step has no time; above 100 ps the step reaches into the high phase at 1.5 GHz"),
    "resolve.hold_read_edges_before_next": ("num", ("[", 0.5), ("[", 4.0), "at 0.5 edge times the read is where the next edge's ramp begins (nearer is inside it); at 5 it is at the deadline itself, so 4 leaves an edge time after it"),
    "regeneration.ladder_mv": ("nums", ("(", 0), ("[", 25), "inputs above 0 and not above the smallest input; at least fit_min_points of them, all different"),
    "regeneration.fit_grid_steps": ("int", ("[", 1), ("[", 100000), "a grid has a step; more than 100000 steps cost time for no reading"),
    "regeneration.fit_grid_reach": ("num", ("[", 0), ("(", 1), "0 fits with no balance term; at 1 the smallest input plus the term reaches 0 and the logarithm fails"),
    "regeneration.fit_min_points": ("int", ("[", 3), ("[", 100), "a line through two points has no residual; above the ladder's length no fit is ever made"),
    "regeneration.balance_reach_mv": ("num", ("(", 0), ("[", 100), "a search reaches somewhere; past 100 mV it is no balance point"),
    "regeneration.balance_ratio": ("num", ("[", 0.5), ("(", 1), "each step smaller than the last; below 0.5 a step can pass over points no later "
                                   "step comes back to, and the search can be off by more than balance_reach_mv x ratio ^ balance_steps, "
                                   "the most the guard below holds it to"),
    "regeneration.balance_steps": ("int", ("[", 1), ("[", 30), "a search has a step; past 30 steps the last is below the simulator's resolution"),
    "offset.reach_mv": ("num", ("(", 0), ("[", 500), "a search reaches somewhere; past 500 mV it is beyond any input here"),
    "offset.ratio": ("num", ("(", 0), ("(", 1), "each step smaller than the last and above 0"),
    "offset.steps": ("int", ("[", 1), ("[", 30), "a search has a step; past 30 steps the last is below the simulator's resolution"),
    "offset.edge_of_search_mv": ("num", ("(", 0), ("[", 500), "above 0, and below offset.reach_mv (checked with it)"),
    "offset.seed_count": ("int", ("[", 1), ("[", 10), "at least one deck of instances; ten is past the gate's time"),
    "offset.instances_per_seed": ("int", ("[", 2), ("[", 100), "a sigma needs two instances; past 100 a deck is too large to run"),
    "offset.chi2_p": ("num", ("(", 0), ("(", 0.5), "a lower percentile, above 0 and below the median"),
    "offset.chi2_z": ("num", ("(", -10), ("(", 0), "the normal quantile of a lower percentile: below 0, and above -10 where no table reaches"),
    "offset.chi2_0p05_39": ("num", ("(", 0), ("(", 39), "a lower percentile of chi-squared with 39 degrees of freedom lies between 0 and 39"),
    "offset.chi2_match_within": ("num", ("(", 0), ("[", 0.1), "0 matches nothing; past 10 percent the table value no longer checks the formula"),
    "offset.same_within_mv": ("num", ("(", 0), ("[", 0.01), "0 would call no two instances the same; past 10 uV two honest instances could be called the same"),
    "bandwidth.amplitude_mv": ("num", ("(", 0), ("[", 25), "a sine has a height; past the smallest input it is no longer a small signal"),
    "bandwidth.phases": ("int", ("[", 3), ("[", 16), "a sine's amplitude needs three phases; past 16 the deck grows for no reading"),
    "bandwidth.whole_periods_within": ("num", ("(", 0), ("[", 0.001), "0 matches nothing in floating point; past a thousandth of a period the sine drifts between edges"),
    "bandwidth.minus_3db": ("num", ("[", 0.7071), ("(", 0.7072), "3 dB down is 0.70711 of DC: the line names it, so no other value"),
    "bandwidth.reach_mv": ("num", ("(", 0), ("[", 100), "a search reaches somewhere; past 100 mV it is beyond the sine's effect"),
    "bandwidth.ratio": ("num", ("(", 0), ("(", 1), "each step smaller than the last and above 0"),
    "bandwidth.steps": ("int", ("[", 1), ("[", 30), "a search has a step; past 30 steps the last is below the simulator's resolution"),
    "bandwidth.edge_of_search_mv": ("num", ("(", 0), ("[", 100), "above 0, and below what the search can reach (checked with it)"),
    "control_below_smallest.agree_within": ("num", ("(", 0), ("[", 0.5), "0 agrees with nothing; past half of tau the agreement says little"),
    "control_below_smallest.floor_v": ("num", ("(", 0), ("[", 0.001), "an input is placed to some resolution; past 1 mV the floor would refuse controls of honest samplers"),
    "control_below_smallest.taus_after_line": ("num", ("(", 0), ("[", 10), "at 0 or below the control is at or above the input the fit says resolves at the line; past 10 tau the fit is far outside its ladder"),
    "control_below_smallest.fallback_of_smallest": ("num", ("(", 0), ("(", 1), "a control input is above 0; at 1 it is the smallest input itself, which must pass check 1"),
    "kickback.source_ohm": ("nums", ("(", 0), ("[", 100000), "a source resistance above 0 and below 100 kohm; at least one"),
    "kickback.cycles": ("int", ("[", 2), ("[", 64), "a window needs two cycles; past 64 the deck grows for no reading"),
    "kickback.from_cycle": ("int", ("[", 0), ("[", 63), "from cycle 0, and below kickback.cycles (checked with it)"),
    "noise.about": ("text", None, None, "the text check 6 prints"),
    "draw.seed_range": ("pair", ("[", 0), ("[", 2 ** 31 - 1), "whole numbers a seed can be: from 0 to the largest the simulator takes"),
    "simulator.timeout_s": ("num", ("(", 0), ("[", 86400), "a deck needs some time; past a day it is no timeout"),
}


def held(v, lo, hi):
    """v inside the bounds (each ("(", x), ("[", x) or None)."""
    if lo is not None and (v < lo[1] or (lo[0] == "(" and v == lo[1])):
        return False
    if hi is not None and (v > hi[1] or (hi[0] == "(" and v == hi[1])):
        return False
    return True


def bounds_text(lo, hi):
    return "%s%s, %s%s" % (lo[0] if lo else "(", "-inf" if lo is None else "%g" % lo[1], "inf" if hi is None else "%g" % hi[1],
                           ")" if hi is None or hi[0] == "(" else "]")


def auth_faults(auth):
    """Every entry the code reads is present, of its kind and inside its range, each failure named with the range's
    reason; and the entries that are held to one another."""
    bad = []
    vals = {}
    for path in AUTH_KEYS:
        node = auth
        for part in path.split("."):
            if not isinstance(node, dict) or part not in node:
                bad.append("authority.json lacks %s" % path)
                break
            node = node[part]
        else:
            vals[path] = node
    for path, v in vals.items():
        kind, lo, hi, why = AUTH_RANGES[path]
        isnum = isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
        if kind == "text":
            ok = isinstance(v, str) and bool(v)
        elif kind == "texts":
            ok = isinstance(v, list) and bool(v) and all(isinstance(x, str) and x for x in v)
        elif kind == "num":
            ok = isnum and held(v, lo, hi)
        elif kind == "int":
            ok = isnum and float(v) == int(v) and held(v, lo, hi)
        elif kind == "nums":
            ok = isinstance(v, list) and bool(v) and all(number(x, positive=False) and held(x, lo, hi) for x in v)
        else:
            ok = (isinstance(v, list) and len(v) == 2 and all(number(x, positive=False) and float(x) == int(x) and held(x, lo, hi) for x in v)
                  and v[0] < v[1])
        if not ok:
            bad.append("authority.json %s is %s: it must be %s%s (%s)" % (path, cut(repr(v), 60), {"num": "a number in ", "int": "a whole number in ",
                       "nums": "a list of numbers, each in ", "pair": "two whole numbers, the first the smaller, each in ", "text": "a text",
                       "texts": "a list of texts"}[kind], bounds_text(lo, hi) if lo or hi else "", why))
    if not bad:
        lad = vals["regeneration.ladder_mv"]
        if len(set(lad)) != len(lad) or len(lad) < vals["regeneration.fit_min_points"]:
            bad.append("authority.json regeneration.ladder_mv must hold at least fit_min_points (%d) different inputs; it is %r"
                       % (vals["regeneration.fit_min_points"], lad))
        if not vals["offset.edge_of_search_mv"] < vals["offset.reach_mv"]:
            bad.append("authority.json offset.edge_of_search_mv (%g) must be below offset.reach_mv (%g): an instance at the reach is past the edge"
                       % (vals["offset.edge_of_search_mv"], vals["offset.reach_mv"]))
        rest = vals["regeneration.balance_reach_mv"] / 1000.0 * vals["regeneration.balance_ratio"] ** vals["regeneration.balance_steps"]
        if not rest < vals["control_below_smallest.floor_v"]:
            bad.append("authority.json regeneration's balance search can be off by %.3g V after its last step (balance_reach_mv x balance_ratio ^ "
                       "balance_steps): that must be below control_below_smallest.floor_v (%g V), the smallest input the gate places about the point it finds"
                       % (rest, vals["control_below_smallest.floor_v"]))
        b_all = vals["bandwidth.reach_mv"] * (1.0 - vals["bandwidth.ratio"] ** vals["bandwidth.steps"])
        if not vals["bandwidth.edge_of_search_mv"] < b_all:
            bad.append("authority.json bandwidth.edge_of_search_mv (%g) must be below what check 4's search can reach, %.4g mV: past it no point "
                       "would ever be named as at the search's end" % (vals["bandwidth.edge_of_search_mv"], b_all))
        if not vals["kickback.from_cycle"] < vals["kickback.cycles"]:
            bad.append("authority.json kickback.from_cycle (%d) must be below kickback.cycles (%d): the window would be empty"
                       % (vals["kickback.from_cycle"], vals["kickback.cycles"]))
        # valid_low below valid_high needs no relation: the ranges, (0, 0.4] and [0.6, 1), cannot meet (GF2R4, E)
        n_off = vals["offset.seed_count"] * vals["offset.instances_per_seed"]
        if n_off != 40:
            bad.append("authority.json offset.seed_count x offset.instances_per_seed is %d: it must be 40, the n whose 39 degrees of freedom "
                       "offset.chi2_0p05_39 holds (the table holds no other n)" % n_off)
        lo_s, hi_s = vals["draw.seed_range"]
        if hi_s - lo_s + 1 < vals["offset.seed_count"]:
            bad.append("authority.json draw.seed_range (%d to %d) must hold at least offset.seed_count (%d) numbers: the seeds of a run are all different"
                       % (lo_s, hi_s, vals["offset.seed_count"]))
        lp = vals["tone.locked_phases_deg"]
        if len(lp) < 4 or len(set(lp)) != len(lp) or circle_gap(lp) > 90.0:
            bad.append("authority.json tone.locked_phases_deg must hold at least four phases, all different, with no gap between neighbours "
                       "around the circle above 90 deg, and is %r (largest gap %.4g deg; checks 3 and 4 run at each; the four argued, 0, 90, 180 "
                       "and 270, are the ends of the tone's value and slope, and a gap of at most 90 deg keeps one phase in each quarter)"
                       % (lp, circle_gap(lp)))
        for rate in ("6g0", "5g0"):
            offs = vals["tone.offsets_deg." + rate]
            if len(offs) < 4 or len(set(offs)) != len(offs):
                bad.append("authority.json tone.offsets_deg.%s must hold at least four phase offsets, all different, and is %r (check 1 and 5a run "
                           "a case at each)" % (rate, offs))
    return bad


def circle_gap(phases):
    """The largest gap (deg) between neighbouring phases around the circle (360 for fewer than two)."""
    ph = sorted(float(p) % 360.0 for p in phases)
    if len(ph) < 2:
        return 360.0
    return max([b - a for a, b in zip(ph, ph[1:])] + [ph[0] + 360.0 - ph[-1]])


def rate_clock_ghz(targets, auth, rate):
    r = targets.get("rates", {}).get(rate)
    if not isinstance(r, dict) or not number(r.get("line_rate_gbps")):
        raise Stop("spec/targets.json rates.%s.line_rate_gbps is absent or not a number above 0" % rate)
    return r["line_rate_gbps"] / float(auth["clock"]["bit_periods_per_clock_period"])


# ------------------------------------------------------------------ the rule (a) and (c)

def close_process():
    """The rule (c): before the first process of the parcel's exists, make this process not dumpable, which closes
    /proc/<gate>/fd and debugger attach to every other process of the same user. Returns the line to print."""
    if not sys.platform.startswith("linux"):
        return "        not Linux (%s): nothing is closed; /proc/<gate>/fd is not shut against the parcel's processes" % sys.platform
    r = ctypes.CDLL(None, use_errno=True).prctl(4, 0, 0, 0, 0)          # PR_SET_DUMPABLE, 0
    if r != 0:
        raise Stop("prctl(PR_SET_DUMPABLE, 0) returned %d (errno %d); the gate stops before running anything of the parcel's"
                   % (r, ctypes.get_errno()))
    return "        this process is closed: prctl(PR_SET_DUMPABLE, 0) returned 0"


def inside_tree(p):
    """True for a sys.path entry that names the tree or a directory in it (an empty entry is the working directory)."""
    a = os.path.abspath(p or os.getcwd())
    return a == ROOT or a.startswith(ROOT.rstrip(os.sep) + os.sep)


def close_path():
    """Section A of brief-GF2R3.md (the lead's ruling): every module the gate uses, with every option, is loaded at
    the top of this file; before the parcel's first process this takes every directory of the tree off sys.path, so
    no import after that can find a file the parcel's process wrote. Returns the entries taken off (put back by
    entry() when the gate ends, for the tests that call it in one process)."""
    gone = [x for x in sys.path if inside_tree(x)]
    sys.path[:] = [x for x in sys.path if not inside_tree(x)]
    return gone


WATCH = {}         # the gate's own files (name: hash) and the names at the tree's top, before the parcel's first process


WATCHED = ("spec", "sim")     # besides the gate's own directory: the gate's inputs a later run reads


def mark_of(q):
    """What one entry is, never following a link and never opening anything but a regular file: its kind, its mode,
    its modification and change times (ns), and for a link where it points (a dangling one too), for a regular file
    its size and the hash of all its bytes. The change time (ctime) is set by the system at every change of the
    entry's bytes, mode, links or name and cannot be set back by a process that cannot set the clock, so a change made
    and undone is seen too (GF2R5, D). A FIFO, a socket or a device is marked by its kind and not opened; a regular
    file that cannot be read is marked so. Returns (mark, refusal text or None)."""
    try:
        st = os.lstat(q)
    except OSError as exc:
        return "cannot be looked at (%s)" % (exc.strerror or exc), "%s cannot be looked at (%s)" % (rel(q), exc.strerror or exc)
    kind = kind_of(st.st_mode)
    if stat.S_ISDIR(st.st_mode):
        # a directory by its kind and mode only: its times move whenever an entry in it is made or removed (build/
        # at the top, by the gate's own runs), and every entry in a watched one is marked itself
        return "%s mode %o" % (kind, stat.S_IMODE(st.st_mode)), None
    head = "%s mode %o mtime %d ctime %d" % (kind, stat.S_IMODE(st.st_mode), st.st_mtime_ns, st.st_ctime_ns)
    if stat.S_ISLNK(st.st_mode):
        return head + " to " + os.readlink(q), None
    if not stat.S_ISREG(st.st_mode):
        return head, "%s is %s: the gate opens no such entry" % (rel(q), kind)
    h = hashlib.sha256()
    try:
        with regular_open(q) as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
    except (NotRegular, OSError) as exc:
        return head + " unreadable", str(exc)
    return "%s size %d sha256 %s" % (head, st.st_size, h.hexdigest()), None


def watch_bases():
    """The watched places, and every directory between the tree's top and each (marked themselves, never followed:
    a base or a parent replaced by a link to an identical copy is a change of that entry)."""
    bases = [HERE] + [os.path.join(ROOT, x) for x in WATCHED]
    steps = set()
    for b in bases:
        r = rel(b).split("/")
        for i in range(1, len(r) + 1):
            steps.add(os.path.join(ROOT, *r[:i]))
    return bases, sorted(steps)


def own_marks():
    """Every entry under the gate's own directory, spec/ and sim/ (compiled files and __pycache__ included: a planted
    one is imported by a later run), each marked by mark_of; each of those bases and the directories above them up to
    the top marked themselves, and not walked when one is not a directory (a link is never followed); every entry at
    the tree's top marked (a directory as one, a link by where it points, a file hashed whole); and the names at the
    top. Returns (marks, names at the top, refusals): a refusal names an entry that is not a regular file, a directory
    or a link, or one that cannot be read."""
    files, refused = {}, []

    def mark(q):
        m, why = mark_of(q)
        files[rel(q)] = m
        if why:
            refused.append(why)
    bases, steps = watch_bases()
    for q in steps:
        mark(q)
    for base in bases:
        if os.path.islink(base) or not os.path.isdir(base):
            continue
        for d, dirs, names in os.walk(base, onerror=lambda e: refused.append("%s cannot be listed (%s)" % (rel(e.filename), e.strerror))):
            dirs.sort()
            for n in sorted(dirs + names):
                mark(os.path.join(d, n))
    top = sorted(os.listdir(ROOT))
    for n in top:
        mark(os.path.join(ROOT, n))
    return files, top, sorted(set(refused))


def own_changes(before, now):
    """Texts naming every entry watched that was added, changed or removed (a name at the top by the top's list), and
    every entry now that is refused (own_marks)."""
    fb, tb = before[0], before[1]
    fn, tn = now[0], now[1]
    bad = []
    for name in sorted(set(fn) - set(fb)):
        if name not in tn:                    # a name at the top is named below, by the names at the top
            bad.append("added %s" % name)
    for name in sorted(set(fb) - set(fn)):
        if name not in tb:
            bad.append("removed %s" % name)
    for name in sorted(set(fb) & set(fn)):
        if fb[name] != fn[name]:
            bad.append("changed %s" % name)
    for name in sorted(set(tn) - set(tb)):
        bad.append("added %s at the tree's top" % name)
    for name in sorted(set(tb) - set(tn)):
        bad.append("removed %s at the tree's top" % name)
    if len(now) > 2:
        bad += [x for x in now[2] if x not in (before[2] if len(before) > 2 else [])]
    return bad


def stat_fields(pid):
    """(state letter, start time in clock ticks, parent's PID) of a process from /proc/<pid>/stat, or None when it is gone."""
    try:
        with open("/proc/%d/stat" % pid, "rb") as f:
            st = f.read()
    except OSError:
        return None
    rest = st[st.rfind(b")") + 2:].split()
    try:
        return rest[0].decode("ascii", "replace"), int(rest[19]), int(rest[1])
    except (IndexError, ValueError):
        return None


def alive(pid):
    """A process that exists and has not ended: every state but a zombie (Z) and a dead one (X, x). A stopped (T) or
    traced (t) process is alive: it runs again when it is woken (GF2R5, B; WF2d's F2)."""
    f = stat_fields(pid)
    return f is not None and f[0] not in ("Z", "X", "x")


def from_the_gate(pid):
    """Whose a process is, by its line of parents in /proc: True when the line leads to this process, the gate; False when
    it leads elsewhere (another gate's under gates/run --jobs, which runs several in one container); None when a process
    on the line ended while it was read. The gate being the subreaper of its descendants' orphans, everything the
    generator starts, however deep and in whatever session, keeps a line to the gate (GF2R6)."""
    while True:
        f = stat_fields(pid)
        if f is None:
            return None
        if f[2] == os.getpid():
            return True
        if f[2] <= 0:
            return False
        pid = f[2]


REAP_WITHIN_S = 30.0     # how long the gate goes on looking and killing; past it the run is a FAIL by name (GF2R5, B)


class Left(Exception):
    """Processes of the generator's run still alive when the gate stopped looking (REAP_WITHIN_S)."""


def look(p, before, all_new):
    """One look at the processes that appeared since `before` (a {pid: start time} of the processes there before the run:
    a PID taken again by a new process has another start time, so it counts as new) and descend from the gate
    (from_the_gate; every new one with all_new, for a system where the gate could not be made the subreaper). Returns three
    lists, the generator itself in none: those alive; those that have ended, which are collected here; and those whose line of
    parents could not be read whole, so that whose they are is not known.

    Every new process the look lists, in any state, keeps the gate looking: one that ended between the listing and its
    read, or is a zombie, may have forked a child the listing came too early to show (WF2d's chain; GF2R5's own run of
    chain:49 and chain:51). The gate is the subreaper of the generator's orphans, so their zombies are its children and it
    reaps them here. A new process whose line of parents leads elsewhere is not the generator's and is left alone; one
    whose line could not be read whole is looked at again, and not killed on that look (GF2R6)."""
    new = [x for x, start in pids().items() if (x not in before or before[x] != start) and x != p.pid and x != os.getpid()]
    ours = dict((x, True if all_new else from_the_gate(x)) for x in new)
    new = [x for x in new if ours[x] is not False]
    now = sorted(x for x in new if ours[x] and alive(x))
    for x in new:
        if x not in now:
            reap(x)
    return now, [x for x in new if x not in now and ours[x]], [x for x in new if ours[x] is None]


def let_end(p, before, within_s, all_new):
    """Give what the generator started within_s seconds to end by itself once the generator has: a pool's helpers and the
    tracker of shared memory see their parent end and end after it, and a gate that looks at once refuses an honest
    generator for them (GF2R6's mends, after two verifiers' runs). Kills nothing and names nothing: what is still there
    afterwards is end_processes's to find. A kept signal ends the time given."""
    t_end = time.monotonic() + within_s
    while time.monotonic() < t_end and SIGNALS["first"] is None:
        if not any(look(p, before, all_new)):
            return
        time.sleep(0.01)


def first_five(them):
    return ", ".join(map(str, them[:5])) + (", ..." if len(them) > 5 else "")


def end_processes(p, before, within_s=None, all_new=False):
    """Kill the generator, its session and every process of its run still alive (look), and go on looking until one look
    lists none. Each look comes before that round's kills, so every process found is named. There is no bound in rounds;
    past within_s seconds (by a clock nobody can set) whatever keeps the gate looking is named and raises Left, which the
    caller turns into a FAIL by name. Reaps the generator. Returns the processes other than the generator found alive."""
    within_s = REAP_WITHIN_S if within_s is None else within_s
    found = set()
    t_end = time.monotonic() + within_s
    while True:
        now, ended, unread = look(p, before, all_new)
        found.update(now)
        if p.poll() is None:              # once it has ended and is collected, its number may be another process's
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except (OSError, AttributeError):
                pass
            try:
                p.kill()
            except OSError:
                pass
        if not (now or ended or unread) and p.poll() is not None:
            break                         # this look listed no new process, and the generator has ended: the gate has looked
        for pid in now:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
        if time.monotonic() > t_end:
            living = now + ([p.pid] if p.poll() is None else [])
            what = ["%d process(es) of the generator's run still alive (%s)" % (len(living), first_five(living))] if living else []
            if unread:
                what.append("%d new process(es) whose line of parents was never read whole, so that whose they are is not known (%s)" % (len(unread), first_five(unread)))
            if ended:
                what.append("%d process(es) of its run that ended and were not collected by their parent (%s)" % (len(ended), first_five(ended)))
            raise Left("after %g s of looking, %s: nothing after this is judged" % (within_s, "; ".join(what)))
        time.sleep(0.01)
    return sorted(found)


def pids():
    """Every process listed in /proc (Linux) with its start time, {pid: start}; a process listed and gone before its
    start time could be read has start None. Empty elsewhere."""
    if not os.path.isdir("/proc"):
        return {}
    out = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            f = stat_fields(int(d))
            out[int(d)] = None if f is None else f[1]
    return out


def reap(pid):
    """Collect a zombie that is the gate's child (an orphan of the generator's, the gate being their subreaper)."""
    try:
        os.waitpid(pid, os.WNOHANG)
    except OSError:
        pass


def subreaper():
    """Linux: make the gate the reaper of its descendants' orphans (prctl PR_SET_CHILD_SUBREAPER, 36), so a process
    of the generator's that ends after its parent stays the gate's to collect, never init's. True if set."""
    if not sys.platform.startswith("linux"):
        return False
    try:
        return ctypes.CDLL(None, use_errno=True).prctl(36, 1, 0, 0, 0) == 0
    except (OSError, AttributeError):
        return False


def wait_for(p, timeout):
    """Wait for the generator to end; False when it has not in `timeout` seconds, or when a signal the gate catches has come
    (the caller's hold keeps it, Held). Not Popen.wait: under a hold no handler ends it, so a signal would wait the timeout out;
    and without one a handler that raises inside it, between its taking Popen's own lock and its try, leaves the lock
    taken, and every later poll() then answers None, as if the generator never ended (GF2R6)."""
    t_end = time.monotonic() + timeout
    while True:
        if p.poll() is not None:
            return True
        if SIGNALS["first"] is not None or time.monotonic() > t_end:
            return False
        time.sleep(0.01)


def tree_hash(paths):
    """A hash over files and directories (every file under them, in path order): what ngspice reads of the kit."""
    h = hashlib.sha256()
    files = []
    for p in paths:
        if os.path.isdir(p):
            for d, dirs, names in os.walk(p):
                dirs.sort()
                files += [os.path.join(d, n) for n in sorted(names)]
        elif os.path.exists(p):
            files.append(p)
    for f in sorted(files):
        h.update(f.encode("utf-8") + b"\0")
        with open(f, "rb") as fh:
            h.update(fh.read() + b"\0")
    return h.hexdigest(), len(files)


def kit_paths(kit):
    """The files of the kit ngspice reads for the gate's decks: the kit's ngspice directory (models, OSDI, .spiceinit)."""
    try:
        init = kits.path_of(kit, "init")
    except RuntimeError:
        return []                 # outside the image there is no kit, and no simulation can run either
    return [os.path.dirname(init)]


# ------------------------------------------------------------------ the parcel's files

def clear(q):
    """Take away what is at q, left by an earlier run: a directory with everything in it; anything else (a file, a link, a
    FIFO) by its name alone, never what a link points to."""
    if os.path.isdir(q) and not os.path.islink(q):
        shutil.rmtree(q)
    elif os.path.lexists(q):
        os.remove(q)


def start_and_end(cmd, out, before, timeout, left_to_end_s, all_new):
    """Start the generator, wait for it, and leave no process of its run alive, all of it under one hold (Held): a signal
    that comes at any moment from before the start to after the last look, and any number of them, waits until the
    processes are dead, and is raised then. Returns (whether its time ran out, the processes it left, its exit code)."""
    with Held():
        # Its output goes to a file, not a pipe: a process it leaves would hold a pipe open, and the gate waits on the
        # generator alone. The file is kept for a reader and never parsed.
        with open(out + ".stdout.txt", "wb") as log:
            p = subprocess.Popen(cmd, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            timed_out = False
            try:
                timed_out = not wait_for(p, timeout)
                if not timed_out:
                    let_end(p, before, left_to_end_s, all_new)
            finally:
                # The rule (a): no process of the parcel's may outlive its run, however it ended (exit, timeout, a
                # signal, an error of the gate's): its whole session, then every process that appeared while it ran and
                # descends from the gate, looked for until a look finds none (Left past REAP_WITHIN_S: a FAIL by name,
                # nothing after it judged).
                try:
                    left = end_processes(p, before, all_new=all_new)
                except Left as exc:
                    raise nl.Refused(str(exc))
        code = p.returncode
        del p                             # its __del__ is Python's own code: run here, where no handler raises in it
    return timed_out, left, code


def signal_name(num):
    """A signal by its name; a real-time one has none of its own in Python's list."""
    try:
        return signal.Signals(num).name
    except ValueError:
        return "a real-time signal"


def run_generator(gen, prof_path, out, mismatch, timeout, left_to_end_s):
    try:
        clear(out)
        clear(out + ".stdout.txt")
        os.makedirs(out)
    except OSError as exc:
        raise Stop("the directory the generator is to write in, %s, could not be made anew (%s): something an earlier run left under build/gate-F2/ "
                   "is in its way; remove it" % (rel(out), exc.strerror or exc))
    cmd = PY + [gen, "--profile", prof_path, "--out", out] + (["--mismatch"] if mismatch else [])
    whole = subreaper()
    timed_out, left, code = start_and_end(cmd, out, pids(), timeout, left_to_end_s, not whole)
    if timed_out:
        raise nl.Refused("the generator did not finish in %d s (its session killed%s)"
                         % (timeout, (", and %d other process(es) it left: %s" % (len(left), first_five(left))) if left else ""))
    if left:
        raise nl.Refused("the generator left %d process(es) running, alive %g s after it exited (killed: %s)" % (len(left), left_to_end_s, first_five(left)))
    if code < 0:
        raise nl.Refused("the generator was ended by signal %d (%s) (its output is in %s.stdout.txt)" % (-code, signal_name(-code), rel(out)))
    if code != 0:
        raise nl.Refused("the generator exited with %d (its output is in %s.stdout.txt)" % (code, rel(out)))
    files = sorted(os.listdir(out))
    if files != ["sampler.json", "sampler.spice"]:
        raise nl.Refused("the generator wrote %s in %s; the gate expects exactly sampler.json and sampler.spice" % (files, rel(out)))
    try:
        regular_bytes(os.path.join(out, "sampler.json"))      # looked at before read_declaration opens it
        text = regular_bytes(os.path.join(out, "sampler.spice")).decode("utf-8")
    except (NotRegular, UnicodeDecodeError) as exc:
        raise nl.Refused(str(exc))
    return text, os.path.join(out, "sampler.json")


def strip_mm(subs, models):
    out = {}
    for name, sub in subs.items():
        els = []
        for n, (kind, inst, nodes, model, params) in sub["elements"]:
            p = dict(params)
            if kind == "x" and model in models:
                p.pop("mm_ok", None)
            els.append((kind, inst, tuple(nodes), model, tuple(sorted(p.items()))))
        out[name] = (tuple(sub["pins"]), tuple(els))
    return out


def laid_out(subs, models, top="sampler"):
    """The transistors of the whole sampler as it is laid out: {(model, w, l, ng): how many}, each subcircuit counted as often
    as it stands there and a transistor with m copies as m. By value, to nine figures: 0.5u, 500n and 5e-7 are one
    size, and an absent m or ng is the kit's default, 1. No name of an instance or a subcircuit is in it, so a new name is no
    change, and a cell used twice as often is one (GF2R6's mends: until then the lines of the definitions were compared by
    their names, so a sampler of equal cells whose number follows the profile was refused and a renamed one passed)."""
    done = {}
    for name, sub in subs.items():                # a subcircuit uses only those above it (netlist.py)
        got = done[name] = {}
        for _, (kind, inst, nodes, model, params) in sub["elements"]:
            if kind != "x":
                continue
            if model in models:
                def value(key, default=None):
                    return "%.9g" % nl.scaled(params[key]) if key in params else default
                inner = {(model, value("w"), value("l"), value("ng", "1")): float(value("m", "1"))}
            else:
                inner = done[model]
            for size, count in inner.items():
                got[size] = got.get(size, 0.0) + count
    return done[top]


def slower_profile(prof_path):
    """The second profile (both gate delays doubled, and the chain delays if the profile has them), written and read
    by the gate before the parcel's first process."""
    data = read_json(prof_path)
    for table in ("gate_delay_ps", "chain_delay_ps"):
        for c in data.get(table, {}).values():
            if not isinstance(c, dict):
                continue
            for key in ("value", "range"):
                if key in c:
                    c[key] = [2 * x for x in c[key]] if key == "range" else 2 * c[key]
    data["written_by"] = "gate F2: the profile under test with both gate delays doubled (second-profile check)"
    p2 = os.path.join(ROOT, "build", "gate-F2", "profile_slower.json")
    try:
        os.makedirs(os.path.dirname(p2), exist_ok=True)
        clear(p2)
        with io.open(p2, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=1)
    except OSError as exc:
        raise Stop("the second profile, %s, could not be written (%s): something an earlier run left there is in its way; remove it" % (rel(p2), exc.strerror or exc))
    profile_mod.load(p2)
    return p2


def check_0(args, auth, prof, prof_path, corner, p2=None):
    """The interface: the generator, the netlist's allow-list, mismatch on every transistor, the declaration,
    and a second profile. Returns (netlist text, mismatch netlist text, declaration) or None."""
    gen = os.path.join(args.work, "generate.py")
    models = set(auth["netlist_rules"]["transistor_models"])
    tmo, end = auth["interface"]["generator_timeout_s"], auth["interface"]["left_to_end_s"]
    base = os.path.join(ROOT, "build", "gate-F2", "gen")
    if not os.path.isfile(gen):
        say("FAIL", "0a", "there is no generator at %s" % rel(gen))
        return None
    try:
        text, decl_path = run_generator(gen, prof_path, os.path.join(base, "nominal"), False, tmo, end)
        subs = nl.read_netlist(text, "sampler", PINS, models, "the netlist")
        tr = nl.transistors(subs, models)
        caps = sum(1 for s in subs.values() for _, e in s["elements"] if e[0] == "c")
        say("PASS", "0a", "the generator ran as its own process; the netlist is inside the allow-list: %d subcircuit(s), %d transistors, %d capacitors"
            % (len(subs), len(tr), caps))
    except nl.Refused as exc:
        say("FAIL", "0a", "refused: %s" % exc)
        return None
    try:
        mtext, _ = run_generator(gen, prof_path, os.path.join(base, "mismatch"), True, tmo, end)
        msubs = nl.read_netlist(mtext, "sampler", PINS, models, "the netlist written with --mismatch")
        if strip_mm(msubs, models) != strip_mm(subs, models):
            raise nl.Refused("the netlist written with --mismatch is not the same circuit as the one written without it")
        mtr = nl.transistors(msubs, models)
        off = [inst for _, _, inst, _, p in mtr if p.get("mm_ok") != "1"]
        if off:
            raise nl.Refused("with --mismatch, %d transistors do not carry mm_ok=1 (%s); every transistor must vary" % (len(off), ", ".join(off[:5])))
        say("PASS", "0b", "with --mismatch the same circuit, and all %d transistors carry mm_ok=1, so every one varies" % len(mtr))
    except nl.Refused as exc:
        say("FAIL", "0b", "refused: %s" % exc)
        return None
    try:
        decl = nl.read_declaration(decl_path, DECL_KEYS)
        vmax = corner["supply_v"]
        cm = decl["input_common_mode_v"]
        if decl["subckt"] != "sampler" or decl["pins"] != PINS:
            raise nl.Refused("the declaration names %s with pins %s; the gate needs sampler with %s" % (decl["subckt"], decl["pins"], PINS))
        if decl["supply"] != "core_v":
            raise nl.Refused("the declaration's supply is %r; the gate knows only core_v" % decl["supply"])
        if not (isinstance(cm, list) and len(cm) == 2 and all(number(x, positive=False) for x in cm)
                and 0.0 < cm[0] <= cm[1] < vmax):
            raise nl.Refused("input_common_mode_v must be [lo, hi] in V with 0 < lo <= hi < %.3g (the slow corner's supply); it is %r" % (vmax, cm))
        ck = decl["clock"]
        if not isinstance(ck, dict) or ck.get("samples_on") != "rise" or ck.get("low_v") != 0 or ck.get("high_v") != "supply":
            raise nl.Refused("the clock must be declared {low_v: 0, high_v: \"supply\", samples_on: \"rise\", edge_ps_designed_for: N}; it is %r" % (ck,))
        if not number(ck.get("edge_ps_designed_for")):
            raise nl.Refused("the clock's edge_ps_designed_for is not a number above 0")
        if decl["output_polarity"] != "outp high when inp is above inn":
            raise nl.Refused("output_polarity must read 'outp high when inp is above inn'")
        say("PASS", "0c", "the declaration: common mode %.3f to %.3f V, clock 0 to the supply, sampling on the rising edge, designed for edges of %g ps"
            % (cm[0], cm[1], ck["edge_ps_designed_for"]))
    except nl.Refused as exc:
        say("FAIL", "0c", "refused: %s" % exc)
        return None
    try:
        if p2 is None:
            p2 = slower_profile(prof_path)
        text2, _ = run_generator(gen, p2, os.path.join(base, "slower"), False, tmo, end)
        subs2 = nl.read_netlist(text2, "sampler", PINS, models, "the netlist from the second profile")
        a, b = laid_out(subs, models), laid_out(subs2, models)
        na, nb = sum(a.values()), sum(b.values())
        same = sum(min(a[size], b[size]) for size in a if size in b)
        if max(na, nb) - same < 1e-6:
            raise nl.Refused("with both gate delays doubled the generator wrote a sampler of the same transistors, %g by model, w, l and ng: "
                             "neither their sizes nor their number come from the profile" % na)
        say("PASS", "0d", "second profile (both gate delays doubled): as laid out, the sampler has %g transistors from the profile and %g from the second, "
            "and %g are the same in both (by model, w, l and ng)" % (na, nb, same))
    except (nl.Refused, profile_mod.ProfileError) as exc:
        say("FAIL", "0d", "refused: %s" % exc)
        return None
    # the simulator is given the netlist as the gate read it, written again, never the parcel's own text
    return nl.write_netlist(subs), nl.write_netlist(msubs), decl


# ------------------------------------------------------------------ decks

def clocks(targets, auth, f_ghz):
    """(period, edge time, the gate's clock, the stretched clock), the times in ps."""
    period = 1000.0 / f_ghz
    edge = targets["stand_ins"]["ideal_phase_source"]["edge_time_of_period"] * period
    hs = auth["clock"]["stretched"]["high_in_half_periods"]
    return period, edge, bench.Clock(period / 2.0, period / 2.0, edge, period), bench.Clock(period / 2.0, hs * period / 2.0, edge, period)


class Setup(object):
    def __init__(self, targets, auth, prof, corner, decl, text, mtext, opts):
        L = targets["pass_lines"]["F2"]
        self.lines = L
        self.auth = auth
        self.kit = prof.kit
        self.corner = corner
        self.vdd = corner["supply_v"]
        self.text, self.mtext = text, mtext
        self.cell = auth["resolve"]["load"]
        self.nload = auth["resolve"]["load"]["count"]
        self.f_ghz = opts["clock_ghz"]
        self.period, self.edge, self.fast, self.slow = clocks(targets, auth, self.f_ghz)
        self.td = opts["resolve_ps"]
        self.A = L["smallest_input_mv_pp"] / 2.0 / 1000.0
        T = L["common_mode_tone_line"]
        self.E = T["differential_eye_mv_pp"][auth["tone"]["eye_rate"]] / 2.0 / 1000.0
        self.dfin = L["metastability_final_input_max_mv"] / 1000.0
        self.tone_on = not opts["tone_off"]
        self.tone_amp = T["tone_mv_pp"] / 2.0 / 1000.0
        self.tone_ghz = T["tone_mhz"] / 1000.0
        self.offsets = [opts["phase_base"] + o for o in opts["offsets"]] if self.tone_on else [None]
        self.locked = list(auth["tone"]["locked_phases_deg"]) if self.tone_on else [None]
        self.full = auth["resolve"]["full_swing_v"]
        self.step = auth["resolve"]["input_step_ps"]
        cm = decl["input_common_mode_v"]
        self.cm_lo, self.cm_hi = float(cm[0]), float(cm[1])
        self.cm_mid = 0.5 * (self.cm_lo + self.cm_hi)
        self.mm_section = corner["process_section"] + "_mismatch"
        self.seeds = opts["seeds"]

    def tone(self, off):
        return None if off is None else (self.tone_amp, self.tone_ghz, off)


def head(su, mismatch=False):
    return [su.mtext if mismatch else su.text, "Vss vss 0 0", "Vddl vddl 0 {vdd}", "Vdd vdd 0 {vdd}"]


def pattern(su, small):
    out = []
    for _ in range(su.auth["resolve"]["repeats"]):
        out += [su.full, -small, -su.full, small]
    return out


def hold_time(auth, edge, clock, n):
    """When cycle n's decision is read the second time: before the next rising edge begins."""
    return clock.edge_at(n + 1) - auth["resolve"]["hold_read_edges_before_next"] * edge


def hold_at(su, clock, n):
    return hold_time(su.auth, su.edge, clock, n)


def resolve_measures(su, k, values, clock, signs=None):
    """Validity at the deadline for every cycle, the same again late in the cycle (the decision held to the next
    edge), and crossing times for the cycles after a decision the other way. signs: the decision each cycle must
    take (+1 outp high, -1 outn high); by default the sign of its input against zero (check 1 and 2: the inputs are
    absolute). The ladder and 5a give it: their inputs are placed about the sampler's own balance point, and a cycle
    is classed by the decision it must take there, never by its sign against zero (GF2R5, A: the lead's ruling)."""
    signs = [1 if v > 0 else -1 for v in values] if signs is None else signs
    lines, asked, opt = [], [], []
    for n, v in enumerate(signs):
        te = clock.edge_at(n)
        for side in ("p", "n"):
            nm = "g_v%d_%d_%s" % (k, n, side)
            lines.append(bench.find_at(nm, "v(o%s%d)" % (side, k), te + su.td))
            asked.append(nm)
            nm = "g_h%d_%d_%s" % (k, n, side)
            lines.append(bench.find_at(nm, "v(o%s%d)" % (side, k), hold_at(su, clock, n)))
            asked.append(nm)
        if n and (signs[n - 1] > 0) != (v > 0):
            hi, lo = ("op%d" % k, "on%d" % k) if v > 0 else ("on%d" % k, "op%d" % k)
            for nm, node, lvl, d in (("g_t%d_%d_h" % (k, n), hi, su.auth["resolve"]["valid_high_of_supply"] * su.vdd, "rise"),
                                     ("g_t%d_%d_l" % (k, n), lo, su.auth["resolve"]["valid_low_of_supply"] * su.vdd, "fall")):
                lines.append(".meas tran %s when v(%s)=%.9g %s=1 from=%.4fp to=%.4fp" % (nm, node, lvl, d, te, clock.edge_at(n + 1)))
                opt.append(nm)
    return lines, asked, opt


def pattern_cases(su, sizes, cms):
    """The cases of a pattern deck: (k, common mode, small input, tone offset) for every size, end and offset."""
    cases, k = [], 0
    for cm in cms:
        for d in sizes:
            for off in su.offsets:
                cases.append((k, cm, d, off))
                k += 1
    return cases


def deck_pattern(su, name, cases, power=False, kick=False):
    """Check 1's pattern on the gate's clock for each case, the tone (if on) free-running at the case's offset."""
    c = su.fast
    body = head(su) + [c.line("clk", "clk")]
    asked, opt, meas = [], [], []
    n_end = 0
    for k, cm, d, off in cases:
        vals = pattern(su, d)
        n_end = max(n_end, len(vals))
        body += ["Vdd%d vdd%d 0 {vdd}" % (k, k)]
        body += bench.pwl_input(k, cm, vals, c, settle=su.step, tone=su.tone(off))
        body += bench.instance(k, "clk", su.nload, su.kit, su.cell, supply="vdd%d" % k)
        l, a, o = resolve_measures(su, k, vals, c)
        meas += l
        asked += a
        opt += o
        if power:
            meas.append(bench.avg("g_i%d" % k, "i(Vdd%d)" % k, c.edge_at(0), c.edge_at(len(vals))))
            asked.append("g_i%d" % k)
    if kick:
        kb = su.auth["kickback"]
        base = len(cases)
        for j, rs in enumerate(kb["source_ohm"]):
            k = base + j
            body += bench.pwl_input(k, su.cm_mid, [su.A] * kb["cycles"], c, settle=su.step, rs_ohm=rs)
            body += bench.instance(k, "clk", su.nload, su.kit, su.cell)
            t1, t2 = c.edge_at(kb["from_cycle"]), c.edge_at(kb["cycles"])
            dexp = "par('v(ip%d)-v(in%d)-v(sp%d)+v(sn%d)')" % (k, k, k, k)
            cexp = "par('(v(ip%d)+v(in%d)-v(sp%d)-v(sn%d))/2')" % (k, k, k, k)
            for nm, kind, e in (("dmax", "max", dexp), ("dmin", "min", dexp), ("cmax", "max", cexp), ("cmin", "min", cexp)):
                meas.append(".meas tran g_kb%d_%s %s %s from=%.4fp to=%.4fp" % (k, nm, kind, e, t1, t2))
                asked.append("g_kb%d_%s" % (k, nm))
            n_end = max(n_end, kb["cycles"])
    body += [bench.tran(c.edge_at(n_end) + 10.0, step=10.0)] + meas
    return {"name": name, "section": su.corner["process_section"], "body": "\n".join(body), "asked": asked, "optional": opt, "seed": None}


def deck_balance(su):
    """The balance point after a full-swing decision the other way, each sign: a search on the stretched clock,
    a test edge after every conditioning edge. No tone."""
    c = su.slow
    a = su.auth["regeneration"]
    steps = bench.search_steps(a["balance_reach_mv"] / 1000.0, a["balance_ratio"], a["balance_steps"])
    body = head(su) + [c.line("clk", "clk")]
    asked = []
    ncyc = 2 * len(steps) + 1
    for k, sign in ((0, 1), (1, -1)):
        cond = [(2 * m, -sign * su.full) for m in range(len(steps) + 1)]
        body += bench.search_input(k, su.cm_mid, su.vdd, c, [2 * m + 1 for m in range(len(steps))], steps, cond=cond, ramp_ps=su.step)
        body += bench.instance(k, "clk", su.nload, su.kit, su.cell)
        body.append(bench.find_at("g_b%d" % k, "v(sk%d)" % k, c.edge_at(ncyc) - 1.0))
        asked.append("g_b%d" % k)
    body.append(bench.tran(c.edge_at(ncyc), step=10.0))
    return {"name": "f2_balance", "section": su.corner["process_section"], "body": "\n".join(body), "asked": asked, "optional": [], "seed": None}


def deck_ladder(su, xp, xn):
    c = su.slow
    lad = [d / 1000.0 for d in su.auth["regeneration"]["ladder_mv"]]
    body = head(su) + [c.line("clk", "clk")]
    opt = []
    k = 0
    for sign, x in ((1, xp), (-1, xn)):
        for d in lad:
            vals = [-sign * su.full, x + sign * d]
            body += bench.pwl_input(k, su.cm_mid, vals, c, settle=su.step)
            body += bench.instance(k, "clk", su.nload, su.kit, su.cell)
            l, _, o = resolve_measures(su, k, vals, c, signs=[-sign, sign])     # each rung decides `sign`, about the balance point
            body += [m for m in l if " when " in m]
            opt += o
            k += 1
    body.append(bench.tran(c.edge_at(2), step=10.0))
    return {"name": "f2_ladder", "section": su.corner["process_section"], "body": "\n".join(body), "asked": [], "optional": opt, "seed": None}


def bandwidth_deck_name(ph):
    return "f2_bandwidth" if ph is None else "f2_bandwidth_tone%03d" % int(round(ph))


def deck_bandwidth(su, ph=None):
    """Check 4 at one held phase of the common-mode tone (None: no tone), as check 3 holds it (section C of
    brief-GF2R3.md: the tone line's 'every F2 line met with it on'). Before every test edge comes one full-swing
    decision, the same way in every instance, so that all five points are found after the same history. Until GF2R6
    there was none: the last decision of the search itself moved the point it was looking for, by as much as the
    sampler remembers, and the response read 0.82 to 1.00 on one sampler by where the search started."""
    c = su.slow
    b = su.auth["bandwidth"]
    steps = bench.search_steps(b["reach_mv"] / 1000.0, b["ratio"], b["steps"])
    f = su.lines["input_passes_ghz"]
    if abs((c.period * f / 1000.0) - round(c.period * f / 1000.0)) > b["whole_periods_within"]:
        raise Stop("the stretched clock's period (%.4f ps) is not a whole number of the %g GHz sine's periods" % (c.period, f))
    body = head(su) + [c.line("clk", "clk")]
    asked = []
    n = b["phases"]
    for k in range(n + 1):
        sine = None if k == n else (b["amplitude_mv"] / 1000.0, f, 2 * math.pi * k / n)
        body += bench.search_input(k, su.cm_mid, su.vdd, c, [2 * m + 1 for m in range(len(steps))], steps, sine=sine,
                                   cond=[(2 * m, su.full) for m in range(len(steps))], ramp_ps=su.step,
                                   locked=None if ph is None else (su.tone_amp, su.tone_ghz, ph))
        body += bench.instance(k, "clk", su.nload, su.kit, su.cell)
        body.append(bench.find_at("g_w%d" % k, "v(sk%d)" % k, c.edge_at(2 * len(steps)) - 1.0))
        asked.append("g_w%d" % k)
    body.append(bench.tran(c.edge_at(2 * len(steps)), step=10.0))
    return {"name": bandwidth_deck_name(ph), "section": su.corner["process_section"], "body": "\n".join(body), "asked": asked, "optional": [], "seed": None}


def offset_deck_name(seed, ph):
    return "f2_offset_seed%d_%s" % (seed, "notone" if ph is None else "tone%03d" % int(round(ph)))


def deck_offset(su, seed, count, ph):
    c = su.slow
    o = su.auth["offset"]
    steps = bench.search_steps(o["reach_mv"] / 1000.0, o["ratio"], o["steps"])
    body = head(su, mismatch=True) + [c.line("clk", "clk")]
    asked = []
    locked = None if ph is None else (su.tone_amp, su.tone_ghz, ph)
    for k in range(count):
        body += bench.search_input(k, su.cm_mid, su.vdd, c, list(range(len(steps))), steps, locked=locked)
        body += bench.instance(k, "clk", su.nload, su.kit, su.cell)
        body.append(bench.find_at("g_o%d" % k, "v(sk%d)" % k, c.edge_at(len(steps)) - 1.0))
        asked.append("g_o%d" % k)
    body.append(bench.tran(c.edge_at(len(steps)), step=10.0))
    return {"name": offset_deck_name(seed, ph), "section": su.mm_section, "body": "\n".join(body), "asked": asked, "optional": [], "seed": seed}


def control_values(su, xp, xn, dc):
    vals = []
    for _ in range(su.auth["resolve"]["repeats"]):
        vals += [su.full, xn - dc, -su.full, xp + dc]
    return vals


def control_signs(su):
    """The decision each of control_values' cycles must take: d_c below the balance point after a positive decision
    is a negative decision, d_c above the one after a negative decision a positive one, whatever their signs
    against zero (GF2R5, A)."""
    return [1, -1, -1, 1] * su.auth["resolve"]["repeats"]


def deck_control(su, xp, xn, dc, sign=1):
    """5a: the input below the smallest, on the gate's clock (check 1's pattern, the tone at check 1's offsets) and
    on the stretched clock (no tone), there on the side of `sign` (the side whose fit predicts it)."""
    body = head(su) + [su.fast.line("clkf", "clkf"), su.slow.line("clks", "clks")]
    asked, opt = [], []
    vals = control_values(su, xp, xn, dc)
    nf = len(su.offsets)
    for k, off in enumerate(su.offsets):
        body += bench.pwl_input(k, su.cm_mid, vals, su.fast, settle=su.step, tone=su.tone(off))
        body += bench.instance(k, "clkf", su.nload, su.kit, su.cell)
        l, a, o = resolve_measures(su, k, vals, su.fast, signs=control_signs(su))
        body += l
        asked += a
        opt += o
    xs = xp if sign > 0 else xn
    for k, v in ((nf, xs + sign * dc), (nf + 1, xs + sign * su.A)):
        sv = [-sign * su.full, v]
        body += bench.pwl_input(k, su.cm_mid, sv, su.slow, settle=su.step)
        body += bench.instance(k, "clks", su.nload, su.kit, su.cell)
        l, _, o = resolve_measures(su, k, sv, su.slow, signs=[-sign, sign])
        body += [m for m in l if " when " in m]
        opt += o
    body.append(bench.tran(max(su.fast.edge_at(len(vals)), su.slow.edge_at(2)) + 10.0, step=10.0))
    return {"name": "f2_control", "section": su.corner["process_section"], "body": "\n".join(body), "asked": asked, "optional": opt, "seed": None}


def run_deck(job):
    """Run one deck; return (name, measures or None, refusal text or None, seconds). Top level, for the pool."""
    kit, corner, d, timeout = job
    t0 = time.monotonic()
    c = dict(corner, process_section=d["section"])
    try:
        # The gate's harness only (lead.md, 23:05): one thread per simulator; never part of what a parcel provides.
        # No 'run' in it: sim/spice.py runs ngspice with -b, which runs the deck's analysis itself; a 'run' here runs
        # it again and prints every measurement twice (measured on aibox; GF2's ledger, 23:18).
        body = d["body"] + "\n".join(["", ".control", "set num_threads=1", ".endc"])
        r = spice.run(kit, c, body, d["name"], cells=False, seed=d["seed"], timeout=timeout)
        m = nl.measures(r.log, d["asked"], d["optional"])
        return d["name"], m, None, time.monotonic() - t0
    except (spice.SpiceError, nl.Refused) as exc:
        text = " | ".join(x.strip() for x in str(exc).splitlines() if x.strip()) or repr(exc)
        return d["name"], None, cut(text), time.monotonic() - t0


def run_many(su, decks, jobs):
    signal_taken()
    to = su.auth["simulator"]["timeout_s"]
    if jobs > 1 and len(decks) > 1:
        # threads, each starting one simulator process: no second Python, and nothing imported by name (section A)
        with ThreadPoolExecutor(max_workers=min(jobs, len(decks))) as ex:
            out = list(ex.map(run_deck, [(su.kit, su.corner, d, to) for d in decks]))
    else:
        out = [run_deck((su.kit, su.corner, d, to)) for d in decks]
    return {name: (m, err, dt) for name, m, err, dt in out}


# ------------------------------------------------------------------ evaluation

def worse(a, b):
    """The later of two resolve times; a NaN, once met, stays (it is judged by finite() and fails by name)."""
    if math.isnan(a) or math.isnan(b):
        return float("nan")
    return max(a, b)


EDGE_TOL_PS = 1e-3      # a thousandth of a ps: far below the transient's 10 ps step, far above the rounding of t * 1e12


def judge_resolve(su, m, k, values, clock, kinds=None):
    """(all good, worst resolve time ps (inf if a crossing is missing), list of faults). Every value read must be finite.
    kinds, if given, gets one word per fault: late (not valid at the deadline), hold (valid, then not held), before
    (a crossing before its own edge), nan, absent."""
    kinds = [] if kinds is None else kinds
    faults = []
    worst = 0.0
    hi_l = su.auth["resolve"]["valid_high_of_supply"] * su.vdd
    lo_l = su.auth["resolve"]["valid_low_of_supply"] * su.vdd
    for n, v in enumerate(values):
        vp, vn = m.get("g_v%d_%d_p" % (k, n)), m.get("g_v%d_%d_n" % (k, n))
        if vp is None or vn is None:
            faults.append("cycle %d: an output at the deadline was not read" % n)
            kinds.append("absent")
            continue
        if not (math.isfinite(vp) and math.isfinite(vn)):
            faults.append("cycle %d: an output at the deadline is not a finite number" % n)
            kinds.append("nan")
            continue
        hi, lo = (vp, vn) if v > 0 else (vn, vp)
        if not (hi >= hi_l and lo <= lo_l):
            faults.append("cycle %d (%+.4g mV): at the deadline outp %.3f V, outn %.3f V" % (n, v * 1000, vp, vn))
            kinds.append("late")
        else:
            hp, hn = m.get("g_h%d_%d_p" % (k, n)), m.get("g_h%d_%d_n" % (k, n))
            if hp is None or hn is None:
                faults.append("cycle %d: an output before the next edge was not read" % n)
                kinds.append("absent")
            elif not (math.isfinite(hp) and math.isfinite(hn)):
                faults.append("cycle %d: an output before the next edge is not a finite number" % n)
                kinds.append("nan")
            else:
                hhi, hlo = (hp, hn) if v > 0 else (hn, hp)
                if not (hhi >= hi_l and hlo <= lo_l):
                    faults.append("cycle %d (%+.4g mV): right at the deadline, not held to the next edge: outp %.3f V, outn %.3f V at %.1f ps"
                                  % (n, v * 1000, hp, hn, hold_at(su, clock, n) - clock.edge_at(n)))
                    kinds.append("hold")
        if n and (values[n - 1] > 0) != (v > 0):
            th, tl = m.get("g_t%d_%d_h" % (k, n)), m.get("g_t%d_%d_l" % (k, n))
            if th is None or tl is None:
                worst = worse(worst, float("inf"))
            elif not (math.isfinite(th) and math.isfinite(tl)):
                worst = float("nan")
                faults.append("cycle %d: a crossing time is not a finite number" % n)
                kinds.append("nan")
            else:
                t = max(th, tl) * 1e12 - clock.edge_at(n)
                # at its own edge to within EDGE_TOL_PS is not before it: the same at every cycle, whatever the rounding
                if min(th, tl) * 1e12 - clock.edge_at(n) < -EDGE_TOL_PS:
                    faults.append("cycle %d: a crossing time read before its own edge (%.1f ps)" % (n, min(th, tl) * 1e12 - clock.edge_at(n)))
                    kinds.append("before")
                worst = worse(worst, t)
    return not faults, worst, faults


def control_cycles(su, m, vals, clock, signs=None):
    """5a on the gate's clock (the lead's ruling, GF2R4 A): what the reads show of each control cycle, and nothing
    more. Every read is judged whenever it is read. A cycle valid the right way at the deadline must be held to the
    next edge and have both crossings. A cycle not valid there is one of: both crossings later than the line within
    the period ('later'); no crossing by the next edge and still showing the previous cycle's decision or none
    ('not by the next edge': not moved yet); or a fault: both crossings in time and then not valid (made in time and
    not held), fully the wrong way after a cycle that was itself not valid (a wrong decision), a crossing missing
    though the decision stands at the hold read, a crossing before its own edge, a full-swing cycle not valid.
    Both crossings later than the line, then not standing the right way at the hold read though they came before it,
    is a fault too (crossed late and not held; GF2R5, A, WF2d's row 4). signs: the decision each cycle must take
    (control_signs; by default the sign against zero). Returns {"n", "small", "invalid", "later", "never", "faults"}."""
    hi_l = su.auth["resolve"]["valid_high_of_supply"] * su.vdd
    lo_l = su.auth["resolve"]["valid_low_of_supply"] * su.vdd
    signs = [1 if v > 0 else -1 for v in vals] if signs is None else signs
    r = {"n": 0, "small": 0, "invalid": 0, "later": 0, "never": 0, "faults": []}
    bad = r["faults"]
    for k in range(len(su.offsets)):
        for n, v in enumerate(vals):
            r["n"] += 1
            s = signs[n]
            small = bool(n) and (signs[n - 1] > 0) != (s > 0)
            r["small"] += small
            at = "case %d cycle %d (%+.4g mV)" % (k, n, v * 1000)
            reads, broken = [], None
            for tag, what in (("v", "at the deadline"), ("h", "before the next edge")):
                a, b = m.get("g_%s%d_%d_p" % (tag, k, n)), m.get("g_%s%d_%d_n" % (tag, k, n))
                if a is None or b is None:
                    broken = "%s: an output %s was not read" % (at, what)
                elif not (math.isfinite(a) and math.isfinite(b)):
                    broken = "%s: an output %s is not a finite number" % (at, what)
                else:
                    reads.append((a, b) if s > 0 else (b, a))        # (the output that must be high, the one that must be low)
                if broken:
                    break
            th = tl = None
            if small and not broken:
                th, tl = m.get("g_t%d_%d_h" % (k, n)), m.get("g_t%d_%d_l" % (k, n))
                if th is not None and tl is not None:
                    if not (math.isfinite(th) and math.isfinite(tl)):
                        broken = "%s: a crossing time is not a finite number" % at
                    elif min(th, tl) * 1e12 - clock.edge_at(n) < -EDGE_TOL_PS:
                        broken = "%s: a crossing time read before its own edge (%.1f ps)" % (at, min(th, tl) * 1e12 - clock.edge_at(n))
            if broken:
                bad.append(broken)
                continue
            (dh, dl), (hh, hl) = reads
            valid = dh >= hi_l and dl <= lo_l
            held_right = hh >= hi_l and hl <= lo_l
            crossed = th is not None and tl is not None
            if valid:
                if not held_right:
                    bad.append("%s: valid at the deadline, not held to the next edge" % at)
                elif small and not crossed:
                    bad.append("%s: a crossing is missing though the decision was valid at the deadline" % at)
                continue
            r["invalid"] += 1
            if not small:
                bad.append("%s: a full-swing cycle not valid at the deadline" % at)
            elif crossed:
                tc = max(th, tl) * 1e12 - clock.edge_at(n)
                hold_rel = hold_at(su, clock, n) - clock.edge_at(n)
                if tc <= su.td:
                    bad.append("%s: both crossings in time (%.1f ps), then not valid at the deadline: made in time and not held" % (at, tc))
                elif tc <= hold_rel and not held_right:
                    bad.append("%s: both crossings later than the line (%.1f ps) and before the hold read (%.1f ps), then not standing there: "
                               "crossed late and not held" % (at, tc, hold_rel))
                else:
                    r["later"] += 1
            elif held_right:
                bad.append("%s: a crossing is missing though the decision stands before the next edge" % at)
            elif any(h <= lo_l and l >= hi_l for h, l in ((dh, dl), (hh, hl))) and not prev_ok(r, k, n, signs, m, hi_l, lo_l):
                bad.append("%s: fully the wrong way after a cycle that was itself not valid: a wrong decision" % at)
            else:
                r["never"] += 1          # not moved yet: the previous decision, or none, at both reads
    return r


def prev_ok(r, k, n, vals, m, hi_l, lo_l):
    """The previous cycle was valid its own way at its deadline (so a cycle still showing it has not moved yet). vals:
    the cycles' inputs or the decisions they must take (control_signs); only each one's sign is read."""
    a, b = m.get("g_v%d_%d_p" % (k, n - 1)), m.get("g_v%d_%d_n" % (k, n - 1))
    if a is None or b is None or not (math.isfinite(a) and math.isfinite(b)):
        return False
    hi, lo = (a, b) if vals[n - 1] > 0 else (b, a)
    return hi >= hi_l and lo <= lo_l


def place_control(reach, e, A, fb):
    """5a's input from the fit: d_c = reach - e, or fb of the smallest when the fit places none (d_c at or below 0)
    or places one not below the smallest (d_c at or above A). Returns (d_c, 'fit' | 'none' | 'above')."""
    dc = reach - e
    if dc <= 0:
        return A * fb, "none"
    if dc >= A:
        return A * fb, "above"
    return dc, "fit"


def under_floor(dc, floor):
    """5a's input below floor_v: the gate cannot place it, and the control cannot be shown."""
    return dc < floor


def around(d, points):
    """5a's stretched-clock line: the measured times the control's input d must lie between, from the same side's own
    measured inputs, points [(input V, resolve time ps), ...]: the nearest input at or above d and the nearest at or
    below it. Returns ((input, time) above, (input, time) below, or None when d is under every one that resolved)."""
    pts = sorted(points)
    above = [p for p in pts if p[0] >= d]
    below = [p for p in pts if p[0] <= d]
    return above[0], (below[-1] if below else None)


def agrees(t1, above, below, within, tau):
    """5a's stretched-clock line: t1 no earlier than the earlier of the two times and no later than the later, each end
    widened by `within` of tau; with no input below d, the early end only. Until GF2R6 t1 was held within the same band
    of the regeneration fit's prediction: the fit is one straight line through a ladder that is not straight, so an
    honest sampler (the passing stub with its latch half as wide again) missed it by a tenth of a ps."""
    times = [above[1]] + ([below[1]] if below is not None else [])
    return min(times) - within * tau <= t1 and (below is None or t1 <= max(times) + within * tau)


def after_line(t1, td):
    """5a's stretched-clock line: the control's input resolves after the line, never at it or before."""
    return t1 > td


def meets_3db(ratio, line):
    """Check 4's line: the response at 3 GHz relative to DC at least `line` (0.7071, 3 dB down)."""
    return ratio >= line


def phase_gap(su, cases_of_one_end, values_of):
    """The largest gap in the tone's phase (degrees) between the sampling edges of one sign that carry the line,
    over the cases given; the worse sign."""
    gaps = []
    for sign in (1, -1):
        ph = []
        for k, cm, d, off in cases_of_one_end:
            vals = values_of(d)
            for n, v in enumerate(vals):
                if abs(v) < su.full and (v > 0) == (sign > 0):
                    ph.append(bench.tone_phase_at(su.tone(off), su.fast.edge_at(n)))
        ph.sort()
        if not ph:
            return 360.0
        g = [b - a for a, b in zip(ph, ph[1:])] + [ph[0] + 360.0 - ph[-1]]
        gaps.append(max(g))
    return max(gaps)


def fit_side(lad, times, steps, reach, min_points):
    """t = a - tau ln(d + e), e on a grid inside the smallest ladder input; least squares. Returns (tau, a, e, rms)."""
    pts = [(d, t) for d, t in zip(lad, times) if t is not None and math.isfinite(t)]
    if len(pts) < min_points:
        return None
    best = None
    dmin = min(d for d, _ in pts)
    for i in range(-steps + 1, steps):
        e = reach * dmin * i / steps
        xs = [math.log(d + e) for d, _ in pts]
        ys = [t for _, t in pts]
        n = len(xs)
        mx, my = sum(xs) / n, sum(ys) / n
        sxx = sum((x - mx) ** 2 for x in xs)
        sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        slope = sxy / sxx
        icpt = my - slope * mx
        sse = sum((y - icpt - slope * x) ** 2 for x, y in zip(xs, ys))
        if best is None or sse < best[0]:
            best = (sse, -slope, icpt, e, math.sqrt(sse / n))
    _, tau, a, e, rms = best
    return tau, a, e, rms


def final_input(t_small, d_small, t_big, d_big, td):
    """The input that resolves at td, with resolve time linear in ln(input) through the two measured points.
    Returns (input in V, 'interpolated' or 'extrapolated'), or (None, why)."""
    if not all(math.isfinite(x) for x in (t_small, t_big)):
        return None, "a resolve time is not finite"
    if t_small <= t_big:
        return None, "the smaller input did not resolve later than the larger"
    slope = (t_small - t_big) / math.log(d_big / d_small)          # ps per e-fold, > 0
    d = d_big * math.exp((t_big - td) / slope)
    how = "interpolated" if t_big <= td <= t_small else "extrapolated"
    return d, how


def offset_figure(offs, line_mv, table_chi2, edge_count, ao):
    """Check 3's arithmetic. Returns a dict; 'good' is the verdict."""
    n = len(offs)
    if n < 2:
        raise Stop("check 3 has %d offsets; a sigma needs two (authority.json offset.seed_count x instances_per_seed)" % n)
    mean = sum(offs) / n
    s = math.sqrt(sum((x - mean) ** 2 for x in offs) / (n - 1))
    chi = chi2_lower(n - 1, ao["chi2_z"])
    p_of_z = 0.5 * (1.0 + math.erf(ao["chi2_z"] / math.sqrt(2.0)))
    table_ok = (table_chi2 is not None and abs(chi - table_chi2) <= ao["chi2_match_within"] * table_chi2
                and abs(p_of_z - ao["chi2_p"]) <= ao["chi2_match_within"] * ao["chi2_p"])
    up = s * math.sqrt((n - 1) / chi)
    q = ao["same_within_mv"]
    so = sorted(offs)
    varied = s > 0 and all(b - a > q for a, b in zip(so, so[1:]))     # no two instances within same_within_mv
    figure = abs(mean) + 3.0 * up
    good = table_ok and varied and figure <= line_mv and edge_count == 0
    return {"n": n, "mean": mean, "s": s, "chi": chi, "table_ok": table_ok, "up": up, "varied": varied, "figure": figure, "good": good}


def sine_amplitude(vs):
    """The amplitude of a sine sampled at len(vs) equally spaced phases (a least-squares fit, which is exact for a sine)."""
    n = len(vs)
    cs = sum(v * math.cos(2 * math.pi * k / n) for k, v in enumerate(vs)) * 2.0 / n
    sn = sum(v * math.sin(2 * math.pi * k / n) for k, v in enumerate(vs)) * 2.0 / n
    return math.hypot(cs, sn)


def chi2_lower(dof, z):
    """The lower percentile of chi-squared with dof degrees of freedom at the normal quantile z (Wilson and
    Hilferty), checked against the table value in authority.json by the caller."""
    h = 2.0 / (9.0 * dof)
    return dof * (1.0 - h + z * math.sqrt(h)) ** 3


# ------------------------------------------------------------------ main

class Parser(argparse.ArgumentParser):
    """A refused option ends on the gate's own FAIL and GATE lines, as every other refusal does (WF2b finding 14)."""

    def error(self, message):
        raise Stop("the command line was refused: %s" % message)


def whole_number(text):
    """ASCII digits and nothing else (no sign, no '_', no other script's digits)."""
    if not (text and all(c in "0123456789" for c in text)):
        raise argparse.ArgumentTypeError("%r is not a whole number written in the digits 0 to 9" % text)
    return int(text)


def options(argv):
    names = [a.split("=", 1)[0] for a in argv if a.startswith("-") and not a.lstrip("-").isdigit()]
    twice = sorted(set(x for x in names if names.count(x) > 1))
    if twice:
        raise Stop("the command line was refused: %s given more than once" % ", ".join(twice))
    ap = Parser(description="The gate of parcel F2.", add_help=False, allow_abbrev=False)
    ap.add_argument("--work", default=os.path.join(ROOT, "cells", "sampler"))
    ap.add_argument("--profile", default=os.path.join(ROOT, "profiles", "ihp-sg13g2.json"))
    ap.add_argument("--only", default=None, help="comma-separated checks from: " + ",".join(ORDER))
    ap.add_argument("--settling", action="store_true", help="every check at the clock of 5 Gb/s; LOWER on every line; no pass")
    ap.add_argument("--tone-off", action="store_true", help="no common-mode tone; no verdict")
    ap.add_argument("--draw", type=whole_number, default=None, help="the run's draw (tone phase base, mismatch seeds); printed by every run")
    ap.add_argument("--jobs", type=whole_number, default=1)
    args = ap.parse_args(argv)
    args.work = os.path.abspath(args.work)
    return args


def draw_seeds(rng, lo, hi, n):
    """n different seeds in [lo, hi]: a seed drawn twice would give two decks one name and the same twenty instances, and
    check 3 would fail a sampler for the draw (GF2R6). auth_faults holds the range to n numbers or more."""
    seeds = []
    while len(seeds) < n:
        s = rng.randint(lo, hi)
        if s not in seeds:
            seeds.append(s)
    return seeds


def main(argv):
    args = options(argv)
    only = ORDER if args.only is None else [c.strip() for c in args.only.split(",")]
    for c in only:
        if c not in ORDER:
            raise Stop("no check named '%s' (there are: %s)" % (c, ", ".join(ORDER)))
    if args.jobs < 1:
        raise Stop("--jobs takes a whole number of 1 or more")
    t_start = time.monotonic()
    MARK.clear()

    # everything the gate reads is read before the parcel's generator runs
    targets = read_json(os.path.join(ROOT, "spec", "targets.json"))
    auth = read_json(os.path.join(HERE, "authority.json"))
    out("gate F2  work: %s  profile: %s" % (rel(args.work), rel(os.path.abspath(args.profile))))
    out("        python %s" % sys.version.split()[0])
    bad = auth_faults(auth)
    if bad:
        for b in bad:
            say("FAIL", "--", b)
        return finish(only, t_start, {}, ran=False)
    L = (targets.get("pass_lines") or {}).get("F2")
    bad = line_faults(L, auth)
    if bad:
        for b in bad:
            say("FAIL", "--", b)
        say("FAIL", "--", "spec/targets.json pass_lines.F2 was not read whole, so nothing was run")
        return finish(only, t_start, {}, ran=False)
    for what, rate in (("clock.verdict_rate", auth["clock"]["verdict_rate"]), ("settling.rate", auth["settling"]["rate"])):
        if rate not in auth["tone"]["offsets_deg"] or not number((targets.get("rates", {}).get(rate) or {}).get("line_rate_gbps")):
            say("FAIL", "--", "authority.json %s is %r: it must name a rate of spec/targets.json (rates.<rate>.line_rate_gbps above 0) "
                "and of authority.json tone.offsets_deg" % (what, rate))
            return finish(only, t_start, {}, ran=False)
    rg = auth["regeneration"]
    reach_all = rg["balance_reach_mv"] * (1.0 - rg["balance_ratio"] ** rg["balance_steps"])
    if not reach_all > L["offset_three_sigma_inside_mv"]:
        say("FAIL", "--", "authority.json regeneration's balance search reaches %.4g mV (balance_reach_mv x (1 - balance_ratio ^ balance_steps)): it must "
            "reach past the offset line, %g mV, so that a balance point inside the line is found and one beyond it is named (GF2R5, A)"
            % (reach_all, L["offset_three_sigma_inside_mv"]))
        return finish(only, t_start, {}, ran=False)
    prof_path = os.path.abspath(args.profile)
    try:
        regular_bytes(prof_path)                  # looked at before the profile's own reader opens it (GF2R5, C)
    except NotRegular as exc:
        raise Stop("the profile: %s" % exc)
    prof = profile_mod.load(prof_path)
    corner = prof.corner("slow")

    f_verdict = rate_clock_ghz(targets, auth, auth["clock"]["verdict_rate"])
    half = 500.0 / f_verdict
    if abs(half - L["resolve_within_ps"]) > auth["clock"]["match_within_ps"]:
        raise Stop("the gate's clock (rates.%s / %g = %g GHz) does not give the resolve line's half period (%g ps against %.4g)"
                   % (auth["clock"]["verdict_rate"], auth["clock"]["bit_periods_per_clock_period"], f_verdict, L["resolve_within_ps"], half))
    opts = {"clock_ghz": f_verdict, "resolve_ps": L["resolve_within_ps"], "tone_off": args.tone_off, "rate": auth["clock"]["verdict_rate"]}
    lowered = {}
    if args.settling:
        f_set = rate_clock_ghz(targets, auth, auth["settling"]["rate"])
        opts["clock_ghz"] = f_set
        opts["rate"] = auth["settling"]["rate"]
        opts["resolve_ps"] = 500.0 / f_set
        lowered["settling"] = opts["resolve_ps"]
        MARK.update(checks=None, note=" [LOWER: settling line, %.4g GHz (rates.%s), resolve %.1f ps, not the pass line %g ps at %.4g GHz]"
                    % (f_set, auth["settling"]["rate"], opts["resolve_ps"], L["resolve_within_ps"], f_verdict))
    if args.tone_off:
        note = " [TONE OFF: no verdict]"
        if MARK:
            MARK["note"] += note
            MARK["checks"] = None if MARK["checks"] is None else "".join(sorted(set(MARK["checks"] + "12345")))
        else:
            MARK.update(checks="12345", note=note)

    lo_s, hi_s = auth["draw"]["seed_range"]
    if args.draw is not None and not lo_s <= args.draw <= hi_s:
        raise Stop("--draw %d is outside authority.json draw.seed_range (%d to %d)" % (args.draw, lo_s, hi_s))
    draw = args.draw if args.draw is not None else random.SystemRandom().randint(lo_s, hi_s)
    rng = random.Random(draw)
    offs = auth["tone"]["offsets_deg"].get(opts["rate"])
    if not (isinstance(offs, list) and offs and all(number(o, positive=False) for o in offs)):
        raise Stop("authority.json tone.offsets_deg has no list of phases for the rate %s" % opts["rate"])
    opts["offsets"] = offs
    spacing = 360.0 / len(offs)
    opts["phase_base"] = round(rng.uniform(0.0, spacing), 3)
    opts["seeds"] = draw_seeds(rng, lo_s, hi_s, auth["offset"]["seed_count"])
    out("        the slow corner: %s, %.3g V, %.4g C; clock %.4g GHz, resolve within %.1f ps" % (
        corner["process_section"], corner["supply_v"], corner["temperature_c"], opts["clock_ghz"], opts["resolve_ps"]))
    out("        draw %d (--draw %d repeats it): tone phase base %.3f deg, mismatch seeds %s" % (
        draw, draw, opts["phase_base"], ", ".join(map(str, opts["seeds"]))))
    if args.tone_off:
        out("NOTONE  --  --tone-off: checks 1, 2, 3, 4 and 5 run without the common-mode tone that pass_lines.F2.common_mode_tone_line puts on "
            "every one of them. No verdict is given by this run.")
    else:
        T = L["common_mode_tone_line"]
        out("        common-mode tone on checks 1, 2, 3, 4 and 5: %g mVpp at %g MHz on both inputs; check 1 also at the stressed eye's height for %s Gb/s, %g mVpp"
            % (T["tone_mv_pp"], T["tone_mhz"], auth["tone"]["eye_rate"], T["differential_eye_mv_pp"][auth["tone"]["eye_rate"]]))
    if "settling" in lowered:
        out("LOWER   --  --settling: every check at %.4g GHz with resolve within %.1f ps, the owner's 'settling with 5'; LOWER than the pass "
            "line (%g ps at %.4g GHz). This run gives no pass." % (opts["clock_ghz"], opts["resolve_ps"], L["resolve_within_ps"], f_verdict))

    _, edge, fast, _ = clocks(targets, auth, opts["clock_ghz"])
    hold_rel = hold_time(auth, edge, fast, 0) - fast.edge_at(0)
    if not hold_rel > opts["resolve_ps"]:
        # WF2d's row 39: the hold read must come after the deadline, or 'held to the next edge' is read before the line
        raise Stop("the hold read comes %.1f ps after its edge (resolve.hold_read_edges_before_next edges before the next edge): it must come "
                   "after the line, %.1f ps" % (hold_rel, opts["resolve_ps"]))

    # The rule (a) and (c): the gate's own files are all read above, the second profile is written and read now,
    # the kit's ngspice files are hashed now (checked again after the last simulation), and this process is closed,
    # all before the first process of the parcel's exists.
    p2 = slower_profile(prof_path)
    KIT["before"] = tree_hash(kit_paths(prof.kit))
    KIT["kit"] = prof.kit
    WATCH["before"] = own_marks()
    if WATCH["before"][2]:
        raise Stop("before the parcel's first process, the watched places hold what the gate does not open or cannot read (%d): %s"
                   % (len(WATCH["before"][2]), "; ".join(WATCH["before"][2][:5])))
    out(close_process())
    WATCH["path"] = close_path()
    out("        sys.path: %d entries in the tree taken off before the parcel's first process; every module the gate uses was loaded before"
        % len(WATCH["path"]))

    got = check_0(args, auth, prof, prof_path, corner, p2=p2)
    if got is None:
        say("FAIL", "--", "the interface was refused, so no simulation was run")
        return finish(only, t_start, lowered, ran=False, notone=args.tone_off)
    text, mtext, decl = got
    su = Setup(targets, auth, prof, corner, decl, text, mtext, opts)

    c1 = pattern_cases(su, [su.A, su.E], [su.cm_lo, su.cm_hi])
    c2 = pattern_cases(su, [su.dfin], [su.cm_lo, su.cm_hi])
    first = []
    if "1" in only or "2" in only or "6" in only:
        first.append(deck_pattern(su, "f2_resolve", c1, power=True, kick=True))
    if "2" in only:
        first.append(deck_pattern(su, "f2_final", c2))
    if any(c in only for c in ("2", "5")):
        first.append(deck_balance(su))
    if "4" in only:
        for ph in su.locked:
            first.append(deck_bandwidth(su, ph))
    if "3" in only:
        o = auth["offset"]
        for seed in su.seeds:
            for ph in su.locked:
                first.append(deck_offset(su, seed, o["instances_per_seed"], ph))
    res = run_many(su, first, args.jobs)

    def got_deck(name, check):
        m, err, dt = res[name]
        if err:
            say("FAIL", check, "the deck %s gave no figures: %s" % (name, err))
            return None
        return m

    # ---- check 1 (and the power and kickback of check 6, from the same deck)
    worst1 = {}
    if "1" in only or "2" in only or "6" in only:
        m = got_deck("f2_resolve", "1")
        if m is not None:
            for cm in (su.cm_lo, su.cm_hi):
                for d, what in ((su.A, "the smallest input (pass_lines.F2.smallest_input_mv_pp)"),
                                (su.E, "the stressed eye's height (common_mode_tone_line, %s Gb/s)" % auth["tone"]["eye_rate"])):
                    ok_all, worst, faults, nc = True, 0.0, [], 0
                    for k, cmk, dk, off in c1:
                        if cmk != cm or dk != d:
                            continue
                        vals = pattern(su, d)
                        ok, w, f = judge_resolve(su, m, k, vals, su.fast)
                        ok_all = ok_all and ok
                        worst = worse(worst, w)
                        faults += f
                        nc += len(vals)
                    worst1[(cm, d)] = worst
                    if "1" in only:
                        wv = worst if worst == float("inf") else finite("check 1's slowest resolve time (common mode %.3f V, %.1f mV pp)" % (cm, 2000 * d), "1", worst)
                        if wv is None:
                            continue
                        within = ok_all and wv <= su.td and nc > 0
                        wtxt = "never, in at least one cycle" if wv == float("inf") else "%.1f ps" % wv
                        say("PASS" if within else "FAIL", "1", "common mode %.3f V, %s, %.1f mV pp, after a full-swing decision the other way, %s: "
                            "slowest to both outputs past 0.9/0.1 of the supply %s (line %.1f ps); %d of %d cycles wrong or not valid at the line%s"
                            % (cm, what, 2000 * d, ("%d tone offsets" % len(su.offsets)) if su.tone_on else "no tone", wtxt, su.td, len(faults), nc,
                               (": " + "; ".join(faults[:2])) if faults else ""))
            if "1" in only and su.tone_on:
                gap = max(phase_gap(su, [c for c in c1 if c[1] == cm and c[2] == d], lambda dd: pattern(su, dd))
                          for cm in (su.cm_lo, su.cm_hi) for d in (su.A, su.E))
                gap = finite("the tone's largest phase gap", "1", gap)
                if gap is not None:
                    gl = auth["tone"]["phase_gap_max_deg"]
                    say("PASS" if gap <= gl else "FAIL", "1", "the tone against the clock: at each case's smallest-input edges of each sign, its phase "
                        "is met with a largest gap of %.1f deg (line: at most %g, authority.json tone.phase_gap_max_deg)" % (gap, gl))
            if "6" in only:
                for k, cmk, dk, off in c1:
                    if dk == su.A and off == su.offsets[0]:
                        p_uw = -m["g_i%d" % k] * su.vdd * 1e6
                        say("report", "6", "power at %.4g GHz, common mode %.3f V, check 1's pattern%s: %.1f uW from the sampler's own supply (loads apart)"
                            % (su.f_ghz, cmk, ", the tone on" if su.tone_on else "", p_uw))
                for j, rs in enumerate(auth["kickback"]["source_ohm"]):
                    k = len(c1) + j
                    dd = max(abs(m["g_kb%d_dmax" % k]), abs(m["g_kb%d_dmin" % k])) * 1000
                    cc = max(abs(m["g_kb%d_cmax" % k]), abs(m["g_kb%d_cmin" % k])) * 1000
                    say("report", "6", "kickback, each pin driven through %g ohm, %.1f mV held, no tone: the pins move from the source by up to %.2f mV differential and %.2f mV common mode"
                        % (rs, 2000 * su.A, dd, cc))
                say("report", "6", "noise: not run. %s" % auth["noise"]["about"])

    # ---- check 2: the final input (metastability line)
    if "2" in only:
        m = got_deck("f2_final", "2")
        if m is not None:
            for cm in (su.cm_lo, su.cm_hi):
                ok_all, worst, faults, nc = True, 0.0, [], 0
                for k, cmk, dk, off in c2:
                    if cmk != cm:
                        continue
                    vals = pattern(su, su.dfin)
                    ok, w, f = judge_resolve(su, m, k, vals, su.fast)
                    ok_all = ok_all and ok
                    worst = worse(worst, w)
                    faults += f
                    nc += len(vals)
                wv = worst if worst == float("inf") else finite("check 2's slowest resolve time (common mode %.3f V)" % cm, "2", worst)
                if wv is None:
                    continue
                within = ok_all and wv <= su.td and nc > 0
                say("PASS" if within else "FAIL", "2", "metastability: common mode %.3f V, an input of %.2f mV (pass_lines.F2.metastability_final_input_max_mv), "
                    "check 1's pattern, %s: slowest %s (line %.1f ps); %d of %d cycles wrong or not valid at the line, so the final input is %s the line%s"
                    % (cm, su.dfin * 1000, ("%d tone offsets" % len(su.offsets)) if su.tone_on else "no tone",
                       "never, in at least one cycle" if wv == float("inf") else "%.1f ps" % wv, su.td, len(faults), nc,
                       "within" if within else "not shown within", (": " + "; ".join(faults[:2])) if faults else ""))
                tA = worst1.get((cm, su.A))
                if tA is not None and wv != float("inf") and tA != float("inf") and math.isfinite(tA):
                    d, how = final_input(wv, su.dfin, tA, su.A, su.td)
                    say("report", "2", "the final input at common mode %.3f V, %s from %.2f mV at %.1f ps and %.1f mV at %.1f ps: %s"
                        % (cm, how if d is not None else "not found", su.dfin * 1000, wv, su.A * 1000, tA,
                           ("%.2f mV" % (d * 1000)) if d is not None else how))
            say("report", "2", "the edge sampler has no metastability line (pass_lines.F2.edge_sampler_note); the line above is the data sampler's, "
                "and it stands for a ratio of %g (metastability_note)" % L["metastability_error_ratio"])

    # ---- the regeneration fit (reported under 2; used by 5)
    fit = None
    beyond = False
    if any(c in only for c in ("2", "5")):
        mb = got_deck("f2_balance", "2" if "2" in only else "5a")
        if mb is not None:
            xp = finite("the balance point after a negative decision", "2", mb["g_b0"])
            xn = finite("the balance point after a positive decision", "2", mb["g_b1"])
            line_v = L["offset_three_sigma_inside_mv"] / 1000.0
            if xp is not None and xn is not None:
                say("report", "2", "balance point after a full-swing decision the other way, no tone: %+.4f mV for a positive decision, %+.4f mV for a negative one "
                    "(the difference, %.4f mV, is the sampler's memory of the last bit)" % (xp * 1000, xn * 1000, (xp - xn) * 1000))
            if xp is not None and xn is not None and max(abs(xp), abs(xn)) >= line_v:
                # GF2R5, A: the ladder and 5a are placed about the balance point; one at or beyond the offset line
                # (the search reaches past it, balance_reach_mv) is no balance point the gate places them about
                beyond = True
                say("FAIL" if "5" in only else "report", "5a" if "5" in only else "2", "the balance point (%+.4f / %+.4f mV) lies at or beyond the "
                    "offset line, %g mV (pass_lines.F2.offset_three_sigma_inside_mv): the ladder and the control are not placed about it, so "
                    "5a is not run" % (xp * 1000, xn * 1000, L["offset_three_sigma_inside_mv"]))
            elif xp is not None and xn is not None:
                r2 = run_many(su, [deck_ladder(su, xp, xn)], 1)
                ml, err, _ = r2["f2_ladder"]
                if err:
                    say("FAIL", "2" if "2" in only else "5a", "the ladder deck gave no figures: %s" % err)
                else:
                    rg = auth["regeneration"]
                    lad = [d / 1000.0 for d in rg["ladder_mv"]]
                    fits = []
                    k = 0
                    for sign in (1, -1):
                        times = []
                        for d in lad:
                            th, tl = ml.get("g_t%d_1_h" % k), ml.get("g_t%d_1_l" % k)
                            times.append(None if th is None or tl is None else max(th, tl) * 1e12 - su.slow.edge_at(1))
                            k += 1
                        f = fit_side(lad, times, rg["fit_grid_steps"], rg["fit_grid_reach"], rg["fit_min_points"])
                        label = "positive" if sign > 0 else "negative"
                        txt = ", ".join("%g mV %s" % (d * 1000, "none" if t is None else "%.1f ps" % t) for d, t in zip(lad, times))
                        if f is None or not all(math.isfinite(x) for x in f):
                            say("report", "2", "%s side: too few of the ladder's inputs resolved to fit (%s)" % (label, txt))
                            continue
                        tau, a, e, rms = f
                        fits.append((tau, a, e, label, sign, [(d, t) for d, t in zip(lad, times) if t is not None and math.isfinite(t)]))
                        say("report", "2", "regeneration, %s side, no tone, stretched clock: resolve times %s; fit tau %.2f ps, a %.1f ps, balance correction %+.4f mV, rms residual %.2f ps"
                            % (label, txt, tau, a, e * 1000, rms))
                    if len(fits) == 2:
                        tau, a, e, label, sign, rungs = max(fits, key=lambda x: x[0])     # the worse side: the larger tau (on a tie, the positive, fitted first)
                        fit = (tau, a, e, label, sign, xp, xn, rungs)
                        say("report", "2", "regeneration time constant (the worse side, %s): %.2f ps; no line holds it (the final-input line does)" % (label, tau))
    if "5" in only and not beyond:
        if fit is None:
            say("FAIL", "5a", "control not run: there is no regeneration fit")
        elif not fit[0] > 0:
            say("FAIL", "5a", "control not run: the regeneration fit's tau is %g ps, not above 0 (a flat ladder); no input can be placed from it" % fit[0])
        else:
            tau, a, e, label, sign, xp, xn, rungs = fit
            ctl = auth["control_below_smallest"]
            k5 = ctl["taus_after_line"]
            fb = ctl["fallback_of_smallest"]
            # Of the worse side (its fit, its balance point, its sign): the fit says d + e = exp((a - t)/tau) resolves at t.
            reach = math.exp(min(700.0, (a - su.td - k5 * tau) / tau))
            dc, placed = place_control(reach, e, su.A, fb)
            if placed == "none":
                how = ("the %s side's fit puts its balance term e (%+.4f mV) at or above the input plus term it says resolves %g tau after the line "
                       "(%.4g mV), so it places no input there: %g of the smallest input instead" % (label, e * 1000, k5, reach * 1000, fb))
            elif placed == "above":
                how = ("the %s side's fit says the input that resolves %g tau after the line is %.4g mV, not below the smallest: %g of the smallest input instead"
                       % (label, k5, (reach - e) * 1000, fb))
            else:
                how = "the input the %s side's fit (its balance term e %+.4f mV included) says resolves %g tau after the line" % (label, e * 1000, k5)
            if under_floor(dc, ctl["floor_v"]):
                say("FAIL", "5a", "control: the input that would fail check 1 is %.3g V, under the floor of %.3g V the gate can place; the control cannot be shown" % (dc, ctl["floor_v"]))
            else:
                r5 = run_many(su, [deck_control(su, xp, xn, dc, sign)], 1)
                mc, err, _ = r5["f2_control"]
                if err:
                    say("FAIL", "5a", "the control deck gave no figures: %s" % err)
                else:
                    vals = control_values(su, xp, xn, dc)
                    nf = len(su.offsets)
                    cc = control_cycles(su, mc, vals, su.fast, signs=control_signs(su))
                    tones = ("%d tone offsets" % nf) if su.tone_on else "no tone"
                    if cc["faults"]:
                        say("FAIL", "5a", "control, %s: %.4g mV above the balance point, %s; %d fault(s) that are no late decision: %s"
                            % (how, dc * 1000, tones, len(cc["faults"]), "; ".join(cc["faults"][:3])))
                    elif cc["invalid"] == 0:
                        say("FAIL", "5a", "control, %s: %.4g mV above the balance point, %s; on check 1's pattern 0 of %d cycles are not valid the right way at %.1f ps, "
                            "so check 1 passes, and it must not" % (how, dc * 1000, tones, cc["n"], su.td))
                    else:
                        # GF2R5, A item 4: what it says is that each small cycle is not valid at the line, later or never alike
                        every = ("; every one of the %d small-input cycles is not valid at the line" % cc["small"]) if cc["invalid"] == cc["small"] else ""
                        say("PASS", "5a", "control, %s: %.4g mV above the balance point, %s; of %d cycles of check 1's pattern, %d are not valid the right way at %.1f ps, "
                            "so check 1 does not pass, and it must not; of those %d, %d completed both crossings later within the period and %d had not by "
                            "the next edge%s (the gate's clock shows only that check 1 fails; when the input decides is the stretched clock's line)"
                            % (how, dc * 1000, tones, cc["n"], cc["invalid"], su.td, cc["invalid"], cc["later"], cc["never"], every))
                    t1 = None if mc.get("g_t%d_1_h" % nf) is None or mc.get("g_t%d_1_l" % nf) is None else max(mc["g_t%d_1_h" % nf], mc["g_t%d_1_l" % nf]) * 1e12 - su.slow.edge_at(1)
                    tA = None if mc.get("g_t%d_1_h" % (nf + 1)) is None or mc.get("g_t%d_1_l" % (nf + 1)) is None else max(mc["g_t%d_1_h" % (nf + 1)], mc["g_t%d_1_l" % (nf + 1)]) * 1e12 - su.slow.edge_at(1)
                    pred = a - tau * math.log(dc + e) if dc + e > 0 else float("inf")
                    if t1 is None or tA is None:
                        say("FAIL", "5a", "control on the stretched clock (%s side): the input did not resolve, so its lateness cannot be held to the ladder" % label)
                    elif finite("the control's resolve time", "5a", t1) is not None and finite("the smallest input's resolve time", "5a", tA) is not None:
                        # GF2R5, A item 4 (WF2d's row 15): in every case, the fit's and the two fallbacks', the input must
                        # also resolve after the line: a control that decides in time on the stretched clock shows nothing
                        # GF2R6: and as late as the same side's measured inputs around it, not as the fit through all of them
                        above, below = around(dc, rungs + [(su.A, tA)])
                        near = agrees(t1, above, below, ctl["agree_within"], tau)
                        agree = near and after_line(t1, su.td)
                        say("PASS" if agree else "FAIL", "5a", "control's lateness, no tone, %s side: it resolves at %.1f ps, %.1f ps after the smallest input (%.1f ps); of the same side's measured inputs, "
                            "%.4g mV took %.1f ps and %s, and it must lie between them, each end widened by %.0f percent of tau (%.1f ps): %s; and it must resolve after the line, %.1f ps: %s"
                            % (label, t1, t1 - tA, tA, above[0] * 1000, above[1],
                               "%.4g mV %.1f ps" % (below[0] * 1000, below[1]) if below is not None else "none below it resolved, so only the early end is held",
                               100 * ctl["agree_within"], ctl["agree_within"] * tau, "it does" if near else "it does not",
                               su.td, "it does" if after_line(t1, su.td) else "it does not"))
                        say("report", "5a", "the %s side's fit, as fitted, predicts %.1f ps at the control's input, the measured less the predicted is %.1f ps, and tau ln(A/d) = %.1f ps (no line holds the fit since GF2R6)"
                            % (label, pred, t1 - pred, tau * math.log(su.A / dc)))
                        say("report", "5a", "the %s side's fit at the smallest input (%.1f mV above the balance point) predicts %.1f ps against %.1f ps measured: "
                            "the gate holds no line to the fit, and 5a shows that check 1 can fail, not where it starts to"
                            % (label, su.A * 1000, a - tau * math.log(su.A + e), tA))

    # ---- check 3
    if "3" in only:
        o = auth["offset"]
        per = {}
        for ph in su.locked:
            offs, edge, bad = [], 0, False
            for seed in su.seeds:
                m = got_deck(offset_deck_name(seed, ph), "3")
                if m is None:
                    bad = True
                    continue
                for k in range(o["instances_per_seed"]):
                    v = finite("offset, seed %d instance %d" % (seed, k), "3", m["g_o%d" % k] * 1000)
                    if v is None:
                        bad = True
                        continue
                    if abs(v) > o["edge_of_search_mv"]:
                        edge += 1
                        v = math.copysign(o["reach_mv"], v)
                    offs.append(v)
            if bad:
                continue
            per[ph] = offs
            n = len(offs)
            r = offset_figure(offs, L["offset_three_sigma_inside_mv"], o.get("chi2_0p05_%d" % (n - 1)), edge, o)
            where = "no tone" if ph is None else "tone held at %g deg at every edge" % ph
            if not r["table_ok"]:
                say("FAIL", "3", "the chi-squared percentile for %d degrees of freedom (%.3f, at z %g) does not match authority.json's table value or its chi2_p"
                    % (n - 1, r["chi"], o["chi2_z"]))
            elif finite("the offset figure (%s)" % where, "3", r["figure"]) is not None:
                say("PASS" if r["good"] else "FAIL", "3", "offset under mismatch, %s, %d instances (%d seeds of %d, section %s): mean %+.2f mV, sigma %.2f mV, its 95 percent upper bound "
                    "%.2f mV; |mean| + 3 x bound = %.2f mV (line: inside %.0f mV)%s%s"
                    % (where, n, len(su.seeds), o["instances_per_seed"], su.mm_section, r["mean"], r["s"], r["up"], r["figure"], L["offset_three_sigma_inside_mv"],
                       "" if r["varied"] else "; the instances do not all differ, so mismatch did not reach every one",
                       "" if not edge else "; %d at the edge of the search, counted at %g mV" % (edge, o["reach_mv"])))
                say("report", "3", "%s: the point figure, |mean| + 3 sigma: %.2f mV; smallest %.2f, largest %.2f mV" % (where, abs(r["mean"]) + 3 * r["s"], min(offs), max(offs)))
        if len(per) > 1:
            keys = list(per)
            move = max(max(per[x][i] for x in keys) - min(per[x][i] for x in keys) for i in range(len(per[keys[0]])))
            say("report", "3", "the largest move of one instance's offset across the tone's %d phases: %.3f mV" % (len(keys), move))

    # ---- check 4
    if "4" in only:
        b = auth["bandwidth"]
        n = b["phases"]
        f = L["input_passes_ghz"]
        worst4 = None
        for ph in su.locked:
            m = got_deck(bandwidth_deck_name(ph), "4")
            if m is None:
                continue
            where = "no tone" if ph is None else "tone held at %g deg at every edge" % ph
            ref = m["g_w%d" % n]
            vs = [m["g_w%d" % k] - ref for k in range(n)]
            ratio = finite("check 4's ratio (%s)" % where, "4", sine_amplitude(vs) / (b["amplitude_mv"] / 1000.0))
            if ratio is not None:
                good = meets_3db(ratio, b["minus_3db"])
                ends = sum(1 for k in range(n + 1) if abs(m["g_w%d" % k]) * 1000 > b["edge_of_search_mv"])
                say("PASS" if good else "FAIL", "4", "%s: a %.0f mV sine at %g GHz moves the balance point by %.3f mV peak: %.3f of a DC input (%s); line: at least %.4f (3 dB down at %g GHz)%s"
                    % (where, b["amplitude_mv"], f, ratio * b["amplitude_mv"], ratio, ("%.2f dB" % (20 * math.log10(ratio))) if ratio > 0 else "no response", b["minus_3db"], f,
                       "; %d of the %d points lie at the end of the search, past %g mV, so the ratio is the search's and not the sampler's" % (ends, n + 1, b["edge_of_search_mv"]) if ends else ""))
                if worst4 is None or ratio < worst4[0]:
                    worst4 = (ratio, vs, where)
        if worst4 is not None:
            ratio, vs, where = worst4
            if True:
                w = None
                if 0 < ratio < 1:
                    lo, hi = 1e-3, 1.0 / f * 1000.0
                    for _ in range(80):
                        mid = 0.5 * (lo + hi)
                        x = math.pi * f * 1e-3 * mid
                        if math.sin(x) / x > ratio:
                            lo = mid
                        else:
                            hi = mid
                    w = 0.5 * (lo + hi)
                say("report", "4", "at the worst (%s), a rectangular window with the same loss at %g GHz is %s wide (an aperture by that reading); the sine's mean over the phases left the "
                    "balance point %+.4f mV from the DC instance's" % (where, f, "%.1f ps" % w if w else "not defined", 1000 * sum(vs) / n))

    return finish(only, t_start, lowered, notone=args.tone_off)


def finish(only, t_start, lowered, ran=True, notone=False):
    if WATCH.get("before") is not None:
        bad = own_changes(WATCH["before"], own_marks())
        if bad:
            say("FAIL", "--", "the gate's own directory, spec/, sim/ or the tree's top changed while the gate ran (%d): %s; no result of this run "
                "stands, nor of a later run in this tree started directly (gates/run compares every file of the tree outside build/ after each "
                "of its steps, and fails by name on such a change)"
                % (len(bad), "; ".join(bad[:8])))
    if KIT.get("before") is not None:
        now = tree_hash(kit_paths(KIT["kit"]))
        if now != KIT["before"]:
            say("FAIL", "--", "the kit's ngspice files (%d before, %d now) changed while the gate ran; no result of this run stands"
                % (KIT["before"][1], now[1]))
    for c in (only if ran else []):
        if c != "6" and not any(m in ("PASS", "FAIL") and name.startswith(c) for m, name in LINES):
            say("FAIL", c, "check %s printed no verdict line; a check that did not run is not passed" % c)
    signal_taken()
    fails = sum(1 for m, _ in LINES if m == "FAIL")
    passes = sum(1 for m, _ in LINES if m == "PASS")
    tail = MARK.get("note", "") if MARK.get("checks", "x") is None else ""
    out("        %d passed, %d failed%s; in %d s" % (passes, fails, tail, int(round(time.monotonic() - t_start))))
    if fails:
        out("GATE F2: NOT PASSED")
        return 1
    if only != ORDER:
        out("GATE F2: part run (%s), no pass given" % ",".join(only))
        return 1
    if "settling" in lowered:
        out("        every line met at the LOWER settling line (%.1f ps); that is not the gate's pass" % lowered["settling"])
        out("GATE F2: no verdict (--settling, a LOWER line)")
        return 1
    if notone:
        out("GATE F2: no verdict (--tone-off)")
        return 1
    out("GATE F2: PASSED")
    return 0


def entry(argv, last=False):
    """Every way the gate stops goes through out() (the rule (b)), and an error, or any of the twelve signals of
    CAUGHT_SIGNALS however many come and whenever, ends on a FAIL line of the gate's own, cut and escaped, then the verdict
    NOT PASSED: never a traceback. A signal that is not in CAUGHT_SIGNALS ends the process where it stands, with none of this
    and with the generator left running, and a standard output that is closed or full takes no last line (README, "What
    the gate cannot see"). last: the process ends after this, so the handlers stay where they are (a signal that comes as Python
    itself ends is taken by on_signal and dropped, not turned into a traceback by the handler that was there before)."""
    SIGNALS.update(held=0, first=None, raised=False)
    saved = {}
    try:
        try:
            with Held():
                for name in CAUGHT_SIGNALS:
                    num = getattr(signal, name, None)
                    if num is not None:
                        try:
                            saved[num] = signal.signal(num, on_signal)
                        except (ValueError, OSError):
                            pass                       # not the main thread (a test): the default stays
                if hasattr(signal, "pthread_sigmask"):         # none of them blocked, whatever the gate was started with
                    signal.pthread_sigmask(signal.SIG_UNBLOCK, [getattr(signal, s) for s in CAUGHT_SIGNALS if hasattr(signal, s)])
            code = main(argv)
        except SystemExit as exc:
            code = stopped("the gate stopped: %s" % exc.code) if isinstance(exc.code, str) else exc.code
        except Stop as exc:
            code = stopped(str(exc))
        except Exception as exc:
            code = stopped("the gate met an error it did not expect: %s: %s" % (type(exc).__name__, exc))
        except BaseException as exc:                     # KeyboardInterrupt and the like: still the gate's own lines
            code = stopped("the gate was stopped: %s %s" % (type(exc).__name__, exc))
        SIGNALS["raised"] = True          # the last line is written; a signal from here on changes nothing
    except BaseException as exc:
        # One raised once main had ended and before the line above: a signal, which is raised once only, so nothing more
        # comes; or an output that takes no line, in which case the lines below fail too and there is nothing to say it on.
        SIGNALS["raised"] = True
        try:
            code = stopped(str(exc))
        except Exception:                 # full, its reader gone, or closed before the gate began (sys.stdout is then None)
            code = 1
    finally:
        if not last:
            for num, old in saved.items():
                signal.signal(num, old)
            SIGNALS.update(held=0, first=None, raised=False)
        sys.path[:0] = WATCH.pop("path", [])
        WATCH.pop("before", None)
    return code


def stopped(text):
    LINES.append(("FAIL", "--"))
    out("FAIL    --  %s" % cut(text, 400))
    out("        the run stopped there; no result of it stands")
    out("GATE F2: NOT PASSED")
    return 1


if __name__ == "__main__":
    sys.exit(entry(sys.argv[1:], last=True))
