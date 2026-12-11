#!/usr/bin/env python3
"""The gate of parcel X: each layout extractor checked on SG13G2 and sky130A, then the gf180mcu ring.

    python -I env/run -- python3 -I calib/gate/check.py                       the parcel's work
    python -I env/run -- python3 -I calib/gate/check.py --flow F --passed P --ring R --seed N
    python -I env/run -- python3 -I calib/gate/check.py --only inputs,solve   a part run gives no verdict

It runs inside the pinned image (Magic, KLayout, FasterCap, ngspice and the kits are there). The gate draws the
test structures itself, at sizes it draws for each run with the changed-file control's factors (from os.urandom, or
--seed N to repeat a run), works its hand figures from the kit's files, solves the coupled pair's cross-section
itself with FasterCap, and runs the parcel's flow, as its own process, to extract each structure into a netlist the
gate names; the gate reads that netlist against an allow-list and does the arithmetic itself. It never imports
the parcel's code, never parses the parcel's standard output, and never takes a number the parcel wrote down as a
result. calib/gate/README.md states the call, each check, and what the gate does not check. Every pass line
comes from spec/targets.json (pass_lines.X) and from nowhere else; a line that is not there stops the gate by
name.

Exit code 0 only if every part ran and nothing failed.
"""
import argparse
import copy
import csv
import decimal
import hashlib
import io
import json
import math
import os
import random
import re
import shutil
import signal
import stat
import subprocess
import sys
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def _within(path, top):
    return path == top or path.startswith(top.rstrip(os.sep) + os.sep)


# GX8, A: nothing a parcel's process can write is on the gate's import path. The gate does not touch sys.path: the
# interpreter's own (python3 -I: the standard library and the image's site directories, none of them in the tree, none
# writable by the gate's user in the image) is the only place a module is found by name. The gate's own modules, and
# the two files of spec/ it uses, are loaded from the files named below by their paths, and from nothing else.
# the absolute entries only (a relative one, such as an editable install's path hook, names no directory), each as
# given and as its real path: a file is Python's if its path as named, or its real path, is under one of them (Debian's
# /usr/lib/python3.12/sitecustomize.py is a link to /etc/python3.12/sitecustomize.py)
_PY = [p for p in sys.path if p and os.path.isabs(p) and not _within(os.path.realpath(p), os.path.realpath(ROOT))
       and not _within(os.path.normpath(p), os.path.normpath(ROOT))]
PYTHON_DIRS = tuple(sorted({os.path.realpath(p) for p in _PY} | {os.path.normpath(p) for p in _PY}))

# every module the gate will use is loaded now, before any of the parcel's code runs, each from its file by path (in
# this order: a later one may use an earlier one by its name). A module that is absent or cannot be loaded is not a
# traceback: it is kept here, and main() prints a FAIL that names its file and the verdict NOT PASSED.
# (spec/__init__.py and spec/extractors.py are not the gate's; the other four are.)
MODULES = (("doubling", "doubling", "calib/gate/doubling.py"), ("fieldsolve", "fieldsolve", "calib/gate/fieldsolve.py"),
           ("layout", "layout", "calib/gate/layout.py"), ("strict", "strict", "calib/gate/strict.py"),
           ("extractors", "spec.extractors", "spec/__init__.py and spec/extractors.py"))
LOAD_FROM = {"doubling": [("doubling", "calib/gate/doubling.py")], "fieldsolve": [("fieldsolve", "calib/gate/fieldsolve.py")],
             "layout": [("layout", "calib/gate/layout.py")], "strict": [("strict", "calib/gate/strict.py")],
             "spec.extractors": [("spec", "spec/__init__.py"), ("spec.extractors", "spec/extractors.py")]}
# the files whose modules the gate's process may hold besides Python's own: these, and check.py itself
OWN_FILES = ["calib/gate/check.py"] + [rel for files in LOAD_FROM.values() for _, rel in files]
OWN_REAL = {os.path.realpath(os.path.join(ROOT, rel)) for rel in OWN_FILES}
LOAD_FAILS = []


def load_file(name, rel):
    """One module from one named file under the tree, by its path, as `name` in sys.modules; no search, no compiled
    file read (the source is compiled here). A package is given no search path, so nothing under it is found by
    name either. Raises what the file raises."""
    path = os.path.join(ROOT, rel)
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


def _load(module, files):
    try:
        m = None
        for name, rel in LOAD_FROM[module]:
            m = load_file(name, rel)
        return m
    except BaseException as exc:      # noqa: B902 (a module's own SystemExit too: the gate prints the verdict)
        LOAD_FAILS.append("%s could not be loaded (%s: %s)" % (files, type(exc).__name__, str(exc)[:300]))
        return None


def foreign_modules(modules=None):
    """GX8, A.3: every module the process holds that has a file and was loaded neither from Python's own directories
    (PYTHON_DIRS) nor from one of OWN_FILES. Returns [(name, file)]. A built-in or frozen module, or a namespace
    package, has no file and is not listed."""
    out = []
    for name, m in sorted(list((modules if modules is not None else sys.modules).items()), key=lambda kv: str(kv[0])):
        f = getattr(m, "__file__", None)
        if not f:
            continue
        r = os.path.realpath(str(f))
        if r in OWN_REAL or any(_within(r, d) or _within(os.path.normpath(os.path.abspath(str(f))), d) for d in PYTHON_DIRS):
            continue
        out.append((str(name), str(f)))
    return out


SELF_CHECK = __name__ == "__main__"     # the gate's own process; a test that imports check sets it itself


def self_check(when):
    """The FAIL lines of foreign_modules(), if the gate checks itself (its own process)."""
    if not SELF_CHECK:
        return []
    return ["a module the gate's process holds was loaded from neither Python's own directories nor the gate's list "
            "of files (%s): %s from %s" % (when, pq(n, 100), pq(f, 300)) for n, f in foreign_modules()]


doubling = _load("doubling", MODULES[0][2])
fieldsolve = _load("fieldsolve", MODULES[1][2])
layout = _load("layout", MODULES[2][2])
strict = _load("strict", MODULES[3][2])
extractors = _load("spec.extractors", MODULES[4][2])

PORTS = {"plate": ["top", "bot"], "subplate": ["top"], "side": ["top", "bot"], "wire_r": ["a", "b"], "wire_c": ["w"], "pair": ["p", "n"]}
GUARDED = ["calib/gate", "spec", "sim", "env", "gates"]

PARTS = ["inputs", "solve", "extract", "passed", "ring"]
STRUCTS = ["plate_large", "plate_small", "sub_large", "sub_small", "side", "wire_r", "wire_c", "pair"]
LINES = []
WORK = os.path.join(ROOT, "build", "gateX")


SAY_MAX = 2000


def clean(text):
    """Every character that is not printable written as an escape, so no text of any origin can start a line or
    move the cursor. Applied to every line the gate prints."""
    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in str(text))


def pq(text, n=80):
    """A string that came from the parcel (a JSON key or value, a name from a netlist, a path, an exception's
    text), escaped and cut to n characters, for use inside one of the gate's messages."""
    t = clean(text)
    return t if len(t) <= n else t[:n] + "...[%d more]" % (len(t) - n)


def say(mark, part, text):
    text = pq(text, SAY_MAX)
    LINES.append((mark, part, text))
    print("%-7s %-8s %s" % (mark, part, text))
    sys.stdout.flush()


