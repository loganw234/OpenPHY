#!/usr/bin/env python3
"""The gate of parcel F4: the rotator and the dividers. The lead's.

    python -I -B env/run -- python3 -I -B cells/rotator/gate/check.py [--work GENERATOR] [--profile PROFILE]
                                         [--seed N] [--only 0,1a,...] [--long] [--jobs N]

It runs the parcel's generator as its own process, reads the two files it is named to write (rotator.spice and
rotator.json in a directory the gate makes), refuses by name a netlist that holds anything outside the allow-list
of deck.py, and simulates the subcircuit at the profile's slow corner, on schematic, fed by the ideal eight-phase
source of sim/phases.py. Every figure is taken from a raw file written by the gate's own .control block.

The verdict run (the default) is at 5 Gb/s: 1.25 GHz, D = 1, 2 and 4 (the owner's word, PLAN section 5), on codes,
boundaries and positions drawn from a seed that is printed (--seed gives it again). The last line is
`GATE F4: PASSED` (exit 0) or `GATE F4: NOT PASSED` (exit 1). --only gives NOT PASSED if a check fails and otherwise
no verdict (exit 2). --long (both ends of the band, every code, every boundary, 30 seeds) gives no verdict of its
own either: it can only fail.

With --ideal-standin (the gate's own stubs only) the output begins and ends with a block of lines that say
`WARNING: STAND-IN, NOT A CIRCUIT`, the second time directly above the last line; no other run prints those words.
"""
import os
import sys

# GF4R4 (WF4c's F2): the gate's own process must be isolated (python3 -I): no PYTHONPATH, no user site, neither the
# script's directory nor the working directory on the import path. os and sys are in the interpreter before any
# script runs; nothing of the tree has been read and nothing else imported when this is asked.
if __name__ == "__main__" and sys.flags.isolated != 1:
    sys.stdout.write("FAIL   0a  the gate was not started isolated (sys.flags.isolated is %d, not 1): run it as "
                     "python3 -I -B cells/rotator/gate/check.py\nGATE F4: NOT PASSED\n" % sys.flags.isolated)
    sys.stdout.flush()
    os._exit(1)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


def _within(path, top):
    return path == top or path.startswith(top.rstrip(os.sep) + os.sep)


# GF4R3, WF4b's W1: no gate runs code from a place the parcel's process can write. The gate changes sys.path nowhere.
# Its own process must be started with -I (python3 -I -B check.py): then sys.path holds Python's own directories and
# nothing of the tree (not the script's directory, not the current one). Started otherwise, the gate stops here, before
# it imports anything more, so that no module of the tree can be found by name.
def _read_as_a_directory(p):
    """Whether import would read files at the sys.path entry p: unless a path hook other than the file system's
    and the zip importer's claims it (as setuptools' editable installs do with entries like
    '__editable__.NAME.finder.__path_hook__', seen in the image, GF4R3), an entry is read as a directory or a zip
    file, a relative one against the working directory (GF4R4: a relative zip is read too)."""
    import importlib.machinery
    import zipimport
    finder = sys.path_importer_cache.get(p)
    if finder is None:
        for hook in sys.path_hooks:
            try:
                finder = hook(p)
                break
            except ImportError:
                continue
    return finder is None or isinstance(finder, (importlib.machinery.FileFinder, zipimport.zipimporter))


def bad_path_entries(paths, root=ROOT):
    """The entries of an import path the gate refuses: an empty one (the working directory), a relative one read from
    files (_read_as_a_directory), an absolute one in the tree as written or as its real path (a link into it)."""
    bad = []
    for p in paths:
        if not p:
            bad.append(p)
        elif not os.path.isabs(p):
            if _read_as_a_directory(p):
                bad.append(p)
        elif _within(os.path.realpath(p), os.path.realpath(root)) or _within(os.path.normpath(p), os.path.normpath(root)):
            bad.append(p)
    return bad


if __name__ == "__main__":
    _in_tree = bad_path_entries(sys.path)
    if _in_tree:
        sys.stdout.write("FAIL   0a  the gate's import path holds places in the tree or relative places (%r): run it as "
                         "python3 -I -B cells/rotator/gate/check.py\nGATE F4: NOT PASSED\n" % (_in_tree[:3],))
        sys.stdout.flush()
        os._exit(1)

import argparse                         # noqa: E402
import collections                      # noqa: E402
import decimal                          # noqa: E402
import random                           # noqa: E402
import re                               # noqa: E402
import concurrent.futures               # noqa: E402
import concurrent.futures.thread        # noqa: E402,F401  (ThreadPoolExecutor: queue, heapq, ...)
import hashlib                          # noqa: E402
import io                               # noqa: E402
import json                             # noqa: E402
import math                             # noqa: E402
import shutil                           # noqa: E402
import subprocess                       # noqa: E402
import time                             # noqa: E402
import types                            # noqa: E402
# every module the gate uses later is imported now, before any process of the parcel's exists (GF4R3, A.2): these are
# the ones it once took only when needed (WF4b's probe saw queue, heapq, secrets, base64, binascii and hmac late)
import ctypes                           # noqa: E402,F401
import heapq                            # noqa: E402,F401
import queue                            # noqa: E402,F401
import signal                           # noqa: E402,F401
import traceback                        # noqa: E402,F401
import secrets                          # noqa: E402,F401
import base64                           # noqa: E402,F401
import binascii                         # noqa: E402,F401
import hmac                             # noqa: E402,F401
import numpy as np                      # noqa: E402
import numpy.random                     # noqa: E402,F401

# Python's own directories: the absolute entries of sys.path outside the tree, each as given and as its real path
_PY = [p for p in sys.path if p and os.path.isabs(p) and not _within(os.path.realpath(p), os.path.realpath(ROOT))
       and not _within(os.path.normpath(p), os.path.normpath(ROOT))]
PYTHON_DIRS = tuple(sorted({os.path.realpath(p) for p in _PY} | {os.path.normpath(p) for p in _PY}))

# The gate's own modules and the files of the tree it uses, each loaded from its file by its path, compiled here from
# the source (never a compiled file from __pycache__), in this order (a later one uses an earlier one by its name).
# A package is given no search path, so nothing under it is found by name.
LOAD_FROM = (("deck", "cells/rotator/gate/deck.py"), ("measure", "cells/rotator/gate/measure.py"),
             ("wave", "cells/rotator/gate/wave.py"), ("sim", "sim/__init__.py"), ("sim.kits", "sim/kits.py"),
             ("sim.phases", "sim/phases.py"), ("sim.spice", "sim/spice.py"), ("spec", "spec/__init__.py"),
             ("spec.profile", "spec/profile.py"))
OWN_FILES = ("cells/rotator/gate/check.py",) + tuple(rel for _, rel in LOAD_FROM)
OWN_REAL = frozenset(os.path.realpath(os.path.join(ROOT, rel)) for rel in OWN_FILES)
SELF_CHECK = __name__ == "__main__"     # the gate's own process; a test that imports check sets it itself


def load_file(name, rel):
    """One module from one named file of the tree, by its path, as `name` in sys.modules: no search, no compiled file
    read. In a test's process (not the gate's), a module of that name already loaded from that file is used again."""
    path = os.path.join(ROOT, rel)
    had = sys.modules.get(name)
    if not SELF_CHECK and had is not None and os.path.realpath(str(getattr(had, "__file__", ""))) == os.path.realpath(path):
        return had
    m = types.ModuleType(name)
    m.__file__ = path
    if os.path.basename(rel) == "__init__.py":
        m.__path__ = []
    sys.modules[name] = m
    try:
        with io.open(path, "rb") as f:
            code = compile(f.read(), path, "exec")
        exec(code, m.__dict__)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    if "." in name:
        parent, _, leaf = name.rpartition(".")
        setattr(sys.modules[parent], leaf, m)
    return m


for _name, _rel in LOAD_FROM:
    load_file(_name, _rel)
deck, measure, wave = sys.modules["deck"], sys.modules["measure"], sys.modules["wave"]
kits, phases, spice = sys.modules["sim.kits"], sys.modules["sim.phases"], sys.modules["sim.spice"]
profiles = sys.modules["spec.profile"]
EARLY = set()                           # the modules held when the parcel's generator was first started


def foreign_modules(modules=None):
    """Every module held that has a file and was loaded neither from Python's own directories (PYTHON_DIRS, each as
    given and as its real path) nor from one of OWN_FILES: [(name, file)]. A package without a file (a namespace
    package) is judged by every place it searches: one place outside is enough. A module with neither a file nor a
    search path (built in, frozen) is not seen."""
    found = []
    for name, m in sorted(list((modules if modules is not None else sys.modules).items()), key=lambda kv: str(kv[0])):
        f = getattr(m, "__file__", None)
        if not f:
            # GF4R4: a package without a file (a namespace package) is judged by the places it searches
            where = getattr(m, "__path__", None)
            try:
                where = [str(x) for x in where] if where is not None else []
            except Exception:
                where = []
            for w in where:
                rw = os.path.realpath(w)
                if not any(_within(rw, d) or _within(os.path.normpath(os.path.abspath(w)), d) for d in PYTHON_DIRS):
                    found.append((str(name), "a package searching " + w))
                    break
            continue
        r = os.path.realpath(str(f))
        if r in OWN_REAL or any(_within(r, d) or _within(os.path.normpath(os.path.abspath(str(f))), d) for d in PYTHON_DIRS):
            continue
        found.append((str(name), str(f)))
    return found


def self_check(when):
    """The FAIL texts of foreign_modules() in the gate's own process (GF4R3, A.2); [] in a test's process."""
    if not SELF_CHECK:
        return []
    return ["0a  a module the gate's process holds was loaded from neither Python's own directories nor the gate's list "
            "of files (%s): %s from %s" % (when, n, f) for n, f in foreign_modules()]


def late_modules():
    """The modules first imported after the parcel's generator was started (from Python's own directories, or
    self_check names them): the gate imports everything it uses before it; a name here is a module it missed."""
    if not EARLY:
        return []
    return sorted(n for n in sys.modules if n not in EARLY)


def trapezoid(y, x):
    """The area under y(x) by trapezoids (numpy 2 dropped np.trapz; this does not depend on the version)."""
    y, x = np.asarray(y, float), np.asarray(x, float)
    return float(np.sum((y[1:] + y[:-1]) * np.diff(x)) / 2.0)


GATE = "F4"
WORK = os.path.join(ROOT, "build", "gate-f4")
COUNTS = {"PASS": 0, "FAIL": 0, "report": 0}


SHOWN_MAX = 2000        # characters of one printed line; a parcel's text in a message is cut here at the latest
ERROR_SHOWN = 400       # characters of an unexpected error's text on its FAIL line
_STDOUT = sys.stdout


def shown(text):
    """The lead's rule (b): every character that is not printable is written as an escape, so no text of any
    origin (a name from the parcel's files, an exception's text, a tool's message) can start a line of its own;
    and a line is cut to SHOWN_MAX characters."""
    text = str(text)
    if len(text) > SHOWN_MAX:
        text = text[:SHOWN_MAX] + "...(cut)"
    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in text)


LOWER = []              # the lines replaced by --lower, as 'key=value'; while it holds any, every line says LOWER
LOOSER = {}             # the same as numbers: {key: (the pass line, the looser line)}
LOWERABLE = ("nonlinearity_turn_pp", "phase_spacing_ui_pp_at_each_divider")


def lower(lines, spec):
    """--lower: replace a pass line by a looser one, to show the pass branch where nothing passes at the line. Only
    a number of LOWERABLE, only looser than the line; every printed line then starts LOWER and there is no verdict."""
    for part in spec.split(","):
        k, _, v = part.partition("=")
        k = k.strip()
        if k not in LOWERABLE:
            raise Stop("%s is not a line --lower can replace (it can: %s)" % (k, ", ".join(LOWERABLE)))
        try:
            x = float(v)
        except ValueError:
            raise Stop("%s=%s is not a number" % (k, v))
        if not (math.isfinite(x) and x > lines[k]):
            raise Stop("%s=%s is not looser than the line, %s" % (k, v, lines[k]))
        LOWER.append("%s=%g (the line is %g)" % (k, x, lines[k]))
        LOOSER[k] = (LOOSER[k][0] if k in LOOSER else lines[k], x)
        lines[k] = x


# The stand-in's warning (GF4R5; the owner, 2026-12-21, on the stand-in as the control that must pass: "Yes accept it,
# but ensure it notifies loudly that it is using a stand-in"). A run given --ideal-standin prints the block of warn()
# before anything else and again directly above its last line. gates/run looks for the words of MARKER, so no other
# text may print them: out() writes MARKER_BROKEN where it meets them.
MARKER = "WARNING: STAND-IN, NOT A CIRCUIT"
MARKER_BROKEN = MARKER.replace(":", "\\x3a")
STANDIN = []            # holds True in a run given --ideal-standin, and in no other
WARNED = []             # holds True once the first block is printed
JUDGED = []             # at a looser line: what passed against a line --lower can replace, as keep() took it


def standin_given(argv):
    """Whether the command line gives --ideal-standin, whole or shortened as argparse takes it: a word of two dashes and
    a letter or more. Asked of the words themselves, so that a command argparse refuses is warned of too. (Until GF4R5's
    round of mends a word that begins "=" was taken for it: --work =abc.)"""
    words = [x.partition("=")[0] for x in argv]
    return any(len(w) > 2 and "--ideal-standin".startswith(w) for w in words)


def keep(ok, at_the_pass_line, what, figure, line, pass_line):
    """A result judged against a line --lower can replace, kept for the block above the last line if it passed at a
    looser one: whether it passed, a function that judges the same figure at the pass line (asked only then), its name,
    its figure in words, and the line it was judged at and the pass line, both in ps."""
    if LOWER and ok:
        JUDGED.append((at_the_pass_line(), what, figure, line, pass_line))


def warn(above_the_last_line=False):
    """Prints the block. Its lines carry no LOWER mark: each starts with the words of MARKER. None of its text comes
    from a parcel."""
    WARNED[:] = [True]
    told = ["with --ideal-standin the interpolator is made of ideal elements (resistors, capacitors and behavioural "
            "sources, ideal_interp.cir), not of transistors."]
    for k in sorted(LOOSER):
        told.append("judged at a LOOSER LINE: %s is %g in this run; the pass line is %g." % (k, LOOSER[k][1], LOOSER[k][0]))
    if above_the_last_line and PASS_CONTROL:
        over = [x for x in JUDGED if not x[0]]
        told.append("of the results judged against a line --lower can replace, %d passed in this run; at the pass lines "
                    "%s" % (len(JUDGED), "%d of them would FAIL:" % len(over) if over else "none of them would fail."))
        for _, what, figure, line, pass_line in over:
            told.append("would FAIL at the pass line: %s: %s; the looser line is %.3f ps, the pass line %.3f ps."
                        % (what, figure, line, pass_line))
        told.append("the last line, below, only tells gates/run whether this gate can end on its passing line. It is no "
                    "verdict on any circuit.")
    told.append("this run shows nothing about any circuit.")
    _STDOUT.write("\n".join(["*" * 120] + ["%s: %s" % (MARKER, x) for x in told] + ["*" * 120]) + "\n")
    _STDOUT.flush()


def out(text, bare=False):
    """The one place the gate prints, warn() apart. bare: without the LOWER mark (finish, the last line of the control
    that must pass, and nothing else). In a run given --ideal-standin the first line printed has the block before it."""
    if STANDIN and not WARNED:
        warn()
    _STDOUT.write(shown(("LOWER " + str(text)) if LOWER and not bare else text).replace(MARKER, MARKER_BROKEN) + "\n")
    _STDOUT.flush()


def last(text, bare=False):
    """The gate's last line, directly under the second block in a run given --ideal-standin."""
    if STANDIN:
        if not WARNED:
            warn()
        warn(above_the_last_line=True)
    out(text, bare)


STUBS = os.path.join(HERE, "stubs")
PASS_CONTROL = []       # holds True in a run that is_pass_control() names, and in no other


def is_pass_control(a):
    """Whether the command is gates/run's control that must pass, the only command whose last line is the passing
    verdict at a line looser than the pass line (GF4R5; README, "The control that must pass"): the gate's own stand-in
    of ideal elements, stubs/ideal_standin.py, by its real path, with --ideal-standin and --lower, on the profile the
    gate takes by itself, whole (no --only, no --long). No parcel's work can be judged by it."""
    return bool(a.lower and a.ideal_standin and not a.only and not a.long and not a.profile
                and os.path.realpath(os.path.join(ROOT, a.work)) == os.path.realpath(os.path.join(STUBS, "ideal_standin.py")))


class _Escaped(object):
    """Standard error (warnings, anything a library writes) through the same escape, each write marked."""

    def write(self, s):
        if s and s != "\n":
            out("stderr: " + s.rstrip("\n"))
        return len(s)

    def flush(self):
        pass


def say(kind, text):
    COUNTS[kind] = COUNTS.get(kind, 0) + 1
    out("%-6s %s" % (kind, text))


