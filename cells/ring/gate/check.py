#!/usr/bin/env python3
"""Gate F1: the ring. The lead's; parcel F1 may not change it.

    python -I env/run -- python3 -I -B cells/ring/gate/check.py [--profile PATH] [--generator PATH]
            [--line-ghz F] [--sky130-profile PATH] [--work DIR] [--only PART,...] [--all] [--more-reports]
            [--jobs N] [--keep-waves]

It reads spec/targets.json's pass_lines.F1 whole, runs the parcel's generator, takes the ring stage it writes,
builds the ring around it, and simulates it on the profile's kit. Every line it prints starts PASS, FAIL or
report (or is an indented note); the last line is the verdict. It stops at its first failed check unless --all.
--line-ghz moves the reach line for this gate only (PLAN section 6, "The gates"); a run at any line but the
row's marks every line it prints and its verdict line. --only runs part of the gate and gives no verdict.
README.md says what each check is.
"""
import argparse
import hashlib
import io
import json
import math
import os
import shutil
import subprocess
import sys
import time
import types
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

# Every module of Python's own that the gate or the files below may come to use, imported now, before any process
# of the parcel's exists (GF1R3, A.2): the gate's own imports, those of the files it loads, the one WF1b saw imported
# after the first generator (encodings.unicode_escape, by escaped()), and those subprocess and --jobs use. GF1R3's
# run P, an import hook in six modes on the gate before this round (--only reach among them, which simulates), saw
# no other; test_isolation.Imports holds it in five (README, "What the gate runs as code").
import ctypes                     # noqa: E402,F401  (rule (c), close_process)
import encodings.unicode_escape   # noqa: E402,F401  (escaped())
import random                     # noqa: E402,F401  (bench)
import re                         # noqa: E402,F401  (bench, sim, spec)
import selectors                  # noqa: E402,F401  (subprocess's waits)
import signal                     # noqa: E402,F401  (subprocess's kills)
import threading                  # noqa: E402,F401  (--jobs)
import concurrent.futures.thread  # noqa: E402,F401  (--jobs)
import queue                      # noqa: E402,F401  (concurrent.futures)
import weakref                    # noqa: E402,F401  (concurrent.futures)
import tempfile                   # noqa: E402,F401
import locale                     # noqa: E402,F401  (text files opened without an encoding)
import codecs                     # noqa: E402,F401


def _within(path, top):
    return path == top or path.startswith(top.rstrip(os.sep) + os.sep)


# GF1R3, A.1: nothing a parcel's process can write is on the gate's import path. The gate changes sys.path nowhere:
# the interpreter's own (python3 -I: the standard library and the image's site directories, none in the tree) is the
# only place a module is found by name. The gate's own modules and the files of the tree it uses are loaded from the
# files named below, by their paths, compiled from their source here (never a compiled file from __pycache__).
# Python's directories: sys.path's absolute entries outside the tree, each as given and as its real path.
_PY = [p for p in sys.path if p and os.path.isabs(p) and not _within(os.path.realpath(p), os.path.realpath(ROOT))
       and not _within(os.path.normpath(p), os.path.normpath(ROOT))]


def python_dirs(paths):
    """Each of paths as given (normalised) and as its real path, sorted, without repeats."""
    return tuple(sorted({os.path.realpath(p) for p in paths} | {os.path.normpath(p) for p in paths}))


PYTHON_DIRS = python_dirs(_PY)
# (module name, file under the tree), in the order they are loaded: a later one may use an earlier one by its name
LOAD_FROM = (("spec", "spec/__init__.py"), ("spec.profile", "spec/profile.py"),
             ("sim", "sim/__init__.py"), ("sim.kits", "sim/kits.py"), ("sim.spice", "sim/spice.py"),
             ("bench", "cells/ring/gate/bench.py"))
OWN_FILES = ["cells/ring/gate/check.py"] + [rel_ for _, rel_ in LOAD_FROM]
OWN_REAL = {os.path.realpath(os.path.join(ROOT, *r.split("/"))) for r in OWN_FILES}
LOAD_FAILS = []


def load_file(name, rel_path):
    """One module from one named file under the tree, by its path, as `name` in sys.modules: no search, no compiled
    file read (the source is compiled here). A package is given no search path, so nothing under it is found by
    name. Raises what the file raises."""
    path = os.path.join(ROOT, *rel_path.split("/"))
    m = types.ModuleType(name)
    m.__file__ = path
    if os.path.basename(path) == "__init__.py":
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


def _load_all(load_from=LOAD_FROM, fails=LOAD_FAILS):
    got = {}
    for name, rel_path in load_from:
        try:
            got[name] = load_file(name, rel_path)
        except BaseException as exc:      # noqa: B902 (a file's own SystemExit too: main prints the verdict)
            fails.append("%s could not be loaded (%s: %s)" % (rel_path, type(exc).__name__, str(exc)[:300]))
            break
    return got


def foreign_modules(modules=None):
    """GF1R3, A.2: every module the process holds that has a file and was loaded neither from Python's own
    directories (PYTHON_DIRS) nor from one of OWN_FILES. Returns [(name, file)]. A built-in or frozen module, or a
    namespace package, has no file and is not listed."""
    found = []
    for name, m in sorted(list((modules if modules is not None else sys.modules).items()), key=lambda kv: str(kv[0])):
        f = getattr(m, "__file__", None)
        if not f:
            continue
        r = os.path.realpath(str(f))
        a = os.path.normpath(os.path.abspath(str(f)))
        if r in OWN_REAL or any(_within(r, d) or _within(a, d) for d in PYTHON_DIRS):
            continue
        found.append((str(name), str(f)))
    return found


SELF_CHECK = __name__ == "__main__"     # the gate's own process; a test that imports check sets it itself


def prefix_fault(given, prefix):
    """GF1R5: why the bytecode directory the gate was started with is not one that gates/run gives, or None when it
    is one. gates/run starts every gate with `-X pycache_prefix=<directory>`: a directory made for that process and
    empty, or a name under a new container's /tmp that nothing has made. Python then looks for compiled files there
    and nowhere else, so an empty or absent directory means that none was read. given: the option's value as Python
    holds it (sys._xoptions), None without the option; prefix: sys.pycache_prefix."""
    if not isinstance(given, str) or given != prefix:
        return "not the one the -X option gave (%r)" % (given,)
    if not os.path.isabs(prefix):
        return "not an absolute path"
    if _within(os.path.realpath(prefix), os.path.realpath(ROOT)):
        return "inside the tree"
    if os.path.lexists(prefix):
        if os.path.islink(prefix) or not os.path.isdir(prefix):
            return "not a directory"
        try:
            if os.listdir(prefix):
                return "not empty"
        except OSError as exc:
            return "it cannot be read (%s)" % type(exc).__name__
    return None


def start_faults(flags, xoptions, pycache_prefix, warnoptions):
    """GF1R4, C: what in the interpreter's start differs from the README's `python3 -I -B` (and what -I and -B
    stand for), each a line; [] when nothing does. GF1R5: gates/run's one option more, an empty or absent bytecode
    directory outside the tree (prefix_fault), is no difference. Read from sys.flags and the like, which code run at
    the start could have changed (README, "Started otherwise")."""
    bad = []
    for name, want in (("isolated", 1), ("dont_write_bytecode", 1), ("ignore_environment", 1), ("no_user_site", 1),
                       ("safe_path", True), ("optimize", 0), ("inspect", 0), ("interactive", 0)):
        got = getattr(flags, name, None)
        if got is None and name == "safe_path":
            continue   # before Python 3.11 there is no -P; -I then does not have it either
        if got is None or bool(got) != bool(want):
            bad.append("sys.flags.%s is %r, not %r" % (name, got, want))
    others = sorted(str(k) for k in xoptions if k != "pycache_prefix")
    if others:
        bad.append("-X options given (%s)" % ", ".join(others))
    if pycache_prefix is not None or "pycache_prefix" in xoptions:
        why = prefix_fault(xoptions.get("pycache_prefix"), pycache_prefix)
        if why:
            bad.append("a bytecode directory is set (sys.pycache_prefix %s): %s" % (pycache_prefix, why))
    if warnoptions:
        bad.append("-W options given (%s)" % ", ".join(map(str, warnoptions)))
    return bad


def self_check(when):
    """The FAIL lines of foreign_modules(), if the gate checks itself (its own process)."""
    if not SELF_CHECK:
        return []
    return ["(A)  a module the gate's process holds was loaded from neither Python's own directories nor the gate's "
            "list of files (%s): %s from %s" % (when, brief(n, 100), brief(f, 300)) for n, f in foreign_modules()]


_LOADED = _load_all()
profile_mod = _LOADED.get("spec.profile")
kits_mod = _LOADED.get("sim.kits")
spice_mod = _LOADED.get("sim.spice")
bench = _LOADED.get("bench")

GATE = "F1"
LEFT = [0]            # processes the generators left running, found and stopped by the look after each
UNEXPECTED_EXIT = 4   # the gate stopped on an error it did not expect (a guard on the command line gives 2)
PARTS = ("generator", "reach", "cover", "controls", "jitter", "spacing", "reports")
MARK = {"text": ""}   # put before every line printed when the run is not at F1's own line (--line-ghz)
OUT = {"pass": 0, "fail": 0, "report": 0}


def escaped(text):
    """Every character that is not printable written as an escape, so no text can start a line of its own."""
    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in str(text))


def out(text):
    """The one place the gate prints (the lead's rule (b)). Every line of the gate's output goes through here."""
    sys.stdout.write(escaped(MARK["text"] + text) + "\n")
    sys.stdout.flush()


def brief(text, limit=300):
    """Text that may carry the parcel's words (a file's content, a name, an exception's message), cut short."""
    text = str(text)
    return text if len(text) <= limit else text[:limit] + "... (cut at %d characters)" % limit


def one_line(text, limit=300):
    """An exception's message of several lines as one, cut short: a line that ends on a colon leads into the next, the
    others are parted by semicolons."""
    told = ""
    for w in str(text).split("\n"):
        if w.strip():
            told += ("" if not told else " " if told.endswith(":") else "; ") + w.strip()
    return brief(told, limit)


def say(kind, text):
    tag = {"pass": "PASS  ", "fail": "FAIL  ", "report": "report"}[kind]
    OUT[kind] += 1
    out("%s %s" % (tag, text))


def note(text):
    out("       " + text)


class Parser(argparse.ArgumentParser):
    """argparse, with its messages sent through out() and not to standard error."""
    def error(self, message):
        out("gate F1: %s" % brief(message))
        out("GATE F1: NOT PASSED")
        raise SystemExit(2)

    def print_help(self, file=None):
        for line in self.format_help().split("\n"):
            out(line)
        out("GATE F1: no run (--help), no verdict")


def close_process():
    """The lead's rule (c): on Linux, PR_SET_DUMPABLE = 0, so that no other process of the same user (the parcel's
    generator among them) can open /proc/<gate>/fd or attach to the gate. Returns the line to print, or raises."""
    if not sys.platform.startswith("linux"):
        return "not Linux (%s): nothing is closed; /proc/<gate>/fd is not guarded on this machine" % sys.platform
    libc = ctypes.CDLL(None, use_errno=True)
    rc = libc.prctl(4, 0, 0, 0, 0)
    if rc != 0:
        raise Refused("prctl(PR_SET_DUMPABLE, 0) returned %d (errno %d): the gate will not run the parcel's code" % (rc, ctypes.get_errno()))
    # GF1R3, B: the gate is its descendants' subreaper, so a process the generator leaves behind, even one that left
    # its session (setsid) and its parent, becomes the gate's child, and stop_descendants() can find and stop it
    rc = libc.prctl(36, 1, 0, 0, 0)
    if rc != 0:
        raise Refused("prctl(PR_SET_CHILD_SUBREAPER, 1) returned %d (errno %d): the gate will not run the parcel's code" % (rc, ctypes.get_errno()))
    # (the line is the one kept runs before GF1R3 printed; the subreaper is said in the README, not on a line)
    return "PR_SET_DUMPABLE set to 0: no other process can open /proc/<gate>/fd or attach to the gate"


def trusted_path(path):
    """GF1R3, A.4: PATH with only the directories that exist and that the gate's user cannot write, each absolute;
    so no process of the parcel's can put a program of a name the gate's tree starts earlier on it (the image's own
    PATH began with /headless/.local/bin, which did not exist: run Q; env/run now gives a pinned PATH without it, and
    sim/spice.py finds ngspice when it is loaded)."""
    keep = []
    for d in (path or "").split(os.pathsep):
        if d and os.path.isabs(d) and os.path.isdir(d) and not os.access(d, os.W_OK) and d not in keep and fixed_above(d):
            keep.append(d)
    return os.pathsep.join(keep)


def fixed_above(d):
    """GF1R4, F11: d is no link, nor is any directory above it, and no directory above it can be written by the
    gate's user (one that can would let the parcel's process rename d away and put its own in its place)."""
    if os.path.realpath(d) != os.path.abspath(d):
        return False
    up = os.path.dirname(os.path.normpath(d))
    while True:
        if os.access(up, os.W_OK):
            return False
        nxt = os.path.dirname(up)
        if nxt == up:
            return True
        up = nxt


def proc_table():
    """{pid: (parent pid, whether it runs, its process group)} of every process /proc shows (Linux); {} where there is
    no /proc. A process runs unless it has ended: a zombie or dead (Z, X) with one thread counted. One whose main
    thread has ended while another goes on is shown as Z with more than one, and runs. A process that ends while it is
    read is left out. The state is read after the last ')', since a process's name can hold any character."""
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
    """Every pid in table whose line of parents leads to root (root itself left out): a tree, any depth."""
    kids = {}
    for pid, row in table.items():
        kids.setdefault(row[0], []).append(pid)
    found, todo = [], [root]
    while todo:
        for c in kids.get(todo.pop(), []):
            if c not in found and c != root:
                found.append(c)
                todo.append(c)
    return found


class Survivors(Exception):
    """Processes that descend from the gate were alive where none may be (README, "What the generator leaves"). Not a
    Refused: no handler of a check's own takes it; main ends the run on it."""


WALL = 0x40000000   # Linux's __WALL: every child is waited for, whatever signal its end sends


def reap_children():
    """Reap every child of the gate that has ended. Returns (their pids, whether the gate has a child left); the second
    is False only on waitpid's own answer that there is none (ECHILD). While the gate is the subreaper a process that
    descends from it always hangs from a child of the gate that has not been reaped (an orphan is handed to the gate, or
    to a subreaper below it, before its parent's end can be reaped), and the kernel holds back the end of a process with
    a thread still running; so when it says that no child is left, nothing that descends from the gate is alive, and only
    the gate can start anything more. A reading of /proc cannot say that: a process born during it can be missing."""
    gone = []
    while len(gone) < 10000:   # processes that end as fast as they are reaped do not hold the look past its time
        try:
            pid = os.waitpid(-1, os.WNOHANG | WALL)[0]
        except ChildProcessError:
            return gone, False
        if pid == 0:
            return gone, True
        gone.append(pid)
    return gone, True