def read_json(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


class Unprotected(Exception):
    pass


def protect():
    """Make the gate's process non-dumpable (Linux prctl PR_SET_DUMPABLE = 0). Then /proc/<gate>/fd belongs to
    root, and a process of the parcel's, though it runs as the same user, cannot open the gate's standard output
    to write a line in the gate's voice. It can still kill the gate; a killed gate prints no verdict and does not
    exit 0. Returns whether it took effect."""
    if not sys.platform.startswith("linux"):
        return False
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(4, 0, 0, 0, 0) != 0:             # PR_SET_DUMPABLE = 4
        raise Unprotected("prctl(PR_SET_DUMPABLE, 0) failed (errno %d)" % ctypes.get_errno())
    return True


def output_files():
    """Which of the gate's standard output and error are regular files. The gate refuses to run so: a parcel's
    process could open such a file by its path and write a verdict into it (WX, finding 4). A kept run is made
    through a pipe (env/run's own output, redirected where env/run runs), and gates/run reads the gate through a
    pipe."""
    out = []
    for fd in (1, 2):
        try:
            st = os.fstat(fd)
        except OSError:
            continue
        if stat.S_ISREG(st.st_mode):
            out.append(fd)
    return out


def guarded_hashes(files=()):
    """The hash of every file the gate rests on, for the guard: every file under its own directory (controls/
    included), spec/, sim/, env/ and gates/, __pycache__ included, and the files named (the ring's netlist and
    table under third_party/ with third_party/MANIFEST.json, and the gate's own layouts under build/gateX/)."""
    out = {}
    for top in GUARDED:
        for d, dirs, names in os.walk(os.path.join(ROOT, top)):
            for f in names:
                p = os.path.join(d, f)
                out[os.path.relpath(p, ROOT).replace(os.sep, "/")] = sha256(p)
    for p in files:
        full = p if os.path.isabs(p) else os.path.join(ROOT, p)
        out[os.path.relpath(full, ROOT).replace(os.sep, "/")] = sha256(full) if os.path.isfile(full) else "missing"
    return out


# authority.json 'numbers': each key, its kind and its range, both ends taken (GX8, C.4; README, "The numbers that
# decide"). A value outside its range is refused by name: a timeout of 1e308 s or a relative tolerance of 5 is no
# line at all.
NUMBER_KEYS = {"flow_process_timeout_s": (int, 1, 86400), "ring_process_timeout_s": (int, 1, 86400),
               "fastercap_timeout_s": (int, 1, 86400), "tool_probe_timeout_s": (int, 1, 3600),
               "figures_as_read_relative": (float, 1e-15, 1e-6), "hand_arithmetic_relative": (float, 1e-9, 1e-2),
               "field_solve_halfwidth_um": (float, 5.0, 1000.0),
               "netlist_max_bytes": (int, 1000, 10 ** 9), "netlist_max_lines": (int, 10, 10 ** 7),
               "netlist_max_nodes": (int, 3, 5000)}
NUMBER_ENTRY = ("measured", "value", "why")      # each entry holds exactly these: the value, and two texts not blank
NUMBERS = {}          # authority.json 'numbers', set by run() from numbers_of() before anything else is run


class NumbersRefused(Exception):
    pass


def numbers_of(auth):
    """authority.json 'numbers' (GX7, F4; GX8, C.4): every key of NUMBER_KEYS and no other but 'what', each an object
    of exactly 'value', 'why' and 'measured', the two texts not blank, the value of its kind (not a bool), finite,
    and within its range, both ends taken. Raises NumbersRefused by name. Returns {key: value}."""
    n = auth.get("numbers") if isinstance(auth, dict) else None
    if not isinstance(n, dict):
        raise NumbersRefused("authority.json has no 'numbers'")
    out = {}
    for k, (kind, lo, hi) in sorted(NUMBER_KEYS.items()):
        e = n.get(k)
        if not isinstance(e, dict) or sorted(e) != sorted(NUMBER_ENTRY):
            raise NumbersRefused("authority.json numbers.%s must be an object of exactly %s" % (k, ", ".join(NUMBER_ENTRY)))
        for t in ("why", "measured"):
            if not isinstance(e[t], str) or not e[t].strip():
                raise NumbersRefused("authority.json numbers.%s has no '%s' text" % (k, t))
        v = e["value"]
        ok = not isinstance(v, bool) and isinstance(v, (int, float)) and (isinstance(v, int) or math.isfinite(v))
        if ok and kind is int:
            ok = isinstance(v, int)         # written whole: 2.0 is refused for a whole-number key (GX9, B)
        if not ok:
            raise NumbersRefused("authority.json numbers.%s has no 'value' that is a finite %s"
                                 % (k, "whole number written whole (2, not 2.0)" if kind is int else "number"))
        if not lo <= v <= hi:
            raise NumbersRefused("authority.json numbers.%s is %r, outside its range %r to %r (check.py NUMBER_KEYS)" % (k, v, lo, hi))
        out[k] = kind(v)
    unknown = sorted(k for k in n if k not in NUMBER_KEYS and k != "what")
    if unknown:
        raise NumbersRefused("authority.json numbers holds %s, which the gate does not use" % ", ".join(unknown))
    return out


def pdk(path):
    return os.path.join(os.environ.get("PDK_ROOT", "/foss/pdks"), path)


def off_pct(got, want):
    return 100.0 * (got / want - 1.0)


def within(got, want, pct):
    """The one comparison every line uses: |got / want - 1| <= pct / 100, both sides."""
    return abs(got / want - 1.0) <= pct / 100.0


# ------------------------------------------------------------------ pass lines

NEEDED_LINES = ["plate_within_percent", "resistance_within_percent", "wire_within_percent", "coupling_within_percent",
                "field_solve_settled_within_percent", "field_solve_selfcheck_within_percent", "doubled_ratio_within_percent"]
WIRE_REFERENCES = {"field_solve"}       # the values of wire_against_by_kit the gate knows; a kit not named: the LEF


class LinesRefused(Exception):
    pass


PLATE_FIGURE = "sg13g2_metal2_over_metal1_af_um2"
LEF_TEXT = "the kit's technology LEF"
KNOWN_LINES = set(NEEDED_LINES) | {"rests_on", PLATE_FIGURE, "wire_against", "wire_against_by_kit"}


def decimals_of(v):
    """How many decimals a number from JSON is written with, from the text the strict reader kept (GX8, C.3): 67.2 is 1,
    67.20 is 2, 67.0 is 1, 67 (a whole number) is 0. A number written with an exponent (6.72e1) has no decimals
    of its own to hold it to: None, and the reading refuses it by name. A number with no kept text (one made in Python,
    not read from a file) is taken by its shortest repr."""
    if isinstance(v, int):
        return 0
    t = getattr(v, "text", None) or repr(float(v))
    if "e" in t or "E" in t:
        return None
    return len(t.split(".")[1]) if "." in t else 0


def text_of(v):
    """A number's own text as the strict reader kept it, for an exact comparison (GX10, C.1); a whole number's digits;
    one with no kept text (made in Python, not read from a file), its shortest repr."""
    if isinstance(v, int):
        return str(v)
    return getattr(v, "text", None) or repr(float(v))


class Lines(object):
    """The pass lines, from spec/targets.json pass_lines.X and from nowhere else. Read whole at the start, before
    anything is run (GX7, F5; WX6 finding 7): every key the gate uses is there and of its kind, each percent line a
    finite number above 0 and below 100; a key the gate does not know is refused by name; wire_against_by_kit and
    wire_against must be there; rests_on gives a reason, as text, for exactly the other keys; and the plate figure
    the targets file states (sg13g2_metal2_over_metal1_af_um2) must be the authority's hand figure as written, to the
    decimals the targets file writes it with, so that one figure does not live in two places unheld. Raises
    LinesRefused, by name."""

    def __init__(self, targets, auth):
        try:
            self.t = targets["pass_lines"]["X"]
        except (KeyError, TypeError):
            raise LinesRefused("spec/targets.json has no pass_lines.X")
        if not isinstance(self.t, dict):
            raise LinesRefused("spec/targets.json pass_lines.X is not an object of lines")
        unknown = sorted(k for k in self.t if k not in KNOWN_LINES)
        if unknown:
            raise LinesRefused("spec/targets.json pass_lines.X holds %s, which the gate does not know (it knows %s)"
                               % (", ".join("'%s'" % pq(k, 60) for k in unknown[:10]), ", ".join(sorted(KNOWN_LINES))))
        for k in NEEDED_LINES:
            v = self.t.get(k)
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not 0 < v < 100:
                raise LinesRefused("spec/targets.json pass_lines.X has no line '%s' (a finite number above 0 and below 100 per cent)" % k)
        fig = self.t.get(PLATE_FIGURE)
        if isinstance(fig, bool) or not isinstance(fig, (int, float)) or not math.isfinite(fig) or not fig > 0:
            raise LinesRefused("spec/targets.json pass_lines.X has no '%s' (a finite positive number)" % PLATE_FIGURE)
        hand, dec = auth["kits"]["ihp-sg13g2"]["plate"]["hand_af_per_um2"], decimals_of(fig)
        # GX10, C.1: compared exactly, as decimal text (the figure's own text against the hand figure's), so that a
        # figure exactly at the bound is taken at any number of decimals; no float slack
        if dec is None or abs(decimal.Decimal(text_of(hand)) - decimal.Decimal(text_of(fig))) > decimal.Decimal(5).scaleb(-dec - 1):
            raise LinesRefused("spec/targets.json pass_lines.X.%s is %r; the gate's authority holds the plate at %r, which is not that to the %s decimal(s) it is written with"
                               % (PLATE_FIGURE, fig, hand, dec))
        if self.t.get("wire_against") != LEF_TEXT:
            raise LinesRefused("spec/targets.json pass_lines.X.wire_against must be '%s' (what the gate holds a kit not named in wire_against_by_kit to); it is %s"
                               % (LEF_TEXT, pq(repr(self.t.get("wire_against")), 80)))
        rests = self.t.get("rests_on")
        others = sorted(k for k in self.t if k != "rests_on")
        if not isinstance(rests, dict) or sorted(rests) != others or not all(isinstance(v, str) and v.strip() for v in rests.values()):
            raise LinesRefused("spec/targets.json pass_lines.X.rests_on must give a reason, as text, for exactly %s" % ", ".join(others))
        if "wire_against_by_kit" not in self.t:
            raise LinesRefused("spec/targets.json pass_lines.X has no 'wire_against_by_kit' (an object of kit to reference; an empty object holds every kit to the LEF)")
        by_kit = self.t.get("wire_against_by_kit", {})
        if not isinstance(by_kit, dict):
            raise LinesRefused("spec/targets.json pass_lines.X.wire_against_by_kit must be an object of kit to reference")
        for kit, ref in sorted(by_kit.items()):
            if kit not in auth["kits"]:
                raise LinesRefused("pass_lines.X.wire_against_by_kit names kit '%s', which the gate has no structures for" % pq(kit))
            if not isinstance(ref, str) or ref not in WIRE_REFERENCES:
                raise LinesRefused("pass_lines.X.wire_against_by_kit gives '%s' for %s; the gate knows only %s (a kit not named is held to the LEF)"
                                   % (pq(ref), kit, ", ".join(sorted(WIRE_REFERENCES))))
            if ref == "field_solve" and "stack_for_field_solve" not in auth["kits"][kit]:
                raise LinesRefused("pass_lines.X.wire_against_by_kit holds %s to the field solve, but the gate's authority for %s "
                                   "gives no permittivities to solve with" % (kit, kit))
        self.by_kit = dict(by_kit)

    def __call__(self, key):
        if key not in self.t:
            raise LinesRefused("spec/targets.json pass_lines.X has no line '%s'" % key)
        return self.t[key]

    def wire_against(self, kit):
        return self.by_kit.get(kit, "lef")


# ------------------------------------------------------------------ inputs: kit files, figures as read, arithmetic

def read_not_owned_json(rel):
    """A JSON file under ROOT that the gate does not own (third_party/MANIFEST.json, spec/targets.json), read
    strictly. Returns (the data, None) or (None, what is wrong with it, by name), never an exception."""
    path = os.path.join(ROOT, rel)
    if not os.path.isfile(path):
        return None, "%s is absent" % rel
    try:
        return strict.load_json(path), None
    except strict.Refused as exc:
        return None, "%s is not JSON the gate can read (%s)" % (rel, pq(str(exc).replace(path, rel), 200))


def manifest_hash(kit, rel):
    """The hash env/manifests/<kit>.txt gives for a kit file. Returns (sha256, None) or (None, what is wrong)."""
    mrel = "env/manifests/%s.txt" % kit
    path = os.path.join(ROOT, mrel)
    if not os.path.isfile(path):
        return None, "%s is absent" % mrel
    try:
        with io.open(path, encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if len(parts) == 3 and parts[2] == rel.split("/", 1)[1]:
                    return parts[0], None
    except (OSError, UnicodeDecodeError) as exc:
        return None, "%s cannot be read (%s)" % (mrel, pq(exc, 200))
    return None, "%s has no entry for %s" % (mrel, rel.split("/", 1)[1])


def third_party_listing():
    """third_party/MANIFEST.json's {path: sha256}. Returns (listing, None) or (None, what is wrong, by name)."""
    m, why = read_not_owned_json("third_party/MANIFEST.json")
    if why:
        return None, why
    try:
        listed = {fl["path"]: fl["sha256"] for s in m["sources"] for fl in s["files"]}
        if not all(isinstance(k, str) and isinstance(v, str) for k, v in listed.items()):
            raise TypeError("a path or sha256 that is not text")
    except (KeyError, TypeError) as exc:
        return None, "third_party/MANIFEST.json does not have the form sources[].files[].{path, sha256} (%s: %s)" % (type(exc).__name__, pq(exc, 100))
    return listed, None


def ring_files_problems(auth):
    """What is wrong with the ring's netlist and table against third_party/MANIFEST.json, one text each, by name;
    an empty list when both are there and are the files it lists."""
    listed, why = third_party_listing()
    out = []
    for rel in (auth["ring"]["netlist"]["path"], auth["ring"]["measurements"]["path"]):
        if not os.path.isfile(os.path.join(ROOT, rel)):
            out.append("%s is absent" % rel)
        elif why:
            out.append("%s cannot be checked: %s" % (rel, why))
        elif rel not in listed:
            out.append("%s: third_party/MANIFEST.json has no entry for it" % rel)
        elif sha256(os.path.join(ROOT, rel)) != listed[rel]:
            out.append("%s is not the file third_party/MANIFEST.json lists" % rel)
    return out


def grab(path, pattern, group=1):
    with io.open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    m = re.search(pattern, text, flags=re.M)
    if not m:
        raise ValueError("%s: no line matches %r" % (path, pattern))
    return float(m.group(group))


def lef_layer(path, layer):
    with io.open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    m = re.search(r"^LAYER %s\s*$(.*?)^END %s\s*$" % (re.escape(layer), re.escape(layer)), text, flags=re.M | re.S)
    if not m:
        raise ValueError("%s: no LAYER %s" % (path, layer))
    body = m.group(1)

    def num(p):
        mm = re.search(p, body, flags=re.M)
        if not mm:
            raise ValueError("%s LAYER %s: no %r" % (path, layer, p))
        return float(mm.group(1))
    return {"width": num(r"^\s*WIDTH\s+([0-9.eE+-]+)\s*;"),
            "cpersqdist": num(r"CPERSQDIST\s+([0-9.eE+-]+)\s*;"),
            "edge": num(r"EDGECAPACITANCE\s+([0-9.eE+-]+)\s*;")}


def part_inputs(auth):
    bad = 0
    for kit, ka in sorted(auth["kits"].items()):
        for key, f in sorted(ka["files"].items()):
            live = sha256(pdk(f["path"])) if os.path.isfile(pdk(f["path"])) else None
            man, why = manifest_hash(kit, f["path"])
            if live == f["sha256"] == man:
                continue
            bad += 1
            say("FAIL", "inputs", "%s: authority.json has %s..., %s, the file in the image is %s"
                % (f["path"], f["sha256"][:12], why or ("env/manifests has %s..." % man[:12]), (live[:12] + "...") if live else "absent"))
    for problem in ring_files_problems(auth):
        bad += 1
        say("FAIL", "inputs", problem)
    if not bad:
        say("PASS", "inputs", "every kit file the authority cites (%d) has its manifest hash in the image; the ring's netlist and table are as fetched"
            % sum(len(k["files"]) for k in auth["kits"].values()))

    # the figures authority.json says it read, read again from the files
    e0 = auth["eps0_af_per_um"]["value"]
    sg, sk = auth["kits"]["ihp-sg13g2"], auth["kits"]["sky130A"]
    itf = pdk(sg["files"]["itf_typ"]["path"])
    skm = pdk(sk["files"]["magic_tech"]["path"])
    got, unread = {}, 0

    def take(names, read, stated):
        """Read one figure (or several, from one LEF layer) from a kit file; a file that is absent or does not hold
        the figure is a FAIL by name, and the gate goes on."""
        nonlocal unread
        try:
            vals = read()
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            unread += 1
            say("FAIL", "inputs", "%s: could not be read from the kit's file: %s: %s" % (", ".join(names), type(exc).__name__, pq(exc, 300)))
            return
        for n, v, s in zip(names, vals if isinstance(vals, tuple) else (vals,), stated):
            got[n] = (v, s)
    take(["SG13G2 ox1 THICKNESS"], lambda: grab(itf, r"^DIELECTRIC\s+ox1\s+\{\s*THICKNESS=([0-9.]+)"), [sg["plate"]["inputs_as_read"]["ox1_thickness_um"]])
    take(["SG13G2 ox1 ER"], lambda: grab(itf, r"^DIELECTRIC\s+ox1\s+\{.*ER=([0-9.]+)"), [sg["plate"]["inputs_as_read"]["ox1_er"]])
    take(["SG13G2 Metal1 THICKNESS"], lambda: grab(itf, r"^CONDUCTOR\s+Metal1\s+\{\s*THICKNESS=([0-9.]+)"), [sg["plate"]["inputs_as_read"]["metal1_thickness_um"]])
    take(["SG13G2 Metal1 RPSQ"], lambda: grab(itf, r"^CONDUCTOR\s+Metal1\s+\{.*RPSQ=([0-9.]+)"), [sg["wire_r"]["inputs_as_read"]["rpsq_ohm"]])
    take(["sky130A met2-over-met1 (Magic)"], lambda: grab(skm, r"^\s*defaultoverlap\s+allm2\s+metal2\s+allm1\s+metal1\s+([0-9.]+)"),
         [sk["plate"]["inputs_as_read"]["magic_m2_over_m1_af_per_um2"]])
    take(["sky130A height allm1"], lambda: grab(skm, r"^\s*height\s+allm1\s+([0-9.]+)"), [sk["plate"]["inputs_as_read"]["met1_bottom_um"]])
    take(["sky130A met1 thickness"], lambda: grab(skm, r"^\s*height\s+allm1\s+[0-9.]+\s+([0-9.]+)"), [sk["plate"]["inputs_as_read"]["met1_thickness_um"]])
    take(["sky130A height allm2"], lambda: grab(skm, r"^\s*height\s+allm2\s+([0-9.]+)"), [sk["plate"]["inputs_as_read"]["met2_bottom_um"]])
    take(["sky130A rm1"], lambda: grab(pdk(sk["files"]["rc_typical"]["path"]), r"^\+\s*rm1\s*=\s*([0-9.]+)"), [sk["wire_r"]["inputs_as_read"]["rpsq_ohm"]])
    # the four figures of magic_terms, which the changed-file control's wire lines rest on (the first such line in
    # each file is the default variant's: the lines authority.json names)
    for kit, ka, key in (("SG13G2", sg, "magic_extract"), ("sky130A", sk, "magic_tech")):
        mt = ka["magic_terms"]
        for word, fig in (("defaultareacap", "area_af_per_um2"), ("defaultperimeter", "perimeter_af_per_um")):
            take(["%s %s %s (Magic)" % (kit, word, mt["layer"])],
                 lambda path=pdk(ka["files"][key]["path"]), word=word: grab(path, r"^\s*%s\s+allm1\s+metal1\s+([0-9.]+)\s*$" % word),
                 [mt[fig]])
    for kit, ka, lay in (("ihp-sg13g2", sg, "Metal1"), ("sky130A", sk, "met1")):
        lef = pdk(ka["files"]["tech_lef"]["path"])
        take(["%s LEF %s %s" % (kit, lay, w) for w in ("CPERSQDIST", "EDGECAPACITANCE", "WIDTH")],
             lambda lef=lef, lay=lay: tuple(lef_layer(lef, lay)[k] for k in ("cpersqdist", "edge", "width")),
             [ka["wire_c"]["inputs_as_read"]["cpersqdist_pf_per_um2"], ka["wire_c"]["inputs_as_read"]["edgecapacitance_pf_per_um"],
              ka["rules"][lay]["min_width_um"]])
    wrong = [k for k, (a, b) in got.items() if abs(a - b) > NUMBERS["figures_as_read_relative"] * max(1.0, abs(b))]
    if wrong or unread:
        for k in wrong:
            say("FAIL", "inputs", "%s: the file says %g, authority.json says %g" % (k, got[k][0], got[k][1]))
    else:
        say("PASS", "inputs", "the %d figures authority.json says it read are what the files say" % len(got))

    # the hand arithmetic, redone from the inputs, against the figures stated
    p = sg["plate"]["inputs_as_read"]
    gap = p["ox1_thickness_um"] - p["metal1_thickness_um"]
    plate = e0 * p["ox1_er"] / gap
    misread = e0 * p["ox1_er"] / sg["plate"]["misread_gap_um"]
    r_sg = sg["wire_r"]["inputs_as_read"]["rpsq_ohm"] * sg["structures"]["wire_r"]["length_um"] / sg["rules"]["Metal1"]["min_width_um"]
    r_sk = sk["wire_r"]["inputs_as_read"]["rpsq_ohm"] * sk["structures"]["wire_r"]["length_um"] / sk["rules"]["met1"]["min_width_um"]

    def lefc(ka, lay):
        w, ln = ka["rules"][lay]["min_width_um"], ka["structures"]["wire_c"]["length_um"]
        i = ka["wire_c"]["inputs_as_read"]
        return i["cpersqdist_pf_per_um2"] * 1e6 * w * ln + i["edgecapacitance_pf_per_um"] * 1e6 * 2 * (w + ln)
    q = sk["plate"]["inputs_as_read"]
    sk_gap = q["met2_bottom_um"] - (q["met1_bottom_um"] + q["met1_thickness_um"])
    checks = [("SG13G2 plate, %.4f x %.2f / (%.3f - %.3f)" % (e0, p["ox1_er"], p["ox1_thickness_um"], p["metal1_thickness_um"]), plate, sg["plate"]["hand_af_per_um2"], "aF/um^2"),
              ("SG13G2 plate with the gap misread as %.2f" % sg["plate"]["misread_gap_um"], misread, sg["plate"]["misread_af_per_um2"], "aF/um^2"),
              ("SG13G2 wire R, RPSQ x L / W", r_sg, sg["wire_r"]["hand_ohm"], "ohm"),
              ("SG13G2 wire C from the LEF", lefc(sg, "Metal1"), sg["wire_c"]["hand_af"], "aF"),
              ("sky130A wire R, rm1 x L / W", r_sk, sk["wire_r"]["hand_ohm"], "ohm"),
              ("sky130A wire C from the LEF", lefc(sk, "met1"), sk["wire_c"]["hand_af"], "aF"),
              ("sky130A plate at er 3.9 over the file's own gap %.4f" % sk_gap, e0 * 3.9 / sk_gap, sk["plate"]["sio2_figure_af_per_um2"], "aF/um^2")]
    bad = [c for c in checks if abs(c[1] / c[2] - 1.0) > NUMBERS["hand_arithmetic_relative"]]
    for name, val, stated, unit in checks:
        say("FAIL" if (name, val, stated, unit) in bad else "report", "inputs", "%s = %.4f %s (authority.json: %.4f)" % (name, val, unit, stated))
    if not bad:
        say("PASS", "inputs", "the hand arithmetic, redone from the figures as read, gives each figure authority.json states")
    return {"plate": plate, "misread": misread}


# ------------------------------------------------------------------ the gate's own field solve (SG13G2)

def fs_solve(stack, conductors, workdir, mesh):
    """One FasterCap solve, with authority.json numbers.fastercap_timeout_s."""
    return fieldsolve.solve(stack, conductors, workdir, mesh, timeout=NUMBERS["fastercap_timeout_s"],
                            program=program_path("FasterCap"))


def stack_of(sg):
    s = sg["stack_for_field_solve"]
    return {"ground_y": s["ground_y_um"], "halfwidth": NUMBERS["field_solve_halfwidth_um"],
            "interfaces": [{"y": i["y_um"], "below": i["below_er"], "above": i["above_er"]} for i in s["interfaces"]]}, s


def solve_twice(stack, conductors, key, name, meshes):
    out = []
    for m in (meshes["coarse"], meshes["fine"]):
        r = fs_solve(stack, conductors, os.path.join(WORK, "solve", "%s_m%g" % (name, m)), m)
        out.append(r[key])
    return out


def part_solve(auth, lines):
    sg = auth["kits"]["ihp-sg13g2"]
    stack, s = stack_of(sg)
    er = s["medium_er"]
    w, sp = sg["rules"]["Metal1"]["min_width_um"], sg["rules"]["Metal1"]["min_space_um"]
    m1 = (s["metal1_y0_um"], s["metal1_y1_um"])
    m2 = (s["metal2_y0_um"], s["metal2_y1_um"])
    settle = lines("field_solve_settled_within_percent")
    sc = sg["field_solve_selfcheck"]
    meshes = sc["meshes"]
    line = lines("field_solve_selfcheck_within_percent")
    res = {}
    ok = True

    # self-check 1: a round wire over a plane, which has an exact answer
    cf = sc["closed_form"]
    exact = fieldsolve.wire_over_plane_exact(cf["r_um"], cf["h_um"], cf["er"], auth["eps0_af_per_um"]["value"] * 1e-12) * 1e12
    got = fs_solve({"ground_y": 0.0, "halfwidth": NUMBERS["field_solve_halfwidth_um"], "interfaces": [], "er": cf["er"]},
                           [{"name": "w", "cx": 0.0, "cy": cf["h_um"], "r": cf["r_um"], "er": cf["er"]}],
                           os.path.join(WORK, "solve", "round_m%g" % meshes["fine"]), meshes["fine"])[("w", "0")] * 1e12
    good = within(got, exact, line)
    ok &= good
    say("PASS" if good else "FAIL", "solve", "self-check: a round wire (r %g um, centre %g um over the plane, er %g): FasterCap %.2f aF/um, exact 2 pi eps / arccosh(h/r) %.2f, off %+.2f %% (line %g %%)"
        % (cf["r_um"], cf["h_um"], cf["er"], got, exact, off_pct(got, exact), line))

    # self-check 2: a plate per micron of width, by two widths, against the hand figure
    wa, wb = sc["widths_um"]
    cs = {}
    for wd in (wa, wb):
        conds = [{"name": "top", "x0": -wd / 2, "x1": wd / 2, "y0": m2[0], "y1": m2[1], "er": er},
                 {"name": "bot", "x0": -wd / 2 - sc["lower_margin_um"], "x1": wd / 2 + sc["lower_margin_um"], "y0": m1[0], "y1": m1[1], "er": er}]
        cs[wd] = fs_solve(stack, conds, os.path.join(WORK, "solve", "plate%g_m%g" % (wd, meshes["coarse"])), meshes["coarse"])[("top", "bot")]
    per = (cs[wa] - cs[wb]) / (wa - wb) * 1e12        # F/m per um of width -> aF/um^2
    hand = sg["plate"]["hand_af_per_um2"]
    good = within(per, hand, line)
    ok &= good
    say("PASS" if good else "FAIL", "solve", "self-check: FasterCap's Metal2 plate over Metal1 in the kit's stack, by widths %g and %g um: %.2f aF/um^2; hand %.2f; off %+.2f %% (line %g %%)"
        % (wa, wb, per, hand, off_pct(per, hand), line))

    # the minimum-width wire alone, to ground
    conds = [{"name": "w", "x0": -w / 2, "x1": w / 2, "y0": m1[0], "y1": m1[1], "er": er}]
    c1, c2 = solve_twice(stack, conds, ("w", "0"), "wire", meshes)
    good = within(c1, c2, settle)
    ok &= good
    res["wire_af_per_um"] = c2 * 1e12
    lef = sg["wire_c"]["inputs_as_read"]
    lef_per = lef["cpersqdist_pf_per_um2"] * 1e6 * w + 2 * lef["edgecapacitance_pf_per_um"] * 1e6
    say("PASS" if good else "FAIL", "solve", "minimum Metal1 wire alone: %.2f aF/um to ground (-m %g: %.2f; apart %.2f %%, line %g %%)"
        % (c2 * 1e12, meshes["coarse"], c1 * 1e12, abs(off_pct(c1, c2)), settle))
    say("report", "solve", "the same wire by the tech LEF: %.2f aF/um (%.1f x %.2f + 2 x %.1f), %+.1f %% from the field solve"
        % (lef_per, lef["cpersqdist_pf_per_um2"] * 1e6, w, lef["edgecapacitance_pf_per_um"] * 1e6, off_pct(lef_per, c2 * 1e12)))
    # which of the LEF's terms is low: the field solve's area term from two wide wires, and what is left per edge
    wide = {}
    for wd in sc["widths_um"]:
        conds = [{"name": "w", "x0": -wd / 2, "x1": wd / 2, "y0": m1[0], "y1": m1[1], "er": er}]
        wide[wd] = fs_solve(stack, conds, os.path.join(WORK, "solve", "wide%g_m%g" % (wd, meshes["coarse"])), meshes["coarse"])[("w", "0")] * 1e12
    wa_, wb_ = sc["widths_um"]
    area = (wide[wa_] - wide[wb_]) / (wa_ - wb_)
    edge = (c2 * 1e12 - area * w) / 2.0
    la, le = lef["cpersqdist_pf_per_um2"] * 1e6, lef["edgecapacitance_pf_per_um"] * 1e6
    say("report", "solve", "the LEF's terms beside the field solve's, Metal1 to the substrate: area %.2f against %.2f aF/um^2 (LEF/solve %.3f, from "
        "wires of %g and %g um); per edge of the minimum wire %.2f against %.2f aF/um (LEF/solve %.3f, the solve's wire less its area term, halved)"
        % (la, area, la / area, wa_, wb_, le, edge, le / edge))

    # the coupled pair at minimum spacing
    conds = [{"name": "p", "x0": -sp / 2 - w, "x1": -sp / 2, "y0": m1[0], "y1": m1[1], "er": er},
             {"name": "n", "x0": sp / 2, "x1": sp / 2 + w, "y0": m1[0], "y1": m1[1], "er": er}]
    c1, c2 = solve_twice(stack, conds, ("p", "n"), "pair", meshes)
    good = within(c1, c2, settle)
    ok &= good
    res["pair_af_per_um"] = c2 * 1e12
    say("PASS" if good else "FAIL", "solve", "Metal1 pair, width %g, spacing %g: coupling %.2f aF/um (-m %g: %.2f; apart %.2f %%, line %g %%)"
        % (w, sp, c2 * 1e12, meshes["coarse"], c1 * 1e12, abs(off_pct(c1, c2)), settle))
    rec = sg["pair"].get("gate_writer_measured_af_per_um")
    if rec:
        say("report", "solve", "the gate-writer's own run of this solve gave %.2f aF/um" % rec)
    res["ok"] = ok
    return res


# ------------------------------------------------------------------ the run's draw: the factors and the sizes

def new_seed():
    return int.from_bytes(os.urandom(8), "big")


def draw_factors(rng, kinds, lo, hi, num, den):
    """A factor for each kind, in whole hundredths from lo to hi, any two in a ratio of at least num/den (in whole
    numbers: den x larger >= num x smaller), drawn smallest first, each as randint over every value that leaves room
    for the rest, then shuffled onto the kinds (authority.json draw 'what')."""
    def up(v):                                   # the least whole number of hundredths at least num/den times v
        return -(-v * num // den)

    def room(v, k):                              # whether k more factors fit above v
        for _ in range(k):
            v = up(v)
        return v <= hi
    vals, a = [], lo
    for i in range(len(kinds)):
        b = hi
        while b >= a and not room(b, len(kinds) - 1 - i):
            b -= 1
        if b < a:
            raise ValueError("%d kinds cannot be drawn in a ratio of %d/%d between %d and %d hundredths" % (len(kinds), num, den, lo, hi))
        v = rng.randint(a, b)
        vals.append(v)
        a = up(v)
    rng.shuffle(vals)
    return {k: v / 100.0 for k, v in zip(kinds, vals)}


def draw(auth, seed):
    """The changed-file control's factor for each kind of capacitance figure, and every structure's size, from one
    seed (authority.json 'draw'). Returns {"seed", "factors": {kind: factor}, "sizes": {kit: {structure: microns}}}."""
    rng = random.Random(seed)
    d = auth["draw"]
    if tuple(d["kinds"]) != doubling.KINDS:
        raise ValueError("authority.json draw 'kinds' %s is not doubling.py's %s" % (d["kinds"], list(doubling.KINDS)))
    lo, hi = d["factor_hundredths"]
    factors = draw_factors(rng, d["kinds"], lo, hi, *d["ratio_at_least"])
    sizes = {}
    for kit in sorted(auth["kits"]):
        sizes[kit] = {}
        for name in sorted(auth["kits"][kit]["structures"]):
            a, b = auth["kits"][kit]["structures"][name]["draw_um"]
            sizes[kit][name] = float(rng.randint(a, b))
    return {"seed": seed, "factors": factors, "sizes": sizes}


def wire_ratio(ka, cell, factors):
    """The ratio by which a lone wire's capacitance moves when the file's area and perimeter figures move by their
    kinds' factors, in the kit's file's own terms (authority.json magic_terms): A = area x W x L, P = perimeter x
    2 (W + L); (f_area A + f_perimeter P) / (A + P). Returns (ratio, A in aF, P in aF)."""
    t = ka["magic_terms"]
    st = ka["structures"][cell]
    if st["layer"] != t["layer"]:
        raise ValueError("%s is on %s; the file's terms are for %s" % (cell, st["layer"], t["layer"]))
    w, ln = ka["rules"][st["layer"]]["min_width_um"], st["length_um"]
    a = t["area_af_per_um2"] * w * ln
    p = t["perimeter_af_per_um"] * 2 * (w + ln)
    return (factors["area"] * a + factors["perimeter"] * p) / (a + p), a, p


def drawn_kit(ka, sizes):
    """The kit's authority with the run's sizes in place of the worked example's."""
    k = copy.deepcopy(ka)
    for name, s in sizes.items():
        st = k["structures"][name]
        st["side_um" if st["kind"] in ("plate", "subplate") else "length_um"] = s
    return k


def references(ka):
    """The run's references for a kit, by the authority's own arithmetic on the drawn sizes: the resistance by
    RPSQ x squares, the wire by the LEF's area and edge figures (CPERSQDIST x area + EDGECAPACITANCE x perimeter)."""
    st = ka["structures"]
    lay = st["wire_r"]["layer"]
    w = ka["rules"][lay]["min_width_um"]
    ln = st["wire_c"]["length_um"]
    i = ka["wire_c"]["inputs_as_read"]
    return {"r_ohm": ka["wire_r"]["inputs_as_read"]["rpsq_ohm"] * st["wire_r"]["length_um"] / w,
            "lef_af": i["cpersqdist_pf_per_um2"] * 1e6 * w * ln + i["edgecapacitance_pf_per_um"] * 1e6 * 2 * (w + ln)}


def say_draw(dr, source):
    say("report", "draw", "seed %d (%s); the changed-file control's factors: %s" % (
        dr["seed"], source, ", ".join("%s %.2f" % (k, dr["factors"][k]) for k in doubling.KINDS)))
    for kit, sz in sorted(dr["sizes"].items()):
        say("report", "draw", "%s: %s (um)" % (kit, ", ".join("%s %g" % (n, s) for n, s in sorted(sz.items()))))


# ------------------------------------------------------------------ the parcel's flow

class FlowError(Exception):
    pass


GROUPS = []           # (process group id, what) of every process of the parcel's the gate started (GX8, B.2)
END_WAIT_S = 10       # how long the gate waits for a group it ended to be gone (typed here; README, "numbers typed in the code")


PROC = "/proc"        # where group_members reads the processes (a test gives a directory of its own)


SUBREAPER = []        # [True] once the gate's own process is the reaper of its orphaned descendants (GX10, B.2)


def become_subreaper():
    """Make the gate's process the reaper of its orphaned descendants (Linux prctl PR_SET_CHILD_SUBREAPER = 36): a
    process a flow left that leaves the session (setsid) and whose parent ends is then the gate's child, not the
    container's first process's, and is still found below the gate by its line of parents (GX10, B.2). Returns
    whether it took effect."""
    if not sys.platform.startswith("linux"):
        return False
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(36, 1, 0, 0, 0) != 0:
        return False
    SUBREAPER[:] = [True]
    return True


def group_members(pgid, below=None):
    """The pids, not zombies, whose process group OR session is pgid, or whose line of parents reaches the process
    below (the gate's own, by default; not that process itself), from /proc (Linux); elsewhere, [pgid] if the group
    can be signalled, else []. A flow is started as a session and a group of its own, both with the id pgid: a child
    that leaves the group by setpgid stays in the session and is found by it (GX9, A.1); one that leaves the session
    by setsid is in neither, and is found by descent: while its parent lives, through that parent, and once its parent
    has ended, because the gate is the reaper of its orphaned descendants (become_subreaper; GX10, B.2). The gate runs
    one flow (or one program of its own) at a time, so what is below it when a flow has ended is that flow's. Descent
    is looked at only below the process named, or, by default, below this process once it has made itself the reaper
    (in the gate; not in a test that imports check, whose other children are not a flow's). An entry of /proc that
    cannot be read (the process ended while it was read) is passed over."""
    if not os.path.isdir(os.path.join(PROC, "self")):
        try:
            os.killpg(pgid, 0)
            return [pgid]
        except OSError:
            return []
    if below is None and SUBREAPER:
        below = os.getpid()
    procs = {}
    for d in os.listdir(PROC):
        if not d.isdigit():
            continue
        try:
            with open(os.path.join(PROC, d, "stat"), "rb") as f:
                st = f.read().decode("utf-8", "replace")
            fields = st[st.rindex(")") + 2:].split()          # after the command's name, which may hold spaces
            # fields: 0 state, 1 parent, 2 process group, 3 session
            procs[int(d)] = (fields[0], int(fields[1]), int(fields[2]), int(fields[3]))
        except (OSError, ValueError, IndexError):
            continue
    out = []
    for pid, (state, parent, group, session) in procs.items():
        if state == "Z" or pid == below:
            continue
        mine = group == pgid or session == pgid
        seen = set()
        while not mine and below is not None and parent not in seen:
            if parent == below:
                mine = True
                break
            if parent not in procs:
                break
            seen.add(parent)
            parent = procs[parent][1]
        if mine:
            out.append(pid)
    return sorted(out)


def kill_pid(pid):
    """SIGKILL to one process (a signal to the group does not reach one that left it, GX9, A.1)."""
    try:
        os.kill(pid, 9)
    except OSError:
        pass


def kill_group(pgid):
    """SIGKILL to a process group the gate started; nothing for BELOW (no group: what is below the gate only)."""
    if pgid <= 0:
        return
    try:
        os.killpg(pgid, 9)
    except OSError:
        pass


BELOW = -1            # end_group's id for what is below the gate in no group of a flow's (GX10, B.2)


def end_group(pgid, what):
    """End what is left of a process group or session the gate started, and wait (up to END_WAIT_S) for it to be
    gone. A process left behind is a FAIL line by name (a flow that leaves a process behind has not passed). Returns
    how many there were. Before each signal the processes are found again, by group, session or descent from the
    gate and not a zombie (group_members), and each is signalled by its own pid as well as the group; the rounds are
    0.05 s apart. A kill that fails (a process of another user, one already gone) is passed over: what still runs
    after END_WAIT_S is the second FAIL by name, a process in uninterruptible sleep (state D) among it."""
    left = group_members(pgid)
    if not left:
        return 0
    say("FAIL", "flow", "%s left %d process%s running in its group, its session or below the gate (pid %s); the gate ended %s: a flow "
        "that leaves a process behind has not passed"
        % (what, len(left), "" if len(left) == 1 else "es", ", ".join(str(x) for x in left[:10]),
           "it" if len(left) == 1 else "them"))
    t = time.time()
    while True:
        kill_group(pgid)
        for pid in group_members(pgid):
            kill_pid(pid)
        if not group_members(pgid) or time.time() - t > END_WAIT_S:
            break
        time.sleep(0.05)
    still = group_members(pgid)
    if still:
        say("FAIL", "flow", "%s: %d process%s of its group, its session or below the gate still ran %d s after the gate ended them (pid %s)"
            % (what, len(still), "" if len(still) == 1 else "es", END_WAIT_S, ", ".join(str(x) for x in still[:10])))
    return len(left)


def end_groups():
    """Before the gate's last line, and on a signal that ends the gate: every group the gate started, ended again
    (GX8, B.2; GX9, A.2); then whatever is still below the gate in none of them (a program of the gate's own, as
    FasterCap during a solve; GX10, B.2)."""
    for pgid, what in list(GROUPS):
        end_group(pgid, what)
    end_group(BELOW, "a process below the gate")


ENDING = (getattr(signal, "SIGTERM", None), getattr(signal, "SIGHUP", None), getattr(signal, "SIGINT", None))
ENDING = tuple(s for s in ENDING if s is not None)


def on_ending_signal(signum, frame):
    """SIGTERM, SIGHUP or SIGINT to the gate (GX9, A.2): every group it started is ended as closing() ends them, no
    verdict line is printed, and the gate exits 128 + the signal's number (never 0)."""
    try:
        sys.stdout.flush()
        end_groups()
        sys.stdout.flush()
    finally:
        os._exit(128 + signum)


def catch_ending_signals():
    for s in ENDING:
        signal.signal(s, on_ending_signal)


DEFAULTED = ENDING + tuple(s for s in (getattr(signal, "SIGQUIT", None),) if s is not None)


def unblock_ending_signals():
    """In a flow's process, before it runs: the ending signals and SIGQUIT are set to their default actions (an
    ignored disposition, as SIGQUIT under env/run, is otherwise passed on through exec; GX10, B.1), and the signals
    the gate blocked around its start are unblocked."""
    for s in DEFAULTED:
        signal.signal(s, signal.SIG_DFL)
    if hasattr(signal, "pthread_sigmask"):
        signal.pthread_sigmask(signal.SIG_UNBLOCK, ENDING)


def run_part_process(script, args, workdir, out_name, timeout=None):
    """Run one of the parcel's scripts as its own process, in a fresh directory. Its standard output and error go to
    a log file the gate never parses; the gate reads only the one file it named. Returns that file's path. The
    timeout is authority.json numbers.flow_process_timeout_s unless the caller gives its own (the ring's)."""
    if timeout is None:
        timeout = NUMBERS["flow_process_timeout_s"]
    if os.path.isdir(workdir):
        shutil.rmtree(workdir)
    os.makedirs(workdir)
    out = os.path.join(workdir, out_name)
    log = os.path.join(workdir, "process.log")
    what = "%s %s" % (os.path.basename(script), args[0])
    with open(log, "wb") as lf:
        # its own process group (a new session whose id is its pid): whatever it starts and leaves running is ended
        # when it returns or meets its limit, and again before the gate's last line (GX8, B.2)
        # the ending signals are blocked from before the start until the group is recorded, so a signal cannot land
        # between them (it is taken, and the group ended, once they are unblocked); the flow unblocks them itself
        # before it runs (GX9, A.2)
        masked = hasattr(signal, "pthread_sigmask")
        if masked:
            signal.pthread_sigmask(signal.SIG_BLOCK, ENDING)
        try:
            p = subprocess.Popen([sys.executable, "-I", "-B", script] + args, cwd=workdir, stdin=subprocess.DEVNULL,
                                 stdout=lf, stderr=subprocess.STDOUT, start_new_session=True,
                                 preexec_fn=unblock_ending_signals if masked else None)
            GROUPS.append((p.pid, what))
        finally:
            if masked:
                signal.pthread_sigmask(signal.SIG_UNBLOCK, ENDING)
        try:
            p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            end_group(p.pid, what)
            raise FlowError("%s did not finish in %d s" % (what, timeout))
    if end_group(p.pid, what):
        raise FlowError("%s left processes running after it returned; the gate ended them" % what)
    if p.returncode != 0:
        raise FlowError("%s %s exited %d (its log: %s)" % (os.path.basename(script), args[0], p.returncode, os.path.relpath(log, ROOT)))
    if not os.path.isfile(out):
        raise FlowError("%s %s did not write %s" % (os.path.basename(script), args[0], out_name))
    return out


def need_keys(obj, keys, where):
    if not isinstance(obj, dict) or sorted(obj) != sorted(keys):
        raise strict.Refused("%s must be an object with exactly the keys %s; it has %s"
                             % (where, sorted(keys), pq(sorted(obj), 200) if isinstance(obj, dict) else type(obj).__name__))
    for k in keys:
        if not isinstance(obj[k], str) or not obj[k].strip():
            raise strict.Refused("%s: '%s' must be non-empty text" % (where, pq(k)))


NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.+-]{0,39}")


def plain_name(x, what):
    if not NAME.fullmatch(x) or ".." in x:          # fullmatch: '$' would let a final newline through (WX 9)
        raise strict.Refused("%s '%s' is not a plain name (letters, digits, _ . + -, at most 40, no '..')" % (what, pq(x, 60)))


def read_offers(path):
    data = strict.load_json(path)
    if not isinstance(data, dict) or sorted(data) != ["not_offered", "offers"] \
            or not isinstance(data["offers"], list) or not isinstance(data["not_offered"], list):
        raise strict.Refused("%s must hold exactly 'offers' and 'not_offered', each a list" % path)
    offers, absent, seen = {}, {}, set()
    for o in data["offers"]:
        need_keys(o, ["extractor", "kit", "version"], "an offer")
        plain_name(o["extractor"], "an extractor's name")
        plain_name(o["kit"], "a kit's name")
        if len(o["version"]) > 80 or not o["version"].isprintable():
            raise strict.Refused("a version must be printable text of at most 80 characters: '%s'" % pq(o["version"]))
        k = (o["extractor"], o["kit"])
        if k in seen:
            raise strict.Refused("%s names %s on %s twice" % (path, k[0], k[1]))
        seen.add(k)
        offers[k] = o["version"]
    for o in data["not_offered"]:
        need_keys(o, ["extractor", "kit", "reason"], "a not_offered record")
        plain_name(o["extractor"], "an extractor's name")
        plain_name(o["kit"], "a kit's name")
        if len(o["reason"]) > 300 or not o["reason"].isprintable():
            raise strict.Refused("a reason must be printable text of at most 300 characters: '%s'" % pq(o["reason"]))
        k = (o["extractor"], o["kit"])
        if k in seen:
            raise strict.Refused("%s names %s on %s twice" % (path, k[0], k[1]))
        seen.add(k)
        absent[k] = o["reason"]
    return offers, absent


def call_extract(flow, ext, kit, gds, cell, ka, replace=None):
    """The flow extracts one structure into a netlist the gate names; the gate reads it against the allow-list."""
    wd = os.path.join(WORK, "extract", "%s__%s__%s%s" % (ext, kit, cell, "__doubled" if replace else ""))
    args = ["extract", ext, kit, gds, cell, "out.spice"]
    if replace:
        os.makedirs(WORK, exist_ok=True)
        rj = os.path.join(WORK, "replace_%s__%s.json" % (ext, kit))
        with io.open(rj, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"replace": replace}, f, indent=1)
        args.append(rj)
    out = run_part_process(flow, args, wd, "out.spice")
    net = strict.read_rc_netlist(out, cell, PORTS[ka["structures"][cell]["kind"]],
                                 max_bytes=NUMBERS["netlist_max_bytes"], max_lines=NUMBERS["netlist_max_lines"])
    return net["C"], net["R"]


def cap(cs, a, b):
    k = tuple(sorted((a, b)))
    if k not in cs:
        raise ValueError("no capacitance between '%s' and '%s' in the flow's result (it has %s)" % (a, b, pq(sorted(cs), 200)))
    return cs[k]


def total(cs, a):
    hits = [v for k, v in cs.items() if a in k and k[0] != k[1]]
    if not hits:
        raise ValueError("no capacitance on net '%s' in the flow's result (it has %s)" % (a, pq(sorted(cs), 200)))
    return sum(hits)


def per_area(c1, c2, auth_kit, large="plate_large", small="plate_small"):
    """Per area, aF/um^2, from two squares' capacitances in farads (the plates' top-bot, or the Metal1 squares'
    to the substrate with large="sub_large", small="sub_small")."""
    s1, s2 = auth_kit["structures"][large]["side_um"], auth_kit["structures"][small]["side_um"]
    # C(s) = a s^2 + 4 p s for an upper square of side s inside a wider lower plate; two sizes give a
    return (c1 * s2 - c2 * s1) / (s1 * s1 * s2 - s2 * s2 * s1) * 1e18


def held_file(ka, path):
    """Whether path is one of the kit's own extraction files the authority holds a hash for. Returns
    (sha256 the authority holds, or None, and why not)."""
    for key in ka.get("extraction_files", []):
        f = ka["files"][key]
        if os.path.normpath(os.path.abspath(path)) == os.path.normpath(pdk(f["path"])):
            return f["sha256"], ""
    return None, "not one of the kit's files whose hash the gate holds (%s)" % (
        ", ".join(pdk(ka["files"][k]["path"]) for k in ka.get("extraction_files", [])) or "none")


def figures(got):
    """The figures the gate takes from one extraction of the seven structures, by its own arithmetic.
    Raises ValueError, by name, for a figure that is not there."""
    c1, c2 = cap(got["plate_large"][0], "top", "bot"), cap(got["plate_small"][0], "top", "bot")
    rr = strict.effective_r(got["wire_r"][1], "a", "b", max_nodes=NUMBERS["netlist_max_nodes"])
    if rr is None:
        raise ValueError("the netlist of wire_r has no resistor path between 'a' and 'b'")
    return {"c1": c1, "c2": c2, "r": rr, "rc": sum(got["wire_r"][0].values()), "w": total(got["wire_c"][0], "w"),
            "pair": cap(got["pair"][0], "n", "p"), "pair_gnd": total(got["pair"][0], "p") - cap(got["pair"][0], "n", "p"),
            "s1": total(got["sub_large"][0], "top"), "s2": total(got["sub_small"][0], "top"), "side": cap(got["side"][0], "top", "bot")}


def run_pair(flow, ext, kit, ka, gds, claimed, lines, hand, solved, factors):
    """All checks on one extractor and kit; ka is the kit's authority with the run's drawn sizes. A pair claimed in
    passed.json gets PASS and FAIL lines; a pair offered and not claimed gets the same checks as report lines,
    whatever is wrong with it (a refused netlist, a missing value, a file the gate holds no hash for, a failed
    control): it is then 'not passed', and only a claim of it could fail the gate. Returns (result, missed checks,
    failed gate controls)."""
    mark = (lambda good: "PASS" if good else "FAIL") if claimed else (lambda good: "report")
    who = "%s on %s" % (ext, kit)
    tag = "" if claimed else " [not claimed in passed.json]"
    st = ka["structures"]
    got = {}
    for cell in STRUCTS:
        try:
            got[cell] = call_extract(flow, ext, kit, gds, cell, ka)
        except (FlowError, strict.Refused) as exc:
            say(mark(False), "extract", "%s, %s%s: refused: %s" % (who, cell, tag, pq(exc, 400)))
            return "not passed", ["the flow"], 1
    missed = []
    try:
        fig = figures(got)
    except ValueError as exc:
        say(mark(False), "extract", "%s%s: %s" % (who, tag, pq(exc, 400)))
        return "not passed", ["the flow"], 1
    gate_fail = 0
    a = per_area(fig["c1"], fig["c2"], ka)
    # a per area of zero or below is not a figure of a plate or of a square over the substrate: refused by name
    # (GX7, F7; WX6 finding 9), on the plates and on the Metal1 squares; the pair then cannot pass, and the gate goes
    # on to (b), (c), (d) and the control, which say what else is wrong (the control's own lines refuse it again)
    sa = per_area(fig["s1"], fig["s2"], ka, "sub_large", "sub_small")
    refused_area = set()
    for key, what, v, large, small, name in (("plate", "the plates' per area (Metal2 over Metal1, top-bot)", a, "plate_large", "plate_small", "(a) plate"),
                                             ("square", "the Metal1 squares' per area to the substrate", sa, "sub_large", "sub_small", "Metal1 squares")):
        if not (v > 0 and math.isfinite(v)):
            refused_area.add(key)
            missed.append("%s: per area not above zero" % name)
            say(mark(False), "extract", "%s%s: %s is %.4g aF/um^2 from the %g and %g um squares: not above zero and finite, which no plate has; refused"
                % (who, tag, what, v, st[large]["side_um"], st[small]["side_um"]))
    rr, cw, cc = fig["r"], fig["w"], fig["pair"]
    ref = references(ka)
    pl = lines("plate_within_percent")
    s1, s2 = st["plate_large"]["side_um"], st["plate_small"]["side_um"]
    if "plate" in refused_area:
        pass                                         # refused above, by name; no ratio of it is printed
    elif ka["plate"]["has_line"]:
        h = ka["plate"]["hand_af_per_um2"]
        good = within(a, h, pl)
        if not good:
            missed.append("(a) plate")
        say(mark(good), "extract", "%s (a) plate%s: %.2f aF/um^2 from the %g and %g um squares (the %g um square alone, fringe in: %.2f); hand %.2f; ratio %.3f, off %+.1f %% (line %g %%)"
            % (who, tag, a, s1, s2, s1, fig["c1"] * 1e18 / s1 ** 2, h, a / h, off_pct(a, h), pl))
        m = ka["plate"]["misread_af_per_um2"]
        bad_ok = within(a, m, pl)
        if good:
            # the plan's first control: a figure that meets the right stack must miss the misread one
            if bad_ok:
                gate_fail += 1
            say(mark(not bad_ok), "extract", "%s control%s: the same comparison against the misread gap's %.2f: off %+.1f %%, %s"
                % (who, tag, m, off_pct(a, m), "within the line: the comparison cannot tell a wrong stack from a right one" if bad_ok else "outside the line, as it must"))
        else:
            say("report", "extract", "%s control: against the misread gap's %.2f the plate is off %+.1f %% (%s the line)"
                % (who, m, off_pct(a, m), "within" if bad_ok else "outside"))
        if ext == "magic":
            say("report", "extract", "%s: Magic's plate is %.3f times the hand figure at the pinned version (the '100x' of 2026 %s)"
                % (who, a / h, "is seen" if a / h > 10 or a / h < 0.1 else "is not seen"))
    else:
        f, s39 = ka["plate"]["file_figure_af_per_um2"], ka["plate"]["sio2_figure_af_per_um2"]
        say("report", "extract", "%s (a) plate, no line (no permittivity in the kit's files): %.2f aF/um^2 from the %g and %g um squares; the Magic file's own figure %.2f (ratio %.3f); er 3.9 over its gap %.2f (ratio %.3f)"
            % (who, a, s1, s2, f, a / f, s39, a / s39))
    rl = lines("resistance_within_percent")
    hr = ref["r_ohm"]
    good = within(rr, hr, rl)
    if not good:
        missed.append("(b) resistance")
    say(mark(good), "extract", "%s (b) wire R%s: %.2f ohm over %g um; hand %.2f (RPSQ x squares); off %+.1f %% (line %g %%)"
        % (who, tag, rr, st["wire_r"]["length_um"], hr, off_pct(rr, hr), rl))
    hc = ref["lef_af"]
    ln = st["wire_c"]["length_um"]
    against = lines.wire_against(kit)                # spec/targets.json pass_lines.X.wire_against_by_kit
    if against == "field_solve":
        wl = lines("coupling_within_percent")
        if solved.get("ok") and solved.get("wire_af_per_um"):
            fsw = solved["wire_af_per_um"] * ln
            good = within(cw * 1e18, fsw, wl)
            if not good:
                missed.append("(c) wire C")
            say(mark(good), "extract", "%s (c) minimum wire C%s: %.1f aF over %g um; the gate's field solve: %.1f (ends left out); off %+.1f %% (line %g %%)"
                % (who, tag, cw * 1e18, ln, fsw, off_pct(cw * 1e18, fsw), wl))
        else:
            missed.append("(c) wire C (no field solve)")
            say(mark(False), "extract", "%s (c) minimum wire C%s: %.1f aF; not checked, because %s" % (
                who, tag, cw * 1e18, "the gate's field solve did not settle" if solved else "the part 'solve' was not run"))
        say("report", "extract", "%s (c) the technology LEF's figure for the same wire: %.1f aF; extractor / LEF = %.3f; no line"
            % (who, hc, cw * 1e18 / hc))
    else:
        wl = lines("wire_within_percent")
        good = within(cw * 1e18, hc, wl)
        if not good:
            missed.append("(c) wire C")
        say(mark(good), "extract", "%s (c) minimum wire C%s: %.1f aF over %g um; the kit's technology LEF: %.1f; off %+.1f %% (line %g %%)"
            % (who, tag, cw * 1e18, ln, hc, off_pct(cw * 1e18, hc), wl))
    coupling_checked = False
    if ka["pair"]["has_line"]:
        if solved.get("ok") and solved.get("pair_af_per_um"):
            cl = lines("coupling_within_percent")
            fs = solved["pair_af_per_um"] * st["pair"]["length_um"]
            good = within(cc * 1e18, fs, cl)
            coupling_checked = True
            if not good:
                missed.append("(d) coupling")
            say(mark(good), "extract", "%s (d) pair coupling%s: %.1f aF over %g um; field solve %.1f; off %+.1f %% (line %g %%)"
                % (who, tag, cc * 1e18, st["pair"]["length_um"], fs, off_pct(cc * 1e18, fs), cl))
        else:
            say("report", "extract", "%s (d) pair coupling: %.1f aF; unchecked, because %s" % (
                who, cc * 1e18, "the gate's field solve did not settle" if solved else "the part 'solve' was not run"))
    else:
        say("report", "extract", "%s (d) pair coupling: %.1f aF over %g um; unchecked: %s" % (who, cc * 1e18, st["pair"]["length_um"], ka["pair"]["why_unchecked"].split(".")[0]))

    # the plan's second control: the kit's own extraction files, copied with every capacitance figure times the
    # run's factor for its kind; every structure extracted again with the copies
    dl = lines("doubled_ratio_within_percent")

    class Stops(Exception):
        """The control cannot go on; the text says why, by its true cause (GX7, F6)."""

    def stage(why, fn, *a, **k):
        """Run one step of the control. What the flow, its netlists or its files.json can raise becomes Stops with
        the cause named; an error of any other kind is the gate's own and is let through to the handler below."""
        try:
            return fn(*a, **k)
        except (FlowError, strict.Refused) as exc:
            raise Stops("%s: the flow was refused: %s" % (why, pq(exc, 400)))
        except doubling.CannotDouble as exc:
            raise Stops("%s: %s" % (why, pq(exc, 400)))
        except ValueError as exc:            # figures() and cap(): a figure the flow's netlist does not give, by name
            raise Stops("%s: %s" % (why, pq(exc, 400)))
        except OSError as exc:
            raise Stops("%s: a file could not be read or written: %s: %s" % (why, type(exc).__name__, pq(exc, 300)))
    try:
        fj = stage("the flow's list of extraction files (files.json)", lambda: strict.load_json(
            run_part_process(flow, ["files", ext, kit, "files.json"], os.path.join(WORK, "files", "%s__%s" % (ext, kit)), "files.json")))
        if not isinstance(fj, dict) or sorted(fj) != ["extraction_files"] or not isinstance(fj["extraction_files"], list) \
                or not all(isinstance(x, str) and os.path.isabs(x) and os.path.isfile(x) for x in fj["extraction_files"]):
            raise Stops("the flow's list of extraction files (files.json): it must hold exactly 'extraction_files', a list of absolute paths of existing files")
        files = fj["extraction_files"]
        if not files:
            raise Stops("the flow's list of extraction files (files.json): the flow names no extraction file")
        if len(set(os.path.basename(x) for x in files)) != len(files):
            raise Stops("the flow's list of extraction files (files.json): two extraction files share a name")
        foreign = []
        for src in files:
            want, why = held_file(ka, src)
            if want is None:
                foreign.append(src)
                say(mark(False), "extract", "%s%s: extraction file %s is %s" % (who, tag, pq(src, 160), why))
                continue
            now = stage("the kit's extraction file %s" % pq(src, 160), sha256, src)
            if now != want:
                foreign.append(src)
                say(mark(False), "extract", "%s%s: extraction file %s is not as pinned now (sha256 %s..., the authority's %s...)"
                    % (who, tag, pq(src, 160), now[:12], want[:12]))
            else:
                say("report", "extract", "%s: extraction file %s, the kit's own (sha256 %s..., as the authority and env/manifests hold it)"
                    % (who, pq(src, 160), want[:12]))
        if foreign:
            missed.append("extraction file not the kit's own")
            say("report", "extract", "%s: the changed-file control is not run: a pair whose extraction files are not the kit's own cannot pass" % who)
            raise _NoControl()

        def copies(name, fk):
            repl, counts = {}, {}
            ddir = os.path.join(WORK, name, "%s__%s" % (ext, kit))
            if os.path.isdir(ddir):
                shutil.rmtree(ddir)
            os.makedirs(ddir)
            for src in files:
                dst = os.path.join(ddir, os.path.basename(src))
                for k, v in doubling.scale_file(src, dst, fk).items():
                    counts[k] = counts.get(k, 0) + v
                repl[src] = dst
            return repl, counts
        repl, counts = stage("the gate's changed copy of the extraction files", copies, "changed", factors)
        say("report", "extract", "%s control: every capacitance figure in %s times its kind's factor: %s"
            % (who, pq(", ".join(os.path.basename(x) for x in files), 200),
               "; ".join("%s %.2f (%s)" % (kd, factors[kd], ", ".join("%d %s" % (v, w) for w, v in sorted(counts.items()) if doubling.KIND_OF[w] == kd) or "none")
                         for kd in doubling.KINDS)))
        chg = {}
        for cell in STRUCTS:
            chg[cell] = stage("%s extracted with the changed copies" % cell, call_extract, flow, ext, kit, gds, cell, ka, replace=repl)
        f2 = stage("the figures of the extraction with the changed copies", figures, chg)
        # a second copy, every kind as in the first but the sideoverlap kind at 1, for the side structure only: Magic
        # 8.3.706 spreads the sideoverlap fringe by a rule that also reads the overlap kind's figure (GX6's probe), so
        # the side moves by the sideoverlap kind's factor only beside a copy whose overlap kind is the same
        repl_b = stage("the gate's second copy (the sideoverlap kind at 1)", copies, "changed_b", dict(factors, sideoverlap=1.0))[0]
        side_b = stage("side extracted with the second copy", lambda: cap(call_extract(flow, ext, kit, gds, "side", ka, replace=repl_b)[0], "top", "bot"))

        def held(what, before, after, want, why, than="before"):
            """One line of the control: after / before must be want within the line. A figure not above zero and
            finite, before or after (a structure with no capacitance at all, or a per area of zero or below), has no ratio:
            a FAIL line that says so by name (GX7, F6 and F7), and the control goes on to its other lines."""
            for which, v in (("before" if than == "before" else "of the second copy", before), ("with the changed copies", after)):
                if not (v > 0 and math.isfinite(v)):
                    say(mark(False), "extract", "%s control%s: %s: the figure %s is %.4g, not above zero and finite (no capacitance, or a per area of zero or below), so no ratio can be taken (%s)"
                        % (who, tag, what, which, v, why))
                    return 1
            ratio = after / before
            good = within(ratio, want, dl)
            say(mark(good), "extract", "%s control%s: %s, %.3f times %s (%s: must be that within %g %%)"
                % (who, tag, what, ratio, than, why, dl))
            return 0 if good else 1
        # the plate per area (two squares' top-bot, the edge taken out) is the overlap kind's figure
        ad = per_area(f2["c1"], f2["c2"], ka)
        gate_fail += held("plate per area %.2f aF/um^2" % ad, a, ad, factors["overlap"], "the overlap kind's %.2f" % factors["overlap"])
        # the upper strip beside the lower plate meets it only by the fringe from its edge: the sideoverlap kind
        gate_fail += held("side, top-bot %.1f aF" % (f2["side"] * 1e18), side_b, f2["side"], factors["sideoverlap"],
                          "the sideoverlap kind's %.2f" % factors["sideoverlap"], than="the second copy's %.1f aF" % (side_b * 1e18))
        say("report", "extract", "%s control: side, top-bot %.3f times before with every kind changed, %.3f with the sideoverlap kind at 1; no line"
            % (who, f2["side"] / fig["side"], side_b / fig["side"]))
        # a Metal1 square over the substrate, per area (two squares, the edge taken out): the area kind
        sd = per_area(f2["s1"], f2["s2"], ka, "sub_large", "sub_small")
        gate_fail += held("Metal1 square to the substrate per area %.2f aF/um^2" % sd, sa, sd, factors["area"], "the area kind's %.2f" % factors["area"])
        # the pair's coupling is the sidewall kind's figure
        gate_fail += held("pair, coupling p-n %.1f aF" % (f2["pair"] * 1e18), fig["pair"], f2["pair"], factors["sidewall"],
                          "the sidewall kind's %.2f" % factors["sidewall"])
        # a lone wire is the area kind's figure and the perimeter kind's, in the file's own terms
        for key, cell, name in (("w", "wire_c", "wire_c, capacitance on w"), ("rc", "wire_r", "wire_r, its capacitance")):
            want, ta, tp = wire_ratio(ka, cell, factors)
            gate_fail += held("%s %.1f aF" % (name, f2[key] * 1e18), fig[key], f2[key], want,
                              "expected %.3f = (%.2f x %.1f + %.2f x %.1f) / %.1f, the area and perimeter kinds' factors on the file's own terms for this wire"
                              % (want, factors["area"], ta, factors["perimeter"], tp, ta + tp))
        gate_fail += held("wire_r, resistance a-b %.3f ohm" % f2["r"], rr, f2["r"], 1.0, "the file's resistances are unchanged, so 1")
        if fig["pair_gnd"] > 0 and f2["pair_gnd"] > 0:
            say("report", "extract", "%s control: pair, p to everything but n, %.3f times before (a lone wire's terms would give %.3f); no line (Magic 8.3.706 shields the facing edges' fringe by a rule of its own, which does not follow the file's terms)"
                % (who, f2["pair_gnd"] / fig["pair_gnd"], wire_ratio(ka, "pair", factors)[0]))
    except _NoControl:
        pass
    except Stops as exc:
        gate_fail += 1
        say(mark(False), "extract", "%s control%s: the control could not go on: %s" % (who, tag, exc))
    except Exception as exc:
        # not the flow's: an error in the gate's own arithmetic or code, named as such, a FAIL whether or not the pair
        # is claimed (a fault of the gate's must not pass as a report)
        gate_fail += 1
        say("FAIL", "extract", "%s control%s: an error the gate does not expect, in its own control (the gate's fault, not the flow's): %s: %s"
            % (who, tag, type(exc).__name__, pq(exc, 400)))
    if missed or gate_fail:
        result = "not passed"
    elif coupling_checked:
        result = "passed"
    else:
        result = "passed, coupling unchecked"
    return result, missed, gate_fail


class _NoControl(Exception):
    pass


def check_expected(auth, offers, absent, claims=()):
    """Every pair the authority expects is offered, or declared not offered with a reason; a pair the plan asks for
    (must_be_run) must be offered."""
    for ep in auth["expected_pairs"]:
        k = (ep["extractor"], ep["kit"])
        if k in offers:
            continue
        if ep["must_be_run"]:
            say("FAIL", "extract", "%s on %s is not offered, and the plan asks for it: %s" % (k[0], k[1], ep["why"]))
        elif k in absent:
            say("report", "extract", "%s on %s: not offered by the flow: %s" % (k[0], k[1], pq(absent[k], 300)))
        else:
            say("FAIL", "extract", "%s on %s is neither offered nor declared absent with a reason (not_offered)" % k)


def write_layouts(auth, dr):
    """The run's structures, drawn into build/gateX/layout/<kit>.gds before any process of the parcel's exists.
    Returns ({kit: gds path}, {kit: the kit's authority with the drawn sizes})."""
    gds, kits = {}, {}
    d = os.path.join(WORK, "layout")
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(d)
    for kit, ka in sorted(auth["kits"].items()):
        kits[kit] = drawn_kit(ka, dr["sizes"][kit])
        gds[kit] = os.path.join(d, kit + ".gds")
        layout.write_gds(kits[kit], gds[kit])
    return gds, kits


def part_extract(auth, lines, flow_path, claims, hand, solved, gds, kits, factors):
    results = {}
    flow = flow_path
    if not os.path.isfile(flow):
        say("FAIL", "extract", "there is no flow at %s" % os.path.relpath(flow, ROOT))
        return results, None
    try:
        offers_v, absent = read_offers(run_part_process(flow, ["offers", "offers.json"], os.path.join(WORK, "offers"), "offers.json"))
    except (FlowError, strict.Refused) as exc:
        say("FAIL", "extract", "the flow's offers: %s" % pq(exc, 400))
        return results, None
    offers = list(offers_v)
    check_expected(auth, offers, absent)
    for ext, kit in offers:
        claimed = (ext, kit) in claims
        if kit not in kits:
            say("FAIL" if claimed else "report", "extract", "%s on %s: the gate has no structures for kit %s" % (ext, kit, kit))
            continue
        ver = offers_v[(ext, kit)]
        say("report", "extract", "%s on %s: version as the flow gives it (the flow's word): %s" % (ext, kit, ver))
        result, missed, _ = run_pair(flow, ext, kit, kits[kit], gds[kit], claimed, lines, hand, solved, factors)
        results[(ext, kit)] = {"result": result, "version": ver, "missed": missed}
        say("report", "extract", "result %s on %s: %s%s" % (ext, kit, result, (" (missed: %s)" % ", ".join(missed)) if missed else ""))
    return results, flow


# ------------------------------------------------------------------ calib/passed.json

def part_passed(passed_path, results):
    rel = os.path.relpath(passed_path, ROOT).replace(os.sep, "/")
    try:
        strict.load_json(passed_path)          # a repeated key would let two readers see two different files
        records = extractors._records(passed_path)
    except strict.Refused as exc:
        say("FAIL", "passed", "%s refused: %s" % (rel, pq(exc, 400)))
        return
    except extractors.ExtractorRefused as exc:
        say("FAIL", "passed", "%s cannot be read by spec/extractors.py: %s" % (rel, pq(exc, 400)))
        return
    records = records or []
    bad = 0
    found = {k: v for k, v in results.items() if v["result"] != "not passed"}
    for rec in records:
        k = (rec["extractor"], rec["kit"])
        gate = ("'%s' (missed: %s)" % (results[k]["result"], ", ".join(results[k]["missed"]) or "the gate's own controls")) \
            if k in results else "nothing (the flow does not offer it)"
        if k not in found:
            bad += 1
            say("FAIL", "passed", "%s claims '%s' for %s on %s; the gate found %s: the file claims more than the gate printed"
                % (rel, pq(rec["result"]), pq(k[0]), pq(k[1]), gate))
        elif rec["result"] != found[k]["result"]:
            bad += 1
            more = rec["result"] == "passed"
            say("FAIL", "passed", "%s claims '%s' for %s on %s; the gate found '%s': the file claims %s than the gate printed"
                % (rel, pq(rec["result"]), pq(k[0]), pq(k[1]), found[k]["result"], "more" if more else "less"))
        elif rec["version"] != found[k]["version"]:
            bad += 1
            say("FAIL", "passed", "%s gives %s on %s version '%s'; the flow reports '%s'" % (rel, pq(k[0]), pq(k[1]), pq(rec["version"]), found[k]["version"]))
    have = {(r["extractor"], r["kit"]) for r in records}
    for k, v in sorted(found.items()):
        if k not in have:
            bad += 1
            say("FAIL", "passed", "the gate found %s on %s '%s' and %s has no record of it: the file must hold what the gate found"
                % (k[0], k[1], v["result"], rel))
    if not found:
        bad += 1
        say("FAIL", "passed", "no extractor reached a passing result on any kit: the parcel has given D13 nothing to use")
    if not bad:
        say("PASS", "passed", "%s holds exactly what the gate found: %s" % (rel, "; ".join("%s on %s: %s" % (k[0], k[1], v["result"]) for k, v in sorted(found.items()))))


# ------------------------------------------------------------------ the ring

def measured_fit(auth):
    path = os.path.join(ROOT, auth["ring"]["measurements"]["path"])
    with io.open(path, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["clksel2"].strip() == "0" and r["ring"].startswith("inv2x")]
    taps = {}
    for r in rows:
        taps.setdefault(int(r["ring"][5:]), []).append(1.0 / float(r["f_ring_Hz"]))
    xs = [int(r["ring"][5:]) for r in rows]
    ys = [1e9 / float(r["f_ring_Hz"]) for r in rows]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    icpt = my - slope * mx
    res = [y - (icpt + slope * x) for x, y in zip(xs, ys)]
    clks = {}
    for r in rows:
        clks[int(r["ring"][5:])] = int(r["clksel"])
    return {k: sum(v) / len(v) for k, v in taps.items()}, slope, icpt, min(res), max(res), n, clks


def read_prediction(ring_path, taps):
    """The parcel's predicted periods, read strictly. Returns ({taps: seconds}, sha256 of the file as written)."""
    path = run_part_process(ring_path, ["predict", "predicted.json"], os.path.join(WORK, "ring_predict"), "predicted.json",
                            timeout=NUMBERS["ring_process_timeout_s"])
    pj = strict.load_json(path)
    if not isinstance(pj, dict) or sorted(pj) != ["periods_s"] or not isinstance(pj["periods_s"], dict):
        raise strict.Refused("predicted.json must hold exactly 'periods_s', an object of tap length to seconds")
    want = sorted(str(t) for t in taps)
    if sorted(pj["periods_s"]) != want:
        raise strict.Refused("periods_s must give exactly the %d measured tap lengths %s; it gives %s"
                             % (len(want), ",".join(str(t) for t in sorted(taps)), pq(",".join(sorted(pj["periods_s"], key=lambda x: (len(x), x))), 200)))
    pred = {}
    for k, v in pj["periods_s"].items():
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not (0 < v < 1e-6):
            raise strict.Refused("periods_s['%s'] = %s is not a period in seconds" % (pq(k), pq(repr(v))))
        pred[int(k)] = float(v)
    return pred, sha256(path)


TIE = os.path.join(HERE, "controls", "tie.json")


def read_tie():
    """The kept tie, read once at the gate's start, before any process of the parcel's exists."""
    if not os.path.isfile(TIE):
        return None, "no kept tie in calib/gate/controls/tie.json"
    try:
        rec = strict.load_json(TIE)
        for k in ("netlist_sha256", "prediction_sha256", "stages", "simulated_s", "predicted_s"):
            if k not in rec:
                raise strict.Refused("it has no '%s'" % k)
        return rec, ""
    except strict.Refused as exc:
        return None, "calib/gate/controls/tie.json refused: %s" % pq(exc, 200)


def read_ring(auth):
    """The ring's table and netlist, read once at the gate's start, before any process of the parcel's exists
    (WX, finding 5): the measured fit and the netlist's sha256, kept in memory for part_ring. A table that is absent
    or cannot be read gives, in place of the fit, the text of what is wrong; an absent netlist gives None (part
    'inputs' fails each by name; the ring part reports it)."""
    ra = auth["ring"]
    tpath = os.path.join(ROOT, ra["measurements"]["path"])
    if not os.path.isfile(tpath):
        fit = "%s is absent" % ra["measurements"]["path"]
    else:
        try:
            fit = measured_fit(auth)
        except (OSError, UnicodeDecodeError, KeyError, ValueError, ZeroDivisionError, csv.Error) as exc:
            fit = "%s cannot be read as the measured table (%s: %s)" % (ra["measurements"]["path"], type(exc).__name__, pq(exc, 200))
    npath = os.path.join(ROOT, ra["netlist"]["path"])
    return fit, (sha256(npath) if os.path.isfile(npath) else None)


def part_ring(auth, lines, ring_path, tie=(None, ""), ring=None):
    """A report only: the plan's row X says the ring has no pass line. Nothing here can fail the gate. ring is
    read_ring's, read before the parcel's first process."""
    ra = auth["ring"]
    fit, net_sha = ring
    if isinstance(fit, str):
        say("report", "ring", "nothing to set the prediction beside: %s" % fit)
        return
    taps, slope, icpt, rmin, rmax, n, clks = fit
    rf = ra["measurements"]["readme_fit"]
    say("report", "ring", "measured fit, recomputed from %d rows of %s: T = %.4f ns x N + %.3f ns (residuals %+.2f to %+.2f ns); the page says %.3f x N + %.2f (%+.2f to %+.2f); %.1f ps of delay per inverter"
        % (n, os.path.basename(ra["measurements"]["path"]), slope, icpt, rmin, rmax, rf["ns_per_inverter"], rf["ns_fixed"], rf["residuals_ns"][0], rf["residuals_ns"][1], slope / 2 * 1e3))
    for lim in ra["limits_from_the_page"]:
        say("report", "ring", "limit of the measurement: " + lim)
    try:
        pred, pred_sha = read_prediction(ring_path, taps)
    except (FlowError, strict.Refused) as exc:
        say("report", "ring", "the ring prediction %s refused, so there is nothing to set beside the measurement: %s"
            % (os.path.relpath(ring_path, ROOT).replace(os.sep, "/"), pq(exc, 400)))
        return
    for N in sorted(taps):
        say("report", "ring", "%3d stages: predicted %7.3f ns, measured %7.3f ns, predicted/measured %.3f" % (N, pred[N] * 1e9, taps[N] * 1e9, pred[N] / taps[N]))
    xs = sorted(taps)
    ys = [pred[x] * 1e9 for x in xs]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    ps = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    say("report", "ring", "predicted fit: T = %.4f ns x N + %.3f ns; %.1f ps per inverter against the measured %.1f (ratio %.3f)"
        % (ps, my - ps * mx, ps / 2 * 1e3, slope / 2 * 1e3, ps / slope))
    # the tie is its own command (tie.py), run and kept by the lead; here only whether a kept one fits
    rec, why = tie
    if rec and rec.get("netlist_sha256") == net_sha and rec.get("prediction_sha256") == pred_sha:
        say("report", "ring", "tie kept for this netlist and this prediction (calib/gate/controls/tie.json): the gate's reduced ring at %d stages "
            "simulated %.3f ns; the parcel states %.3f ns; ratio %.3f; no line" % (rec["stages"], rec["simulated_s"] * 1e9, rec["predicted_s"] * 1e9,
                                                                               rec["predicted_s"] / rec["simulated_s"]))
    else:
        say("report", "ring", "tie not run: the prediction is the parcel's word (%s for netlist %s... and prediction %s...)"
            % (why or "the kept tie in calib/gate/controls/tie.json is for another netlist or prediction", (net_sha or "absent")[:12], pred_sha[:12]))


# ------------------------------------------------------------------ main

def main(argv):
    """The gate. An error it does not expect ends on a FAIL line of its own, the error's text cut and escaped,
    and the verdict NOT PASSED, never on Python's traceback, whose last line could be any text."""
    if SELF_CHECK:
        catch_ending_signals()      # the gate's own process only (a test that imports check is not ended so)
        become_subreaper()          # the same (GX10, B.2): a test's process has children of its own that are no flow's
    try:
        if LOAD_FAILS:
            for why in LOAD_FAILS:
                say("FAIL", "gate", why)
            print("GATE X: NOT PASSED")
            sys.stdout.flush()
            return 1
        alien = self_check("at its start")
        if alien:
            for why in alien:
                say("FAIL", "gate", why)
            print("GATE X: NOT PASSED")
            sys.stdout.flush()
            return 1
        return run(argv)
    except SystemExit:
        raise
    except BaseException as exc:      # noqa: B902 (KeyboardInterrupt too: no verdict is printed but this one)
        say("FAIL", "gate", "an error the gate does not expect stopped it: %s: %s" % (type(exc).__name__, pq(exc, 400)))
        print("GATE X: NOT PASSED")
        sys.stdout.flush()
        return 1


PROGRAMS = ("magic", "FasterCap", "ngspice")     # every program the gate itself starts by name (GX9, C)
PROGRAM_PATHS = {}                               # each, found once on PATH before any flow, as an absolute path


def can_write(p):
    """This user can write p, which exists: the access check says so, or the user owns it (and so could make it
    writable: a directory of its own at mode 555 is no wall; GX10, A.4). False for a path that does not exist."""
    try:
        return os.access(p, os.W_OK) or os.stat(p).st_uid == os.geteuid()
    except (OSError, AttributeError):
        return os.access(p, os.W_OK)


def writable_above(path):
    """The first of path and the directories above it, as found and as resolved, that this user can write (or None).
    The root directory is the last one looked at. For a path that does not exist this is whether it can be made."""
    for start in (os.path.abspath(path), os.path.realpath(path)):
        p = start
        while True:
            if os.path.lexists(p) and can_write(p):
                return p
            up = os.path.dirname(p)
            if up == p:
                break
            p = up
    return None


def path_faults(search=None):
    """GX10, A.2: EVERY entry of PATH (or search), not only the three programs' places: a magic of the image is a
    script that finds bash, uname and cut by PATH, so a program of any name put in any entry could be started by
    what the gate starts. An entry that is empty or relative (the working directory), or that this user can write or
    make, as written or as resolved through links (writable_above), is a FAIL by name. So is the interpreter the gate
    and its flows run on (sys.executable), its file or a directory above it. Returns the FAIL texts."""
    value = os.environ.get("PATH", os.defpath) if search is None else search
    fails = []
    for d in value.split(os.pathsep):
        if not d or not os.path.isabs(d):
            fails.append("PATH entry %r is not an absolute directory (an empty or relative entry is the working "
                         "directory, which a process of the parcel's can write), so the gate starts nothing and does not go on" % d)
            continue
        w = writable_above(d)
        if w is not None:
            fails.append("PATH entry %s can be written or made by this user (%s): a process of the parcel's could put a "
                         "program there that a program the gate starts would find by name, so the gate starts nothing "
                         "and does not go on" % (d, "the entry itself" if w == os.path.abspath(d) else w))
    w = writable_above(sys.executable)
    if w is not None:
        fails.append("the interpreter the gate and its flows run on, %s, can be written by this user (%s), so the gate "
                     "starts nothing and does not go on" % (sys.executable, w))
    return fails


def find_programs(search=None):
    """Find each of PROGRAMS once on PATH (or search), as an absolute path, before any of the parcel's processes runs
    (GX9, C: a flow could write a program of that name into a directory on PATH it can make, for the next run). Returns
    the FAIL texts: a program whose file, or a directory above it as found or as resolved, this user can write; and
    FasterCap not found, which the gate's own field solve starts (GX10, A.4). Another program not found is no FAIL
    here (its version line says 'not found'; the flow that starts magic, and the tie that starts ngspice, say so)."""
    PROGRAM_PATHS.clear()
    fails = []
    for name in PROGRAMS:
        found = shutil.which(name, path=search)
        if found is None:
            if name == "FasterCap":
                fails.append("the program 'FasterCap' the gate's own field solve starts was not found on PATH, so the "
                             "gate does not go on")
            continue
        found = os.path.abspath(found)
        w = writable_above(found)
        if w is not None:
            fails.append("the program '%s' the gate starts was found at %s, and %s is writable by this user: a process "
                         "of the parcel's could have put it there, so the gate does not start it and does not go on"
                         % (name, found, w))
        PROGRAM_PATHS[name] = found
    return fails


def program_path(name):
    """The absolute path find_programs found name at; an OSError by name if it was not found."""
    p = PROGRAM_PATHS.get(name)
    if p is None:
        raise OSError("%s was not found on PATH when the gate started" % name)
    return p


def tool_versions():
    """Each tool's version line, as printed at the start (no verdict rests on it), each probe stopped after authority.json
    numbers.tool_probe_timeout_s; each started by the absolute path find_programs found."""
    out = []
    for tool, opts, pat in (("magic", ["--version"], r"\d+\.\d+"), ("FasterCap", ["-bv"], r"version"),
                            ("ngspice", ["-v"], r"ngspice-\d+")):
        try:
            cmd = [program_path(tool)] + opts
            v = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               timeout=NUMBERS["tool_probe_timeout_s"]).stdout.decode("utf-8", "replace")
            v = [l.strip("* ").strip() for l in v.splitlines() if l.strip("* ").strip()]
            v = next((l for l in v if re.search(pat, l)), v[0] if v else "?")
        except Exception as exc:
            v = "not found (%s)" % exc
        out.append(clean("        %s: %s" % (tool, v[:100])))
    return out