def note(text):
    out("       " + text)


def read_json(path):
    def hook(pairs):
        seen = {}
        for k, v in pairs:
            if k in seen:
                raise ValueError("%s: '%s' twice" % (path, k))
            seen[k] = v
        return seen
    with io.open(path, encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=hook)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class Stop(Exception):
    """A fault that ends the gate on a FAIL line of its own (a line key absent, a choice missing)."""


# ---------------------------------------------------------------- the lines, read whole

# Every key of pass_lines.F4 the gate knows, with the shape it must have. A key absent or of another shape, or a
# key the gate does not know, ends the gate on a FAIL line that names it.
LINE_KEYS = {
    "band_ghz": "a list of two numbers, low then high",
    "dividers": "a list of whole numbers",
    "nonlinearity_turn_pp": "a number above zero",
    "phase_spacing_ps_pp_at_fastest_rate": "an object of objects with line_rate_gbps and ps",
    "phase_spacing_ui_pp_at_each_divider": "a number above zero",
    "rests_on": "an object",
    "rotator_bits": "a whole number",
    "runt_pulses": "a whole number, zero or more",
    "steps": "the word monotonic",
}


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def read_lines(targets):
    """pass_lines.F4, read once and whole. Returns the dict; raises Stop naming the first key at fault."""
    try:
        lines = targets["pass_lines"][GATE]
    except (KeyError, TypeError):
        raise Stop("spec/targets.json has no pass_lines.%s" % GATE)
    if not isinstance(lines, dict):
        raise Stop("pass_lines.%s is not an object" % GATE)
    for k in sorted(lines):
        if k not in LINE_KEYS:
            raise Stop("pass_lines.%s.%s is a key the gate does not know (it knows %s)" % (GATE, k, ", ".join(sorted(LINE_KEYS))))
    for k in sorted(LINE_KEYS):
        if k not in lines:
            raise Stop("pass_lines.%s.%s is absent (it must be %s)" % (GATE, k, LINE_KEYS[k]))
        v = lines[k]
        ok = {
            "band_ghz": lambda v: isinstance(v, list) and len(v) == 2 and all(_num(x) and x > 0 for x in v) and v[0] < v[1],
            "dividers": lambda v: isinstance(v, list) and len(v) > 0 and all(isinstance(x, int) and not isinstance(x, bool) and x > 0 for x in v),
            "nonlinearity_turn_pp": lambda v: _num(v) and v > 0,
            "phase_spacing_ps_pp_at_fastest_rate": lambda v: isinstance(v, dict) and all(
                isinstance(x, dict) and _num(x.get("line_rate_gbps")) and _num(x.get("ps")) for x in v.values()),
            "phase_spacing_ui_pp_at_each_divider": lambda v: _num(v) and v > 0,
            "rests_on": lambda v: isinstance(v, dict),
            "rotator_bits": lambda v: isinstance(v, int) and not isinstance(v, bool),
            "runt_pulses": lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 0,
            "steps": lambda v: v == "monotonic",
        }[k](v)
        if not ok:
            raise Stop("pass_lines.%s.%s is %r; it must be %s" % (GATE, k, v, LINE_KEYS[k]))
    if lines["rotator_bits"] != 8:
        raise Stop("pass_lines.%s.rotator_bits is %d; this gate drives eight code pins (256 codes a turn)" % (GATE, lines["rotator_bits"]))
    if sorted(lines["dividers"]) != [1, 2, 4]:
        raise Stop("pass_lines.%s.dividers is %r; this gate drives D = 1, 2 and 4 through d2 and d4" % (GATE, lines["dividers"]))
    # the printed figures in ps must be the spacing line at each divider's fastest rate, by spec/budget.py's own
    # arithmetic (phase_spacing_rotator_ui_pp x 1000 / line_rate_gbps, rounded to 0.01 ps), at a rate the band gives
    fr, ui, band = lines["phase_spacing_ps_pp_at_fastest_rate"], lines["phase_spacing_ui_pp_at_each_divider"], lines["band_ghz"]
    if sorted(fr) != sorted(str(d) for d in lines["dividers"]):
        raise Stop("pass_lines.%s.phase_spacing_ps_pp_at_fastest_rate names dividers %s; the dividers are %s"
                   % (GATE, ", ".join(sorted(fr)), ", ".join(str(d) for d in lines["dividers"])))
    for D in sorted(lines["dividers"]):
        rate, ps = fr[str(D)]["line_rate_gbps"], fr[str(D)]["ps"]
        if not (rate > 0 and band[0] - 1e-9 <= rate * D / 4.0 <= band[1] + 1e-9):
            raise Stop("pass_lines.%s.phase_spacing_ps_pp_at_fastest_rate at D=%d gives %r Gb/s, which no frequency of "
                       "the band %s GHz makes (a rate is 4 f / D)" % (GATE, D, rate, band))
        want = round(ui * 1000.0 / rate, 2)
        if not abs(ps - want) <= 0.005 + 1e-9:
            raise Stop("pass_lines.%s.phase_spacing_ps_pp_at_fastest_rate at D=%d is %r ps; the spacing line %g UI at %g "
                       "Gb/s is %.2f ps (spec/budget.py's arithmetic): the two differ" % (GATE, D, ps, ui, rate, want))
    return dict(lines)            # a copy: --lower changes it, never the targets read


# Every value of authority.json's gate_choices the code reads, with its kind and its range, and the reason for each
# end (GF4R2, WF4's F6). A choice absent, of another kind, not finite, or outside its range ends the gate, before
# anything is run, on a FAIL line naming it. Kinds: "num" a finite number that is not a bool; "int" a whole number
# (not a bool); "nums" / "ints" a list of one or more of those, each in the range; "profile" a .json file directly in
# profiles/; and the shapes "levels", "load", "groups", "order". A range is written "[lo" or "(lo" and "hi]" or "hi)".
_TIME = ("zero or less is no time at all",
         "a bound so that a slip cannot ask for a run of days: 200 periods are about 26 minutes for one instance at "
         "the stand-in's 7.8 s an instance-period")
_SHARE_HALF = ("zero would allow nothing", "past half the spacing an edge could be matched to its neighbour's place")
_CODE = ("a code is 0 or more", "a code is 255 or less (eight pins)")
_OFFSET = ("an offset of 0 codes would compare a lane with itself", "an offset of 256 codes is no offset (a turn)")
CHOICE_RULES = {
    "profile_default": ("profile", None, None, None),
    "slower_profile_factor": ("num", "(1", "3]", ("the second profile of check 0b must be a slower process than the first",
                              "past three times the delay a generator could meet its own bounds (a least width, a "
                              "largest finger) at every transistor, and an honest one be failed")),
    "size_grid_pm": ("num", "(0", "1000]", ("a grid of zero divides nothing", "past 1 nm the grid would hide a change "
                     "of a nanometre in a transistor's size")),
    "verdict_frequency_ghz": ("num", "(0", "10]", ("a frequency is above zero",
                              "row F4's band is 1.25 to 1.62 GHz; past 10 GHz the step max_step_ps is no longer small "
                              "beside a period")),
    "long_frequencies_ghz": ("nums", "(0", "10]", ("a frequency is above zero", "as verdict_frequency_ghz")),
    "report_frequencies_ghz": ("nums", "(0", "10]", ("a frequency is above zero", "as verdict_frequency_ghz")),
    "least_load_ff": ("load", "(0", "1000]", ("a load of zero is no load", "past 1 pF the load is no longer a "
                      "serializer's input (row F4 drives a serializer and a sampler)")),
    "levels_of_supply": ("levels", "(0", "1)", ("a level of zero is the low rail, which an edge need not reach",
                         "a level of one is the high rail")),
    "runt_share_of_period": ("num", "(0", "0.5)", ("zero would make no pulse a runt",
                             "at half a period an ordinary high or low time would be a runt")),
    "interval_tolerance_share": ("num", "(0", "0.125)", ("zero would leave no room for the simulator's step",
                                 "at an eighth of a period an edge at the next phase's place would be taken as "
                                 "in time")),
    "stimulus_edge_ps": ("num", "(0", "50]", ("an edge of zero time is no edge the simulator can take",
                         "past 50 ps the source's edge is more than an eighth of the 1.62 GHz period (77 ps)")),
    "strobe_high_share": ("num", "(0", "1)", ("a strobe high for no time is no strobe", "a strobe high a whole "
                          "period never falls")),
    "code_setup_share": ("num", "[0", "1)", ("a setup below zero is after the strobe", "a setup of a period or more "
                         "reaches the update before")),
    "code_hold_share": ("num", "(0", "1)", ("the code must stay at least a moment after the strobe rises",
                        "a hold of a period or more reaches the next update")),
    "bit_change_order": ("order", None, None, None),
    "first_update_periods": ("num", "[1", "200]", ("the bus needs a period from time zero to settle", _TIME[1])),
    "max_step_ps": ("num", "(0", "10]", ("a step of zero is no step", "past 10 ps the step is more than the 4 ps "
                    "spacing line at D=1; edges are taken between steps")),
    "threads_per_run": ("int", "[1", "64]", ("a run needs one thread", "aibox has 64 threads")),
    "parallel_runs": ("int", "[1", "16]", ("one run at a time at least", "the lead's rule is one busy process; 16 "
                      "is a bound so a slip cannot fill the machine")),
    "run_timeout_s": ("num", "[60", "172800]", ("no run of the gate takes under a minute",
                      "48 hours: past the longest planned run (--long, about 31 hours)")),
    "generator_timeout_s": ("num", "[1", "3600]", ("the generator needs a second at least",
                            "a generator that writes two files is given an hour at most")),
    "lead_in_periods": ("num", "[1",  "200]", ("the outputs need a period to start", _TIME[1])),
    "linearity_window_periods": ("num", "(0", "200]", _TIME),
    "settled_share_of_step": ("num", "(0", "1]", ("zero would ask two edges to agree exactly",
                              "past a whole code step an unsettled edge could pass as the next code's")),
    "turn_lead_in_periods": ("num", "[1", "200]", ("the outputs need a period to start", _TIME[1])),
    "turn_release_periods": ("num", "(0", "200]", _TIME),
    "turn_bins": ("int", "[1", "256]", ("one bin at least", "256 bins of one code each")),
    "walk_half_codes": ("int", "[1", "16]", ("the walk crosses its boundary by one code at least",
                        "past 16 codes each side the walk reaches the next octant boundary (32 codes on)")),
    "steps_reset_hold_periods": ("num", "[1", "200]", ("reset is held a period at least", _TIME[1])),
    "runt_offsets": ("int", "[1", "256]", ("one strobe place at least", "256 places is one for each code step")),
    "runt_pause_periods": ("num", "[0", "200]", ("a pause below zero overlaps the segments", _TIME[1])),
    "runt_tail_periods": ("num", "[1", "200]", ("a period after the last update at least", _TIME[1])),
    "mismatch_sigmas": ("num", "[3", "6]", ("PLAN takes three sigma under mismatch for the ring's spacing, and the "
                        "gate holds the rotator's to the same (row F4 names no figure); fewer would loosen the line", "past six sigma the figure says more of the sample's spread than six "
                        "instances can show")),
    "mismatch_instances_per_divider": ("int", "[2", "16]", ("a sample sd needs two instances",
                                       "16 instances of three dividers: a bound on the run's size")),
    "lanes_offset_codes": ("int", "[1", "255]", _OFFSET),
    "reset_latency_periods_max": ("num", "(0", "64]", ("a latency of zero no circuit has",
                                  "the run after a release grows with it (reset_run_periods); past 64 periods it "
                                  "is a slip, not a line (WF4 saw a value of 1e9 end the gate's process)")),
    "reset_all_up_by_lane_periods": ("num", "(0", "8]", ("zero would ask all eight lane clocks up at once",
                                     "past 8 lane periods the run after a release is a slip, not a line")),
    "reset_order_tolerance_share_of_spacing": ("num",) + ("(0", "0.5]") + (_SHARE_HALF,),
    "reset_quiet_after_assert_periods": ("num", "[0", "200]", ("a time below zero is before reset", _TIME[1])),
    "reset_level_look_before_release_periods": ("num", "(0", "1]", ("the level is read before the release",
                                                "a period before at most, so it is read while reset is held")),
    "lanes_tolerance_share_of_spacing": ("num", "(0", "0.5]", _SHARE_HALF),
    "linearity_parts": ("int", "[1", "256]", ("one part at least", "one code a part at most")),
    "runt_lead_in_periods": ("num", "[1", "200]", ("the outputs need a period to start", _TIME[1])),
    "runt_offsets_long": ("int", "[1", "256]", ("one strobe place at least", "256 places is one for each code step")),
    "runt_boundary_groups": ("groups", None, None, None),
    "spacing_codes": ("ints", "[0", "255]", _CODE),
    "spacing_hold_periods": ("num", "[1", "200]", ("a code is held a period at least", _TIME[1])),
    "spacing_lead_in_periods": ("num", "[1", "200]", ("the outputs need a period to start", _TIME[1])),
    "mismatch_seeds_long": ("int", "[2", "1000]", ("a sample sd needs two seeds", "a bound on --long's size")),
    "reset_positions": ("int", "[1", "64]", ("one release at least", "a bound on the run's size")),
    "reset_code": ("int", "[0", "255]", _CODE),
    "reset_lane_offset_codes": ("int", "[1", "255]", _OFFSET),
    "reset_hold_periods": ("num", "[1", "200]", ("reset is held a period at least", _TIME[1])),
    "reset_run_periods": ("int", "[1", "200]", _TIME),
    "ladder_steps": ("ints", "[1", "255]", ("a step of zero codes is no step", "a step of 256 codes is a turn")),
    "ladder_boundaries": ("ints", "[0", "7]", ("the octant boundaries are 0 to 7", "the octant boundaries are 0 to 7")),
    "release_offset_periods": ("num", "[0", "200]", ("a time below zero is before reset", _TIME[1])),
}
CHOICES = tuple(sorted(CHOICE_RULES))


def _is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _in_range(x, lo, hi):
    a, b = float(lo[1:]), float(hi[:-1])
    return (x > a if lo[0] == "(" else x >= a) and (x < b if hi[-1] == ")" else x <= b)


def choice_fault(k, v):
    """None if gate_choices.k = v is of its kind and in its range; else why not, with the reason of the end it passed."""
    kind, lo, hi, why = CHOICE_RULES[k]
    rng = "%s, %s" % (lo, hi) if lo else ""

    def outside(x):
        if _in_range(x, lo, hi):
            return None
        low = x < float(lo[1:]) or (lo[0] == "(" and x == float(lo[1:]))
        return "%r is outside %s (%s)" % (x, rng, why[0] if low else why[1])
    if kind == "num":
        return "%r is not a finite number" % (v,) if not _is_num(v) else outside(v)
    if kind == "int":
        return "%r is not a whole number" % (v,) if not _is_int(v) else outside(v)
    if kind in ("nums", "ints"):
        test = _is_num if kind == "nums" else _is_int
        if not isinstance(v, list) or not v:
            return "%r is not a list of one or more %s" % (v, "numbers" if kind == "nums" else "whole numbers")
        for x in v:
            if not test(x):
                return "%r holds %r, not a %s" % (v, x, "finite number" if kind == "nums" else "whole number")
            o = outside(x)
            if o:
                return o
        return None
    if kind == "profile":
        if not (isinstance(v, str) and re.match(r"^profiles/[A-Za-z0-9_.-]+\.json$", v) and os.path.isfile(os.path.join(ROOT, v))):
            return "%r is not a .json file in profiles/, written from the root (profiles/NAME.json)" % (v,)
        return None
    if kind == "load":
        if not (isinstance(v, dict) and _is_num(v.get("value"))):
            return "%r is not an object with a finite number 'value'" % (v,)
        return outside(v["value"])
    if kind == "levels":
        if not (isinstance(v, list) and len(v) == 3 and all(_is_num(x) for x in v) and v[0] < v[1] < v[2]):
            return "%r is not three rising finite numbers (low, crossing, high)" % (v,)
        for x in v:
            o = outside(x)
            if o:
                return o
        return None
    if kind == "order":
        if not (isinstance(v, list) and all(_is_int(x) for x in v) and sorted(v) == list(range(8))):
            return "%r does not name each of the bits 0 to 7 once" % (v,)
        return None
    if kind == "groups":
        if not (isinstance(v, list) and v and all(isinstance(g, list) and g and all(_is_int(b) and 0 <= b <= 7 for b in g) for g in v)):
            return "%r is not a list of groups of octant boundaries 0 to 7" % (v,)
        return None
    raise AssertionError(kind)