def stop_descendants(bound_s):
    """Kill every process that descends from the gate (with the subreaper, everything the generator started, however
    deep its chain and whatever sessions it made) and reap it, until the kernel says that the gate has no child left
    (reap_children), or bound_s seconds have passed. Each round reads the whole of /proc anew and sends SIGKILL to every
    process group that holds only processes below the gate, ended ones counted (a process that starts the next and ends
    at once is caught by its group, which stays the same, and not by its number), and to every process found running
    below the gate. Called when no process of the gate's own runs, or to stop those too (an interrupt, an error): it
    does not tell the gate's own children from the generator's. Returns (how many distinct processes ran below the gate
    since the call, as far as the readings of /proc and the reaping saw them, whether the kernel said that none is left,
    [the pids the last reading found running]). Outside Linux it looks at nothing: (0, True, [])."""
    if not sys.platform.startswith("linux"):
        return 0, True, []
    me = os.getpid()
    ran = set()
    t0 = time.monotonic()
    _, left = reap_children()   # what had ended before the look is not counted
    while left:
        table = proc_table()
        below = set(descendants(table, me))
        running = sorted(q for q in below if table[q][1])
        ran.update(running)
        if time.monotonic() - t0 > bound_s:
            return len(ran), False, running
        groups = {table[q][2] for q in below} - {row[2] for q, row in table.items() if q not in below}
        for g in sorted(groups):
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
        ran.update(gone)
    return len(ran), True, []


LOOK_S = [30.0]   # set from authority.json's generator.leftover_s before the first generator


def look_for_leftovers(where, generator=False):
    """The gate's look (stop_descendants). Raises Survivors, naming where and what, when the gate could not stop all it
    found. Directly after a generator (generator=True) what it finds and stops is what that generator left, and is
    counted in LEFT. At any other look nothing may be alive but the gate: a process found there could have acted on
    what the gate has read since the look before, so it raises Survivors too, though the process is stopped."""
    n, none_left, running = stop_descendants(LOOK_S[0])
    if not none_left:
        raise Survivors("%s, %d process(es) descending from the gate were still alive after %g s of killing "
                        "(pids %s): the gate cannot say that nothing of the generator's acts on what it reads"
                        % (where, max(1, len(running)), LOOK_S[0], ", ".join(map(str, sorted(running)[:8]))
                           or "not known: a child of the gate that no reading of /proc caught running"))
    if generator:
        LEFT[0] += n
    elif n:
        raise Survivors("%s, %d process(es) descending from the gate were running where none may be; the gate stopped "
                        "them, but they could have acted on what it has read since the look before" % (where, n))


class Refused(Exception):
    """A file the gate reads is not as it must be."""