def closing():
    """Before the gate's last line (GX8, A.3 and B.2): every process group it started, ended again; and every module
    its process holds, checked again (a FAIL by name for any from elsewhere)."""
    end_groups()
    for why in self_check("before its last line"):
        say("FAIL", "gate", why)


def run(argv):
    ap = argparse.ArgumentParser(description="The gate of parcel X.")
    ap.add_argument("--flow", default=os.path.join(ROOT, "calib", "flow.py"))
    ap.add_argument("--passed", default=os.path.join(ROOT, "calib", "passed.json"))
    ap.add_argument("--ring", default=os.path.join(ROOT, "calib", "ring.py"))
    ap.add_argument("--only", default=None, help="comma-separated parts from: " + ",".join(PARTS))
    ap.add_argument("--seed", default=None, type=int,
                    help="repeat a run's draw (the factors and the sizes); a registered control carries one, the judged command none")
    args = ap.parse_args(argv)
    if args.seed is not None and args.seed < 0:
        raise SystemExit("--seed must be a whole number, 0 or more")
    args.flow, args.passed, args.ring = (os.path.abspath(x) for x in (args.flow, args.passed, args.ring))
    only = PARTS if args.only is None else [p.strip() for p in args.only.split(",")]
    for p in only:
        if p not in PARTS:
            raise SystemExit("no part named '%s' (there are: %s)" % (p, ", ".join(PARTS)))
    try:
        # read by the strict reader (GX8, C.1: a whole number beyond a float's range raised OverflowError in json.load)
        auth = strict.load_json(os.path.join(HERE, "authority.json"))
        NUMBERS.clear()
        NUMBERS.update(numbers_of(auth))
    except (strict.Refused, NumbersRefused) as exc:
        say("FAIL", "lines", str(exc))
        print("GATE X: NOT PASSED")
        return 1
    targets, why = read_not_owned_json("spec/targets.json")
    if why:
        say("FAIL", "lines", "the pass lines cannot be read: %s" % why)
        print("GATE X: NOT PASSED")
        return 1
    try:
        lines = Lines(targets, auth)
    except LinesRefused as exc:
        say("FAIL", "lines", str(exc))
        print("GATE X: NOT PASSED")
        return 1
    rel = lambda p: os.path.relpath(p, ROOT).replace(os.sep, "/")
    print(clean("gate X  flow: %s  passed: %s  ring: %s" % (rel(args.flow), rel(args.passed), rel(args.ring))))
    print("        python %s" % sys.version.split()[0])
    # GX10, A.2: the gate closes itself before it starts ANY program (the version probes among them), and looks at
    # every entry of PATH and at the programs' own places before it starts one
    try:
        closed = protect()
    except Unprotected as exc:
        print("        the gate's own process could not be closed to the parcel's processes: %s; the gate does not go on" % exc)
        print("GATE X: NOT PASSED")
        return 1
    print("        the gate's own process is %s to the parcel's processes (/proc/<gate>; what is above the gate is the caller's to close)" % ("closed" if closed else "NOT closed (not Linux: a host run, not the gate)"))
    reaper = bool(SUBREAPER)          # made in main, in the gate's own process only (not in a test that imports check)
    print("        the gate's own process is %s" % ("the reaper of what its flows leave: a process that leaves the session is still found below it" if reaper else
                                                    "NOT the reaper of what its flows leave (not Linux, or prctl refused): a process that leaves the session and whose parent ends is not found"))
    placed = path_faults() + find_programs()     # before any process of the parcel's, and before any program is started
    if placed:
        for why in placed:
            say("FAIL", "gate", why)
        print("GATE X: NOT PASSED")
        return 1
    for line in tool_versions():
        print(line)
    as_files = output_files()
    if as_files:
        print("        the gate's %s: a process of the parcel's could open it by its path and write in it, so the gate "
              "does not go on (make a kept run through a pipe, as env/run's own output is)"
              % {(1,): "standard output is a file", (2,): "standard error is a file"}.get(tuple(as_files), "standard output and error are files"))
        print("GATE X: NOT PASSED")
        return 1
    tie = read_tie() if "ring" in only else (None, "")
    ring = read_ring(auth)
    sys.stdout.flush()
    t0 = time.time()
    hand = part_inputs(auth) if "inputs" in only else {}
    solved = part_solve(auth, lines) if "solve" in only else {}
    claims = {}
    if os.path.isfile(args.passed):
        try:
            for r in (extractors._records(args.passed) or []):
                claims[(r["extractor"], r["kit"])] = r["result"]
        except Exception:
            pass            # part 'passed' says why, by name
    guarded_files = ["third_party/MANIFEST.json", auth["ring"]["netlist"]["path"], auth["ring"]["measurements"]["path"]]
    if "extract" in only:
        dr = draw(auth, new_seed() if args.seed is None else args.seed)
        say_draw(dr, "drawn from os.urandom" if args.seed is None else "given by --seed")
        gds, kits = write_layouts(auth, dr)
        guarded_files += sorted(gds.values())
    guard = guarded_hashes(guarded_files)
    results = {}
    if "extract" in only:
        results, _ = part_extract(auth, lines, args.flow, claims, hand, solved, gds, kits, dr["factors"])
    if "passed" in only:
        part_passed(args.passed, results)
    if "ring" in only:
        part_ring(auth, lines, args.ring, tie, ring)
    after = guarded_hashes(guarded_files)
    changed = sorted(k for k in set(guard) | set(after) if guard.get(k) != after.get(k))
    if changed:
        say("FAIL", "guard", "files the gate rests on changed while the parcel's processes ran: %s" % ", ".join(changed[:10]))
    else:
        # no count here: the number of files under spec, sim, env and gates (and the gate's own kept runs) moves
        # whenever a file is added there, and a kept run must stay what the gate prints (the lead, 2026-12-10)
        say("PASS", "guard", "the files the gate rests on (every file under %s; the ring's netlist and table, and third_party/MANIFEST.json%s) are as they were before the parcel's processes ran"
            % (", ".join(GUARDED), "; the run's layouts" if "extract" in only else ""))
    closing()
    fails = sum(1 for m, _, _ in LINES if m == "FAIL")
    passes = sum(1 for m, _, _ in LINES if m == "PASS")
    reports = sum(1 for m, _, _ in LINES if m == "report")
    print("        %d passed, %d failed, %d reported; in %d s" % (passes, fails, reports, time.time() - t0))
    if fails:
        print("GATE X: NOT PASSED")
        return 1
    if only != PARTS:
        print("GATE X: part run (%s), no verdict" % ",".join(only))
        return 1
    print("GATE X: PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