def read_choices(A):
    ch = A.get("gate_choices")
    if not isinstance(ch, dict):
        raise Stop("authority.json has no gate_choices")
    for k in CHOICES:
        if k not in ch:
            raise Stop("authority.json gate_choices.%s is absent: the gate reads it and has no figure of its own" % k)
        why = choice_fault(k, ch[k])
        if why:
            raise Stop("authority.json gate_choices.%s: %s" % (k, why))
    if 256 % ch["turn_bins"]:
        raise Stop("authority.json gate_choices.turn_bins is %d: it must divide the 256 codes of a turn into bins of "
                   "one width" % ch["turn_bins"])
    if ch["mismatch_instances_per_divider"] % 2:
        raise Stop("authority.json gate_choices.mismatch_instances_per_divider is %d: it must be even, the instances "
                   "are compared in pairs of lanes" % ch["mismatch_instances_per_divider"])
    for a, b, ok, why in PAIR_RULES:
        if not ok(ch[a], ch[b]):
            raise Stop("authority.json gate_choices.%s (%r) against %s (%r): %s" % (a, ch[a], b, ch[b], why))
    for keys, ok, why in MORE_RULES:
        if not ok(*[ch[k] for k in keys]):
            raise Stop("authority.json gate_choices %s: %s" % (", ".join("%s (%r)" % (k, ch[k]) for k in keys), why))
    return ch


# GF4R3, WF4b's W6: rules between two choices, each refused at reading by a line that names both keys
PAIR_RULES = (
    ("strobe_high_share", "code_hold_share", lambda s, h: s <= h,
     "the strobe must fall before the code may change (strobe_high_share no more than code_hold_share), or the bus "
     "changes while the strobe is high"),
    ("first_update_periods", "turn_lead_in_periods", lambda f, l: f <= l,
     "the turn's first update comes at turn_lead_in_periods, which may not be before first_update_periods (the deck "
     "could not be built)"),
    ("reset_quiet_after_assert_periods", "steps_reset_hold_periods", lambda q, h: q + 1 <= h,
     "the quiet look in reset runs from reset_quiet_after_assert_periods to the release at steps_reset_hold_periods "
     "and must be a period at least, or it is empty"),
    ("turn_release_periods", "turn_lead_in_periods", lambda r, l: r + 1 <= l,
     "the turn's reset must be released a period at least before its first code (turn_lead_in_periods), or the turn "
     "is judged while in reset"),
    # GF4R4 (WF4c's F6): eight more
    ("code_setup_share", "code_hold_share", lambda s, h: s + h < 1,
     "the code is held steady from code_setup_share of a period before each strobe to code_hold_share after it; "
     "together they must leave part of a period (the shortest time between updates) in which the bits can change"),
    ("reset_quiet_after_assert_periods", "reset_hold_periods", lambda q, h: q + 1 <= h,
     "--long's reset run: the quiet look in reset runs from reset_quiet_after_assert_periods to the release at "
     "reset_hold_periods and must be a period at least, or it is empty"),
    ("release_offset_periods", "runt_lead_in_periods", lambda r, l: r + 1 <= l,
     "--long's runt runs release the reset at release_offset_periods; it must come a period at least before their "
     "first code (runt_lead_in_periods), or they are judged while in reset"),
    ("release_offset_periods", "spacing_lead_in_periods", lambda r, l: r + 1 <= l,
     "--long's spacing runs release the reset at release_offset_periods; it must come a period at least before their "
     "first code (spacing_lead_in_periods), or they are judged while in reset"),
    ("reset_latency_periods_max", "reset_run_periods", lambda m, r: m + 1 <= r,
     "--long's reset run goes on reset_run_periods after each release; q0 may take up to reset_latency_periods_max "
     "to rise, and a period more is needed to see the lanes, or a late q0 is cut off by the next assertion"),
    ("first_update_periods", "lead_in_periods", lambda f, l: f <= l,
     "--long's walks make their first update at lead_in_periods, which may not be before first_update_periods (the "
     "deck could not be built)"),
    ("first_update_periods", "runt_lead_in_periods", lambda f, l: f <= l,
     "--long's runt runs make their first update at runt_lead_in_periods, which may not be before "
     "first_update_periods (the deck could not be built)"),
    ("first_update_periods", "spacing_lead_in_periods", lambda f, l: f <= l,
     "--long's spacing runs make their first update at spacing_lead_in_periods, which may not be before "
     "first_update_periods (the deck could not be built)"),
)

# GF4R4 (WF4c's F6): a rule among three choices. The code bus changes its bits one at a time, each edge
# stimulus_edge_ps long, eight of them in what the steady window leaves of the shortest time between updates (one
# period, at the band's top: 1000 / 1.62 ps) and of the three quarters of a period before the first strobe
# (deck.code_sources); a deck that cannot be built would otherwise stop the gate on deck.py's ValueError.
T_BAND_TOP_PS = 1000.0 / 1.62
MORE_RULES = (
    (("code_setup_share", "code_hold_share", "stimulus_edge_ps"),
     lambda s, h, e: (1.0 - s - h) * T_BAND_TOP_PS >= 8 * e and (0.75 - s) * T_BAND_TOP_PS >= 8 * e,
     "the eight bit changes, each stimulus_edge_ps long, must fit in what the steady window (code_setup_share before "
     "the strobe, code_hold_share after it) leaves of a period at 1.62 GHz, and in the three quarters of a period "
     "before the first strobe less code_setup_share (deck.code_sources)"),
)


def finite(name, x):
    """Every judged figure passes here first. A figure that is not a finite number fails by its name (NaN compares
    false with everything, and max(0.0, nan) is 0.0: it could otherwise pass)."""
    try:
        ok = math.isfinite(float(x))
    except (TypeError, ValueError):
        ok = False
    if not ok:
        say("FAIL", "%s is not a finite number (%r): nothing can be judged on it" % (name, x))
    return ok


# ---------------------------------------------------------------- the parcel's files

def close_process():
    """The lead's rule (c): before any process of the parcel's exists, make the gate's own process not dumpable,
    which closes /proc/<gate>/fd and debugger attach to other processes of the same user. Returns a note."""
    if not sys.platform.startswith("linux"):
        return "not Linux: nothing is closed (/proc/<gate> is open to the parcel's processes)"
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(4, 0, 0, 0, 0) != 0:          # PR_SET_DUMPABLE, 0
        raise RuntimeError("prctl(PR_SET_DUMPABLE, 0) failed (errno %d): the gate does not run open" % ctypes.get_errno())
    return "the gate's process is not dumpable (prctl PR_SET_DUMPABLE 0): /proc/<gate>/fd is closed to the parcel"


def kit_files(kit, sections):
    """The kit files the gate names to ngspice (the model files of its .lib lines, the start-up file: 5 for
    ihp-sg13g2), with their sha256: hashed before the parcel's generator runs and checked again before the verdict.
    The files those pull in by their own .lib and .include lines (19 for ihp-sg13g2) are not hashed (README, "0d's
    files")."""
    paths = set()
    try:
        for sec in sections:
            for line in kits.model_lines(kit, sec):
                for tok in line.split():
                    if os.path.isfile(tok):
                        paths.add(tok)
        paths.add(kits.path_of(kit, "init"))
    except RuntimeError:
        return {}                                  # outside the image there is no kit; nothing is simulated
    return {p: sha(p) for p in sorted(paths) if os.path.isfile(p)}


def group_members(pgid):
    """(pid, name) of every process still in process group pgid or in session pgid, from /proc (Linux); [] elsewhere.
    The generator starts a session of its own whose id is its pid, so a process that left its group by setpgid is
    still found here by its session (GF4R3, WF4b's W7); one that started a session of its own (setsid) is not."""
    found = []
    if not os.path.isdir("/proc"):
        return found
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            with open("/proc/%s/stat" % d, "rb") as f:
                st = f.read().decode("ascii", "replace")
            fields = st[st.rindex(")") + 2:].split()
            if int(fields[2]) == pgid or int(fields[3]) == pgid:
                found.append((int(d), st[st.index("(") + 1:st.rindex(")")]))
        except (OSError, ValueError, IndexError):
            continue
    return found


def simulator_places(exe):
    """[(what, path)] a parcel's process must not be able to change for the simulator file exe to stay the one
    found: the file (its real path first when exe is a link), the directory holding it (as resolved through links,
    then as found) and every directory above each, to /. In that order."""
    exe = os.path.abspath(exe)
    real = os.path.realpath(exe)
    out = [("the file it links to", real), ("the link", exe)] if real != exe else [("the file", exe)]
    for start, how in ((os.path.dirname(real), "as resolved"), (os.path.dirname(exe), "as found")):
        d = start
        first = True
        while True:
            item = ("the directory holding it (%s)" % how if first else "a directory above it (%s)" % how, d)
            if all(d != q for _, q in out):
                out.append(item)
            up = os.path.dirname(d)
            if up == d:
                break
            d, first = up, False
    return out


def simulator_dir():
    """(directory, None) of the ngspice that PATH finds now, before the parcel's generator runs, or (None, None)
    when there is none (outside the image: nothing is simulated); (None, why) when a parcel's process could change
    it: the file, the directory holding it, or a directory above (as found or as resolved through links) is
    writable by the gate's user, or, failing that, is the user's own (its owner can make it writable). The first
    such place is named (GF4R3 brief A.5, GF4R4 brief B). sim/spice.py finds the simulator itself, once, when the
    gate loads it, which is before the generator too, and starts that file by its path whatever PATH says later; it
    refuses a run whose simulator, or an entry of PATH ahead of it, the user can write. This check says the same of
    the file and its directories before the generator is started, as a FAIL of 0a."""
    exe = shutil.which("ngspice")
    if exe is None:
        return None, None
    exe = os.path.abspath(exe)
    places = simulator_places(exe)
    for what, p in places:
        if os.access(p, os.W_OK):
            return None, ("the simulator found on PATH, %s, can be changed by a parcel's process: %s, %s, is writable "
                          "by the gate's user" % (exe, what, p))
    uid = os.getuid() if hasattr(os, "getuid") else None
    for what, p in places:
        if uid is not None and os.stat(p).st_uid == uid:
            return None, ("the simulator found on PATH, %s, can be changed by a parcel's process: %s, %s, belongs to "
                          "the gate's user (uid %d), who can make it writable" % (exe, what, p, uid))
    return os.path.dirname(exe), None


def generate(gen, prof_bytes, tag, timeout):
    """Run the generator as its own process, on a fresh copy of a profile the gate read before any process of
    the parcel's existed (rule (a)); return the two files' contents.

    Its output goes straight to its log file (build/gate-f4/gen-<tag>.log), not to a pipe the gate reads: the gate
    waits for the generator's own process, not for whatever holds its output open (GF4R2, WF4's F3). It runs in a
    session and process group of its own. A generator past its timeout is a FAIL of 0a. Any process of its group
    still alive when it has returned is stopped and is a FAIL of 0a by name. A process that has left the group
    (setsid again) is not seen: the README states what it can still do."""
    outdir = os.path.join(WORK, "gen-" + tag)
    if os.path.isdir(outdir):
        shutil.rmtree(outdir)
    os.makedirs(outdir)
    prof_path = os.path.join(WORK, "profile-" + tag + ".json")
    with open(prof_path, "wb") as f:
        f.write(prof_bytes)
    kw = {"start_new_session": True} if os.name == "posix" else {}
    log_path = os.path.join(WORK, "gen-%s.log" % tag)
    left, late = [], False
    with open(log_path, "wb") as log:
        p = subprocess.Popen([sys.executable, "-I", "-B", gen, "--profile", prof_path, "--out", outdir], cwd=ROOT,
                             stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, **kw)
        try:
            p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            late = True
        finally:
            if os.name == "posix" and p.pid > 0:       # killpg(0) would end the gate's own group
                import signal
                left = [x for x in group_members(p.pid) if x[0] != p.pid]
                try:
                    os.killpg(p.pid, signal.SIGKILL)
                except OSError:
                    pass
                for pid_, _ in left:                    # those of its session outside its group (setpgid), by pid
                    try:
                        os.kill(pid_, signal.SIGKILL)
                    except OSError:
                        pass
            if p.poll() is None:
                p.kill()
                p.wait()
    if late:
        raise deck.Refused("the generator ran past its timeout of %g s and was stopped (its output is in "
                           "build/gate-f4/gen-%s.log)" % (timeout, tag))
    if left:
        raise deck.Refused("the generator returned while processes of its group or session were still running: %s (stopped)"
                           % ", ".join("%s (pid %d)" % (n, i) for i, n in left))
    if p.returncode != 0:
        raise deck.Refused("the generator exited with %d (its output is in build/gate-f4/gen-%s.log)" % (p.returncode, tag))
    for name in ("rotator.spice", "rotator.json"):
        if not os.path.isfile(os.path.join(outdir, name)):
            raise deck.Refused("the generator did not write %s" % name)
    with io.open(os.path.join(outdir, "rotator.spice"), encoding="utf-8", newline="") as f:
        text = f.read()
    decl = deck.read_declaration(os.path.join(outdir, "rotator.json"))
    return text, decl


def grid_steps(v, grid_pm):
    """A netlist's w or l as a whole number of steps of grid_pm picometres, worked out in decimal from the token: one
    size gives one number however it is written (0.5u, 500n, 5e-7). GF4R5, WF4d's finding 4: the floats of
    deck.value_of differ in the last bit between 0.5u and 500n, and 0b took that for a change of size."""
    metres = deck.exact(v)
    return int((metres * 10 ** 12 / decimal.Decimal(repr(grid_pm))).to_integral_value(decimal.ROUND_HALF_EVEN))


def sizes_of(cards, grid_pm):
    """The transistors of f4_rotator as it stands in the netlist, its subcircuits opened, as a Counter: {(model, w, l,
    ng, m): how many}, w and l in steps of the grid (grid_steps), ng and m whole numbers. Names and the order of the
    lines are no part of it, a subcircuit used three times counts three times, and one never used counts nothing."""
    own, uses, cur = {}, {}, None
    for c in cards:
        if c[0] == ".subckt":
            cur = c[1]
            own[cur], uses[cur] = collections.Counter(), collections.Counter()
        elif c[0] == "X" and c[4] is None:
            uses[cur][c[3].lower()] += 1
        elif c[0] == "X":
            kv = {k.lower(): v.lower() for k, v in c[4]}
            own[cur][(c[3].lower(), grid_steps(kv["w"], grid_pm), grid_steps(kv["l"], grid_pm),
                      int(deck.value_of(kv.get("ng", "1"))), int(deck.value_of(kv.get("m", "1"))))] += 1
    whole = {}

    def opened(name):
        if name not in whole:
            bag = collections.Counter(own[name])
            for sub, times in uses[name].items():
                if sub in own:                      # not in own: the gate's ideal elements (--ideal-standin)
                    for size, n in opened(sub).items():
                        bag[size] += n * times
            whole[name] = bag
        return whole[name]
    return opened(deck.SUBCKT)


def sizes_changed(s1, s2):
    """0b's rule: how many transistors of one circuit have no transistor of the same model and sizes in the other, the
    larger of the two ways round (one resized, one added or one taken away each count one)."""
    return max(sum((s1 - s2).values()), sum((s2 - s1).values()))


def slower_profile(prof_bytes, factor, where):
    """(bytes, Profile): the profile under test with every figure of gate_delay_ps, and of chain_delay_ps where it has
    one, at every corner, factor times as long, and nothing else changed but a line of notes that says so: a slower
    process that does not exist, for check 0b only. Checked by spec/profile.py as any profile is."""
    d = json.loads(prof_bytes.decode("utf-8"))
    for table in ("gate_delay_ps", "chain_delay_ps"):
        for q in d.get(table, {}).values():
            if "range" in q:
                q["range"] = [x * factor for x in q["range"]]
            else:
                q["value"] = q["value"] * factor
    d["notes"] = list(d.get("notes", [])) + ["NOT A PROCESS: made by gate F4 from %s for its check 0b, every gate_delay_ps "
                                             "and chain_delay_ps %g times as long." % (where, factor)]
    profiles.validate(d, "the slower profile of check 0b")
    return (json.dumps(d, indent=2) + "\n").encode("utf-8"), profiles.Profile(d, "the slower profile of check 0b")


# ---------------------------------------------------------------- the gate's decks

class Plan(object):
    """One simulator run: instances of the parcel's subcircuit, their code buses, the reset, what is saved."""

    def __init__(self, name, f, tstop, instances, buses, rst, mismatch=False, seed=None):
        self.name, self.f, self.tstop = name, f, tstop
        self.T = 1000.0 / f
        self.instances = instances      # [(tag, D, bus)]
        self.buses = buses              # {bus: (first_code, [(t_ps, code)])}
        self.rst = rst                  # [(t_ps, level)]
        self.mismatch, self.seed = mismatch, seed
        self.result = None
        self.error = None
        self.seconds = None

    def vectors(self):
        v = []
        for tag, _, _ in self.instances:
            v += ["v(%s_o%d)" % (tag, k) for k in range(8)] + ["v(%s_q%d)" % (tag, k) for k in range(8)]
        return v + ["i(vdd_%s)" % tag for tag, _, _ in self.instances]