def _no_dup(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise Refused("the key '%s' appears twice" % k)
        out[k] = v
    return out


def _no_constant(name):
    raise Refused("'%s' is not a number" % name)


def read_json_strict(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=_no_dup, parse_constant=_no_constant)


def number(v, above=None, at_least=None):
    """A real number (not a bool), finite, and above / at least a bound where one is given."""
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return False
    if above is not None and not v > above:
        return False
    if at_least is not None and not v >= at_least:
        return False
    return True


def text_entry(v):
    return isinstance(v, str) and bool(v.strip())


def ghz_table(v):
    """{"<GHz>": number above 0, ...}, at least one entry, every key a number above 0 as text."""
    if not isinstance(v, dict) or not v:
        return False
    for k, x in v.items():
        try:
            f = float(k)
        except ValueError:
            return False
        if not (math.isfinite(f) and f > 0 and number(x, above=0)):
            return False
    return True


def band_pair(v):
    return isinstance(v, list) and len(v) == 2 and all(number(x, above=0) for x in v) and v[0] < v[1]


def adjacent_line(v):
    """{"5": ps rms}: the one rate the gate holds it at, 5 Gb/s (PLAN section 5, the owner's answer)."""
    return isinstance(v, dict) and sorted(v) == ["5"] and number(v["5"], above=0)


def adjacent_report(v):
    want = ["assumed_ps_rms", "line_ps_rms", "line_ui_rms", "nothing_left_for_the_stage_ps_rms", "set_by"]
    if not (isinstance(v, dict) and sorted(v) == ["5"] and isinstance(v["5"], dict) and sorted(v["5"]) == want):
        return False
    r = v["5"]
    return all(number(r[k], above=0) for k in want if k != "set_by") and text_entry(r["set_by"])


# Every key of spec/targets.json pass_lines.F1, and what it must be. The table is read whole: a key absent or of
# the wrong shape ends the gate on a FAIL line of its own naming it, and so does a key not in this list.
LINE_KEYS = (
    ("covers_band_at_fast_corner_ghz", band_pair, "two numbers above 0, the lower first"),
    ("interpolators_per_phase", lambda v: isinstance(v, int) and not isinstance(v, bool) and v > 0, "a whole number above 0"),
    ("phase_spacing_note", text_entry, "a text"),
    ("phase_spacing_ps_pp_at_ghz", ghz_table, "a table of GHz (as text) to ps above 0"),
    ("phase_spacing_turn_pp", lambda v: number(v, above=0), "a number above 0"),
    ("reported_lines_ghz", ghz_table, "a table of GHz (as text) to GHz above 0"),
    ("rests_on", lambda v: isinstance(v, dict), "a table"),
    ("ring_adjacent_edge_note", text_entry, "a text"),
    ("ring_adjacent_edge_random_ps_rms_line", adjacent_line, "a table holding only \"5\" (Gb/s), a number above 0 (ps rms)"),
    ("ring_adjacent_edge_report", adjacent_report, "a table holding only \"5\", with assumed_ps_rms, line_ps_rms, line_ui_rms, nothing_left_for_the_stage_ps_rms (numbers above 0) and set_by (a text)"),
    ("schematic_line_ghz", lambda v: number(v, above=0), "a number above 0"),
)
NOTES = ("phase_spacing_note", "ring_adjacent_edge_note", "rests_on")   # the keys that need no reason under rests_on


def line_faults(lines):
    """spec/targets.json pass_lines.F1 read whole. Returns [(key, what is wrong)]; empty when every key is right."""
    if not isinstance(lines, dict):
        return [("pass_lines.F1", "it is not a table")]
    bad = []
    known = [k for k, _, _ in LINE_KEYS]
    for key in sorted(set(lines) - set(known)):
        bad.append((key, "a key this gate does not know (it knows: %s)" % ", ".join(known)))
    for key, ok, shape in LINE_KEYS:
        if key not in lines:
            bad.append((key, "absent"))
        elif not ok(lines[key]):
            bad.append((key, "not %s" % shape))
    rests = lines.get("rests_on")
    if isinstance(rests, dict):
        for key in known:
            if key not in NOTES and key in lines and not text_entry(rests.get(key)):
                bad.append((key, "has no reason under rests_on"))
    return bad


def other_faults(targets):
    """The other parts of spec/targets.json the gate reads: stand_ins.interpolator_load.range, and the rate whose
    line_rate_gbps is 5 (its divider and ui_ps). Returns [(key, what is wrong)]."""
    bad = []
    try:
        r = targets["stand_ins"]["interpolator_load"]["range"]
        if not band_pair(r):
            bad.append(("stand_ins.interpolator_load.range", "not two numbers above 0, the lower first"))
    except (KeyError, TypeError):
        bad.append(("stand_ins.interpolator_load.range", "absent"))
    rates = targets.get("rates") if isinstance(targets, dict) else None
    found = [k for k, v in sorted(rates.items()) if isinstance(v, dict) and v.get("line_rate_gbps") == 5] if isinstance(rates, dict) else []
    if len(found) != 1:
        bad.append(("rates (line_rate_gbps 5)", "%d rates have line_rate_gbps 5; the gate needs exactly one" % len(found)))
    else:
        v = rates[found[0]]
        if not (isinstance(v.get("divider"), int) and not isinstance(v.get("divider"), bool) and v["divider"] > 0):
            bad.append(("rates.%s.divider" % found[0], "not a whole number above 0"))
        if not number(v.get("ui_ps"), above=0):
            bad.append(("rates.%s.ui_ps" % found[0], "not a number above 0"))
    return bad


def rate_5(targets):
    """(key, ring frequency in GHz, ui in ps) of the rate at 5 Gb/s: the ring runs at rate / (4 x divider)."""
    k = [k for k, v in sorted(targets["rates"].items()) if isinstance(v, dict) and v.get("line_rate_gbps") == 5][0]
    v = targets["rates"][k]
    return k, 5.0 / (4.0 * v["divider"]), v["ui_ps"]


NOISE_STEP_MAX_PS = 10   # jitter.noise_step_ps at most this: the step measured; a longer one lowers the figure (README)

# Every value of authority.json that decides a verdict, by its path. The gate refuses a file without one, or
# with one that is not a number of the right kind; the README lists them as the gate's own lines.
AUTHORITY_NUMBERS = (
    ("control.sweep_points", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 3),
    ("oscillation.run_ns", lambda v: number(v, above=0)),
    ("oscillation.settle_fraction", lambda v: number(v, above=0) and v < 1),
    ("oscillation.min_cycles", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 2),
    ("oscillation.max_period_spread", lambda v: number(v, above=0) and v <= 0.2),
    ("oscillation.max_swing_growth", lambda v: number(v, above=0) and v <= 0.5),
    ("oscillation.time_step_ps", lambda v: number(v, above=0) and v <= 2),
    ("oscillation.max_step_factor", lambda v: number(v, at_least=1) and v <= 10),
    ("oscillation.spice_timeout_s", lambda v: number(v, above=0)),
    ("spacing.first_seed", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 1),
    ("spacing.seeds_first_look", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 3),
    ("spacing.seeds_second_look", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 3),
    ("spacing.run_ns", lambda v: number(v, above=0)),
    ("spacing.settle_fraction", lambda v: number(v, above=0) and v < 1),
    ("spacing.time_step_ps", lambda v: number(v, above=0) and v <= 2),
    ("spacing.max_step_factor", lambda v: number(v, at_least=1) and v <= 10),
    ("spacing.tune_tolerance", lambda v: number(v, above=0) and v <= 0.1),
    ("spacing.tune_corrections", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 0),
    ("spacing.confidence", lambda v: number(v, at_least=0.9) and v < 1),
    ("spacing.mismatch_acting_min_sd_turn", lambda v: number(v, above=0)),
    ("jitter.periods", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 10),
    ("jitter.settle_ns", lambda v: number(v, above=0)),
    ("jitter.time_step_ps", lambda v: number(v, above=0) and v <= 2),
    ("jitter.noise_step_ps", lambda v: number(v, above=0) and v <= NOISE_STEP_MAX_PS),
    ("jitter.seed", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 1),
    ("jitter.confidence", lambda v: number(v, at_least=0.9) and v < 1),
    ("jitter.floor_share_max", lambda v: number(v, above=0) and v <= 0.25),
    ("jitter.control.move_in_lines", lambda v: number(v, at_least=0.5)),
    ("jitter.quiet_periods", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 3),
    ("jitter.max_step_factor", lambda v: number(v, at_least=1) and v <= 10),
    ("jitter.stage_noise.f_lo_hz", lambda v: number(v, above=0)),
    ("jitter.stage_noise.f_hi_hz", lambda v: number(v, above=0)),
    ("jitter.stage_noise.points_per_decade", lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 1),
    ("jitter.stage_noise.white_from_f_ring", lambda v: number(v, above=0)),
    ("jitter.stage_noise.white_to_f_ring", lambda v: number(v, above=0)),
    ("jitter.control.model_factor", lambda v: number(v, above=1) and v <= 4),
    ("jitter.control.scale", lambda v: number(v, at_least=2)),
    ("jitter.control.scale_tolerance", lambda v: number(v, above=0) and v <= 0.3),
    ("jitter.pass_share", lambda v: number(v, above=0) and v <= 0.5),
    ("jitter.fail_multiple", lambda v: number(v, at_least=1)),
    ("jitter.noise_control.r_ohm", lambda v: number(v, above=0)),
    ("jitter.noise_control.factor", lambda v: number(v, above=1) and v <= 1.5),
    ("controls.doubling.tolerance", lambda v: number(v, above=0) and v <= 0.5),
    ("controls.process_swap.min_rise", lambda v: number(v, at_least=0.01)),
    ("generator.profile_scale", lambda v: number(v, above=1)),
    ("generator.timeout_s", lambda v: number(v, above=0)),
    ("generator.leftover_s", lambda v: number(v, above=0)),
    ("generator.prediction_tolerance", lambda v: number(v, above=0) and v <= 0.1),
    ("proposed_pass_lines.min_swing_of_supply.value", lambda v: number(v, at_least=0.2) and v < 1),
    ("supply_sensitivity.step_v", lambda v: number(v, above=0)),
    ("phase_noise.offset_hz", lambda v: number(v, above=0)),
)


def at_path(data, path):
    for part in path.split("."):
        if not isinstance(data, dict) or part not in data:
            raise KeyError(path)
        data = data[part]
    return data


def authority_faults(auth):
    """[(path, what is wrong)] over AUTHORITY_NUMBERS; each must also sit beside an 'about' or a 'standing'."""
    bad = []
    if not (isinstance(auth, dict) and text_entry(auth.get("kit"))):
        bad.append(("kit", "absent, or not the name of a kit (the kit this gate's claims are on)"))
    for path, ok in AUTHORITY_NUMBERS:
        try:
            v = at_path(auth, path)
        except KeyError:
            bad.append((path, "absent"))
            continue
        if not ok(v):
            bad.append((path, "not a number of the kind the gate needs (%s)" % brief(repr(v), 40)))
            continue
        parent = at_path(auth, path.rsplit(".", 1)[0]) if "." in path else auth
        if not (text_entry(parent.get("about")) or text_entry(parent.get("standing")) or text_entry(parent.get("what"))):
            bad.append((path, "has no reason beside it (an 'about', 'standing' or 'what' in the same table)"))
    for low, high in AUTHORITY_ORDERED:
        try:
            a, b = at_path(auth, low), at_path(auth, high)
        except KeyError:
            continue   # an absent value is a fault above already
        if number(a) and number(b) and not a < b:
            bad.append((low, "not below %s (%s against %s)" % (high, brief(repr(a), 20), brief(repr(b), 20))))
    return bad + supply_faults(auth) + netlist_faults(auth)


# no ring supply of PLAN D12 is above the kit's 3.3 V I/O supply; 3.6 V is that plus ten percent (3.63), rounded down
SUPPLY_MAX_V = 3.6


def supply_faults(auth):
    """[(path, what is wrong)] for supply_options, which decide at what supply every check is judged: order a list
    of distinct names, each an option; each option either names a profile supply (from_profile_supply) or gives
    slow_v at most fast_v, both above 0 and at most SUPPLY_MAX_V, and also_reported_at_slow_v (the --more-reports
    report at the top of its range) the same; each with a standing."""
    bad = []
    so = auth.get("supply_options") if isinstance(auth, dict) else None
    if not isinstance(so, dict):
        return [("supply_options", "absent")]
    order = so.get("order")
    if not (isinstance(order, list) and order and all(isinstance(n, str) and n.strip() for n in order)
            and len(set(order)) == len(order)):
        return [("supply_options.order", "not a list of distinct option names (%s)" % brief(repr(order), 60))]
    if "core_regulated" not in order:
        bad.append(("supply_options.order", "holds no option named core_regulated (the gate reads that option's "
                                            "also_reported_at_slow_v for --more-reports)"))
    for name in order:
        o = so.get(name)
        where = "supply_options." + name
        if not isinstance(o, dict):
            bad.append((where, "absent"))
            continue
        if not text_entry(o.get("standing")):
            bad.append((where + ".standing", "absent"))
        if "from_profile_supply" in o:
            if not text_entry(o["from_profile_supply"]):
                bad.append((where + ".from_profile_supply", "not the name of a profile supply"))
            for k in ("slow_v", "fast_v"):
                if k in o:
                    bad.append((where + "." + k, "given beside from_profile_supply (one or the other)"))
        else:
            for k in ("slow_v", "fast_v"):
                if k not in o:
                    bad.append((where + "." + k, "absent"))
                elif not (number(o[k], above=0) and o[k] <= SUPPLY_MAX_V):
                    bad.append((where + "." + k, "not a supply above 0 and at most %g V (%s)" % (SUPPLY_MAX_V, brief(repr(o[k]), 30))))
            if number(o.get("slow_v")) and number(o.get("fast_v")) and not o["slow_v"] <= o["fast_v"]:
                bad.append((where + ".slow_v", "above fast_v (the low figure is the slow corner's)"))
            if "also_reported_at_slow_v" not in o:
                bad.append((where + ".also_reported_at_slow_v", "absent (the report at the top of the option's range)"))
        if "also_reported_at_slow_v" in o:
            v = o["also_reported_at_slow_v"]
            if not (number(v, above=0) and v <= SUPPLY_MAX_V):
                bad.append((where + ".also_reported_at_slow_v", "not a supply above 0 and at most %g V (%s)" % (SUPPLY_MAX_V, brief(repr(v), 30))))
    return bad


NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
PARAMS_NEVER = ("as", "ad", "ps", "pd", "nrd", "nrs", "mm_ok",   # geometry overrides, and the gate's own mm_ok
                "rfmode", "pre_layout", "trise", "z1", "z2")    # model overrides (README, check 5b)


def netlist_faults(auth):
    """[(path, what is wrong)] for the netlist's allow-lists, which decide check 5b: each a list, not empty, of
    distinct plain names; the parameter lists hold none of PARAMS_NEVER; and for each device list the number of nodes
    of every device on it, and of no other."""
    bad = []
    nl = auth.get("netlist") if isinstance(auth, dict) else None
    if not isinstance(nl, dict):
        return [("netlist", "absent")]
    for k in ("devices", "params", "sky130A_devices", "sky130A_params"):
        v = nl.get(k)
        where = "netlist." + k
        if v is None:
            bad.append((where, "absent"))
        elif not (isinstance(v, list) and v and all(isinstance(x, str) and NAME.match(x) for x in v) and len(set(v)) == len(v)):
            bad.append((where, "not a list of distinct plain names (%s)" % brief(repr(v), 60)))
        elif k.endswith("params") and any(x.lower() in PARAMS_NEVER for x in v):
            bad.append((where, "holds a parameter the gate refuses (%s)" % ", ".join(x for x in v if x.lower() in PARAMS_NEVER)))
    for k, of in (("device_nodes", "devices"), ("sky130A_device_nodes", "sky130A_devices")):
        v, names = nl.get(k), nl.get(of)
        where = "netlist." + k
        if v is None:
            bad.append((where, "absent"))
        elif not (isinstance(v, dict) and isinstance(names, list) and set(v) == {x for x in names if isinstance(x, str)}):
            bad.append((where, "does not give a number of nodes for each device of netlist.%s and for no other (%s)" % (of, brief(repr(v), 60))))
        else:
            bad += [(where + "." + d, "not a number of nodes (%s)" % brief(repr(v[d]), 40)) for d in sorted(v)
                    if not (isinstance(v[d], int) and not isinstance(v[d], bool) and v[d] >= 2)]
    return bad


# Pairs of authority.json's values that must be in order, the first below the second.
AUTHORITY_ORDERED = (
    ("jitter.stage_noise.f_lo_hz", "jitter.stage_noise.f_hi_hz"),
    ("jitter.stage_noise.white_from_f_ring", "jitter.stage_noise.white_to_f_ring"),
    ("jitter.pass_share", "jitter.fail_multiple"),
)


def finite(check, name, value):
    """The one test of finiteness every judged figure goes through. A figure that is not a finite number (NaN
    compares false with everything, and max(0.0, nan) is 0.0) is a FAIL naming it. Returns True when finite."""
    if number(value):
        return True
    say("fail", "%s  %s is not a finite number (%s): nothing is judged on it" % (check, name, brief(repr(value), 40)))
    return False


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def rel(path):
    return os.path.relpath(os.path.abspath(path), ROOT).replace(os.sep, "/")


# ------------------------------------------------------------------ the generator, run as its own process

def generator_command(gen, profile_path, sup_path, out_dir):
    """The only Python process the gate starts: the parcel's generator, with -I (no user site, no current directory
    on the path) and -B (no bytecode written into the tree)."""
    return [sys.executable, "-I", "-B", gen, "--profile", profile_path, "--supplies", sup_path, "--out", out_dir]


POPEN = subprocess.Popen   # a test puts a recorder here to read each child's command


def run_generator(gen, profile_bytes, supplies, out_dir, timeout_s):
    """Run the parcel's generator in a process of its own, with a bare environment. Its output is not read.

    The profile it is given is a fresh copy, written from the bytes the gate read before any process of the
    parcel's ran; the gate never reads that copy back."""
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir)
    profile_path = os.path.join(os.path.dirname(out_dir), os.path.basename(out_dir) + ".profile.json")
    with open(profile_path, "wb") as f:
        f.write(profile_bytes)
    sup_path = os.path.join(os.path.dirname(out_dir), os.path.basename(out_dir) + ".supplies.json")
    with io.open(sup_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(supplies, f, indent=1, sort_keys=True)
        f.write("\n")
    env = {"PATH": os.path.dirname(sys.executable), "HOME": out_dir, "LANG": "C.UTF-8"}
    p = None
    try:
        p = POPEN(generator_command(gen, profile_path, sup_path, out_dir),
                             cwd=ROOT, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
        try:
            p.wait(timeout=timeout_s)
        except subprocess.TimeoutExpired:
            raise Refused("the generator did not finish in %g s" % timeout_s)
    finally:
        # the generator itself first, when it has not ended (past its time, or an interrupt): it is not one of the
        # processes it left. Then what it left: on Linux the look stops and counts it, in the generator's session or
        # out of it (the gate is the subreaper of all it starts); elsewhere the session is all the gate can stop
        if p is not None and p.returncode is None:
            p.kill()
            try:
                p.wait(timeout=LOOK_S[0])
            except subprocess.TimeoutExpired:
                pass   # not even SIGKILL ended it: the look says so
        if p is not None and hasattr(os, "killpg") and not sys.platform.startswith("linux"):
            try:
                os.killpg(p.pid, 9)
            except OSError:
                pass
        look_for_leftovers("after the generator", generator=True)
    if p.returncode != 0:
        raise Refused("the generator exited with %d" % p.returncode)


def read_prediction(out_dir, options, tolerance):
    """prediction.json: exactly {claimed_option, options: {name: {stage_delay_ps, frequency_ghz, from}}}."""
    path = os.path.join(out_dir, "prediction.json")
    if not os.path.isfile(path):
        raise Refused("the generator wrote no prediction.json")
    try:
        data = read_json_strict(path)
    except (ValueError, Refused) as exc:
        raise Refused("prediction.json: %s" % brief(exc))
    if not isinstance(data, dict) or sorted(data) != ["claimed_option", "options"]:
        raise Refused("prediction.json must hold exactly 'claimed_option' and 'options'")
    if data["claimed_option"] not in options:
        raise Refused("prediction.json claims '%s', which is not an option the gate gave (%s)" % (data["claimed_option"], ", ".join(options)))
    if not isinstance(data["options"], dict) or sorted(data["options"]) != sorted(options):
        raise Refused("prediction.json must give a prediction for each option the gate gave, and no other")
    for name, p in data["options"].items():
        if not isinstance(p, dict) or sorted(p) != ["frequency_ghz", "from", "stage_delay_ps"]:
            raise Refused("prediction.json, option %s: must hold exactly stage_delay_ps, frequency_ghz and from" % name)
        for k in ("stage_delay_ps", "frequency_ghz"):
            v = p[k]
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
                raise Refused("prediction.json, option %s: %s is not a positive number" % (name, k))
        if not isinstance(p["from"], str) or not p["from"].strip():
            raise Refused("prediction.json, option %s: 'from' must say what the prediction rests on" % name)
        ring = 1000.0 / (8.0 * p["stage_delay_ps"])
        if not abs(ring / p["frequency_ghz"] - 1.0) <= tolerance:
            raise Refused("prediction.json, option %s: %.4g GHz is not 1/(8 x %.4g ps) = %.4g GHz (a four-stage ring)"
                          % (name, p["frequency_ghz"], p["stage_delay_ps"], ring))
    return data, sha256(path)


def stage_file(out_dir, option):
    return os.path.join(out_dir, "ring_stage.%s.spice" % option)


def read_stage(out_dir, option, devices, params, nodes):
    """The stage netlist a generator wrote for an option, through the screen (bench.screen, whose result this returns).
    Every netlist of the parcel's the gate reads is read here: the first run's, check 5c's second and sky130A's."""
    path = stage_file(out_dir, option)
    if not os.path.isfile(path):
        raise Refused("the generator wrote no %s" % os.path.basename(path))
    try:
        with io.open(path, encoding="utf-8", newline="") as f:
            text = f.read()
    except (OSError, ValueError) as exc:
        raise Refused("the stage netlist cannot be read as UTF-8 text: %s" % brief(exc))
    try:
        return bench.screen(text, devices, params, nodes)
    except bench.NetlistRefused as exc:
        raise Refused("the stage netlist is refused: %s" % brief(exc))


SI = {"t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12, "f": 1e-15}


def size_value(text):
    """A parameter's number as ngspice reads the forms bench.screen takes (0.5u and 500n are one value), to six
    figures: two sizes that differ by less are not told apart."""
    m = re.match(r"^(.*?)(meg|[tgkmunpf])?$", text.lower())
    return "%.6g" % (float(m.group(1)) * SI.get(m.group(2), 1.0))


def device_sizes(netlist_text):
    """The parameters of every device line, by their values, as a sorted list, for telling whether two netlists'
    sizes differ (check 5c). GF1R5: values, not spellings; a second writing of the same sizes is no other size."""
    out = []
    for _, line in bench.logical_lines(netlist_text):
        if line.lower().startswith("x"):
            ps = [p.lower().split("=", 1) for p in line.split() if "=" in p]
            out.append(" ".join(sorted("%s=%s" % (k, size_value(v)) for k, v in ps if k != "mm_ok")))
    return sorted(out)


def scaled_profile(src_bytes, src_name, dst, scale):
    """The profile the gate read first, with every gate delay multiplied by scale, as bytes. It must still load."""
    data = json.loads(src_bytes.decode("utf-8"), object_pairs_hook=_no_dup, parse_constant=_no_constant)
    for q in list(data["gate_delay_ps"].values()) + list(data.get("chain_delay_ps", {}).values()):
        if "value" in q:
            q["value"] = round(q["value"] * scale, 6)
        else:
            q["range"] = [round(x * scale, 6) for x in q["range"]]
        q["source"] = "gate F1: the profile %s with every gate delay and chain delay times %g" % (src_name, scale)
    text = (json.dumps(data, indent=1) + "\n").encode("utf-8")
    with open(dst, "wb") as f:
        f.write(text)
    profile_mod.load(dst)   # read back before the generator runs on it; the gate keeps the bytes
    return text


def kit_files(kit):
    """The kit files the simulator reads on every run, for hashing before and after: the start-up file, the cell
    library, each model file the kit's sections name, and every file those name in turn (GF1R4, D)."""
    paths = []
    try:
        paths.append(kits_mod.path_of(kit, "init"))
    except (KeyError, TypeError):
        pass
    for section in sorted(kits_mod.KITS.get(kit, {}).get("sections", {})):
        for line in kits_mod.model_lines(kit, section):
            parts = line.split()
            if len(parts) >= 2:
                paths.append(parts[1])
    try:
        paths.append(kits_mod.path_of(kit, "cells"))
    except (KeyError, TypeError):
        pass
    seen, outp = set(), []
    todo = list(paths)
    while todo:
        p = todo.pop(0)
        if p in seen:
            continue
        seen.add(p)
        outp.append(p)
        todo += included(p)
    return outp


INCLUDE = re.compile(r"^\s*\.(?:lib|include|inc)\s+[\"']?([^\s\"']+)", re.IGNORECASE)


def included(path):
    """GF1R4, D: the files a model or library file names in its .lib, .include and .inc lines, as paths relative to
    its own directory (absolute ones as given), that exist; [] for a file that cannot be read. A `.lib name` line
    that opens a section names no file and is passed over by the existence test."""
    try:
        with io.open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except (OSError, ValueError):
        return []
    found = []
    for line in text.splitlines():
        m = INCLUDE.match(line)
        if m:
            q = os.path.normpath(os.path.join(os.path.dirname(path), m.group(1)))
            if os.path.isfile(q) and q not in found:
                found.append(q)
    return found


def hash_all(paths):
    """{path: sha256 or 'missing'} over the files (a directory's files, recursively, for a model directory)."""
    h = {}
    for p in paths:
        if os.path.isdir(p):
            for d, _, fs in os.walk(p):
                for f in sorted(fs):
                    q = os.path.join(d, f)
                    h[q] = sha256(q)
        else:
            h[p] = sha256(p) if os.path.isfile(p) else "missing"
    return h


# ------------------------------------------------------------------ simulation

ERROR_WORDS = re.compile(r"error|fatal|unknown|undefined|could not|cannot|can't|singular|too small", re.IGNORECASE)


def run_fault(exc):
    """Why a simulator run gave no table, on one line: the error's own first line without the deck's place, and then the
    lines of the simulator's log it carries that name an error (all it carries when none does), cut short."""
    told = [w for w in str(exc).split("\n") if w.strip()] or [type(exc).__name__]
    first = re.sub(r" \(deck in [^)]*\)", "", re.sub(r"; deck in [^)]*\)", ")", told[0]))
    return one_line("\n".join([first] + ([w for w in told[1:] if ERROR_WORDS.search(w)] or told[1:])))


def no_oscillation(results):
    """For a line that says the ring does not oscillate: the first run's reason, and, where that run gave a table and
    another gave none (a time-out, an error of the simulator's), the first of those too, so that a simulator that did not
    do its work does not read as a ring that stands still."""
    none = [r for r in results if not r.get("oscillates")]
    if not none:
        return "every run oscillates"
    whys = [r.get("why") or "no reason given" for r in none]
    text = whys[0] if len(results) == 1 else "the first of %d run(s) that did not, of %d: %s" % (len(none), len(results), whys[0])
    lost = [w for r, w in zip(none, whys) if r.get("no_table")]
    if lost and not none[0].get("no_table"):
        text += "; the first of %d that gave no table: %s" % (len(lost), lost[0])
    return brief(text, 600)


class Sim(object):
    def __init__(self, kit, jobs, authority, keep=False):
        self.spice = spice_mod
        self.kit = kit
        self.jobs = jobs
        self.auth = authority
        self.keep = keep
        self.cache = {}

    def run(self, job):
        """job: dict with corner, netlist, vring, vctl, load_f, kind ('sweep', 'cin', 'spacing'), seed, name."""
        key = json.dumps(job, sort_keys=True)
        if key in self.cache:
            return self.cache[key]
        a = self.auth
        if job["kind"] == "noise":
            res = self.stage_noise(job)
            self.cache[key] = res
            return res
        if job["kind"] == "jitter":
            res = self.jitter(job)
            self.cache[key] = res
            return res
        if job["kind"] == "spacing":
            s = a["spacing"]
            tstop, settle, step, most = s["run_ns"], s["settle_fraction"], s["time_step_ps"], s["max_step_factor"]
        else:
            o = a["oscillation"]
            tstop, settle, step, most = o["run_ns"], o["settle_fraction"], o["time_step_ps"], o["max_step_factor"]
        amm = job["kind"] == "cin"
        body = bench.ring_deck(job["netlist"], job["vring"], job["vctl"], job["load_f"], step, tstop, "wave.txt",
                               ammeters=amm, maxstep_ps=step * most)
        want = ["v(p%d)" % i for i in range(4)] + ["v(n%d)" % i for i in range(4)]
        if amm:
            want += ["i(vamp%d)" % i for i in range(4)] + ["i(vamn%d)" % i for i in range(4)]
        want.append("i(vring)")
        min_swing = a["proposed_pass_lines"]["min_swing_of_supply"]["value"] * job["vring"]
        try:
            table = self.table(job, body, want)
        except (self.spice.SpiceError, bench.BenchError, OSError) as exc:
            res = {"oscillates": False, "no_table": True, "why": "the run failed: %s" % run_fault(exc)}
            self.cache[key] = res
            return res
        res = bench.analyse(table, settle, a["oscillation"]["min_cycles"], min_swing)
        if res.get("oscillates"):
            o = a["oscillation"]
            if res["period_spread"] > o["max_period_spread"]:
                res = dict(res, oscillates=False, why="the period moves by %.2f%% over the measured cycles (more than %.1f%%)"
                           % (100 * res["period_spread"], 100 * o["max_period_spread"]))
            elif res["swing_growth"] > o["max_swing_growth"]:
                res = dict(res, oscillates=False, why="the swing changes by %.1f%% between the halves of the measured part (more than %.1f%%)"
                           % (100 * res["swing_growth"], 100 * o["max_swing_growth"]))
        if res.get("oscillates"):
            cur = table["i(vring)"]
            n0 = int(len(cur) * settle)
            res["supply_current_a"] = -sum(cur[n0:]) / len(cur[n0:])
            if amm:
                res["cin_f"], _ = bench.charge_capacitance(
                    table, settle, [("v(p%d)" % i, "i(vamp%d)" % (i + 1)) for i in range(3)])
        self.cache[key] = res
        return res

    def table(self, job, body, want, out_file="wave.txt", scale="time", min_rows=100):
        """Run one deck and read its table. The run's directory is removed once read (unless the gate was asked to
        keep the waveforms): a run sent to another machine brings back every file it wrote, and a whole run of the
        gate writes gigabytes of waveforms."""
        r = self.spice.run(job["kit"], job["corner"], body, job["name"], cells=False, seed=job.get("seed"),
                           timeout=self.auth["oscillation"]["spice_timeout_s"])
        try:
            return bench.read_table(os.path.join(r.workdir, out_file), want, scale=scale, min_rows=min_rows)
        except (bench.BenchError, OSError) as exc:
            # ngspice can end with exit 0 after an analysis it gave up, its table missing or cut short: the reason a
            # reader needs is then in its log, not in the name of a file that is not there
            what = ("the simulator wrote no %s" % out_file if isinstance(exc, FileNotFoundError)
                    else str(exc).replace(r.workdir + os.sep, ""))
            named = [w for w in r.log.splitlines() if ERROR_WORDS.search(w)]
            raise bench.BenchError("\n".join(["%s: %s%s" % (job["name"], what, ":" if named else "")] + named))
        finally:
            if not self.keep:
                shutil.rmtree(r.workdir, ignore_errors=True)

    def stage_noise(self, job):
        """The white level of one stage's differential short-circuit output current noise at its balanced point,
        from the kit's own device models (.noise). Returns {'density': A^2/Hz, 'at': {Hz: A^2/Hz}} or {'why'}."""
        jt = self.auth["jitter"]["stage_noise"]
        f0 = job["f_ring_hz"]
        body = bench.stage_noise_deck(job["netlist"], job["vring"], job["vctl"], "noise.txt", jt["f_lo_hz"], jt["f_hi_hz"],
                                      jt["points_per_decade"], test_stage=job["test_stage"])
        try:
            tab = self.table(job, body, ["onoise_spectrum"], out_file="noise.txt", scale="frequency", min_rows=10)
        except (self.spice.SpiceError, bench.BenchError, OSError) as exc:
            return {"why": "the noise analysis failed: %s" % run_fault(exc)}
        fr, sp = tab["time"], tab["onoise_spectrum"]   # wrdata's first column is the scale: frequency here
        lo, hi = jt["white_from_f_ring"] * f0, jt["white_to_f_ring"] * f0
        density, points = bench.band_density(fr, sp, lo, hi)
        if points < 2:
            return {"why": "the noise analysis gave %d points between %.3g and %.3g Hz" % (points, lo, hi)}
        at = {}
        for want_f in (fr[0], f0, fr[-1]):
            k = min(range(len(fr)), key=lambda i: abs(fr[i] - want_f))
            at[fr[k]] = sp[k] * sp[k]
        return {"density": density, "at": at, "points": points, "band": (lo, hi)}

    def jitter(self, job):
        """One transient of the loaded ring with white current noise on phase nodes (job['sources']: a list of
        (tag, one-sided density in A^2/Hz, the nodes)), and the rms of neighbouring clock edges' displacement
        differences."""
        jt = self.auth["jitter"]
        period_ns = 1.0 / job["f_ring_ghz"]
        tstop = jt["settle_ns"] + (job["periods"] + 1) * period_ns
        extra = bench.noise_lines(job["sources"], jt["noise_step_ps"], job["seed"], tstop)
        step = jt["time_step_ps"]
        body = bench.ring_deck(job["netlist"], job["vring"], job["vctl"], job["load_f"], step, tstop, "wave.txt",
                               maxstep_ps=step * jt["max_step_factor"], extra_lines=extra)
        want = ["v(p%d)" % i for i in range(4)] + ["v(n%d)" % i for i in range(4)] + ["i(vring)"]
        try:
            tab = self.table(job, body, want)
            edges = bench.clock_edges(tab, jt["settle_ns"] * 1e-9)
            rms, n, dof = bench.adjacent_rms(edges)
            sr, vse = bench.node_figures(tab, jt["settle_ns"] * 1e-9)
        except (self.spice.SpiceError, bench.BenchError, OSError) as exc:
            return {"why": "the run failed: %s" % run_fault(exc)}
        per = (edges[-1] - edges[0]) / ((len(edges) - 1) / 4.0)
        return {"rms_s": rms, "intervals": n, "dof": dof, "slew_v_per_s": sr, "swing_se_v": vse, "period_s": per}

    def many(self, jobs):
        with ThreadPoolExecutor(self.jobs) as ex:
            return list(ex.map(self.run, jobs))


def corner_with(profile, name, vring):
    c = profile.corner(name)
    return {"process_section": c["process_section"], "supply_v": vring, "temperature_c": c["temperature_c"]}


def grid(vring, points):
    return [round(vring * k / (points - 1), 6) for k in range(points)]


def sweep_summary(vctls, results):
    """The oscillating points of a sweep, whether they are one unbroken run, and whether f is monotonic in vctl."""
    osc = [(v, r["frequency_ghz"]) for v, r in zip(vctls, results) if r.get("oscillates")]
    idx = [k for k, r in enumerate(results) if r.get("oscillates")]
    contiguous = bool(idx) and idx == list(range(idx[0], idx[-1] + 1))
    fs = [f for _, f in osc]
    up = all(b > a for a, b in zip(fs, fs[1:]))
    down = all(b < a for a, b in zip(fs, fs[1:]))
    return {"points": osc, "contiguous": contiguous, "monotonic": len(fs) >= 2 and (up or down),
            "fmax": max(fs) if fs else None, "fmin": min(fs) if fs else None, "count": len(fs)}


def vctl_for(summary, f):
    """The control voltage for f, by linear interpolation between the sweep points that bracket it, or None."""
    pts = summary["points"]
    for (v1, f1), (v2, f2) in zip(pts, pts[1:]):
        if min(f1, f2) <= f <= max(f1, f2) and f1 != f2:
            return v1 + (v2 - v1) * (f - f1) / (f2 - f1), (f2 - f1) / (v2 - v1)
    return None


def chi2_quantile(p, k):
    """Wilson-Hilferty: the p quantile of chi-square with k degrees of freedom."""
    # the normal quantile, by Acklam's rational approximation, good to about 1e-9
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    lo = 0.02425
    if p < lo:
        q = math.sqrt(-2 * math.log(p))
        z = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    elif p > 1 - lo:
        q = math.sqrt(-2 * math.log(1 - p))
        z = -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    else:
        q = p - 0.5
        r = q * q
        z = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)
    h = 2.0 / (9.0 * k)
    return k * (1 - h + z * math.sqrt(h)) ** 3


def centred(p):
    return [x - sum(p) / len(p) for x in p]


def spacing_stats(positions_by_seed, nominal, pooled):
    """Check 4's statistics. Each run's eight positions are taken about their own mean (a delay common to all eight
    phases is no error of spacing). Each phase's centre is its position in the run without mismatch (to first order
    mismatch moves a phase as often one way as the other, so the nominal run is the mean, with no sampling error);
    its spread is the rms of the seeds' deviations from it. Pooled (the parcel's four stages are one circuit, so
    by the ring's symmetry every phase has the same spread): one sd over all eight phases, with at most 7 degrees
    of freedom a seed (the eight centred deviations sum to zero) and as few as one. Not pooled: each phase its own
    sd, n degrees of freedom.
    Returns (sds, dof, offsets): offsets are the mean deviations from the nominal position, a check of the centre.

    The degrees of freedom are the least the data can have whatever the phases' correlation, one a seed: the
    pooled variance is a sum over seeds of a quadratic form in eight correlated deviations, which counts as few as
    one degree of freedom a seed when the eight move together (the passing stub's opposite phases correlate at
    -0.46 to -0.72: WF1, 2026-12-10). Each phase's own sd has its own n, one a seed, as before. The chance of a
    wrong pass this gives is tested by drawing seeds (tests/test_gate_f1.py, Decisions.test_wrong_pass_chance)."""
    n = len(positions_by_seed)
    nom = centred(nominal)
    devs = [[x - c for x, c in zip(centred(p), nom)] for p in positions_by_seed]
    offsets = [sum(d[k] for d in devs) / n for k in range(8)]
    if pooled:
        s = math.sqrt(sum(x * x for d in devs for x in d) / (8.0 * n))
        return [s] * 8, n, offsets
    return [math.sqrt(sum(d[k] ** 2 for d in devs) / n) for k in range(8)], n, offsets


def effective_dof(positions_by_seed, nominal):
    """For the record only, never judged on: the degrees of freedom a seed the eight deviations carry by their own
    sample covariance S, tr(S)^2 / tr(S^2) (between 1 and 7). It is biased low at a few seeds."""
    nom = centred(nominal)
    devs = [[x - c for x, c in zip(centred(p), nom)] for p in positions_by_seed]
    n = len(devs)
    if not n:
        return float("nan")
    s = [[sum(d[i] * d[j] for d in devs) / n for j in range(8)] for i in range(8)]
    tr = sum(s[i][i] for i in range(8))
    tr2 = sum(s[i][j] * s[j][i] for i in range(8) for j in range(8))
    return tr * tr / tr2 if tr2 > 0 else float("nan")


def spacing_figures(nominal, sds, dof, confidence):
    """(figure, lower, upper): max(centre + 3 sd) - min(centre - 3 sd) over the eight phases, in turns, with every
    sd at its estimate and at the ends of its one-sided interval of the given confidence (chi-square on dof)."""
    nom = centred(nominal)
    lo_f = math.sqrt(dof / chi2_quantile(confidence, dof))
    hi_f = math.sqrt(dof / chi2_quantile(1.0 - confidence, dof))

    def fig(f):
        return max(c + 3 * s * f for c, s in zip(nom, sds)) - min(c - 3 * s * f for c, s in zip(nom, sds))
    return fig(1.0), fig(lo_f), fig(hi_f)


def one_circuit(circuits):
    """Whether the four stages are one circuit: circuits is bench.Screened's, the text of each stage's own lines in ring
    order (bench.stage_circuit), so one ring_stage used four times is one, and so are ring_stage_0 to ring_stage_3 that
    hold the same lines."""
    return len(set(circuits)) == 1


def spacing_pooled(circuits):
    """Check 4 pools one sd over the eight phases only when the four stages are one circuit."""
    return one_circuit(circuits)


def look_seeds(first_seed, first_count, second_count):
    """Check 4's mismatch seeds: the first look's, then the second look's, which are new ones (they follow the
    first look's last), so the second look adds data and does not repeat it."""
    first = list(range(first_seed, first_seed + first_count))
    return first, list(range(first[-1] + 1, first[-1] + 1 + second_count))


def spacing_confidence(confidence, pooled):
    """Check 4's confidence for each of its two looks: one sd sets the figure when pooled, two otherwise."""
    return look_confidence(confidence, 2, 1 if pooled else 2)


def stages_to_analyse(circuits):
    """Check 8's ring stages whose noise is analysed: stage 0 for all four when they are one circuit, else each."""
    return [0] if one_circuit(circuits) else [0, 1, 2, 3]


def look_confidence(confidence, looks, sds_that_set_it=1):
    """The one-sided confidence of each look, so that over all the looks the chance of a wrong pass stays within
    1 - confidence (Bonferroni). With one pooled sd a wrong pass needs that sd's bound to fall short (one
    chance); with each phase's own sd the figure is set by two phases, the highest and the lowest, and a wrong
    pass needs either one's bound to fall short (two chances), so each is held to half."""
    return 1.0 - (1.0 - confidence) / (looks * sds_that_set_it)


def spacing_verdict(figure, lower, upper, line_turn):
    """Check 4 at one look: 'pass' when the upper end is within the line, 'fail' when the lower end is above it,
    else 'undecided' (the seeds do not settle it)."""
    if not all(number(x) for x in (figure, lower, upper)):
        return "fail"
    if upper <= line_turn:
        return "pass"
    if lower > line_turn:
        return "fail"
    return "undecided"


def rms_bounds(rms, dof, confidence):
    """The one-sided bounds of an rms of dof degrees of freedom at the confidence given (chi-square)."""
    return (rms * math.sqrt(dof / chi2_quantile(confidence, dof)), rms * math.sqrt(dof / chi2_quantile(1.0 - confidence, dof)))


def jitter_verdict(rms, lo, hi, line, pass_share, fail_multiple):
    """Check 8, by the lead's ruling of 2026-12-10: 'pass' only when the upper bound of the rms is at or under
    pass_share of the line (a half), 'fail' when its lower bound is above fail_multiple times the line (twice),
    else 'undecided', which is not a pass. The factor of 2 either way is the doubt of the conversion from the
    stage's noise to the ring's that nothing here can check (README, check 8). 'refused' when jitter_refusal names
    a reason (a figure or a line of zero or below, or the ruling's numbers out of order)."""
    if jitter_refusal(rms, lo, hi, line, pass_share, fail_multiple):
        return "refused"
    if not all(number(x) for x in (rms, lo, hi, line, pass_share, fail_multiple)) or not lo <= rms <= hi:
        return "fail"
    if hi <= pass_share * line:
        return "pass"
    if lo > fail_multiple * line:
        return "fail"
    return "undecided"


def jitter_refusal(rms, lo, hi, line, pass_share, fail_multiple):
    """Why check 8 cannot be judged on these numbers, or None: a figure, a bound or the line not above 0, or the
    ruling's pass_share not above 0 or not below its fail_multiple."""
    for name, v in (("the figure", rms), ("its lower bound", lo), ("its upper bound", hi), ("the line", line)):
        if number(v) and not v > 0:
            return "%s is not above 0 (%r)" % (name, v)
    if number(pass_share) and not pass_share > 0:
        return "the ruling's pass share is not above 0 (%r)" % pass_share
    if number(pass_share) and number(fail_multiple) and not pass_share < fail_multiple:
        return "the ruling's pass share (%r) is not below its fail multiple (%r)" % (pass_share, fail_multiple)
    return None


def noise_control_ok(read, expected, factor):
    """Check 8n: the density the gate's .noise path reads for its reference stage, against 2 x 4kT/R by hand,
    within a factor either way."""
    ratio = read / expected if number(read) and number(expected, above=0) else float("nan")
    return number(ratio) and 1.0 / factor <= ratio <= factor, ratio


def floor_ok(floor, rms, share_max):
    """Check 8's floor: the noiseless run's rms (the simulator's own) must be at most share_max of the figure."""
    share = floor / rms if number(floor, at_least=0) and number(rms, above=0) else float("nan")
    return number(share) and share <= share_max, share


def added_rms(total, base):
    """The rms a source added to a run moves the figure by: sqrt(total^2 - base^2), NaN if total is not above base."""
    if not (number(total) and number(base)) or not total > base:
        return float("nan")
    return math.sqrt(total * total - base * base)


def model_rms(density, swing_se, cap_f, slew):
    """The hand model (README, check 8): sigma_adj^2 = S_i V_se / (C^2 SR_d^3)."""
    if not all(number(x, above=0) for x in (density, swing_se, cap_f, slew)):
        return float("nan")
    return math.sqrt(density * swing_se / (cap_f * cap_f * slew ** 3))


def control_ok(measured, predicted, factor):
    """Check 8's control: the measured move within a factor of the model's, either way."""
    ratio = measured / predicted if number(measured) and number(predicted, above=0) else float("nan")
    in_factor = number(ratio) and 1.0 / factor <= ratio <= factor
    return in_factor, ratio


def scale_ok(moved, moved_scaled, scale, tolerance):
    """Check 8's control: scale times the density must move the figure by sqrt(scale) times as much."""
    want = math.sqrt(scale)
    got = moved_scaled / moved if number(moved, above=0) and number(moved_scaled) else float("nan")
    scales = number(got) and abs(got / want - 1.0) <= tolerance
    return scales, got, want


# ------------------------------------------------------------------ the decisions, each on its own (tested by tests/)

def reach_ok(fmax, line_ghz):
    """Check 1: the highest frequency of the sweep is at or above the line."""
    return number(fmax) and fmax >= line_ghz


def cover_ok(summary, band):
    """Check 3: the oscillating points are one unbroken, monotonic run that spans the band. Returns (ok, reasons)."""
    why = []
    if not summary["contiguous"]:
        why.append("the points that oscillate are not one unbroken run")
    if not summary["monotonic"]:
        why.append("the frequency is not monotonic in the control")
    if not number(summary["fmin"]) or summary["fmin"] > band[0]:
        why.append("the lowest is above %.4g GHz" % band[0] if number(summary["fmin"]) or summary["fmin"] is None
                   else "the lowest is not a number (%r)" % (summary["fmin"],))
    if not number(summary["fmax"]) or summary["fmax"] < band[1]:
        why.append("the highest is below %.4g GHz" % band[1] if number(summary["fmax"]) or summary["fmax"] is None
                   else "the highest is not a number (%r)" % (summary["fmax"],))
    return not why, why


def mismatch_acting(sds, min_sd):
    """Check 4's guard: some phase must move between seeds. Phase 0 is the reference and never moves."""
    return bool(sds) and all(number(s) for s in sds) and max(sds) > min_sd


def doubling_ok(f0, f1, f2, tol):
    """Check 6a: from the frequencies at load 0, L and 2L. Returns (ok, predicted f at 2L, predicted fall, fall)."""
    if not all(number(f, above=0) for f in (f0, f1, f2)):
        return False, float("nan"), float("nan"), float("nan")
    t0, t1 = 1.0 / f0, 1.0 / f1
    f2_pred = 1.0 / (2 * t1 - t0) if 2 * t1 - t0 > 0 else float("nan")
    fall_pred = f1 - f2_pred
    fall = f1 - f2
    ok = number(fall_pred) and fall_pred > 0 and abs(fall - fall_pred) <= tol * fall_pred
    return ok, f2_pred, fall_pred, fall


def swap_ok(f_slow, f_swapped, min_rise):
    """Check 6b: the fast process section must raise the frequency by at least min_rise."""
    rise = f_swapped / f_slow - 1.0 if number(f_slow, above=0) and number(f_swapped) else float("nan")
    return number(rise) and rise >= min_rise, rise


def verdict_line(passed, line_ghz, row_line_ghz):
    """The last line. At any line but the row's it says so, in words."""
    if abs(line_ghz - row_line_ghz) < 1e-9:
        return "GATE F1: %s" % ("PASSED" if passed else "NOT PASSED")
    return "GATE F1: %s AGAINST %.4g GHZ GIVEN ON THE COMMAND LINE, NOT F1'S LINE OF %.4g GHZ" % (
        "PASSED" if passed else "NOT PASSED", line_ghz, row_line_ghz)


# ------------------------------------------------------------------ the gate

BOLTZMANN = 1.380649e-23   # J/K, exact in the SI


def check8(sim, auth, ctx):
    """Check 8, adjacent-edge random jitter at 5 Gb/s, on the ring already set to its frequency. ctx holds: base
    (the job's common keys: kit, corner, netlist, vring, vctl, load_f, f_ring_ghz, seed), unloaded (the job of the
    unloaded ring at the same control), load_f, line (ps rms), report (ring_adjacent_edge_report's row), ui_ps,
    stage_ks (the ring stages whose noise is analysed: one when the four are one circuit, else all four).
    Everything it prints goes through say(), note() and finite(); tests drive it with a simulator of their own
    (tests/test_revision.py, class Check8)."""
    jt = auth["jitter"]
    base = ctx["base"]
    line_j = ctx["line"]
    f_ring_hz = base["f_ring_ghz"] * 1e9
    p8, n8 = bench.phase_nodes()
    every = p8 + n8

    # 8n: the .noise path read against a density known by hand
    nc = jt["noise_control"]
    temp_k = base["corner"]["temperature_c"] + 273.15
    expect = 2.0 * 4.0 * BOLTZMANN * temp_k / nc["r_ohm"]
    ref = sim.run(dict(base, kind="noise", name="f1_noise_ref", netlist=bench.reference_stage(nc["r_ohm"]), test_stage=0,
                       f_ring_hz=f_ring_hz))
    ok_n = False
    if "why" in ref:
        say("fail", "8n  the control of the noise analysis: %s" % ref["why"])
    elif finite("8n ", "the reference stage's noise density", ref["density"]):
        ok_n, ratio_n = noise_control_ok(ref["density"], expect, nc["factor"])
        say("pass" if ok_n else "fail",
            "8n  the control of the noise analysis: the gate's reference stage (each output tied to the supply by %g ohm, at %.4g C) read by the gate's own .noise path gives %.4g A^2/Hz for the difference of its outputs' short-circuit currents; 2 x 4kT/R by hand is %.4g; ratio %.3f, within a factor of %g either way: %s"
            % (nc["r_ohm"], base["corner"]["temperature_c"], ref["density"], expect, ratio_n, nc["factor"], "yes" if ok_n else "no"))

    # the stage's own noise: each distinct stage analysed, each stage's outputs given half its own density
    dens = {}
    for k in ctx["stage_ks"]:
        nz = sim.run(dict(base, kind="noise", name="f1_stage_noise_%d" % k, test_stage=k, f_ring_hz=f_ring_hz))
        if "why" in nz:
            say("fail", "8   the noise of ring stage %d: %s" % (k, nz["why"]))
            return
        if not finite("8  ", "the noise density of ring stage %d" % k, nz["density"]):
            return
        dens[k] = nz["density"]
        note("8   ring stage %d at its balanced point (.noise, the kit's device models): the difference of its two outputs' short-circuit currents has %.3g A^2/Hz on average over %.3g to %.3g GHz (%d points); %s"
             % (k, nz["density"], nz["band"][0] / 1e9, nz["band"][1] / 1e9, nz["points"],
                "; ".join("%.3g A^2/Hz at %.3g Hz" % (d, f) for f, d in sorted(nz["at"].items()))))
    if len(ctx["stage_ks"]) == 1:
        k = ctx["stage_ks"][0]
        own_sources = [["own", dens[k] / 2.0, every]]
        note("8   the four stages are one circuit, so that one analysis stands for all four: each of the eight phase nodes is given its own white current of %.3g A^2/Hz in the transient (half the difference's density), independent of the others" % (dens[k] / 2.0))
    else:
        own_sources = [["own%d" % k, dens[k] / 2.0, bench.stage_outputs(k)] for k in ctx["stage_ks"]]
        note("8   the four stages are not one circuit, so each was analysed: stage k's two output nodes are each given their own white current of half stage k's density (%s), independent of the others"
             % ", ".join("stage %d %.3g A^2/Hz" % (k, dens[k] / 2.0) for k in ctx["stage_ks"]))
    s_mean = sum(s[1] * len(s[2]) for s in own_sources) / 8.0

    scale = jt["control"]["scale"]
    runs = [dict(base, kind="jitter", name="f1_jit_quiet", periods=jt["quiet_periods"], sources=[]),
            dict(base, kind="jitter", name="f1_jit_own", periods=jt["periods"], sources=own_sources),
            ctx["unloaded"]]
    q, own, unl = sim.many(runs)
    bad = [(n_, r_["why"]) for n_, r_ in (("noiseless", q), ("with the stage's noise", own)) if "why" in r_]
    if not unl.get("oscillates"):
        bad.append(("unloaded", unl.get("why", "it does not oscillate")))
    ctl = ctl2 = None
    if not bad:
        # the hand model's inputs, all from the gate's own noiseless runs
        per0 = 1e-9 / unl["frequency_ghz"]
        per1 = q["period_s"]
        load = ctx["load_f"]
        c_self = load * per0 / (per1 - per0) if per1 > per0 else float("nan")
        cap = load + c_self
        # the known source is sized by the hand model to move the figure by move_in_lines lines
        want_move = jt["control"]["move_in_lines"] * line_j * 1e-12
        k_dens = want_move ** 2 * cap ** 2 * q["slew_v_per_s"] ** 3 / q["swing_se_v"] if number(cap, above=0) else float("nan")
        if not finite("8a ", "the known source's density", k_dens):
            bad.append(("the known source", "its density could not be set"))
        else:
            ctl, ctl2 = sim.many([
                dict(base, kind="jitter", name="f1_jit_ctl", periods=jt["periods"], sources=own_sources + [["known", k_dens, every]]),
                dict(base, kind="jitter", name="f1_jit_ctl_scaled", periods=jt["periods"], sources=own_sources + [["known", scale * k_dens, every]])])
            bad += [(n_, r_["why"]) for n_, r_ in (("with the known source", ctl), ("with the known source scaled", ctl2)) if "why" in r_]
    if bad:
        say("fail", "8   the jitter runs: %s" % "; ".join("%s: %s" % b_ for b_ in bad))
        return
    ok_all = ok_n
    pred_k = model_rms(k_dens, q["swing_se_v"], cap, q["slew_v_per_s"])
    note("8   the hand model's inputs (noiseless runs): SR_d %.4g V/ps, V_se %.4g V, period %.2f ps loaded and %.2f ps unloaded, so C_self %.4g fF and C %.4g fF"
         % (q["slew_v_per_s"] * 1e-12, q["swing_se_v"], per1 * 1e12, per0 * 1e12, c_self * 1e15, cap * 1e15))
    moved = added_rms(ctl["rms_s"], own["rms_s"])
    moved2 = added_rms(ctl2["rms_s"], own["rms_s"])
    factor = jt["control"]["model_factor"]
    if finite("8a ", "the move by the known source", moved) and finite("8a ", "the hand model's figure", pred_k):
        ok, ratio = control_ok(moved, pred_k, factor)
        ok_all &= ok
        say("pass" if ok else "fail",
            "8a  the control: a known white current of %.3g A^2/Hz (%.3g times the stage's own, a node) added on every phase node (sized by the hand model to move the figure by %g of the line) moves it by %.4g ps rms (%.4g with it, %.4g without); the hand model, written first, gives %.4g ps; ratio %.3f, within a factor of %g either way: %s"
            % (k_dens, k_dens / s_mean, jt["control"]["move_in_lines"], moved * 1e12, ctl["rms_s"] * 1e12, own["rms_s"] * 1e12, pred_k * 1e12, ratio, factor, "yes" if ok else "no"))
    else:
        ok_all = False
    if finite("8b ", "the move by the scaled source", moved2) and finite("8b ", "the move by the known source", moved):
        ok, got, want = scale_ok(moved, moved2, scale, jt["control"]["scale_tolerance"])
        ok_all &= ok
        say("pass" if ok else "fail",
            "8b  the control: %g times that density moves the figure by %.4g ps rms, %.3f times the first; sqrt(%g) = %.3f wanted, within %g%% (this shows the measure is linear in the density, nothing more): %s"
            % (scale, moved2 * 1e12, got, scale, want, 100 * jt["control"]["scale_tolerance"], "yes" if ok else "no"))
    else:
        ok_all = False
    if finite("8c ", "the noiseless rms", q["rms_s"]) and finite("8c ", "the figure", own["rms_s"]):
        ok, share = floor_ok(q["rms_s"], own["rms_s"], jt["floor_share_max"])
        ok_all &= ok
        say("pass" if ok else "fail",
            "8c  the floor: with no noise source the same measure gives %.3g fs over %d intervals, %.2g of the figure (at most %g)"
            % (q["rms_s"] * 1e15, q["intervals"], share, jt["floor_share_max"]))
    else:
        ok_all = False
    rms = own["rms_s"] * 1e12
    conf = jt["confidence"]
    lo, hi = rms_bounds(rms, own["dof"], conf)
    half, twice = jt["pass_share"], jt["fail_multiple"]
    text = ("8   adjacent-edge random jitter at 5 Gb/s (ring at %.4g GHz, vctl %.4g V, slow corner, loaded, no mismatch; clock edges one bit apart, %.4g ps): the stage's own noise from the kit's models by a transient over %d periods (%d intervals, %d degrees of freedom, noise seed %s): %.4g ps rms, one-sided %g%% bounds %.4g to %.4g, against the line %.4g ps rms, judged by the lead's ruling: a pass at or under %g of it, a fail above %g times it"
            % (base["f_ring_ghz"], base["vctl"], ctx["ui_ps"], jt["periods"], own["intervals"], own["dof"], base["seed"], rms, 100 * conf, lo, hi, line_j, half, twice))
    if not ok_all:
        say("fail", text + "; NOT JUDGED: the measurement failed its control above")
    elif finite("8  ", "the jitter's lower bound", lo) and finite("8  ", "the jitter's upper bound", hi):
        vd = jitter_verdict(rms, lo, hi, line_j, half, twice)
        if vd == "pass":
            say("pass", text)
        elif vd == "refused":
            say("fail", text + "; REFUSED: " + jitter_refusal(rms, lo, hi, line_j, half, twice))
        elif vd == "fail":
            say("fail", text)
        else:
            say("fail", text + "; NOT DECIDED: the figure's bounds lie between %g of the line and %g times it, where the conversion's own doubt could put the ring's true figure on either side; that is not a pass" % (half, twice))
    rep = ctx["report"]
    say("report", "8   beside it (pass_lines.F1.ring_adjacent_edge_report): %.4g ps rms assumed until F1 measured it; %.4g ps rms leaves nothing for the output stage (set by %s)"
        % (rep["assumed_ps_rms"], rep["nothing_left_for_the_stage_ps_rms"], rep["set_by"]))
    say("report", "8   what this measures and what it does not: the transient resolves the injected noise (8a to 8c, 8b only its linearity); 8n holds the reading of the noise analysis against a known density; whether the injected noise is the ring's own is a model the simulator cannot check, which is why a pass needs half the line (README, check 8)")


def main(argv):
    ap = Parser(description="Gate F1: the ring.")
    ap.add_argument("--profile", default="profiles/ihp-sg13g2.json")
    ap.add_argument("--generator", default="cells/ring/generate.py")
    ap.add_argument("--line-ghz", type=float, default=None)
    ap.add_argument("--sky130-profile", default="profiles/sky130A.json")
    ap.add_argument("--work", default="build/gate-F1")
    ap.add_argument("--only", default=None)
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--all", action="store_true",
                    help="go on after the first failed check (the verdict is the same; the run is longer)")
    ap.add_argument("--more-reports", action="store_true",
                    help="also the reports that take long: the other supply option's sweep and its reach, the core "
                         "option at the top of its range, and sky130A")
    ap.add_argument("--keep-waves", action="store_true", help="keep each simulator run's directory under build/sim")
    args = ap.parse_args(argv)
    started = start_faults(sys.flags, getattr(sys, "_xoptions", {}), getattr(sys, "pycache_prefix", None),
                           sys.warnoptions) if SELF_CHECK else []
    if started:
        out("gate F1: the ring (cells/ring/gate/check.py)")
        for w in started:
            say("fail", "(C)  the gate was not started as `python3 -I -B`: %s; code a parcel planted may have run" % w)
        out("%d checks: 0 passed, %d failed; 0 reported" % (len(started), len(started)))
        out("GATE F1: NOT PASSED")
        return 1
    if LOAD_FAILS:
        out("gate F1: the ring (cells/ring/gate/check.py)")
        for w in LOAD_FAILS:
            say("fail", "(A)  %s" % w)
        out("%d checks: 0 passed, %d failed; 0 reported" % (len(LOAD_FAILS), len(LOAD_FAILS)))
        out("GATE F1: NOT PASSED")
        return 1
    if args.only is not None and not [p for p in args.only.split(",") if p.strip()]:
        out("gate F1: --only names no part (%r); it takes one or more of %s" % (brief(args.only, 40), ", ".join(PARTS)))
        out("GATE F1: NOT PASSED")
        return 2
    if args.jobs < 1:
        out("gate F1: --jobs must be 1 or more")
        out("GATE F1: NOT PASSED")
        return 2
    t_start = time.monotonic()
    os.chdir(ROOT)
    # One thread a simulator run: every deck the gate writes says `set num_threads=1` in its .control
    # (bench.ring_deck; the lead's rule of 23:05). The environment variable is set as well; it costs nothing.
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OMP_THREAD_LIMIT"] = "1"

    only = None
    if args.only is not None:
        only = [p.strip() for p in args.only.split(",") if p.strip()]
        for p in only:
            if p not in PARTS:
                out("gate F1: --only takes %s; not '%s'" % (", ".join(PARTS), brief(p, 40)))
                out("GATE F1: NOT PASSED")
                return 2

    def doing(part):
        return only is None or part in only

    # (a) Read first: everything the gate rests on is read here, before any process of the parcel's exists.
    targets = read_json_strict(os.path.join(ROOT, "spec", "targets.json"))
    auth = read_json_strict(os.path.join(HERE, "authority.json"))
    pl = targets.get("pass_lines") if isinstance(targets, dict) else None
    lines = pl.get("F1") if isinstance(pl, dict) else None
    faults = [("spec/targets.json pass_lines.F1." + k if not k.startswith(("stand_ins", "rates")) else "spec/targets.json " + k, w)
              for k, w in line_faults(lines) + (other_faults(targets) if isinstance(targets, dict) else [])]
    faults += [("cells/ring/gate/authority.json " + k, w) for k, w in authority_faults(auth)]
    if faults:
        out("gate F1: the ring (cells/ring/gate/check.py)")
        for k, w in faults:
            say("fail", "(lines)  %s: %s" % (k, w))
        out("%d checks: 0 passed, %d failed; 0 reported" % (len(faults), len(faults)))
        out("GATE F1: NOT PASSED")
        return 1
    stand = targets["stand_ins"]["interpolator_load"]
    rate_key, ring_ghz_5, ui_ps_5 = rate_5(targets)
    profile_bytes = open(args.profile, "rb").read() if os.path.isfile(args.profile) else None
    sky_bytes = open(args.sky130_profile, "rb").read() if os.path.isfile(args.sky130_profile) else None
    sky_prof = None
    if sky_bytes is not None:
        try:
            sky_prof = profile_mod.load(args.sky130_profile)
        except profile_mod.ProfileError as exc:
            sky_prof = "the sky130A profile does not load: %s" % one_line(exc)
    row_line = lines["schematic_line_ghz"]
    line = row_line if args.line_ghz is None else args.line_ghz
    at_row_line = abs(line - row_line) < 1e-9
    if not at_row_line:
        MARK["text"] = "GIVEN LINE %.4g GHZ, NOT F1'S: " % line

    out("gate F1: the ring (cells/ring/gate/check.py)")
    out("  profile   %s  sha256 %s" % (args.profile, sha256(args.profile)[:16] if os.path.isfile(args.profile) else "(missing)"))
    out("  generator %s  sha256 %s" % (args.generator, sha256(args.generator)[:16] if os.path.isfile(args.generator) else "(missing)"))
    if at_row_line:
        out("  reach line %.4g GHz: the row's line (spec/targets.json pass_lines.F1.schematic_line_ghz)" % line)
    else:
        out("  reach line %.4g GHz, GIVEN ON THE COMMAND LINE. It is not F1's line, which is %.4g GHz "
              "(spec/targets.json pass_lines.F1.schematic_line_ghz). A pass here is not F1's pass." % (line, row_line))
    sys.stdout.flush()

    before = {}
    watched = []

    def verdict():
        if before:
            after = hash_all(watched)
            changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
            if changed:
                say("fail", "(a)  %d file(s) the gate rests on changed during the run, %s among them: nothing above can be trusted"
                    % (len(changed), rel(changed[0])))
        none_alive = True
        try:
            look_for_leftovers("before the last line")
        except Survivors as exc:
            none_alive = False
            say("fail", "(B)  %s; nothing above is judged" % exc)
        if LEFT[0] and none_alive:
            note("the generator left %d process(es) behind, running or ended and not yet reaped; the gate stopped them, and a look found none alive" % LEFT[0])
        for w in self_check("before its last line"):
            say("fail", w)
        total = OUT["pass"] + OUT["fail"]
        out("%d checks: %d passed, %d failed; %d reported" % (total, OUT["pass"], OUT["fail"], OUT["report"]))
        out("time taken in %d s" % (time.monotonic() - t_start))
        if only is not None:
            out("GATE F1: part run (--only %s), no verdict" % ",".join(only))
            return 3
        passed = OUT["fail"] == 0 and OUT["pass"] > 0
        out(verdict_line(passed, line, row_line))
        return 0 if passed else 1

    # ---- the profile
    try:
        if profile_bytes is None:
            raise profile_mod.ProfileError("there is no profile at %s" % args.profile)
        prof = profile_mod.load(args.profile)
    except profile_mod.ProfileError as exc:
        say("fail", "5a  the profile does not load: %s" % one_line(exc))
        return verdict()
    kit = prof.kit
    if kit != auth["kit"]:
        say("fail", "5a  the profile is for kit %s; this gate's claims are on %s" % (kit, auth["kit"]))
        return verdict()

    # ---- the supply options, as the gate applies them
    so = auth["supply_options"]
    options = so["order"]
    volts = {}
    for name in options:
        o = so[name]
        if "from_profile_supply" in o:
            v = prof.supply(o["from_profile_supply"]).value()
            volts[name] = {"slow_v": v, "fast_v": v}
        else:
            volts[name] = {"slow_v": o["slow_v"], "fast_v": o["fast_v"]}
    for name in options:
        out("  supply option %-15s ring supply %.3g V at the slow corner, %.3g V at the fast (%s)"
              % (name, volts[name]["slow_v"], volts[name]["fast_v"], so[name]["standing"]))
    supplies = {"kit": kit, "options": volts,
                "about": "D12's supply options as gate F1 applies them: the ring's own supply, in volts, at the slow and the fast corner."}
    # files read again after the parcel's code has run (the simulator reads the kit's on every run): hashed now,
    # checked before the verdict
    watched = [os.path.join(ROOT, "spec", "targets.json"), os.path.join(HERE, "authority.json")]
    try:
        watched += kit_files(kit)
        if isinstance(sky_prof, profile_mod.Profile):
            watched += kit_files(sky_prof.kit)
    except RuntimeError as exc:
        note("the kit's files are not hashed: %s" % brief(exc, 120))
    before = hash_all(watched)
    LOOK_S[0] = auth["generator"]["leftover_s"]
    # (c) Close the process before the first process of the parcel's.
    try:
        note(close_process())
    except Refused as exc:
        say("fail", "5a  %s" % exc)
        return verdict()

    # (A) Nothing the gate holds came from a place the parcel's process can write: checked directly before the first
    # generator starts (and again before the last line, in verdict()).
    os.environ["PATH"] = trusted_path(os.environ.get("PATH"))
    alien = self_check("before the first generator")
    if alien:
        for w in alien:
            say("fail", w)
        return verdict()

    # ---- 5: the generator, before any simulation
    work = os.path.abspath(args.work)
    os.makedirs(work, exist_ok=True)
    gen_dir = os.path.join(work, "gen")
    netlists = {}
    pred = None
    try:
        if not os.path.isfile(args.generator):
            raise Refused("there is no generator at %s" % args.generator)
        run_generator(args.generator, profile_bytes, supplies, gen_dir, auth["generator"]["timeout_s"])
        pred, pred_hash = read_prediction(gen_dir, options, auth["generator"]["prediction_tolerance"])
    except Refused as exc:
        say("fail", "5a  the generator: %s" % brief(exc))
        return verdict()
    say("pass", "5a  the generator ran as its own process and wrote prediction.json, well formed (sha256 %s), before any simulation" % pred_hash[:16])
    claimed = pred["claimed_option"]
    for name in options:
        p = pred["options"][name]
        say("report", "5a  predicted from the profile before any simulation, option %s: %.4g ps a stage, %.4g GHz (%s)"
            % (name, p["stage_delay_ps"], p["frequency_ghz"], brief(p["from"], 160)))
    note("the parcel claims the option '%s'; reach, cover, the controls, jitter and spacing are held there, the other is reported" % claimed)
    nl = auth["netlist"]
    refused = False
    for name in options:
        try:
            netlists[name], count = read_stage(gen_dir, name, nl["devices"], nl["params"], nl["device_nodes"])
        except Refused as exc:
            say("fail", "5b  option %s: %s" % (name, exc))
            refused = True
            continue
        say("pass", "5b  option %s: the stage netlist holds only subcircuits of the kit's devices (%s devices a stage%s, every one given mm_ok=1 by the gate)"
            % (name, count if isinstance(count, int) else "/".join(map(str, count)), "" if isinstance(count, int)
               else ", four stages that are one circuit" if one_circuit(netlists[name].circuits) else ", four stages that are not one circuit"))
    if refused:
        note("the gate does not simulate a netlist it has refused; nothing further is run")
        return verdict()
    if doing("generator"):
        scaled_dir = os.path.join(work, "gen_scaled")
        scale = auth["generator"]["profile_scale"]
        try:
            os.makedirs(work, exist_ok=True)
            sp = os.path.join(work, "profile_scaled.json")
            scaled = scaled_profile(profile_bytes, rel(args.profile), sp, scale)
            run_generator(args.generator, scaled, supplies, scaled_dir, auth["generator"]["timeout_s"])
            same = []
            for name in options:
                try:
                    other, _ = read_stage(scaled_dir, name, nl["devices"], nl["params"], nl["device_nodes"])
                except Refused as exc:
                    raise Refused("option %s: %s" % (name, exc))
                if device_sizes(other) == device_sizes(netlists[name]):
                    same.append(name)
            if same:
                say("fail", "5c  with every gate delay and chain delay of the profile times %g the generator writes the same device sizes (option %s): its sizes do not come from the profile's gate delay" % (scale, ", ".join(same)))
            else:
                say("pass", "5c  with every gate delay and chain delay of the profile times %g the generator writes different device sizes, for every option" % scale)
        except (Refused, OSError, profile_mod.ProfileError) as exc:
            say("fail", "5c  the generator on the profile with its gate and chain delays times %g: %s" % (scale, one_line(exc)))

    if only is not None and not any(doing(p) for p in PARTS if p != "generator"):
        return verdict()

    look_for_leftovers("before the first simulation")
    sim = Sim(kit, args.jobs, auth, keep=args.keep_waves)
    npts = auth["control"]["sweep_points"]
    units = lines["interpolators_per_phase"] * stand["range"][1]
    units_low = lines["interpolators_per_phase"] * stand["range"][0]
    more = args.more_reports

    def stop_here():
        """After the first failed check the gate stops, unless --all: the verdict cannot change after a FAIL, and a
        failing ring run to the end takes as long as a passing one."""
        if OUT["fail"] and not args.all:
            note("the gate stops at its first failed check; --all runs the rest (the verdict is the same)")
            return True
        return False

    def job(kind, corner_name, option, vring, vctl, load_f, name, seed=None, section=None, kit_=None, netlist=None):
        corner = corner_with(prof, corner_name, vring)
        if section:
            corner["process_section"] = section
        return {"kind": kind, "kit": kit_ or kit, "corner": corner, "netlist": netlist or netlists[option], "vring": vring,
                "vctl": vctl, "load_f": load_f, "name": name, "seed": seed}

    def measure_cin(corner_name, option, vring, netlist=None, kit_=None, prof_=None):
        """The stage input's capacitance, in the unloaded ring, at the highest point of the control that oscillates:
        (farads, the control's volts, the runs made), the first two None when none gave one."""
        tried = []
        for v in reversed(grid(vring, npts)):
            pr = prof_ or prof
            c = pr.corner(corner_name)
            j = {"kind": "cin", "kit": kit_ or kit, "corner": {"process_section": c["process_section"], "supply_v": vring, "temperature_c": c["temperature_c"]},
                 "netlist": netlist or netlists[option], "vring": vring, "vctl": v, "load_f": 0.0, "name": "f1_cin_%s_%s" % (option, corner_name), "seed": None}
            r = sim.run(j)
            if r.get("oscillates") and r.get("cin_f"):
                return r["cin_f"], v, tried
            tried.append(r if not r.get("oscillates") else {"why": "it oscillates, and its input capacitance came out as %r" % r.get("cin_f")})
        return None, None, tried

    # ---- the input capacitance, then the sweeps: the claimed option at the slow and the fast corner; the other
    # options' slow sweeps only with --more-reports (they are reported, never judged)
    cin = {}
    sweeps = {}

    def sweep_part(need, what):
        t0 = time.monotonic()
        cins = [measure_cin(c_, n_, v_) for n_, c_, v_ in need]
        for (n_, c_, _), r in zip(need, cins):
            cin[(n_, c_)] = r
        for (name, corner_name, vring), (c, v, tried) in zip(need, cins):
            if c is None:
                note("option %s, %s corner, %.3g V: the unloaded ring oscillates at no point of the control; its input capacitance cannot be measured: %s" % (name, corner_name, vring, no_oscillation(tried)))
            else:
                note("option %s, %s corner, %.3g V: one stage input is %.3f fF (measured in the unloaded ring at vctl %.3g V); the load on each phase is %g of them, %.3f fF"
                     % (name, corner_name, vring, c * 1e15, v, units, units * c * 1e15))
        sweep_jobs = [((n_, c_), v_, cin[(n_, c_)][0]) for n_, c_, v_ in need if cin[(n_, c_)][0] is not None]
        flat = []
        for key, vring, c in sweep_jobs:
            for v in grid(vring, npts):
                flat.append(job("sweep", key[1], key[0], vring, v, units * c, "f1_sweep_%s_%s" % key))
        res = sim.many(flat)
        k = 0
        for key, vring, c in sweep_jobs:
            vs = grid(vring, npts)
            sweeps[key] = (vs, res[k:k + npts], sweep_summary(vs, res[k:k + npts]))
            k += npts
        for key, vring, c in sweep_jobs:
            vs, rs, _ = sweeps[key]
            note("sweep, option %s, %s corner: %s" % (key[0], key[1], "; ".join(
                "%.3g V %s" % (v, ("%.4g GHz" % r["frequency_ghz"]) if r.get("oscillates") else "-") for v, r in zip(vs, rs))))
        note("%s: input capacitance and sweep in %d s" % (what, time.monotonic() - t0))

    # the slow corner first: reach (check 1) is judged on it before the fast corner is run
    need = [(claimed, "slow", volts[claimed]["slow_v"])]
    if more:
        need += [(name, "slow", volts[name]["slow_v"]) for name in options if name != claimed]
    sweep_part(need, "slow corner")

    # ---- 1: reach
    def reach_of(name):
        s = sweeps.get((name, "slow"))
        return s[2]["fmax"] if s else None

    def silence(name, corner_name):
        """Why the ring did not oscillate at a corner: the sweep's runs, or the unloaded ring's where that kept the sweep
        from being run."""
        s = sweeps.get((name, corner_name))
        return no_oscillation(s[1] if s else cin[(name, corner_name)][2])
    if doing("reach"):
        for name in options:
            if name != claimed and (name, "slow") not in sweeps:
                say("report", "1   option %s (%.3g V): not swept in this run (not the claimed option; --more-reports sweeps it)" % (name, volts[name]["slow_v"]))
                continue
            f = reach_of(name)
            p = pred["options"][name]["frequency_ghz"]
            text = ("option %s (%.3g V), slow corner, schematic, %g interpolator loads, each %g stage input, on every phase: highest frequency %s against the line %.4g GHz; predicted %.4g GHz"
                    % (name, volts[name]["slow_v"], lines["interpolators_per_phase"], stand["range"][1],
                       ("%.4g GHz" % f) if f is not None else "none (it does not oscillate; %s)" % silence(name, "slow"), line, p))
            if name != claimed:
                say("report", "1   " + text + " (not the claimed option: reported)")
            elif f is None:
                say("fail", "1   " + text)
            elif finite("1  ", "the highest frequency of option %s" % name, f):
                say("pass" if reach_ok(f, line) else "fail", "1   " + text)

    if stop_here():
        return verdict()
    sweep_part([(claimed, "fast", volts[claimed]["fast_v"])], "fast corner")

    # ---- 3: cover
    band = lines["covers_band_at_fast_corner_ghz"]
    if doing("cover"):
        for corner_name in ("slow", "fast"):
            s = sweeps.get((claimed, corner_name))
            if s is None:
                say("fail", "3   option %s, %s corner: no sweep (the ring did not oscillate unloaded; %s)" % (claimed, corner_name, silence(claimed, corner_name)))
                continue
            sm = s[2]
            if not all(finite("3  ", "the %s corner's %s frequency" % (corner_name, w), sm[w]) for w in ("fmin", "fmax") if sm[w] is not None):
                continue
            ok, why = cover_ok(sm, band)
            if not ok and sm["count"] < len(s[1]):
                why = why + ["points at which it does not oscillate: %s" % silence(claimed, corner_name)]
            say("pass" if ok else "fail", "3   option %s, %s corner (%.3g V), loaded: the control tunes from %s to %s GHz over %d points, against the band %.4g to %.4g GHz%s"
                % (claimed, corner_name, volts[claimed]["%s_v" % corner_name], "%.4g" % sm["fmin"] if sm["fmin"] else "-",
                   "%.4g" % sm["fmax"] if sm["fmax"] else "-", sm["count"], band[0], band[1], ("; " + "; ".join(why)) if why else ""))
    if stop_here():
        return verdict()

    slow = sweeps.get((claimed, "slow"))
    c_slow = cin[(claimed, "slow")][0]
    vr = volts[claimed]["slow_v"]
    if slow is None:
        for part, label in (("controls", "6  "), ("jitter", "8  "), ("spacing", "4  ")):
            if doing(part):
                say("fail", "%s option %s: the ring does not oscillate unloaded at the slow corner, so nothing more can be run there: %s" % (label, claimed, silence(claimed, "slow")))
        return verdict()

    # ---- 6: the controls, at the control that puts the loaded ring at the middle of the band (from the slow
    # sweep), or at the reach point if the sweep does not cross the middle. At the top of the control an unloaded
    # ring runs far above the band, where a ring with little gain to spare may not oscillate at all.
    ctl_v = None
    reach_v = None
    mid = 0.5 * (band[0] + band[1])
    if slow[2]["points"]:
        at_mid = vctl_for(slow[2], mid)
        reach_v = max(slow[2]["points"], key=lambda p: p[1])[0]
        ctl_v = at_mid[0] if at_mid else reach_v
        where = ("the control for %.4g GHz loaded, the middle of the band" % mid) if at_mid else "the reach point's control (the sweep does not cross the middle of the band)"
    if doing("controls"):
        if ctl_v is None:
            say("fail", "6a  doubling the load: no point of the control to run it at")
            say("fail", "6b  swapping the process section: no point of the control to run it at")
        else:
            note("6   the controls are run at vctl %.4g V, %s" % (ctl_v, where))
            fast_section = prof.corner("fast")["process_section"]
            jobs = [job("sweep", "slow", claimed, vr, ctl_v, 0.0, "f1_dbl0"),
                    job("sweep", "slow", claimed, vr, ctl_v, units * c_slow, "f1_dbl1"),
                    job("sweep", "slow", claimed, vr, ctl_v, 2 * units * c_slow, "f1_dbl2"),
                    job("sweep", "slow", claimed, vr, ctl_v, units * c_slow, "f1_swap", section=fast_section)]
            r0, r1, r2, rs = sim.many(jobs)
            if all(r.get("oscillates") for r in (r0, r1, r2)):
                tol = auth["controls"]["doubling"]["tolerance"]
                ok, f2_pred, fall_pred, fall = doubling_ok(r0["frequency_ghz"], r1["frequency_ghz"], r2["frequency_ghz"], tol)
                if finite("6a ", "the predicted fall", fall_pred) and finite("6a ", "the measured fall", fall):
                    say("pass" if ok else "fail",
                        "6a  doubling the attached load (%g to %g stage inputs) at vctl %.3g V: %.4g to %.4g GHz, a fall of %.4g GHz; predicted from the runs at 0 and %g (%.4g GHz unloaded) %.4g GHz, a fall of %.4g GHz; within %g of it: %s"
                        % (units, 2 * units, ctl_v, r1["frequency_ghz"], r2["frequency_ghz"], fall, units, r0["frequency_ghz"],
                           f2_pred, fall_pred, tol, "yes" if ok else "no (off by %.1f%%)" % (100 * abs(fall - fall_pred) / fall_pred if fall_pred else float("inf"))))
            else:
                say("fail", "6a  doubling the attached load: the ring does not oscillate at %s"
                    % "; ".join("%g stage inputs: %s" % (n_, no_oscillation([r])) for n_, r in ((0, r0), (units, r1), (2 * units, r2)) if not r.get("oscillates")))
            if rs.get("oscillates") and r1.get("oscillates"):
                m = auth["controls"]["process_swap"]["min_rise"]
                ok, rise = swap_ok(r1["frequency_ghz"], rs["frequency_ghz"], m)
                if finite("6b ", "the rise", rise):
                    say("pass" if ok else "fail",
                        "6b  that point with process section %s in place of %s: %.4g GHz against %.4g GHz, a rise of %.1f%% (at least %.0f%%)"
                        % (fast_section, prof.corner("slow")["process_section"], rs["frequency_ghz"], r1["frequency_ghz"], 100 * rise, 100 * m))
            else:
                say("fail", "6b  swapping the process section: the ring does not oscillate with %s"
                    % "; ".join("%s: %s" % (n_, no_oscillation([r])) for n_, r in ((prof.corner("slow")["process_section"], r1), (fast_section, rs)) if not r.get("oscillates")))
        if stop_here():
            return verdict()

    # ---- setting the ring to a frequency: from the slow sweep, then corrected by nominal runs
    tuned = {}
    untuned = {}      # why, for a frequency the control could not be set to
    sp = auth["spacing"]
    f5 = "%g" % ring_ghz_5
    freqs = set()
    if doing("spacing"):
        freqs |= set(lines["phase_spacing_ps_pp_at_ghz"])
    if doing("jitter") or doing("reports"):
        freqs |= {f5}
    at = {}
    for fs in sorted(freqs, key=float):
        a_ = vctl_for(slow[2], float(fs))
        if a_ is None:
            tuned[fs] = None
            untuned[fs] = "no two neighbouring points of the slow corner's sweep have it between them"
        else:
            at[fs] = a_
    for step in range(sp["tune_corrections"] + 1):
        todo = sorted(at, key=float)
        if not todo:
            break
        res = sim.many([job("spacing", "slow", claimed, vr, at[fs][0], units * c_slow, "f1_tune%d_%s" % (step, fs)) for fs in todo])
        for fs, r in zip(todo, res):
            f = float(fs)
            v, slope = at.pop(fs)
            if r.get("oscillates") and abs(r["frequency_ghz"] / f - 1) <= sp["tune_tolerance"]:
                tuned[fs] = (v, r)
            elif r.get("oscillates") and step < sp["tune_corrections"] and slope:
                at[fs] = (v + (f - r["frequency_ghz"]) / slope, slope)
            else:
                tuned[fs] = None
                untuned[fs] = ("after %d correction(s) of the control it runs at %.4g GHz, and is to be within %g%%" % (step, r["frequency_ghz"], 100 * sp["tune_tolerance"])
                               if r.get("oscillates") else "it does not oscillate at the control read from the sweep (%.4g V): %s" % (v, no_oscillation([r])))

    # ---- 4: spacing, in up to two looks
    if doing("spacing"):
        t0 = time.monotonic()
        section = prof.corner("slow")["process_section"] + "_mismatch"
        pooled = spacing_pooled(netlists[claimed].circuits)
        conf = spacing_confidence(sp["confidence"], pooled)
        first, second = look_seeds(sp["first_seed"], sp["seeds_first_look"], sp["seeds_second_look"])
        keys = sorted(lines["phase_spacing_ps_pp_at_ghz"], key=float)
        got = {fs: [] for fs in keys}
        line_turn = lines["phase_spacing_turn_pp"]
        open_ = []
        for fs in keys:
            if not tuned.get(fs):
                say("fail", "4   %.4g GHz: the control cannot set the ring there at the slow corner (option %s), so its spacing is not measured: %s" % (float(fs), claimed, untuned.get(fs)))
            else:
                open_.append(fs)
        note("4   %s; each look one-sided at %.4g (two looks%s, so that a wrong pass has at most %.2g chance)"
             % ("the four stages are one circuit, so one sd is pooled over the eight phases, with one degree of freedom a seed (the least the eight correlated phases can carry)" if pooled
                else "the four stages are not one circuit, so each phase has its own sd (one degree of freedom a seed)", conf,
                "" if pooled else ", and two phases setting the figure", 1 - sp["confidence"]))
        for look, seeds in ((1, first), (2, second)):
            if not open_:
                break
            flat = [job("spacing", "slow", claimed, vr, tuned[fs][0], units * c_slow, "f1_mm_%s" % fs, seed=s, section=section)
                    for fs in open_ for s in seeds]
            res = sim.many(flat)
            k = 0
            still = []
            for fs in open_:
                rs = res[k:k + len(seeds)]
                k += len(seeds)
                f = float(fs)
                line_ps = lines["phase_spacing_ps_pp_at_ghz"][fs]
                bad = [s for s, r in zip(seeds, rs) if not r.get("oscillates")]
                if bad:
                    say("fail", "4   %.4g GHz: with mismatch the ring does not oscillate steadily at seed(s) %s: %s" % (f, ", ".join(map(str, bad[:5])), no_oscillation(rs)))
                    continue
                got[fs] += rs
                v, nom = tuned[fs]
                pos = [r["positions_turn"] for r in got[fs]]
                n = len(pos)
                sds, dof, offsets = spacing_stats(pos, nom["positions_turn"], pooled)
                if not mismatch_acting(sds, sp["mismatch_acting_min_sd_turn"]):
                    say("fail", "4   %.4g GHz: mismatch is not acting: over %d seeds no phase moves by more than %.2g turn (sd)" % (f, n, max(sds)))
                    continue
                figure, lower, upper = spacing_figures(nom["positions_turn"], sds, dof, conf)
                if not all(finite("4  ", "the spacing figure at %s GHz" % fs, x) for x in (figure, lower, upper)):
                    continue
                vd = spacing_verdict(figure, lower, upper, line_turn)
                fmean = sum(r["frequency_ghz"] for r in got[fs]) / n
                text = ("4   %.4g GHz (control %.4g V, nominal %.4g GHz, mean over seeds %.4g GHz): eight phases, three sigma over %d seeds, peak to peak %.5f of a period (%.2f ps), one-sided bounds %.5f to %.5f, against %.4g (%.3g ps)"
                        % (f, v, nom["frequency_ghz"], fmean, n, figure, figure * 1000.0 / fmean, lower, upper, line_turn, line_ps))
                note("4   at %.4g GHz: without mismatch the eight phases span %.5f of a period; largest sd %.5f; largest mean offset from the nominal position %.5f (%.2g sd/sqrt(n)); the seeds' own covariance carries %.2f degrees of freedom a seed (for the record; the bounds take 1)"
                     % (f, bench.spacing_pp(nom["positions_turn"]), max(sds), max(abs(o) for o in offsets),
                        max(abs(o) for o in offsets) / (max(sds) / math.sqrt(n)) if max(sds) > 0 else 0.0,
                        effective_dof(pos, nom["positions_turn"])))
                if vd == "pass":
                    say("pass", text + "; decided at look %d" % look)
                elif vd == "fail":
                    say("fail", text + "; decided at look %d" % look)
                elif look == 1:
                    note(text[4:] + "; not decided at look 1: %d more seeds" % len(second))
                    still.append(fs)
                else:
                    say("fail", text + "; NOT DECIDED at %d seeds, which is not a pass" % n)
            open_ = still
        note("spacing runs in %d s" % (time.monotonic() - t0))
        if stop_here():
            return verdict()

    # ---- 8: adjacent-edge random jitter at 5 Gb/s (check8, above)
    if doing("jitter"):
        t0 = time.monotonic()
        t = tuned.get(f5)
        if not t:
            say("fail", "8   the control cannot set the ring to %.4g GHz (5 Gb/s, %s) at the slow corner, so its jitter is not measured: %s" % (ring_ghz_5, rate_key, untuned.get(f5)))
        else:
            v, nom = t
            base = {"kit": kit, "corner": corner_with(prof, "slow", vr), "netlist": netlists[claimed], "vring": vr, "vctl": v,
                    "load_f": units * c_slow, "f_ring_ghz": nom["frequency_ghz"], "seed": auth["jitter"]["seed"]}
            check8(sim, auth, {"base": base, "unloaded": job("sweep", "slow", claimed, vr, v, 0.0, "f1_jit_unloaded"),
                               "load_f": units * c_slow, "line": lines["ring_adjacent_edge_random_ps_rms_line"]["5"],
                               "report": lines["ring_adjacent_edge_report"]["5"], "ui_ps": ui_ps_5,
                               "stage_ks": stages_to_analyse(netlists[claimed].circuits)})
        note("jitter runs in %d s" % (time.monotonic() - t0))
        if stop_here():
            return verdict()

    # ---- 7: reported
    if doing("reports"):
        for name in options:
            f = reach_of(name)
            if (name, "slow") not in sweeps:
                continue
            for fosc in sorted(lines["reported_lines_ghz"], key=float):
                ln = lines["reported_lines_ghz"][fosc]
                say("report", "7   option %s: reach %s against the line for %s GHz, %.4g GHz (%s)"
                    % (name, ("%.4g GHz" % f) if f else "none", fosc, ln, "reaches it" if f and f >= ln else "does not reach it"))
        extra = so["core_regulated"].get("also_reported_at_slow_v")
        if extra is not None and more:
            c, _, tried = measure_cin("slow", "core_regulated", extra)
            if c is None:
                say("report", "7   option core_regulated at %.3g V: the ring does not oscillate unloaded: %s" % (extra, no_oscillation(tried)))
            else:
                rs = sim.many([job("sweep", "slow", "core_regulated", extra, v, units * c, "f1_sweep_core_hi") for v in grid(extra, npts)])
                s = sweep_summary(grid(extra, npts), rs)
                say("report", "7   option core_regulated at %.3g V (the top of D12's range), slow corner, loaded: highest %s against the line %.4g GHz"
                    % (extra, ("%.4g GHz" % s["fmax"]) if s["fmax"] else "none (%s)" % no_oscillation(rs), line))
        elif extra is not None:
            say("report", "7   option core_regulated at %.3g V (the top of D12's range): not run (--more-reports runs it)" % extra)
        if reach_v is not None:
            r = sim.run(job("sweep", "slow", claimed, vr, reach_v, units_low * c_slow, "f1_lowload"))
            say("report", "7   option %s, slow corner, with the interpolator load at the bottom of its range (%g stage inputs a phase): %s"
                % (claimed, units_low, ("%.4g GHz" % r["frequency_ghz"]) if r.get("oscillates") else "does not oscillate: %s" % no_oscillation([r])))
        fast = sweeps.get((claimed, "fast"))
        say("report", "7   option %s, fast corner (%.3g V), loaded: lowest frequency %s" % (
            claimed, volts[claimed]["fast_v"], ("%.4g GHz" % fast[2]["fmin"]) if fast and fast[2]["fmin"] else "none"))
        for corner_name in ("slow", "fast"):
            s = sweeps.get((claimed, corner_name))
            for f in (0.625, 1.25):
                a_ = vctl_for(s[2], f) if s else None
                say("report", "7   option %s, %s corner: the control's gain at %g GHz %s" % (
                    claimed, corner_name, f, ("%.3g GHz per volt (at vctl %.3g V, between sweep points)" % (a_[1], a_[0])) if a_ else "not measured: the sweep does not reach it"))
        t = tuned.get(f5)
        if t:
            v, nom = t
            step = auth["supply_sensitivity"]["step_v"]
            lo_, hi_ = sim.many([job("spacing", "slow", claimed, vr - step, v, units * c_slow, "f1_supply_lo"),
                                 job("spacing", "slow", claimed, vr + step, v, units * c_slow, "f1_supply_hi")])
            if lo_.get("oscillates") and hi_.get("oscillates"):
                slope = (hi_["frequency_ghz"] - lo_["frequency_ghz"]) / (2 * step) / nom["frequency_ghz"] * 0.1 * 100
                say("report", "7   supply sensitivity, option %s, slow corner, at %.4g GHz (vctl %.4g V held): %.4g to %.4g GHz for %.3g to %.3g V, %.1f%% per 100 mV"
                    % (claimed, nom["frequency_ghz"], v, lo_["frequency_ghz"], hi_["frequency_ghz"], vr - step, vr + step, slope))
            else:
                say("report", "7   supply sensitivity: the ring does not oscillate at one of the two supplies: %s" % no_oscillation([lo_, hi_]))
            pwr = nom["supply_current_a"] * vr
            kT = 1.380649e-23 * (prof.corner("slow")["temperature_c"] + 273.15)
            df = auth["phase_noise"]["offset_hz"]
            f0 = nom["frequency_ghz"] * 1e9
            floor = 10 * math.log10(7.33 * kT / pwr * (f0 / df) ** 2)
            say("report", "7   phase noise, from a formula and not simulated: at %.4g GHz the ring draws %.3g mW; Abidi's floor for a ring at that power is %.1f dBc/Hz at %g MHz offset (ngspice-47 has no pnoise; see README)"
                % (nom["frequency_ghz"], pwr * 1e3, floor, df / 1e6))
        else:
            say("report", "7   supply sensitivity and phase noise: not measured, the ring cannot be set to %.4g GHz at the slow corner: %s" % (ring_ghz_5, untuned.get(f5)))
        if more:
            look_for_leftovers("after the last simulation that is judged")
            sky_report(args, auth, sim, lines, units, sky_prof, sky_bytes)
        else:
            say("report", "7   sky130A: not run (--more-reports runs it)")

    look_for_leftovers("after the last simulation")
    return verdict()


def sky_report(args, auth, sim, lines, units, sky, sky_bytes):
    """The same generator on sky130A, reported only. The profile was read before anything of the parcel's ran."""
    if sky is None:
        say("report", "7   sky130A: not run: there is no profile at %s" % args.sky130_profile)
        return
    if isinstance(sky, str):
        say("report", "7   sky130A: not run: %s" % sky)
        return
    try:
        slow_v, fast_v = sky.corner("slow")["supply_v"], sky.corner("fast")["supply_v"]
        sup = {"kit": sky.kit, "options": {"kit_corners": {"slow_v": slow_v, "fast_v": fast_v}},
               "about": "For sky130A the ring is fed at the kit's own corner supplies; D12's options are SG13G2's."}
        d = os.path.join(os.path.abspath(args.work), "gen_sky130")
        run_generator(args.generator, sky_bytes, sup, d, auth["generator"]["timeout_s"])
        pred, _ = read_prediction(d, ["kit_corners"], auth["generator"]["prediction_tolerance"])
        nl = auth["netlist"]
        net, _ = read_stage(d, "kit_corners", nl["sky130A_devices"], nl["sky130A_params"], nl["sky130A_device_nodes"])
    except (Refused, profile_mod.ProfileError, OSError, ValueError) as exc:
        say("report", "7   sky130A: not run: %s" % one_line(exc))
        return
    npts = auth["control"]["sweep_points"]
    cin = None
    tried = []
    c = sky.corner("slow")
    corner = {"process_section": c["process_section"], "supply_v": slow_v, "temperature_c": c["temperature_c"]}
    for v in reversed(grid(slow_v, npts)):
        r = sim.run({"kind": "cin", "kit": sky.kit, "corner": corner, "netlist": net, "vring": slow_v, "vctl": v, "load_f": 0.0, "name": "f1_sky_cin", "seed": None})
        if r.get("oscillates") and r.get("cin_f"):
            cin = r["cin_f"]
            break
        tried.append(r)
    p = pred["options"]["kit_corners"]["frequency_ghz"]
    if cin is None:
        say("report", "7   sky130A, slow corner (%s, %.3g V, %g C): the unloaded ring oscillates at no point of the control (%s); predicted %.4g GHz" % (c["process_section"], slow_v, c["temperature_c"], no_oscillation(tried), p))
        return
    rs = sim.many([{"kind": "sweep", "kit": sky.kit, "corner": corner, "netlist": net, "vring": slow_v, "vctl": v, "load_f": units * cin,
                    "name": "f1_sky_sweep", "seed": None} for v in grid(slow_v, npts)])
    s = sweep_summary(grid(slow_v, npts), rs)
    say("report", "7   sky130A, the same generator, slow corner (%s, %.3g V, %g C), loaded as on SG13G2 (stage input %.3f fF): %s to %s GHz; predicted %.4g GHz"
        % (c["process_section"], slow_v, c["temperature_c"], cin * 1e15, ("%.4g" % s["fmin"]) if s["fmin"] else "-", ("%.4g" % s["fmax"]) if s["fmax"] else "-", p))


if __name__ == "__main__":
    try:
        code = main(sys.argv[1:])
    except KeyboardInterrupt:
        stop_descendants(LOOK_S[0])
        out("GATE F1: interrupted, NOT PASSED")
        code = 130
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else 2
        if not isinstance(exc.code, int) and exc.code is not None:
            out("gate F1 stopped: %s" % brief(exc.code))
            out("GATE F1: NOT PASSED")
    except Survivors as exc:
        out("FAIL   (B)  %s; the gate judges nothing more" % brief(exc, 600))
        stop_descendants(LOOK_S[0])
        out("GATE F1: NOT PASSED")
        code = 1
    except Exception as exc:   # nothing reaches standard error unescaped
        out("FAIL   the gate itself stopped on an error: %s: %s" % (type(exc).__name__, brief(exc)))
        stop_descendants(LOOK_S[0])
        for w in self_check("before its last line"):
            out("FAIL   " + w)
        out("GATE F1: NOT PASSED")
        code = UNEXPECTED_EXIT
    sys.stdout.flush()
    os._exit(code)