PULSE = re.compile(r"^V(\S+) (\S+) 0 pulse\(0 \{(\w+)\} ([0-9.]+)p ([0-9.]+)p ([0-9.]+)p ([0-9.]+)p ([0-9.]+)p\)$")


def phase_sources(targets, f, tstop_ps):
    """The ideal source of sim/phases.py, every figure taken from phases.netlist(), written as PWL.

    phases.netlist() gives each phase as a PULSE whose times are rounded to 1e-6 ps. Corners of two phases that
    should coincide (at 1.62 GHz, ph4's fall starting as ph0 rises again) then lie 1e-6 ps apart, and ngspice
    stops on them ("Timestep too small", seen 2026-12-09 at 740.74 and 895.06 ps). Here every corner up to
    tstop is listed, and corners within 1e-3 ps of each other are given one value, so the simulator sees one
    breakpoint. Nothing else changes: the same delay, edges, top and period; each half-supply crossing is
    checked against phases.crossing_ps()."""
    out, corners = [], []
    for line in phases.netlist(targets, f):
        if line.startswith("*"):
            out.append(line + " (written as PWL by gate F4: phase_sources)")
            continue
        m = PULSE.match(line)
        if not m:
            raise ValueError("phases.netlist() wrote a line the gate does not read: %s" % line)
        name, node, sup = m.group(1), m.group(2), m.group(3)
        delay, rise, fall, high, per = (float(m.group(i)) for i in range(4, 9))
        pts, n = [], 0
        while delay + n * per <= tstop_ps + per:
            b = delay + n * per
            pts += [(b, 0), (b + rise, 1), (b + rise + high, 1), (b + rise + high + fall, 0)]
            n += 1
        corners += [x for x, _ in pts]
        out.append((name, node, sup, pts, delay, rise))
    snap = {}
    for x in sorted(corners):
        for y in (snap.get(round(x, 3)), snap.get(round(x - 0.0005, 3)), snap.get(round(x + 0.0005, 3))):
            if y is not None and abs(y - x) < 1e-3:
                snap[round(x, 3)] = y
                break
        else:
            snap[round(x, 3)] = x
    lines = []
    for item in out:
        if isinstance(item, str):
            lines.append(item)
            continue
        name, node, sup, pts, delay, rise = item
        k = int(node[len("ph"):])
        cross = delay + rise / 2.0
        if abs(cross - phases.crossing_ps(targets, f, k)) > 1e-5:
            raise ValueError("phase %d crosses at %.6f ps, not at %.6f" % (k, cross, phases.crossing_ps(targets, f, k)))
        body = " ".join("%.6fp %s" % (snap[round(x, 3)], "{%s}" % sup if v else "0") for x, v in pts)
        lines.append("V%s %s 0 pwl(0p 0 %s)" % (name, node, body))
    return lines


IDEAL = []     # the stand-in's ideal elements, only with --ideal-standin


def deck_body(plan, cards, decl, A, targets):
    ch = A["gate_choices"]
    edge = ch["stimulus_edge_ps"]
    load = max(decl["load_ff"], ch["least_load_ff"]["value"])
    b = ["* gate F4: %s at %g GHz" % (plan.name, plan.f), "Vhi hi 0 {vdd}"]
    b += phase_sources(targets, plan.f, plan.tstop)
    for bus, (first, ups) in sorted(plan.buses.items()):
        try:
            b += deck.code_sources(ups, plan.T, edge, first, node=bus + "c", strobe=bus + "upd")
        except ValueError as exc:
            # GF4R4: an error of the bus names the choices that shape it
            raise ValueError("%s: the code bus of run %s cannot be built from gate_choices code_setup_share (%r), "
                             "code_hold_share (%r), stimulus_edge_ps (%r) and first_update_periods (%r): %s"
                             % (GATE, plan.name, ch["code_setup_share"], ch["code_hold_share"], edge,
                                ch["first_update_periods"], exc))
    b.append(deck.level_source("rst", "rst", plan.rst, edge))
    b += IDEAL
    b += deck.emit(cards, plan.mismatch)
    for tag, D, bus in plan.instances:
        d2 = "hi" if D == 2 else "0"
        d4 = "hi" if D == 4 else "0"
        b.append("Vdd_%s vdd_%s 0 {vdd}" % (tag, tag))
        b.append("X%s vdd_%s 0 %s %s %supd rst %s %s %s %s %s" % (
            tag, tag, " ".join("ph%d" % k for k in range(8)), " ".join("%sc%d" % (bus, k) for k in range(8)), bus,
            d2, d4, " ".join("%s_o%d" % (tag, k) for k in range(8)), " ".join("%s_q%d" % (tag, k) for k in range(8)),
            deck.SUBCKT))
        for k in range(8):
            b.append("C%s_o%d %s_o%d 0 %gf" % (tag, k, tag, k, load))
            b.append("C%s_q%d %s_q%d 0 %gf" % (tag, k, tag, k, load))
    b.append(".tran %gp %.3fp" % (ch["max_step_ps"], plan.tstop))
    b += [".control", "set num_threads=%d" % ch["threads_per_run"], "set filetype=binary", "run",
          "write wave.raw " + " ".join(plan.vectors()), ".endc"]
    return "\n".join(b)


def finite_vectors(names, t, w, where):
    """Every figure the gate judges comes from these vectors: a NaN or an infinity in one fails the run by name."""
    for name in ["time"] + list(names):
        x = t if name == "time" else w[name]
        if not np.all(np.isfinite(x)):
            raise wave.WaveError("the vector %s holds a value that is not a finite number (deck in %s)" % (name, where))


def run_plan(plan, cards, decl, A, targets, kit, corner):
    body = deck_body(plan, cards, decl, A, targets)
    t0 = time.time()
    try:
        r = spice.run(kit, corner, body, "f4_" + plan.name, cells=False, seed=plan.seed,
                      timeout=A["gate_choices"]["run_timeout_s"])
        n_tran = r.log.count("Initial Transient Solution")
        if n_tran != 1:
            # the lead's rule of 2026-12-09: an analysis run twice (a .control `run` beside a batch run) is refused
            raise wave.WaveError("the log shows %d transient analyses, not one (deck in %s)" % (n_tran, r.workdir))
        raw = os.path.join(r.workdir, "wave.raw")
        if not os.path.isfile(raw):
            raise wave.WaveError("the run wrote no wave.raw (deck in %s)" % r.workdir)
        t, w = wave.read_raw(raw, plan.vectors())
        os.remove(raw)            # the gate keeps the deck and the log; the waveforms are read once
        finite_vectors(plan.vectors(), t, w, r.workdir)
        if t[-1] * 1e12 < plan.tstop - 1.0:
            # ngspice that stops on "Timestep too small" still writes the raw file it has (seen 2026-12-09; it
            # exited 1 then, which sim/spice.py catches: this is the second guard, not the first)
            raise wave.WaveError("the run stopped at %.1f ps of %.1f (deck in %s)" % (t[-1] * 1e12, plan.tstop, r.workdir))
        plan.result = (t * 1e12, w)
    except (spice.SpiceError, wave.WaveError) as exc:
        plan.error = str(exc).splitlines()[0]
    plan.seconds = time.time() - t0
    return plan


# ---------------------------------------------------------------- schedules

def lin_plans(f, A, decl, codes_from, codes_to, tag):
    """A walk of the code by +1 from codes_from to codes_to (inclusive, mod 256), each held H periods."""
    T = 1000.0 / f
    ch = A["gate_choices"]
    S = decl["settle_periods"]
    H = max(decl["update_every_periods"], int(math.ceil(S + ch["linearity_window_periods"])))
    lead = ch["lead_in_periods"]
    codes = [(codes_from + i) % 256 for i in range(codes_to - codes_from + 1)]
    ups = [((lead + i * H) * T, c) for i, c in enumerate(codes)]
    tstop = (lead + len(codes) * H) * T
    p = Plan("lin_%s" % tag, f, tstop, [("a", 1, "a")], {"a": (codes[0], ups)}, [(0.0, 0)])
    p.kind, p.H, p.S, p.codes, p.ups = "lin", H, S, codes, ups
    return p


def after_jump(decl, pause):
    """Whole periods from a positioning update to the first of the steps after it (and to the window 2b judges):
    runt_pause_periods, or ceil(settle_periods) if that is more. The positioning update is a jump the gate does not
    judge, and a cell may take its declared settle after the strobe to be at the new code; so the window opens after
    it. A cell that declares 2 or less is judged where it was (GF4R5's third round of mends: the window opened
    runt_pause_periods after the jump whatever the cell declared, and a cell that met a settle above 2 could be
    failed for a jump it was still making)."""
    return max(pause, int(math.ceil(decl["settle_periods"])))


def runt_plan(f, A, decl, boundaries, steps, tag, M=None, instances=None):
    """For each step s and each octant boundary b: one positioning update to the code just below b (a jump the
    gate does not judge), a pause (after_jump: until the declared settle is over), then 2M updates back and forth
    across b by s, each K T + T/M after the last, so that the strobe falls at M places across the period in each
    direction (M odd). Only those 2M updates and what follows them up to the next positioning are judged."""
    T = 1000.0 / f
    ch = A["gate_choices"]
    M = M or ch["runt_offsets"]
    K = decl["update_every_periods"]
    lead = ch["runt_lead_in_periods"]
    pause = ch["runt_pause_periods"]
    wait = after_jump(decl, pause)
    first = (32 * boundaries[0] - (steps[0] + 1) // 2) % 256
    ups, t = [], lead * T
    segs = []
    for s in steps:
        for b in boundaries:
            lo = (32 * b - (s + 1) // 2) % 256
            hi = (lo + s) % 256
            ups.append((t, lo))
            t += wait * T
            ta = t
            for i in range(2 * M):
                ups.append((t, hi if i % 2 == 0 else lo))
                t += K * T + T / M
            t += pause * T - (K * T + T / M)
            segs.append((s, ta, t))
    tstop = t + ch["runt_tail_periods"] * T
    inst = instances or [("d2", 2, "a"), ("d4", 4, "a")]
    p = Plan("runt_%s" % tag, f, tstop, inst, {"a": (first, ups)}, [(0.0, 1), (ch["release_offset_periods"] * T, 0)])
    p.kind, p.segs, p.ups, p.lead = "runt", segs, ups, lead
    return p


def spacing_plan(f, A, decl, tag, mismatch=False, seed=None):
    T = 1000.0 / f
    ch = A["gate_choices"]
    codes = ch["spacing_codes"]
    # each code held spacing_hold_periods after its declared settle: analyse_spacing's window opens ceil(settle) + 1
    # periods after the update (D more for a lane clock), so it is as long at every settle as at none, a whole lane
    # period at D=4 (GF4R5's third round of mends: held spacing_hold_periods whatever the settle, the window at D=4
    # was 4 - ceil(settle) periods, and check 3 failed every cell that declared a settle above 0)
    hold = ch["spacing_hold_periods"] + int(math.ceil(decl["settle_periods"]))
    lead = ch["spacing_lead_in_periods"]
    ups = [((lead + i * hold) * T, c) for i, c in enumerate(codes)]
    tstop = (lead + len(codes) * hold) * T
    inst = [("d1", 1, "a"), ("d2", 2, "a"), ("d4", 4, "a")]
    p = Plan("space_%s" % tag, f, tstop, inst, {"a": (codes[0], ups)}, [(0.0, 1), (ch["release_offset_periods"] * T, 0)],
             mismatch=mismatch, seed=seed)
    p.kind, p.ups, p.hold, p.codes = "space", ups, hold, codes
    return p


def settled_by(decl, ch, hold):
    """The whole periods reset is held before its first release in a run: hold, or more for a cell that declares a
    settle time that would end after it. The bus's first code comes with the strobe at time zero, and again (the same
    code) with the update at first_update_periods; a cell may take settle_periods after that strobe to be at its code
    (README, the interface). So the first release, at this many periods plus a place in a period, comes after the
    outputs are due at their code, and 4a judges no edge the interface lets them still be settling at (GF4R5's second
    round of mends: the release came at 3 periods and a place whatever the cell declared)."""
    return max(hold, int(math.ceil(ch["first_update_periods"] + decl["settle_periods"])))


def reset_plan(f, A, decl, tag):
    T = 1000.0 / f
    ch = A["gate_choices"]
    P = ch["reset_positions"]
    ca = ch["reset_code"]
    cb = (ca + ch["reset_lane_offset_codes"]) % 256
    hold_hi, run = ch["reset_hold_periods"], ch["reset_run_periods"]
    rst, releases = [(0.0, 1)], []
    t = 0.0
    for p in range(P):
        # the first release after the declared settle (settled_by); the later ones come after reset was asserted again,
        # with the code unchanged since time zero
        start = (math.floor(t / T) + (settled_by(decl, ch, hold_hi) if p == 0 else hold_hi)) * T
        rel = start + 0.25 * T + (p + 0.5) / P * T       # measured from ph0's crossing in that period
        rst.append((rel, 0))
        releases.append(rel)
        t = rel + run * T
        rst.append((t, 1))
    tstop = t + T
    inst = [("a2", 2, "a"), ("b2", 2, "b"), ("a4", 4, "a"), ("b4", 4, "b")]
    first = ch["first_update_periods"] * T
    p = Plan("reset_%s" % tag, f, tstop, inst, {"a": (ca, [(first, ca)]), "b": (cb, [(first, cb)])}, rst)
    p.kind, p.releases, p.codes = "reset", releases, {"a": ca, "b": cb}
    p.run_periods, p.pairs = run, [("a2", "b2"), ("a4", "b4")]
    return p



# ---------------------------------------------------------------- the verdict run's schedules (5 Gb/s, drawn)

def draw(seed, ch):
    """What the verdict run asks, drawn from the seed (printed; --seed gives it again). One draw per run of the gate,
    in this order, so a seed always gives the same questions."""
    rng = random.Random(seed)
    bins = ch["turn_bins"]
    width = 256 // bins
    d = {}
    d["samples"] = [i * width + rng.randrange(width) for i in range(bins)]
    d["walk_boundary"] = rng.randrange(8)
    d["steps_code"] = rng.randrange(256)
    d["steps_boundary"] = rng.randrange(8)
    d["steps_release"] = rng.random()
    d["steps_strobe"] = rng.random()
    d["lanes_code"] = rng.randrange(256)
    d["lanes_release"] = rng.random()
    d["mismatch_seeds"] = dict(zip((1, 2, 4), rng.sample(range(1, 1 << 30), 3)))       # three different ones
    return d


def hold_periods(decl, ch):
    S = decl["settle_periods"]
    return max(decl["update_every_periods"], int(math.ceil(S + ch["linearity_window_periods"])))


def turn_plan(f, A, decl, d):
    """Run 1 (D=1, one instance): the drawn codes of the turn, one in each bin, in rising order, each reached by one
    update (a jump the gate does not judge for runts) and held H periods; then a +1 walk across the drawn octant
    boundary, 2 x walk_half_codes steps, each held H periods. Phase, settling and spacing at every code; steps and
    runts in the walk."""
    T = 1000.0 / f
    ch = A["gate_choices"]
    H = hold_periods(decl, ch)
    half = ch["walk_half_codes"]
    walk = [(32 * d["walk_boundary"] - half + i) % 256 for i in range(2 * half + 1)]
    codes = sorted(d["samples"]) + walk
    lead = ch["turn_lead_in_periods"]
    ups = [((lead + i * H) * T, c) for i, c in enumerate(codes)]
    tstop = (lead + len(codes) * H) * T
    p = Plan("turn_%g" % f, f, tstop, [("a", 1, "a")], {"a": (codes[0], ups)},
             [(0.0, 1), (ch["turn_release_periods"] * T, 0)])
    p.kind, p.H, p.S, p.codes, p.ups = "turn", H, decl["settle_periods"], codes, ups
    p.walk_from = len(codes) - len(walk)
    return p


def reset_run_periods(ch):
    """Periods from a release to the end of what is looked at: the latency allowed, the lane periods within which
    every lane clock must be up, and one lane period more (D=4) in which the spacing is taken, and one period."""
    return int(ch["reset_latency_periods_max"] + 4 * (ch["reset_all_up_by_lane_periods"] + 1) + 1)


def steps_plan(f, A, decl, d, segments=True):
    """Run 2 (D=2 and D=4, nominal): reset released at the drawn place in a period; the named state and the spacing
    at the drawn code; then, if segments, the declared steps (1 and the largest) back and forth across the drawn
    octant boundary, the strobe at runt_offsets places across the period (the first place drawn), each segment's
    window opening after the declared settle of the jump before it (after_jump)."""
    T = 1000.0 / f
    ch = A["gate_choices"]
    K = decl["update_every_periods"]
    M = ch["runt_offsets"]
    pause = ch["runt_pause_periods"]
    rel = (settled_by(decl, ch, ch["steps_reset_hold_periods"]) + d["steps_release"]) * T
    run = reset_run_periods(ch)
    c0 = d["steps_code"]
    ups = [(ch["first_update_periods"] * T, c0)]
    t = rel + run * T
    segs = []
    if segments:
        b = d["steps_boundary"]
        for s in sorted(set([1, decl["largest_step_codes"]])):
            lo = (32 * b - (s + 1) // 2) % 256
            hi = (lo + s) % 256
            ups.append((t, lo))
            t += after_jump(decl, pause) * T + d["steps_strobe"] * T / M
            ta = t
            for i in range(2 * M):
                ups.append((t, hi if i % 2 == 0 else lo))
                t += K * T + T / M
            t += pause * T - (K * T + T / M)
            segs.append((s, ta, t))
        t += ch["runt_tail_periods"] * T
    p = Plan("steps_%g" % f, f, t, [("d2", 2, "a"), ("d4", 4, "a")], {"a": (c0, ups)}, [(0.0, 1), (rel, 0)])
    p.kind, p.segs, p.ups, p.releases, p.run_periods, p.pairs = "steps", segs, ups, [rel], run, []
    p.codes = {"a": c0}
    return p


def lanes_plan(f, A, decl, d, D):
    """Runs 3 to 5 (under mismatch), one at each divider D, each on a drawn mismatch seed of its own:
    mismatch_instances_per_divider instances, every transistor varying, sharing one reset released at the drawn place
    (the same in the three); the even ones at the drawn code, the odd ones lanes_offset_codes later, so each pair is
    two lanes that must start together. (GF4R5: one run of all three dividers until then; three can run at once.)"""
    T = 1000.0 / f
    ch = A["gate_choices"]
    n = ch["mismatch_instances_per_divider"]
    rel = (settled_by(decl, ch, ch["steps_reset_hold_periods"]) + d["lanes_release"]) * T
    run = reset_run_periods(ch)
    ca = d["lanes_code"]
    cb = (ca + ch["lanes_offset_codes"]) % 256
    inst = [("m%d%s" % (D, "abcdefghijklmnop"[i]), D, "a" if i % 2 == 0 else "b") for i in range(n)]
    pairs = [(inst[i][0], inst[i + 1][0]) for i in range(0, n - 1, 2)]
    first = ch["first_update_periods"] * T
    p = Plan("lanes_%g_mm_D%d" % (f, D), f, rel + run * T, inst, {"a": (ca, [(first, ca)]), "b": (cb, [(first, cb)])},
             [(0.0, 1), (rel, 0)], mismatch=True, seed=d["mismatch_seeds"][D])
    p.kind, p.releases, p.run_periods, p.pairs = "lanes", [rel], run, pairs
    p.codes = {"a": ca, "b": cb}
    return p


def wrap(x, P):
    return (x + P / 2.0) % P - P / 2.0


def analyse_turn(plan, vdd, A, decl):
    """Phase of every o and q (D=1) at every code; settling, and at how many codes each output had two edges to compare
    (one edge alone in a code's window shows no settling); runts and edge-interval faults in the +1 walk."""
    T = plan.T
    ch = A["gate_choices"]
    S = plan.S
    phi = {"o": {}, "q": {}}
    unsettled, runts, ivals = [], [], []
    compared = dict(("%s%d" % (kind, k), 0) for kind in ("o", "q") for k in range(8))
    tw = plan.ups[plan.walk_from][0] + S * T     # after the jump into the walk has settled: the walk itself is judged
    for kind in ("o", "q"):
        for k in range(8):
            e = out_edges(plan, vdd, A, "a", kind, k)
            r = e["rise"]
            phi[kind][k] = []
            for n, (tn, code) in enumerate(plan.ups):
                t_end = plan.ups[n + 1][0] if n + 1 < len(plan.ups) else plan.tstop
                inwin = measure.edge_in(r, tn + S * T, t_end)
                if len(inwin) == 0:
                    unsettled.append("%s%d: no edge for code %d" % (kind, k, code))
                    phi[kind][k].append(None)
                    continue
                ph = [phase_of(x, T, k) for x in inwin]
                if len(ph) > 1:
                    compared["%s%d" % (kind, k)] += 1
                    dd = wrap(ph[-1] - ph[-2], T)
                    if not abs(dd) <= ch["settled_share_of_step"] * T / 256:
                        unsettled.append("%s%d code %d: two edges %.2f ps apart in phase" % (kind, k, code, dd))
                phi[kind][k].append(ph[-1])
            share = ch["runt_share_of_period"]
            runts += ["%s%d: %s" % (kind, k, x) for x in measure.runts(e, T, share, tw, plan.tstop)]
            tol = ch["interval_tolerance_share"] * T
            ivals += ["%s%d: rising edges %.1f ps apart at %.1f ps" % (kind, k, dd, te)
                      for te, dd in measure.interval_faults(r, T, T / 256.0, tol, tw, plan.tstop)]
            ivals += ["%s%d: %s" % (kind, k, x) for x in measure.stops(r, T, T / 256.0, tol, tw, plan.tstop)]
    return phi, unsettled, runts, ivals, compared


def lane_window(plan, D):
    """The lane period in which the spacing is taken after a release: the last whole one before the run's end."""
    rel = plan.releases[0]
    end = rel + (plan.run_periods - 1) * plan.T
    return end - D * plan.T, end


def spacing_at(plan, vdd, A, tag, D, kind):
    """pp spacing error of tag's kind0..7 in the lane window, or None if an output has no edge there."""
    P = (D if kind == "q" else 1) * plan.T
    w0, w1 = lane_window(plan, D)
    rs = [measure.edge_in(out_edges(plan, vdd, A, tag, kind, k)["rise"], w0, w1) for k in range(8)]
    if any(len(r) == 0 for r in rs):
        return None
    return spacing_errors(rs, P)


# ---------------------------------------------------------------- analysis

def lv(A):
    return A["gate_choices"]["levels_of_supply"]


def out_edges(plan, vdd, A, tag, kind, k):
    t, w = plan.result
    lo, mid, hi = (x * vdd for x in lv(A))
    return measure.edges(t, w["v(%s_%s%d)" % (tag, kind, k)], lo, hi, mid)


def inl_line_ps(lines, T):
    """pass_lines.F4.nonlinearity_turn_pp is a share of a turn; a turn is one oscillator period T."""
    return lines["nonlinearity_turn_pp"] * T


def spacing_line_ps(lines, D, T):
    """pass_lines.F4.phase_spacing_ui_pp_at_each_divider is in bit times; a bit time is D T / 4."""
    return lines["phase_spacing_ui_pp_at_each_divider"] * D * T / 4.0


def within(value, line):
    return value <= line


def three_sigma(x, k):
    """Mean plus k sample standard deviations (ddof 1) of the instances' or seeds' figures (k: gate_choices.
    mismatch_sigmas)."""
    x = np.asarray(x, dtype=float)
    return float(x.mean() + k * x.std(ddof=1))


def judge_spread(vals, line, k):
    """3b's rule: passed only when every instance's figure is within the line and so is mean + k sd (ddof 1).
    Returns (passed, mean + k sd, the figures over the line)."""
    stat = three_sigma(vals, k)
    over = [v for v in vals if not within(v, line)]
    return within(stat, line) and not over, stat, over


def not_rising(steps):
    """Codes whose step to the next code does not move the edge later."""
    return [(c, d) for c, d in sorted(steps.items()) if not d > 0]


def phase_of(t_edge, T, k, n=8):
    """Where an output's rising edge sits against the ideal source's phase k, in ps, in [0, T)."""
    return (t_edge - (0.25 + k / float(n)) * T) % T


def analyse_lin(plans, f, vdd, A, decl):
    """Returns per output: (dphi list of 256 steps, closure error, settle faults, runts)."""
    T = 1000.0 / f
    ch = A["gate_choices"]
    res = {k: {"phi": {}, "unsettled": [], "runts": [], "intervals": []} for k in range(8)}
    for p in plans:
        for k in range(8):
            e = out_edges(p, vdd, A, "a", "o", k)
            r = e["rise"]
            r_q = out_edges(p, vdd, A, "a", "q", k)
            for n, (tn, code) in enumerate(p.ups):
                t_end = p.ups[n + 1][0] if n + 1 < len(p.ups) else p.tstop
                inwin = measure.edge_in(r, tn + p.S * T, t_end)
                if len(inwin) == 0:
                    res[k]["unsettled"].append("no edge for code %d" % code)
                    continue
                ph = [phase_of(x, T, k) for x in inwin]
                if len(ph) > 1:
                    d = (ph[-1] - ph[-2] + T / 2) % T - T / 2
                    if abs(d) > ch["settled_share_of_step"] * T / 256:
                        res[k]["unsettled"].append("code %d: two edges %.2f ps apart in phase" % (code, d))
                res[k]["phi"].setdefault((p.name, code), ph[-1])
            t0 = p.ups[0][0]
            share = ch["runt_share_of_period"]
            res[k]["runts"] += measure.runts(e, T, share, t0, p.tstop)
            res[k]["runts"] += measure.runts(r_q, T, share, t0, p.tstop)
            tol = ch["interval_tolerance_share"] * T
            res[k]["intervals"] += measure.interval_faults(r, T, T / 256.0, tol, t0, p.tstop)
            res[k]["intervals"] += measure.interval_faults(r_q["rise"], T, T / 256.0, tol, t0, p.tstop)
            for rr in (r, r_q["rise"]):
                res[k]["intervals"] += [(p.tstop, x) for x in measure.stops(rr, T, T / 256.0, tol, t0, p.tstop)]
    out = {}
    for k in range(8):
        steps = {}
        for p in plans:
            for a, b in zip(p.codes[:-1], p.codes[1:]):
                pa, pb = res[k]["phi"].get((p.name, a)), res[k]["phi"].get((p.name, b))
                if pa is None or pb is None or a in steps:
                    continue
                steps[a] = (pb - pa + T / 2) % T - T / 2
        out[k] = dict(res[k], steps=steps)
    return out


def inl_of(steps, T):
    """From the 256 steps of a full turn: INL in ps at each code (endpoint line) and the closure error."""
    d = np.array([steps[c] for c in range(256)])
    total = d.sum()
    cum = np.concatenate([[0.0], np.cumsum(d)[:-1]])
    inl = cum - np.arange(256) * total / 256.0
    return inl, total - T, d


def analyse_runt(plan, vdd, A, decl):
    """Every output of every instance: runts, partial swings, interval faults, from the first update on."""
    T = plan.T
    ch = A["gate_choices"]
    s_max = max(s for s, _, _ in plan.segs)
    faults = []
    for tag, D, _ in plan.instances:
        for kind in ("o", "q"):
            P = T if (kind == "o" or D == 1) else D * T
            for k in range(8):
                e = out_edges(plan, vdd, A, tag, kind, k)
                for s, ta, tb in plan.segs:
                    for x in measure.runts(e, P, ch["runt_share_of_period"], ta, tb):
                        faults.append((s, "%s_%s%d: %s" % (tag, kind, k, x)))
                    shift = (D if kind == "q" else 1) * s * T / 256.0
                    for te, d in measure.interval_faults(e["rise"], P, shift, ch["interval_tolerance_share"] * T, ta, tb):
                        faults.append((s, "%s_%s%d: rising edges %.1f ps apart at %.1f ps (period %.1f ps)" % (tag, kind, k, d, te, P)))
                    for x in measure.stops(e["rise"], P, shift, ch["interval_tolerance_share"] * T, ta, tb):
                        faults.append((s, "%s_%s%d: %s" % (tag, kind, k, x)))
    return faults


def spacing_errors(rises, P):
    """rises: the 8 outputs' rising edges; the pp of their errors against k P/8, using output 0's first edge."""
    r0 = rises[0][0]
    e = [0.0]
    for k in range(1, 8):
        if len(rises[k]) == 0:
            return None
        x = rises[k]
        d = ((x - r0 - k * P / 8.0 + P / 2) % P) - P / 2
        e.append(float(d[np.argmin(np.abs(d))]))
    return max(e) - min(e), e


def analyse_spacing(plan, vdd, A, decl):
    """For each instance (D) and code: pp spacing error of q (and of o for D=1) in ps."""
    T = plan.T
    S = decl["settle_periods"]
    out = {}
    for tag, D, _ in plan.instances:
        P = D * T
        sets = [("q", P)] + ([("o", T)] if D == 1 else [])
        for kind, PP in sets:
            rs = [out_edges(plan, vdd, A, tag, kind, k)["rise"] for k in range(8)]
            for n, (tn, code) in enumerate(plan.ups):
                t_end = plan.ups[n + 1][0] if n + 1 < len(plan.ups) else plan.tstop
                w0 = tn + (math.ceil(S) + 1 + (D if kind == "q" else 0)) * T
                win = [measure.edge_in(r, w0, t_end) for r in rs]
                if len(win[0]) == 0:
                    out[(D, kind, code)] = None
                    continue
                got = spacing_errors(win, PP)
                out[(D, kind, code)] = got
    return out


def steady_intervals(r, P, tol, t_from, t_to):
    """Rising edges of one output, in a window in which the code stands still, that are not a period after the one before
    (interval_tolerance_share's rule with no code step in it). Messages."""
    return ["rising edges %.1f ps apart at %.1f ps (period %.1f ps)" % (d, te, P)
            for te, d in measure.interval_faults(r, P, 0.0, tol, t_from, t_to)]


def analyse_reset(plan, vdd, A, decl):
    """The named state after each release, for every instance at D=2 or 4; that every o, and every q at D=1, goes on
    from the release (q at D=1 may instead be low in reset and start as the divided ones do: q0 within the latency
    allowed, each q_k within the lane periods allowed of q0), and that each edge comes a period after the one before, from
    an output's first edge after the release to the window's end; then each pair of lanes in plan.pairs."""
    T = plan.T
    ch = A["gate_choices"]
    tol_i = ch["interval_tolerance_share"] * T
    lo, mid, hi = (x * vdd for x in lv(A))
    t, w = plan.result
    faults, lat, lanes = [], [], []
    rises = {}
    run = getattr(plan, "run_periods", ch["reset_run_periods"])
    pairs = getattr(plan, "pairs", [("a2", "b2"), ("a4", "b4")])
    divided = [(tag, D) for tag, D, _ in plan.instances if D in (2, 4)]
    for tag, D, _ in plan.instances:
        rises[tag] = [out_edges(plan, vdd, A, tag, "q", k)["rise"] for k in range(8)]
    for i, rel in enumerate(plan.releases):
        end = rel + run * T
        asserted = (plan.releases[i - 1] + run * T) if i else 0.0
        for tag, D in divided:
            P = D * T
            # in reset: every lane clock low, and no edge in the last periods before the release
            j = np.searchsorted(t, rel - ch["reset_level_look_before_release_periods"] * T)
            levels = [w["v(%s_q%d)" % (tag, k)][j] for k in range(8)]
            if any(not x <= lo for x in levels):
                faults.append("release %d (%s, D=%d): in reset the lane clocks are not all low: %s" % (
                    i, tag, D, " ".join("%.2f" % x for x in levels)))
            quiet0 = asserted + ch["reset_quiet_after_assert_periods"] * T
            if any(len(measure.edge_in(rises[tag][k], quiet0, rel)) for k in range(8)):
                faults.append("release %d (%s, D=%d): a lane clock rose while reset was held" % (i, tag, D))
            after = [measure.edge_in(rises[tag][k], rel, end) for k in range(8)]
            if len(after[0]) == 0:
                faults.append("release %d (%s, D=%d): q0 never rose after the release" % (i, tag, D))
                continue
            E = after[0][0]
            lat.append((E - rel) / T)
            if not E - rel <= ch["reset_latency_periods_max"] * T:
                faults.append("release %d (%s, D=%d): q0 first rose %.2f periods after the release" % (i, tag, D, (E - rel) / T))
            first_any = min(x[0] for x in after if len(x))
            if first_any < E:
                k0 = [k for k in range(8) if len(after[k]) and after[k][0] == first_any][0]
                faults.append("release %d (%s, D=%d): q%d rose before q0" % (i, tag, D, k0))
            tol = ch["reset_order_tolerance_share_of_spacing"] * P / 8.0
            for k in range(8):
                for x in after[k]:
                    d = ((x - E - k * P / 8.0 + P / 2) % P) - P / 2
                    if not abs(d) <= tol:
                        faults.append("release %d (%s, D=%d): q%d rose %.1f ps from its place (k D T / 8 after q0's first "
                                      "rise); it sits %.2f places after q0" % (i, tag, D, k, d, (((x - E) % P) / (P / 8.0))))
                        break
                if not len(after[k]) or not after[k][0] <= E + ch["reset_all_up_by_lane_periods"] * P:
                    faults.append("release %d (%s, D=%d): q%d had not risen %d lane period(s) after q0" % (i, tag, D, k, ch["reset_all_up_by_lane_periods"]))
                # and goes on to the window's end (GF4R2, WF4's F1), a period from edge to edge (GF4R5: the places are taken
                # modulo the period and 4b compares two lanes, so an edge that every instance missed was seen by nothing)
                for x in (steady_intervals(rises[tag][k], P, tol_i, rel, end)
                          + measure.stops(rises[tag][k], P, 0.0, tol_i, E + k * P / 8.0, end)):
                    faults.append("release %d (%s, D=%d): q%d: %s" % (i, tag, D, k, x))
        # every o, and q at D=1, goes on from the release to the window's end too, a period from edge to edge
        for tag, D, _ in plan.instances:
            for kind in (("o", "q") if D == 1 else ("o",)):
                for k in range(8):
                    if kind == "o" and "v(%s_o%d)" % (tag, k) not in w:
                        continue            # a plan that saved no o (the tests' written-down lane clocks)
                    r_ = rises[tag][k] if kind == "q" else out_edges(plan, vdd, A, tag, "o", k)["rise"]
                    # GF4R5: the interface says that in reset every q is low, with no word of D. The gate asked a q at
                    # D=1 to run on from the release itself, and failed a cell that holds it low and starts it
                    since = rel
                    if kind == "q":
                        q0, qk = measure.edge_in(rises[tag][0], rel, end), measure.edge_in(r_, rel, end)
                        if (len(q0) and len(qk) and q0[0] - rel <= ch["reset_latency_periods_max"] * T
                                and abs(qk[0] - q0[0]) <= ch["reset_all_up_by_lane_periods"] * T):
                            since = qk[0]
                    for x in steady_intervals(r_, T, tol_i, since, end) + measure.stops(r_, T, 0.0, tol_i, since, end):
                        faults.append("release %d (%s, D=%d): %s%d: %s" % (i, tag, D, kind, k, x))
        # two lanes: b's clocks follow a's by the code offset, never a period apart
        Ds = dict((x[0], x[1]) for x in plan.instances)
        for ta, tb in pairs:
            D = Ds[ta]
            P = D * T
            off = ((plan.codes[dict((x[0], x[2]) for x in plan.instances)[tb]] -
                    plan.codes[dict((x[0], x[2]) for x in plan.instances)[ta]]) % 256) * T / 256.0
            tol_l = ch["lanes_tolerance_share_of_spacing"] * P / 8.0
            for k in range(8):
                xa = measure.edge_in(rises[ta][k], rel, end)
                xb = measure.edge_in(rises[tb][k], rel + off, end + off)
                if len(xa) == 0 or len(xb) == 0:
                    lanes.append("release %d: lane %s or %s has no rising q%d (D=%d) to compare" % (i, ta, tb, k, D))
                    continue
                # both ways (GF4R2, WF4's F2): every edge of a has its partner in b at the code offset, and every edge
                # of b its partner in a; a partner is looked for in all of the other lane's edges, so an edge just
                # inside the window is not matched to the wrong one, and an edge whose partner could lie outside the
                # run's data is not judged (the two mends of 2026-12-10)
                for src, other, shift, name, oname in ((xa, rises[tb][k], off, ta, tb), (xb, rises[ta][k], -off, tb, ta)):
                    for x in src:
                        if x + shift + P / 2.0 > t[-1] or x + shift - P / 2.0 < t[0]:
                            continue
                        d = other - x - shift
                        dd = d[np.argmin(np.abs(d))] if len(d) else float("inf")
                        if not abs(dd) <= tol_l:
                            lanes.append("release %d: lane %s's q%d (D=%d) edge at %.1f ps has no partner in lane %s within %.1f ps "
                                         "of the code offset (the nearest is %.1f ps off)" % (i, name, k, D, x, oname, tol_l, dd))
                            break
                # and the same count of edges: a's from its first to its last judged edge, b's over the same span moved
                # by the code offset and widened by half a lane period each side
                ja = xa[xa + off + P / 2.0 <= t[-1]]
                if len(ja):
                    nb = len(measure.edge_in(rises[tb][k], ja[0] + off - P / 2.0, ja[-1] + off + P / 2.0))
                    if nb != len(ja):
                        lanes.append("release %d: lane %s has %d rising q%d (D=%d) where lane %s has %d, from %.1f to %.1f ps"
                                     % (i, tb, nb, k, D, ta, len(ja), ja[0], ja[-1]))
    return faults, lat, lanes
# ---------------------------------------------------------------- the checks

CHECK_IDS = ("0", "1a", "1b", "1c", "2a", "2b", "3a", "3b", "4a", "4b", "6")


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="cells/rotator/generate.py")
    ap.add_argument("--profile", default=None)
    ap.add_argument("--only", default=None)
    ap.add_argument("--long", action="store_true")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--lower", default=None,
                    help="KEY=VALUE[,KEY=VALUE]: judge at a line looser than the pass line; every line says LOWER, no verdict")
    ap.add_argument("--jobs", type=int, default=None,
                    help="how many simulator runs at once (1 to 16; one thread each); no printed figure depends on it")
    ap.add_argument("--ideal-standin", action="store_true",
                    help="offer the gate's ideal interpolator (ideal_interp.cir) to the netlist: for the gate's own stubs only")
    a = ap.parse_args(argv)
    t_start = time.time()
    A = read_json(os.path.join(HERE, "authority.json"))
    targets = read_json(os.path.join(ROOT, "spec", "targets.json"))
    try:
        lines = read_lines(targets)
        ch = read_choices(A)
    except Stop as exc:
        say("FAIL", "the gate cannot read what it judges by: %s" % exc)
        return finish(False, t_start)
    deck.configure(ch)
    only = None
    if a.only:
        only = set(x.strip() for x in a.only.split(","))
        unknown = sorted(x for x in only if x not in CHECK_IDS and x not in set(c[0] for c in CHECK_IDS))
        if unknown:
            say("FAIL", "--only names checks the gate does not have: %s (it has %s)" % (", ".join(unknown), ", ".join(CHECK_IDS)))
            return finish(False, t_start)
    if a.lower:
        try:
            lower(lines, a.lower)
        except Stop as exc:
            say("FAIL", "--lower: %s" % exc)
            return finish(False, t_start)
    give_verdict = only is None and not a.long and not LOWER
    mode = "long, no verdict of its own" if a.long else ("part" if only else "the verdict run, at 5 Gb/s")
    if LOWER:
        mode += "; LOWER LINES, no verdict: %s" % ", ".join(LOWER)
    jobs = ch["parallel_runs"] if a.jobs is None else a.jobs
    why = choice_fault("parallel_runs", jobs)
    if why:
        say("FAIL", "--jobs: %s" % why)
        return finish(False, t_start)
    if a.ideal_standin and not _within(os.path.realpath(os.path.join(ROOT, a.work)), os.path.realpath(STUBS)):
        say("FAIL", "--ideal-standin offers ideal elements to the gate's own stubs (cells/rotator/gate/stubs/) and to "
            "nothing else; --work is %s" % a.work)
        return finish(False, t_start)
    PASS_CONTROL[:] = [True] if is_pass_control(a) else []
    seed = a.seed if a.seed is not None else random.SystemRandom().randrange(1, 1 << 30)

    if a.ideal_standin:
        out("gate F4, IDEAL STAND-IN (ideal elements, not a circuit): the rotator and the dividers (mode: %s)" % mode)
        out("IDEAL STAND-IN: the interpolator is ideal; the dividers, reset and lane pick are transistors. It does not show "
            "that a circuit can pass: not 1, 2a, 2b, 3a, 3b or 4 on real interpolators (PLAN section 6 asks for one: 'For F2 to F4 the passing stub is a hand-made circuit that meets the line').")
    else:
        out("gate F4: the rotator and the dividers (mode: %s)" % mode)
    prof_path = a.profile or os.path.join(ROOT, ch["profile_default"])
    note("profile: %s" % os.path.relpath(prof_path, ROOT))
    note("pass lines: spec/targets.json pass_lines.F4, read whole (%d keys), sha256 of the file %s"
         % (len(lines), sha(os.path.join(ROOT, "spec", "targets.json"))[:16]))
    # rule (a): everything the gate rests on is read here, before any process of the parcel's exists
    prof = profiles.load(prof_path)
    with open(prof_path, "rb") as f:
        prof_bytes = f.read()
    other_bytes, other_prof = slower_profile(prof_bytes, ch["slower_profile_factor"], os.path.basename(prof_path))
    kit = prof.kit
    kit_before = kit_files(kit, [prof.corner("slow")["process_section"], prof.corner("slow")["process_section"] + "_mismatch"])
    KIT_BEFORE.update(kit_before)
    external = None
    if a.ideal_standin:
        # the lead's stand-in: an interpolator of ideal elements, not a circuit (README); read here, as everything is
        with open(os.path.join(HERE, "ideal_interp.cir"), "rb") as f:
            ideal = f.read()
        IDEAL[:] = ideal.decode("ascii").splitlines()
        external = {"f4_ideal_interp": 27}
        out("IDEAL STAND-IN: the subcircuit f4_ideal_interp (ideal_interp.cir, sha256 %s) is offered to the netlist."
            % hashlib.sha256(ideal).hexdigest()[:16])
    note("kit files hashed before the parcel's generator runs: %d" % len(kit_before))
    note(close_process())
    corner = prof.corner("slow")
    vdd = corner["supply_v"]
    mm_section = corner["process_section"] + "_mismatch"
    corner_mm = dict(corner, process_section=mm_section)
    note("slow corner: section %s, %.3g V, %.4g C; mismatch runs use section %s" % (corner["process_section"], vdd, corner["temperature_c"], mm_section))

    # ---- 0: the parcel's files
    gen = os.path.join(ROOT, a.work)
    if not os.path.isfile(gen):
        say("FAIL", "0a  the generator %s does not exist" % a.work)
        return finish(give_verdict, t_start)
    _, why = simulator_dir()
    if why:
        say("FAIL", "0a  %s" % why)
        return finish(give_verdict, t_start)
    bad = self_check("before the parcel's generator runs")
    if bad:
        for x in bad:
            say("FAIL", x)
        return finish(give_verdict, t_start)
    EARLY.update(sys.modules)
    try:
        text, decl = generate(gen, prof_bytes, "slow", ch["generator_timeout_s"])
        cards, counts = deck.accept_netlist(text, kit, external)
    except deck.Refused as exc:
        say("FAIL", "0a  the parcel's files are refused: %s" % exc)
        return finish(give_verdict, t_start)
    if decl["kit"] != kit:
        say("FAIL", "0a  the declaration names kit %s; the profile is %s" % (decl["kit"], kit))
        return finish(give_verdict, t_start)
    say("PASS", "0a  generator ran as its own process; rotator.spice accepted (%d subcircuits, %d transistors, "
        "allow-list of deck.py); rotator.json accepted" % (counts["subckts"], counts["transistors"]))
    say("report", "0e  drawn: %d devices (each m counted), %.1f um of gate width in all (w x m); area is not judged"
        % (counts["devices"], counts["width_um"]))
    load = max(decl["load_ff"], ch["least_load_ff"]["value"])
    say("report", "0c  declared: an update every %d oscillator period(s), steps of up to %d codes, settled %g periods "
        "after the strobe, designed for %g fF (the gate loads every output with %g fF)"
        % (decl["update_every_periods"], decl["largest_step_codes"], decl["settle_periods"], decl["load_ff"], load))
    if only is None or "0" in only:
        try:
            text2, _ = generate(gen, other_bytes, "other", ch["generator_timeout_s"])
            cards2, _ = deck.accept_netlist(text2, kit, external)
            s1, s2 = sizes_of(cards, ch["size_grid_pm"]), sizes_of(cards2, ch["size_grid_pm"])
            changed = sizes_changed(s1, s2)
            g1 = prof.gate_delay_ps("slow").value()
            g2 = other_prof.gate_delay_ps("slow").value()
            n1, n2 = sum(s1.values()), sum(s2.values())
            more = "" if n1 == n2 else "; the first circuit has %d transistors, the second %d" % (n1, n2)
            if changed:
                say("PASS", "0b  the sizes change with the profile: with the slow gate delay at %g ps instead of %g, %d of %d "
                    "transistors differ in w, l, ng or m (as numbers, in either direction)%s" % (g2, g1, changed, max(n1, n2), more))
            else:
                say("FAIL", "0b  the sizes do not change with the profile: with the slow gate delay at %g ps instead of %g "
                    "every transistor's w, l, ng and m are the same numbers" % (g2, g1))
        except deck.Refused as exc:
            say("FAIL", "0b  on the second profile the parcel's files are refused: %s" % exc)

    if spice.SIMULATOR is not None:
        note("the simulator: %s, found by sim/spice.py when the gate loaded it, before the generator ran" % spice.SIMULATOR[0])

    # printed only now, when the generator's process group is gone: a generator that reads the pipe its gate's parent
    # reads (through /proc/<parent>/fd) must not find the questions there before it writes its netlist (GF4R2)
    note("seed %d: it draws the codes, boundaries, release and strobe places and the mismatch seeds; --seed %d draws them again"
         % (seed, seed))

    def want(c):
        return only is None or c in only or c[0] in only

    ctx = dict(a=a, A=A, ch=ch, lines=lines, decl=decl, cards=cards, targets=targets, kit=kit, corner=corner,
               corner_mm=corner_mm, mm_section=mm_section, vdd=vdd, jobs=jobs, want=want, only=only)
    try:
        if a.long:
            long_run(ctx)
        else:
            verdict_run(ctx, seed)
    except Stop as exc:
        say("FAIL", "the gate cannot go on: %s" % exc)
    return finish(give_verdict, t_start, long_run=a.long)


def run_all(plans, ctx):
    note("%d simulator run(s) planned" % len(plans))
    with concurrent.futures.ThreadPoolExecutor(max_workers=ctx["jobs"]) as ex:
        # started longest first (by instances x time simulated), so that several at once end sooner; what is printed
        # is in the order planned, whatever ran beside what
        futs = [ex.submit(run_plan, p, ctx["cards"], ctx["decl"], ctx["A"], ctx["targets"], ctx["kit"],
                          ctx["corner_mm"] if p.mismatch else ctx["corner"])
                for p in sorted(plans, key=lambda p: -len(p.instances) * p.tstop)]
        concurrent.futures.wait(futs)
    for fu in futs:
        fu.result()
    for p in plans:
        note("run %-22s %s in %.0f s" % (p.name, "failed" if p.error else "done", p.seconds))
    for p in plans:
        if p.error:
            say("FAIL", "the run %s gave nothing the gate can judge (it did not finish, or its raw file or log was refused): %s" % (p.name, p.error))


def power_mw(p, tag, vdd):
    t, w = p.result
    win = t >= p.releases[0] if hasattr(p, "releases") else t >= p.ups[0][0]
    return float(-trapezoid(w["i(vdd_%s)" % tag][win], t[win]) / (t[win][-1] - t[win][0]) * vdd * 1e3)


def verdict_run(ctx, seed):
    """The run the verdict rests on: 5 Gb/s, that is 1.25 GHz with D = 1, 2 and 4 (5g0, 2g5, 1g25), five simulator
    runs on questions drawn from the seed (README, 'The verdict run')."""
    A, ch, lines, decl, vdd, want = ctx["A"], ctx["ch"], ctx["lines"], ctx["decl"], ctx["vdd"], ctx["want"]
    f = ch["verdict_frequency_ghz"]
    band = lines["band_ghz"]
    if not band[0] <= f <= band[1]:
        raise Stop("gate_choices.verdict_frequency_ghz %g is outside pass_lines.F4.band_ghz %r" % (f, band))
    T = 1000.0 / f
    d = draw(seed, ch)
    H = hold_periods(decl, ch)
    half = ch["walk_half_codes"]
    note("drawn: turn codes %s; the walk across boundary %d; the steps at code %d, across boundary %d, reset released "
         "%.3f of a period on, the strobe's first place %.3f of a step on; the lanes at code %d, released %.3f of a period "
         "on; mismatch seeds %s at D = 1, 2, 4"
         % (" ".join(str(c) for c in sorted(d["samples"])), d["walk_boundary"], d["steps_code"], d["steps_boundary"],
            d["steps_release"], d["steps_strobe"], d["lanes_code"], d["lanes_release"],
            ", ".join(str(d["mismatch_seeds"][D]) for D in (1, 2, 4))))
    note("at %g GHz (T = %.3f ps): a code is %.4f ps; each code held %d periods" % (f, T, T / 256, H))
    plans = []
    p1 = p2 = None
    lanes_runs = {}
    if any(want(x) for x in ("1a", "1b", "1c", "2a", "3a")):
        p1 = turn_plan(f, A, decl, d)
        plans.append(p1)
    if any(want(x) for x in ("2b", "3a", "4a")):
        p2 = steps_plan(f, A, decl, d, segments=want("2b"))
        plans.append(p2)
    if any(want(x) for x in ("3b", "4b")):
        for D in (1, 2, 4):
            lanes_runs[D] = lanes_plan(f, A, decl, d, D)
            plans.append(lanes_runs[D])
    run_all(plans, ctx)
    allowed = lines["runt_pulses"]
    at_pass = dict(lines, **{k: v[0] for k, v in LOOSER.items()})      # the pass lines, whatever --lower replaced
    line_inl, pass_inl = inl_line_ps(lines, T), inl_line_ps(at_pass, T)
    sp_ui = lines["phase_spacing_ui_pp_at_each_divider"]
    tag = "%g GHz" % f

    # ---- 1 and 2a and 3a at D=1: the turn
    if p1 is not None and not p1.error:
        phi, unsettled, runts, ivals, compared = analyse_turn(p1, vdd, A, decl)
        codes, wf = p1.codes, p1.walk_from
        if want("1a"):
            bad, steps = [], []
            for k in range(8):
                ds = {}
                for n in range(wf, len(codes) - 1):
                    x, y = phi["o"][k][n], phi["o"][k][n + 1]
                    if x is None or y is None:
                        bad.append("o%d: code %d to %d not measured" % (k, codes[n], codes[n + 1]))
                        continue
                    dd = wrap(y - x, T)
                    if not finite("1a  the step of o%d from code %d" % (k, codes[n]), dd):
                        bad.append("o%d: code %d to %d not a number" % (k, codes[n], codes[n + 1]))
                        continue
                    steps.append(dd)
                    ds[n] = dd
                for n, dd in not_rising(ds):
                    bad.append("o%d: code %d to %d moves %.3f ps" % (k, codes[n], codes[n + 1], dd))
            what = ("%s: the %d +1 steps of the walk across boundary %d (codes %d to %d), on o0..o7"
                    % (tag, len(codes) - 1 - wf, d["walk_boundary"], codes[wf], codes[-1]))
            if bad:
                say("FAIL", "1a  %s: %d not rising (line: %s): %s" % (what, len(bad), lines["steps"], "; ".join(bad[:3])))
            else:
                say("PASS", "1a  %s: all %d rise (smallest %.3f ps, largest %.3f ps; a code is %.3f ps)"
                    % (what, len(steps), min(steps), max(steps), T / 256))
        if want("1b"):
            if unsettled:
                say("FAIL", "1b  %s: %d codes not settled %g periods after the strobe: %s"
                    % (tag, len(unsettled), decl["settle_periods"], "; ".join(unsettled[:3])))
            elif not all(compared.values()):
                say("FAIL", "1b  %s: nothing shows that these settled: %s had one edge alone between %g periods after the strobe "
                    "and the next strobe, at every one of the %d codes"
                    % (tag, ", ".join(x for x in sorted(compared) if not compared[x]), decl["settle_periods"], len(codes)))
            else:
                say("PASS", "1b  %s: o0..o7 and q0..q7 (D=1) settled %g periods after the strobe wherever two edges fall between "
                    "then and the next strobe: at %d of %d pairs of an output and a code (%d codes; the last two edges agree within "
                    "%g of a code); at the others one edge falls there and nothing is compared"
                    % (tag, decl["settle_periods"], sum(compared.values()), len(compared) * len(codes), len(codes),
                       ch["settled_share_of_step"]))
        if want("1c"):
            worst, wk, missing = None, None, False
            for k in range(8):
                ph = phi["o"][k]
                if any(x is None for x in ph):
                    missing = True
                    continue
                ref = ph[0] - codes[0] * T / 256.0
                r = [wrap(ph[n] - codes[n] * T / 256.0 - ref, T) for n in range(len(codes))]
                pp = max(r) - min(r)
                if worst is None or not pp <= worst:
                    worst, wk = pp, k
            if missing or worst is None:
                say("FAIL", "1c  %s: an output had no edge at a code, so the nonlinearity could not be measured" % tag)
            elif finite("1c  the nonlinearity at o%d" % wk, worst):
                ok = within(worst, line_inl)
                say("PASS" if ok else "FAIL",
                    "1c  %s: nonlinearity over the %d codes measured (one drawn in each of %d bins, and the walk) %.3f ps pp "
                    "at o%d = %.5f of a turn (line %.4f turn = %.3f ps); a sample of the turn: --long measures every code"
                    % (tag, len(set(codes)), ch["turn_bins"], worst, wk, worst / T, lines["nonlinearity_turn_pp"], line_inl))
                keep(ok, lambda: within(worst, pass_inl), "1c nonlinearity", "%.3f ps pp at o%d" % (worst, wk), line_inl, pass_inl)
        if want("2a"):
            n_f = len(runts) + len(ivals)
            what = "%s, the +1 walk at D=1, o0..o7 and q0..q7" % tag
            if not n_f <= allowed:
                say("FAIL", "2a  %s: %d runts, %d missing or extra edges (line %d): %s"
                    % (what, len(runts), len(ivals), allowed, "; ".join((runts + ivals)[:3])))
            else:
                say("PASS", "2a  %s: no runt, no partial swing, no missing or extra edge" % what)
        if want("3a"):
            line1, pass1 = spacing_line_ps(lines, 1, T), spacing_line_ps(at_pass, 1, T)
            for kind in ("o", "q"):
                worst, at = None, None
                for n in range(len(codes)):
                    ph = [phi[kind][k][n] for k in range(8)]
                    if any(x is None for x in ph):
                        worst, at = float("nan"), codes[n]
                        break
                    e = [wrap(ph[k] - ph[0], T) for k in range(8)]
                    pp = max(e) - min(e)
                    if worst is None or not pp <= worst:
                        worst, at = pp, codes[n]
                if finite("3a  the spacing of %s0..%s7 at D=1" % (kind, kind), worst):
                    ok = within(worst, line1)
                    say("PASS" if ok else "FAIL",
                        "3a  %s, D=1, %s0..%s7, no mismatch, at all %d codes of the turn's run: worst %.3f ps pp at code %d "
                        "= %.4f UI (line %.2f UI = %.3f ps)" % (tag, kind, kind, len(codes), worst, at, worst / (T / 4.0), sp_ui, line1))
                    keep(ok, lambda: within(worst, pass1), "3a spacing at D=1, %s0..%s7, no mismatch" % (kind, kind),
                         "%.3f ps pp" % worst, line1, pass1)
        say("report", "6b  power at %s, D=1: %.3f mW from the supply over the turn's run (one instance)" % (tag, power_mw(p1, "a", vdd)))

    # ---- 2b, 3a at D=2 and 4, 4a: the steps
    if p2 is not None and not p2.error:
        if want("2b") and p2.segs:
            faults = analyse_runt(p2, vdd, A, decl)
            what = ("%s: %d updates watched at D=2 and 4, steps of 1 and %d codes back and forth across boundary %d (0 is the "
                    "wrap 255 to 0), the strobe at %d places across the period" % (tag, len(p2.ups) - 1, decl["largest_step_codes"],
                                                                                     d["steps_boundary"], ch["runt_offsets"]))
            if not len(faults) <= allowed:
                say("FAIL", "2b  %s: %d faults (line %d): %s" % (what, len(faults), allowed, "; ".join(x for _, x in faults[:4])))
            else:
                say("PASS", "2b  %s: no runt, no partial swing, no missing or extra edge on any o or q" % what)
        if want("3a"):
            for tag_, D in (("d2", 2), ("d4", 4)):
                got = spacing_at(p2, vdd, A, tag_, D, "q")
                line_d, pass_d = spacing_line_ps(lines, D, T), spacing_line_ps(at_pass, D, T)
                if got is None:
                    say("FAIL", "3a  %s, D=%d: a lane clock had no edge in the lane period looked at" % (tag, D))
                elif finite("3a  the spacing of q0..q7 at D=%d" % D, got[0]):
                    ok = within(got[0], line_d)
                    say("PASS" if ok else "FAIL",
                        "3a  %s, D=%d, q0..q7, no mismatch, at code %d after the reset: %.3f ps pp = %.4f UI (line %.2f UI = %.3f ps)"
                        % (tag, D, d["steps_code"], got[0], got[0] / (D * T / 4.0), sp_ui, line_d))
                    keep(ok, lambda: within(got[0], pass_d), "3a spacing at D=%d, q0..q7, no mismatch" % D, "%.3f ps pp" % got[0],
                         line_d, pass_d)
        if want("4a"):
            faults, lat, _ = analyse_reset(p2, vdd, A, decl)
            what = "%s, no mismatch: reset released %.3f of a period on, D=2 and D=4" % (tag, d["steps_release"])
            if faults:
                say("FAIL", "4a  %s: %d faults: %s" % (what, len(faults), "; ".join(faults[:3])))
            else:
                say("PASS", "4a  %s: all lane clocks low in reset; q0 rises first, %.2f to %.2f periods after the release; every "
                    "edge in its place (k D T/8 after q0), none missing on any o or q" % (what, min(lat), max(lat)))
        for tag_, D in (("d2", 2), ("d4", 4)):
            say("report", "6b  power at %s, D=%d: %.3f mW from the supply over the steps' run (one instance)" % (tag, D, power_mw(p2, tag_, vdd)))

    # ---- 3b, 4a and 4b under mismatch: the lanes (a run that gave nothing has failed by name above)
    good = [lanes_runs[D] for D in (1, 2, 4) if D in lanes_runs and not lanes_runs[D].error]
    if good:
        n = ch["mismatch_instances_per_divider"]
        sets = []
        for p in good:
            D = p.instances[0][1]
            sets.append((D, "q", [(p, t_) for t_, _, _ in p.instances]))
            if D == 1:
                sets.append((1, "o", [(p_, t_) for p_ in good for t_, _, _ in p_.instances]))
        for D, kind, members in sets if want("3b") else []:
            line_d, pass_d = spacing_line_ps(lines, D, T), spacing_line_ps(at_pass, D, T)
            tags = [t_ for _, t_ in members]
            seeds = []
            for p, _ in members:
                if p.seed not in seeds:
                    seeds.append(p.seed)
            vals = []
            for p, t_ in members:
                got = spacing_at(p, vdd, A, t_, D if kind == "q" else 1, kind)
                vals.append(float("nan") if got is None else got[0])
            if not all(finite("3b  the spacing of %s's %s0..%s7 at D=%d" % (t_, kind, kind, D), v) for t_, v in zip(tags, vals)):
                continue
            if len(vals) < 2:          # read_choices holds mismatch_instances_per_divider to 2 or more
                say("FAIL", "3b  %s D=%d %s: fewer than two instances" % (tag, D, kind))
                continue
            x = np.array(vals)
            stat = three_sigma(x, ch["mismatch_sigmas"])
            over = ["%s %.3f" % (t_, v) for t_, v in zip(tags, vals) if not within(v, line_d)]
            say("report", "3b  %s, D=%d, %s0..%s7 under mismatch, each instance's pp: %s ps; supply power each: %s mW" % (
                tag, D, kind, kind, " ".join("%s %.3f" % (t_, v) for t_, v in zip(tags, vals)),
                " ".join("%.3f" % power_mw(p, t_, vdd) for p, t_ in members)))
            if finite("3b  mean + %g sd of %s at D=%d" % (ch["mismatch_sigmas"], kind, D), stat):
                # both: every instance within the line, and mean + k sd within it (GF4R2: brief C.2)
                ok = judge_spread(vals, line_d, ch["mismatch_sigmas"])[0]
                say("PASS" if ok else "FAIL",
                    "3b  %s, D=%d, %s0..%s7 under mismatch (every transistor mm_ok=1, section %s, seed%s %s), %d instances: pp "
                    "mean %.3f ps, sd %.3f ps, largest %.3f ps; mean + %g sd = %.3f ps = %.4f UI (line %.2f UI = %.3f ps); "
                    "instances over the line: %s"
                    % (tag, D, kind, kind, ctx["mm_section"], "" if len(seeds) == 1 else "s", ", ".join(str(s) for s in seeds),
                       len(x), x.mean(), x.std(ddof=1), x.max(), ch["mismatch_sigmas"], stat, stat / (D * T / 4.0), sp_ui,
                       line_d, ", ".join(over) or "none"))
                keep(ok, lambda: judge_spread(vals, pass_d, ch["mismatch_sigmas"])[0],
                     "3b spacing at D=%d, %s0..%s7 under mismatch" % (D, kind, kind),
                     "mean + %g sd %.3f ps, largest instance %.3f ps" % (ch["mismatch_sigmas"], stat, x.max()), line_d, pass_d)
        faults, lat, lanes = [], [], []
        for p in good:
            got = analyse_reset(p, vdd, A, decl)
            faults, lat, lanes = faults + got[0], lat + got[1], lanes + got[2]
        if want("4a"):
            what = "%s, under mismatch: reset released %.3f of a period on, %s" % (
                tag, d["lanes_release"], " and ".join("%d instances at D=%d" % (n, p.instances[0][1]) for p in good))
            if faults:
                say("FAIL", "4a  %s: %d faults: %s" % (what, len(faults), "; ".join(faults[:3])))
            elif not lat:
                say("FAIL", "4a  %s: no lane clock at D=2 or 4 was run, so no start was seen" % what)
            else:
                say("PASS", "4a  %s: all lane clocks low in reset at D=2 and 4; q0 first, %.2f to %.2f periods after the "
                    "release; every edge in its place, none missing on any o or q" % (what, min(lat), max(lat)))
        if want("4b"):
            pairs = sum(len(p.pairs) for p in good)
            what = "%s, under mismatch: %d pairs of lanes (D=%s) on one reset, the second %d codes later" % (
                tag, pairs, ", ".join(str(p.instances[0][1]) for p in good), ch["lanes_offset_codes"])
            if lanes:
                say("FAIL", "4b  %s: %d faults: %s" % (what, len(lanes), "; ".join(lanes[:3])))
            elif not pairs:
                say("FAIL", "4b  %s: no pair of lanes was run (mismatch_instances_per_divider is below 2)" % what)
            else:
                say("PASS", "4b  %s: every edge of the second lane lies at the first's plus the code offset, within %g of a "
                    "spacing" % (what, ch["lanes_tolerance_share_of_spacing"]))


def long_run(ctx):
    """--long: both ends of the band (and 625 MHz, reported), every code of the turn, every octant boundary, 17
    strobe places, 30 mismatch seeds, 6 release places, larger steps. Gives no verdict of its own (README)."""
    a, A, ch, lines, decl, cards = ctx["a"], ctx["A"], ctx["ch"], ctx["lines"], ctx["decl"], ctx["cards"]
    targets, kit, corner, corner_mm = ctx["targets"], ctx["kit"], ctx["corner"], ctx["corner_mm"]
    mm_section, vdd, jobs, only = ctx["mm_section"], ctx["vdd"], ctx["jobs"], ctx["only"]
    want = lambda c: only is None or c in only or any(x.startswith(c) for x in only)
    freqs = list(ch["long_frequencies_ghz"])
    report_freqs = list(ch["report_frequencies_ghz"])
    T_of = lambda f: 1000.0 / f

    # ---- plan the runs
    plans = []
    lin_parts = ch["linearity_parts"]
    long_inst = [("d1", 1, "a"), ("d2", 2, "a"), ("d4", 4, "a")]
    for f in freqs + report_freqs:
        rep = f in report_freqs
        if (want("1") and not rep) or (want("6") and rep):
            n = 256 // lin_parts
            for i in range(lin_parts):
                plans.append(lin_plans(f, A, decl, i * n, (i + 1) * n, "%g_%d" % (f, i)))
        if (want("2") and not rep) or (want("6") and rep):
            groups = ch["runt_boundary_groups"]
            steps = sorted(set([1, decl["largest_step_codes"]]))
            for i, g in enumerate(groups):
                plans.append(runt_plan(f, A, decl, g, steps, "%g_%d" % (f, i), M=ch["runt_offsets_long"],
                                       instances=long_inst))
        if (want("3") and not rep) or (want("6") and rep):
            plans.append(spacing_plan(f, A, decl, "%g_nom" % f))
        if (want("4") and not rep) or (want("6") and rep):
            plans.append(reset_plan(f, A, decl, "%g" % f))
    if want("3"):
        n_seeds = ch["mismatch_seeds_long"]
        mm_freqs = freqs
        for f in mm_freqs:
            for s in range(1, n_seeds + 1):
                plans.append(spacing_plan(f, A, decl, "%g_mm%d" % (f, s), mismatch=True, seed=s))
    if want("6"):
        ladder = [s for s in ch["ladder_steps"] if s > decl["largest_step_codes"]]
        for f in freqs:
            if ladder:
                plans.append(runt_plan(f, A, decl, ch["ladder_boundaries"], ladder, "%g_ladder" % f, instances=long_inst))
                plans[-1].kind = "ladder"
    note("%d simulator runs planned" % len(plans))
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as ex:
        futs = [ex.submit(run_plan, p, cards, decl, A, targets, kit, corner_mm if p.mismatch else corner) for p in plans]
        concurrent.futures.wait(futs)
    for fu in futs:
        p = fu.result()
        note("run %-22s %s in %.0f s" % (p.name, "failed" if p.error else "done", p.seconds))
    failed_runs = [p for p in plans if p.error]
    for p in failed_runs:
        say("FAIL", "the run %s gave nothing the gate can judge (it did not finish, or its raw file or log was refused): %s" % (p.name, p.error))

    def ok_runs(kind, f):
        return [p for p in plans if p.kind == kind and abs(p.f - f) < 1e-9 and not p.mismatch and not p.error]

    lines_turn = lines["nonlinearity_turn_pp"]
    sp_ui = lines["phase_spacing_ui_pp_at_each_divider"]
    pw = {}

    # ---- 1: steps and nonlinearity
    inl_keep = {}
    for f in freqs + report_freqs:
        if not (want("1") or want("6")):
            break
        T = T_of(f)
        kind = "PASS" if f in freqs else "report"
        runs = ok_runs("lin", f)
        if not runs:
            continue
        res = analyse_lin(runs, f, vdd, A, decl)
        for p in runs:
            t, w = p.result
            win = (t >= p.ups[0][0])
            pw.setdefault((f, 1), []).append(float(-trapezoid(w["i(vdd_a)"][win], t[win]) / (t[win][-1] - t[win][0]) * vdd * 1e3))
        worst_inl, worst_k, mono_bad, unsettled, runts, ivals = 0.0, None, [], [], [], []
        for k in range(8):
            r = res[k]
            unsettled += ["o%d %s" % (k, x) for x in r["unsettled"]]
            runts += ["o%d/q%d %s" % (k, k, x) for x in r["runts"]]
            ivals += ["o%d/q%d %s" % (k, k, d if isinstance(d, str) else "edges %.1f ps apart at %.1f ps" % (d, te))
                      for te, d in r["intervals"]]
            steps = r["steps"]
            for c, d in not_rising(steps):
                mono_bad.append("o%d: code %d to %d moves %.3f ps" % (k, c, (c + 1) % 256, d))
            if len(steps) < 256:
                # a part of the turn: the deviation from the chord over the part is at most twice the turn's
                # (both ends of the chord lie within the turn's band), so half of it is a floor for the turn
                d = np.array([steps[c] for c in sorted(steps)])
                cum = np.concatenate([[0.0], np.cumsum(d)])
                line = np.arange(len(cum)) * cum[-1] / max(1, len(d))
                pp = float((cum - line).max() - (cum - line).min())
                if pp > worst_inl:
                    worst_inl, worst_k = pp, k
                continue
            inl, closure, d = inl_of(steps, T)
            pp = inl.max() - inl.min()
            if k == 0:
                inl_keep[f] = (inl, d, closure)
            if pp > worst_inl:
                worst_inl, worst_k = pp, k
        tag = "%g GHz" % f
        nst = min(len(res[k]["steps"]) for k in range(8))
        if nst < 256:
            # a part run: what it shows is a failure for certain (a step that falls, a code not settled, a
            # nonlinearity whose floor is over the line); a pass needs the whole turn
            line_ps = inl_line_ps(lines, T)
            fk = "FAIL" if kind == "PASS" else "report"
            say("report", "1   %s, part: %d codes walked; smallest step %.3f ps, largest %.3f ps (a code is %.3f ps)"
                % (tag, nst, min(min(res[k]["steps"].values()) for k in range(8)),
                   max(max(res[k]["steps"].values()) for k in range(8)), T / 256))
            if mono_bad:
                say(fk, "1a  %s: steps not monotonic, %d of those walked: %s" % (tag, len(mono_bad), "; ".join(mono_bad[:3])))
            if unsettled:
                say(fk, "1b  %s: %d codes not settled in the declared time: %s" % (tag, len(unsettled), "; ".join(unsettled[:3])))
            if worst_k is not None:
                over = worst_inl / 2 > line_ps
                say(fk if over else "report", "1c  %s: over codes %d to %d the deviation from the chord is %.3f ps pp at o%d, so the "
                    "turn's is at least %.3f ps (line %.4f turn = %.3f ps)%s"
                    % (tag, min(res[0]["steps"]), max(res[0]["steps"]) + 1, worst_inl, worst_k, worst_inl / 2,
                       lines_turn, line_ps, "" if over else "; a part cannot show a pass"))
            if runts or ivals:
                say(fk, "2a  %s, the +1 walk at D=1 (part): %d runts, %d edge-interval faults: %s"
                    % (tag, len(runts), len(ivals), "; ".join((runts + ivals)[:3])))
            continue
        if mono_bad:
            say("FAIL" if kind == "PASS" else "report", "1a  %s: steps not monotonic, %d of 2048: %s" % (tag, len(mono_bad), "; ".join(mono_bad[:3])))
        else:
            smallest = min(min(res[k]["steps"].values()) for k in range(8))
            largest = max(max(res[k]["steps"].values()) for k in range(8))
            nst = min(len(res[k]["steps"]) for k in range(8))
            if kind == "PASS" and nst < 256:
                say("FAIL", "1a  %s: only %d of the 256 steps could be measured" % (tag, nst))
            else:
                say(kind, "1a  %s: all %d steps walked, of all eight outputs, rise (smallest %.3f ps, largest %.3f ps; a code is %.3f ps)"
                    % (tag, nst, smallest, largest, T / 256))
        if unsettled:
            say("FAIL" if kind == "PASS" else "report", "1b  %s: %d codes not settled in the declared time: %s" % (tag, len(unsettled), "; ".join(unsettled[:3])))
        line_ps = inl_line_ps(lines, T)
        if worst_k is None:
            say("FAIL" if kind == "PASS" else "report", "1c  %s: the turn could not be measured" % tag)
        else:
            res_k = "PASS" if within(worst_inl, line_ps) else "FAIL"
            if kind == "report":
                res_k = "report"
            span = "the turn" if min(len(res[k]["steps"]) for k in range(8)) >= 256 else (
                "codes %d to %d only (endpoint line)" % (min(res[0]["steps"]), max(res[0]["steps"]) + 1))
            say(res_k, "1c  %s: nonlinearity over %s %.3f ps pp at o%d = %.5f of a turn (line %.4f turn = %.3f ps)"
                % (tag, span, worst_inl, worst_k, worst_inl / T, lines_turn, line_ps))
        if runts or ivals:
            say("FAIL" if kind == "PASS" else "report", "2a  %s, the +1 walk at D=1: %d runts, %d edge-interval faults: %s"
                % (tag, len(runts), len(ivals), "; ".join((runts + ivals)[:3])))
        else:
            say(kind, "2a  %s, the +1 walk at D=1: no runt and no missing or extra edge on o0..o7, q0..q7" % tag)

    # ---- 2: runts under the declared steps
    for f in freqs + report_freqs:
        if not (want("2") or want("6")):
            break
        kind = "PASS" if f in freqs else "report"
        runs = ok_runs("runt", f)
        if not runs:
            continue
        faults, n_up = [], 0
        for p in runs:
            faults += analyse_runt(p, vdd, A, decl)
            n_up += len(p.ups)
            t, w = p.result
            win = t >= p.ups[0][0]
            for tag_, D, _ in p.instances:
                pw.setdefault((f, D), []).append(float(-trapezoid(w["i(vdd_%s)" % tag_][win], t[win]) / (t[win][-1] - t[win][0]) * vdd * 1e3))
        bounds = sorted(set(b for g in ch["runt_boundary_groups"] for b in g))
        Ds = sorted(set(D for p in runs for _, D, _ in p.instances))
        what = ("%g GHz: %d updates watched at D=%s, steps of 1 and %d codes back and forth across octant boundaries %s "
                "(0 is the wrap 255 to 0), the strobe walking in %d places across the period"
                % (f, n_up, ",".join(str(D) for D in Ds), decl["largest_step_codes"], bounds,
                   ch["runt_offsets_long"]))
        if faults:
            say("FAIL" if kind == "PASS" else "report", "2b  %s: %d faults: %s" % (what, len(faults), "; ".join(x for _, x in faults[:4])))
        else:
            say(kind, "2b  %s: no runt, no partial swing, no missing or extra edge on any o or q" % what)

    # ---- 3: spacing
    for f in freqs + report_freqs:
        if not (want("3") or want("6")):
            break
        kind = "PASS" if f in freqs else "report"
        runs = ok_runs("space", f)
        if not runs:
            continue
        sp = analyse_spacing(runs[0], vdd, A, decl)
        T = T_of(f)
        for D in (1, 2, 4):
            ui = D * T / 4.0
            line_ps = spacing_line_ps(lines, D, T)
            for kname in (("q", "o") if D == 1 else ("q",)):
                vals = [sp[(D, kname, c)] for c in runs[0].codes if sp.get((D, kname, c))]
                if len(vals) < len(runs[0].codes):
                    say("FAIL" if kind == "PASS" else "report", "3a  %g GHz D=%d %s: an output did not run in a window" % (f, D, kname))
                    continue
                worst = max(v[0] for v in vals)
                verdict = kind if (kind == "report" or within(worst, line_ps)) else "FAIL"
                say(verdict, "3a  %g GHz, D=%d, %s0..%s7, no mismatch, codes %s: spacing error %.3f ps pp = %.4f UI (line %.2f UI = %.3f ps)"
                    % (f, D, kname, kname, runs[0].codes, worst, worst / ui, sp_ui, line_ps))
    if want("3"):
        mm_freqs = freqs
        for f in mm_freqs:
            T = T_of(f)
            runs = [p for p in plans if p.kind == "space" and p.mismatch and abs(p.f - f) < 1e-9]
            good = [p for p in runs if not p.error]
            per = {1: [], 2: [], 4: []}
            for p in good:
                sp = analyse_spacing(p, vdd, A, decl)
                for D in (1, 2, 4):
                    vals = [sp[(D, "q", c)] for c in p.codes]
                    if any(v is None for v in vals):
                        per[D].append(float("inf"))
                    else:
                        per[D].append(max(v[0] for v in vals))
            for D in (1, 2, 4):
                x = np.array(per[D])
                ui = D * T / 4.0
                line_ps = spacing_line_ps(lines, D, T)
                if len(x) < 2:
                    say("FAIL", "3b  %g GHz D=%d: fewer than two mismatch runs finished" % (f, D))
                    continue
                stat = three_sigma(x, ch["mismatch_sigmas"])
                say("PASS" if within(stat, line_ps) else "FAIL",
                    "3b  %g GHz, D=%d, q0..q7 under mismatch (every transistor mm_ok=1, section %s), seeds 1 to %d: worst-code pp "
                    "mean %.3f ps, sd %.3f ps, largest %.3f ps; mean + 3 sd = %.3f ps = %.4f UI (line %.2f UI = %.3f ps)"
                    % (f, D, mm_section, len(x), x.mean(), x.std(ddof=1), x.max(), stat, stat / ui, sp_ui, line_ps))

    # ---- 4: reset
    for f in freqs + report_freqs:
        if not (want("4") or want("6")):
            break
        kind = "PASS" if f in freqs else "report"
        runs = ok_runs("reset", f)
        if not runs:
            continue
        faults, lat, lanes = analyse_reset(runs[0], vdd, A, decl)
        faults = faults + lanes
        p = runs[0]
        what = ("%g GHz: reset released at %d places across a period, D=2 and D=4, two lanes at codes %d and %d"
                % (f, len(p.releases), p.codes["a"], p.codes["b"]))
        if faults:
            say("FAIL" if kind == "PASS" else "report", "4   %s: %d faults: %s" % (what, len(faults), "; ".join(faults[:3])))
        else:
            say(kind, "4   %s: all lane clocks low in reset; q0 rises first, %.2f to %.2f periods after the release; every "
                "edge in its place (k D T/8 after q0), none missing on any o or q; lane b follows lane a by the code offset"
                % (what, min(lat), max(lat)))

    # ---- 6: reports
    if want("6"):
        for f, (inl, d, closure) in sorted(inl_keep.items()):
            T = T_of(f)
            spec = np.abs(np.fft.rfft(inl)) / 128.0
            top = np.argsort(spec[1:])[::-1][:3] + 1
            turn_hz = targets["spread"]["depth_ppm"] * 1e-6 * f * 1e9
            say("report", "6a  %g GHz, o0: the nonlinearity's shape over the turn: largest components %s (harmonic of the "
                "turn: amplitude in ps); turning under %g ppm at this frequency, harmonic h repeats at h x %.3f MHz; "
                "closure of the turn %.3f ps"
                % (f, ", ".join("%d: %.3f" % (h, spec[h]) for h in top), targets["spread"]["depth_ppm"], turn_hz / 1e6, closure))
        for (f, D), vals in sorted(pw.items()):
            say("report", "6b  power at %g GHz, D=%d: %.3f mW from the supply, mean over the runs (one instance)" % (f, D, float(np.mean(vals))))
        for p in [p for p in plans if p.kind == "ladder" and not p.error]:
            faults = analyse_runt(p, vdd, A, decl)
            bad = sorted(set(s for s, _ in faults))
            clean = [s for s, _, _ in p.segs if s not in bad]
            say("report", "6c  %g GHz, update every %d period(s), boundaries %s: larger steps without a runt: %s; with one: %s"
                % (p.f, decl["update_every_periods"], ch["ladder_boundaries"], clean or "none", bad or "none"))
        say("report", "6d  the fastest update rate tested is the declared one (every %d period(s)); the gate's strobe allows "
            "no faster than one a period" % decl["update_every_periods"])


KIT_BEFORE = {}


def finish(give_verdict, t_start, long_run=False):
    if KIT_BEFORE:
        changed = [p for p, h in KIT_BEFORE.items() if not os.path.isfile(p) or sha(p) != h]
        if changed:
            say("FAIL", "0d  kit files changed while the gate ran (the simulator read them after the parcel's generator "
                "ran): %s" % ", ".join(changed[:3]))
        else:
            note("the %d kit files have the hashes they had before the parcel's generator ran" % len(KIT_BEFORE))
    # GF4R3, A.2: before the last line, nothing the gate's process holds may come from a place the parcel can write
    for x in self_check("before the last line"):
        say("FAIL", x)
    late = late_modules()
    if late and SELF_CHECK:
        note("imported after the parcel's generator was started, from Python's own directories: %s" % ", ".join(late[:20]))
    out("%d PASS, %d FAIL, %d report in %d s" % (COUNTS["PASS"], COUNTS["FAIL"], COUNTS["report"], time.time() - t_start))
    if LOWER and PASS_CONTROL:
        out("(at LOWER lines, not the pass lines: %s; %s)" % (", ".join(LOWER), "a check failed" if COUNTS["FAIL"]
                                                             else "every check judged passed at them"))
        good = not COUNTS["FAIL"] and COUNTS["PASS"] > 0
        last("GATE F4: PASSED" if good else "GATE F4: NOT PASSED", bare=True)
        return 0 if good else 1
    if LOWER:
        # never a verdict: the last line is not one of the gate's two
        last("(at LOWER lines, not the pass lines: %s; %s; no verdict)" % (", ".join(LOWER), "a check failed" if COUNTS["FAIL"]
                                                                         else "every check judged passed at them"))
        return 1 if COUNTS["FAIL"] else 2
    if not give_verdict:
        if COUNTS["FAIL"]:
            # a check that fails in a part run fails the gate; only PASSED needs the whole default run
            out("(the long run: a check failed)" if long_run else "(a part run: a check failed)")
            last("GATE F4: NOT PASSED")
            return 1
        last("(the long run: no verdict of its own)" if long_run else "(a part run: no verdict)")
        return 2
    if COUNTS["FAIL"] or COUNTS["PASS"] == 0:
        last("GATE F4: NOT PASSED")
        return 1
    last("GATE F4: PASSED")
    return 0


def entry(argv):
    """main() with every way out through shown(): standard error escaped, and an exception that stops the gate
    printed as one escaped line (its traceback goes to build/gate-f4/stopped.txt)."""
    sys.stderr = _Escaped()
    STANDIN[:] = [True] if standin_given(argv) else []
    try:
        return main(argv)
    except SystemExit as exc:
        if exc.code not in (None, 0) and not isinstance(exc.code, int):
            last("the gate stopped: %s" % exc.code)
            return 3
        if STANDIN and exc.code:
            last("(the command line was refused: nothing was run)")
        return exc.code or 0
    except BaseException as exc:
        for x in self_check("on the way out"):
            say("FAIL", x)
        late = late_modules()
        if late and SELF_CHECK:
            note("imported after the parcel's generator was started, from Python's own directories: %s" % ", ".join(late[:20]))
        os.makedirs(WORK, exist_ok=True)
        with io.open(os.path.join(WORK, "stopped.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write(shown(traceback.format_exc()))
        text = "%s: %s" % (type(exc).__name__, exc)
        if len(text) > ERROR_SHOWN:
            text = text[:ERROR_SHOWN] + "...(cut)"
        # an error the gate does not expect ends on a FAIL line of the gate's own, escaped and cut, never a traceback;
        # a must-fail control that stopped this way would not match its kept run (gates/run compares them)
        say("FAIL", "the gate stopped on an error it does not expect: %s (traceback in build/gate-f4/stopped.txt)" % text)
        last("GATE F4: NOT PASSED")
        return 1


if __name__ == "__main__":
    sys.exit(entry(sys.argv[1:]))
