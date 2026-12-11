#!/usr/bin/env python3
"""The gate of parcel D: 8b/10b coding, comma alignment, pattern generator and checker, in plain Verilog.

    python -I env/run -- python3 -I rtl/gate/check.py                 the parcel's modules, in rtl/
    python -I env/run -- python3 -I rtl/gate/check.py --rtl DIR ...   other directories; a later one replaces files of the same name
    python -I env/run -- python3 -I rtl/gate/check.py --only T,E,D    some groups of checks (no verdict is given for a part run)
    python -I env/run -- python3 -I rtl/gate/check.py --stub          for the lead's stubs only: they may read the table

It runs in the tool image (Icarus Verilog and Yosys are there). rtl/gate/README.md states the modules the parcel must
provide and what each check does and rests on. The table is third_party/8b10b/8b10b_a.mem; the gate's own choices
and the standard's sub-block tables are in authority.json. The last line is `GATE D: PASSED` (exit 0) or
`GATE D: NOT PASSED` (exit 1).
"""
# brief-GD10 G: run as a program, the gate first looks at its import path, before it imports anything that is not loaded
# already: a place inside the tree, the directory it was started in (an empty entry), or a directory named relative to it
# could hold a file of the parcel's that Python would run as a module of the gate's (python3 without -I puts rtl/gate/
# there; the image's path holds a relative entry, a package's import hook named
# __editable__.kqcircuits-4.9.14.finder.__path_hook__, which Python reads as a directory if one of that name is there).
# The gate then prints one FAIL line and stops with no verdict (exit 2). A relative entry that names no directory is left:
# Python finds no module through it. sys and os are loaded by Python before any script runs.
if __name__ == "__main__":
    import os as _os
    import sys as _sys
    _top = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.realpath(__file__))))
    _wrong = [p for p in _sys.path if p in ("", ".") or (not _os.path.isabs(p) and _os.path.isdir(p))
              or (_os.path.isabs(p) and (_os.path.realpath(p) + _os.sep).startswith(_top + _os.sep))]
    if _wrong:
        _sys.stdout.write("FAIL   G3        the import path holds %s, inside the tree or relative to where the gate was started: "
                          "a file there could run as the gate's own code; start it as python3 -I -B rtl/gate/check.py, so the "
                          "gate stops (no verdict)\n" % ascii(_wrong[0])[:300])
        _sys.stdout.flush()
        _sys.exit(2)
import argparse
import ctypes
import hashlib
import io
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def own_module(name):
    """brief-GD10 G: a module of the gate's own (rtl/gate/<name>.py), loaded from its file by path, compiled from its
    source (no cached bytecode is read) and put in sys.modules under its name, so that the gate's own `import` of it finds
    it there. Nothing is added to sys.path: no place in the tree is ever searched for a module."""
    path = os.path.join(HERE, name + ".py")
    held = sys.modules.get(name)
    if held is not None and os.path.realpath(getattr(held, "__file__", "") or "") == os.path.realpath(path):
        return held
    mod = types.ModuleType(name)
    mod.__file__ = path
    with io.open(path, "rb") as f:
        code = compile(f.read(), path, "exec")
    sys.modules[name] = mod
    exec(code, mod.__dict__)
    return mod


T = own_module("table8b10b")      # before gatelib, whose `import table8b10b` then finds it loaded
G = own_module("gatelib")

# esc() writes a character that is not printable with the unicode_escape codec, which Python loads at its first use: it
# is loaded here, so that no module is imported after the gate's first process (brief-GD9 E.1)
"\t".encode("unicode_escape")

GROUPS = ["T", "N", "L", "E", "D", "S", "A", "P", "R"]
REQUIRED = ["enc8b10b", "dec8b10b", "comma_align", "prbs_gen", "prbs_chk"]
LINES = []


class BadChoice(Exception):
    """A setting of the gate's in authority.json gate_choices that is absent or not of its kind; the text names it."""


# brief-GD10 D: the keys each block of settings may hold. A key the gate does not read is refused by name, so that a
# setting misspelt is not taken for one left out.
LIMIT_KEYS = ("simulation_s", "compile_s", "yosys_s")
TIME_KEYS = LIMIT_KEYS + ("most_s", "most_why", "standing", "decided", "why")
RULE_10_KEYS = ("max_bits", "most_bits", "most_why", "standing", "decided", "why")
RANGE_KEYS = ("min", "max", "why")
# The ends of a range's bounds: those of a 64-bit whole number, which every JSON reader holds as written.
WHOLE_LEAST, WHOLE_MOST = -2 ** 63, 2 ** 63 - 1
# The greatest wait Python's subprocess can be given: it waits by poll(), which takes milliseconds as a C int, so a
# limit above 2^31 - 1 ms raises OverflowError at the first timed tool (brief-GD10 D.2; measured in the image, README
# "Settings"). most_s, the limits' own upper end, may not pass it.
WAIT_MOST_S = (2 ** 31 - 1) // 1000


def _block(choices, name, keys):
    held = choices.get(name) if isinstance(choices, dict) else None
    if not isinstance(held, dict):
        raise BadChoice("authority.json gate_choices has no object %s" % name)
    _known(held, name, keys)
    return held


def _known(held, where, keys):
    for k in sorted(held):
        if k not in keys:
            raise BadChoice("authority.json gate_choices.%s has a key the gate does not know: %s" % (where, cut(k, 60)))


def _why(held, where):
    if not isinstance(held.get("why"), str) or not held["why"].strip():
        raise BadChoice("authority.json gate_choices.%s gives no why" % where)


def _whole(held, where, key, least, most):
    """held[key], a whole number (not a bool, not a float: so no NaN and no infinity) from `least` to `most`, both
    taken."""
    if key not in held:
        raise BadChoice("authority.json gate_choices.%s has no %s" % (where, key))
    v = held[key]
    if isinstance(v, bool) or not isinstance(v, int):
        raise BadChoice("authority.json gate_choices.%s.%s is %s, not a whole number" % (where, key, cut(json.dumps(v), 40)))
    if v < least:
        raise BadChoice("authority.json gate_choices.%s.%s is %d: it must be %d or more" % (where, key, v, least))
    if v > most:
        raise BadChoice("authority.json gate_choices.%s.%s is %d: it must be %d or less" % (where, key, v, most))
    return v


# The gate's time limits (brief-GD8 H5): read from authority.json gate_choices.time_limits_s, the one source. main reads
# them (brief-GD9 B.1: inside run()'s guard, from the one reading of authority.json the gate rests on, before anything of
# the parcel's runs: rule (a)), and a limit that is absent or not a whole number of seconds above 0 stops the gate at C2 by
# name. A simulation, of the source or of the netlist, a compile and a run of Yosys that do not finish in their limit are a
# FAIL line, whatever the cause (README, "What the gate rests on", 1).
def load_limits(path=None, choices=None):
    if choices is None:
        with io.open(path or os.path.join(HERE, "authority.json"), encoding="utf-8") as f:
            choices = json.load(f).get("gate_choices")
    held = _block(choices, "time_limits_s", TIME_KEYS)
    _why(held, "time_limits_s")
    most = _whole(held, "time_limits_s", "most_s", 1, WAIT_MOST_S)
    return {k: _whole(held, "time_limits_s", k, 1, most) for k in LIMIT_KEYS}


def load_settings(auth):
    """brief-GD9 B.1, brief-GD10 D: every setting of gate_choices the verdict rests on, read whole before anything runs,
    from the one reading of authority.json given (never from the disk again): the time limits and their upper end, rule
    10's edge and its upper end, and the pass lines' ranges. Returns the limits; raises BadChoice naming the first setting
    that is wrong."""
    choices = auth.get("gate_choices") if isinstance(auth, dict) else None
    if not isinstance(choices, dict):
        raise BadChoice("authority.json has no object gate_choices")
    limits = load_limits(choices=choices)
    r10 = _block(choices, "rule_10", RULE_10_KEYS)
    _why(r10, "rule_10")
    _whole(r10, "rule_10", "max_bits", 1, _whole(r10, "rule_10", "most_bits", 1, WHOLE_MOST))
    ranges = _block(choices, "pass_line_ranges", PASS_LINES + ("standing", "decided", "about"))
    for n in PASS_LINES:
        r = ranges.get(n)
        if not isinstance(r, dict):
            raise BadChoice("authority.json gate_choices.pass_line_ranges has no object %s" % n)
        _known(r, "pass_line_ranges." + n, RANGE_KEYS)
        lo = _whole(r, "pass_line_ranges." + n, "min", WHOLE_LEAST, WHOLE_MOST)
        hi = _whole(r, "pass_line_ranges." + n, "max", WHOLE_LEAST, WHOLE_MOST)
        if lo > hi:
            raise BadChoice("authority.json gate_choices.pass_line_ranges.%s has min %d above max %d" % (n, lo, hi))
        _why(r, "pass_line_ranges." + n)
    return limits


LIMITS = {}       # filled by main from load_settings (the tests fill it with load_limits())
STARTED = []      # the process group (its leader's id) of every tool the gate started, in order: a test reads it
_LIVE = set()     # the groups not yet ended
_TAKEN = []       # the signal run() has taken (0 once the gate's work is done): a later one does nothing more
TIMEOUT_WHY = ("did not finish in %d s: an endless loop in the parcel's logic, or a netlist too slow to simulate "
               "(README, L3)")
L3_NOT_RUN_N1 = ("not judged: N1 refuses the sources, so the gate does not simulate their netlists (the verdict is already "
                 "NOT PASSED, and a netlist of refused sources tells the parcel nothing it can act on before it mends N1; "
                 "the lead's decision of 2026-12-10, README L3)")


MAX_LINE = 700        # a line of the output is cut here, so a parcel's text cannot take up the report
MAX_PARCEL = 200      # text of the parcel's in a message is cut to this


def esc(text):
    """Every character that is not printable is written as an escape, so that no text of any origin can end a line."""
    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in str(text))


def cut(text, n=MAX_PARCEL):
    """Text of the parcel's (a name, a message of a tool about its files), escaped and bounded."""
    t = esc(text)
    return t if len(t) <= n else t[:n] + "..."


def emit(text):
    """The one place the gate prints. Every line, the verdict included, goes through here."""
    t = esc(text)
    if len(t) > MAX_LINE:
        t = t[:MAX_LINE] + "..."
    sys.stdout.write(t + "\n")
    sys.stdout.flush()


def stop(text, code=2):
    """A message that stops the gate (it goes to standard error, escaped), and the exit."""
    sys.stdout.flush()
    sys.stderr.write(esc(text)[:MAX_LINE] + "\n")
    sys.stderr.flush()
    raise SystemExit(code)


def shown(text, limit=3):
    """Captured output of a parcel's process or of a tool run on its files: the first lines, split only at line feeds,
    each escaped and bounded, joined with a mark in front of each."""
    lines = [l for l in text.split("\n") if l.strip()]
    out = " | ".join("> " + cut(l) for l in lines[:limit])
    return out + (" (and %d more lines)" % (len(lines) - limit) if len(lines) > limit else "")


def say(mark, cid, text):
    LINES.append((mark, cid))
    emit("%-6s %-9s %s" % (esc(mark), esc(cid), text))


def close_process():
    """Rule (c): on Linux the gate's process is made not dumpable (PR_SET_DUMPABLE 0), which closes /proc/<gate>/fd and
    debugger attach to the other processes of the same user, the parcel's simulations among them. Returns (ok, text)."""
    if not sys.platform.startswith("linux"):
        return True, "nothing is closed: this is not Linux, so /proc/<gate>/fd is not shut to the parcel's processes"
    libc = ctypes.CDLL(None, use_errno=True)
    r = libc.prctl(4, 0, 0, 0, 0)
    if r != 0:
        return False, "prctl(PR_SET_DUMPABLE, 0) returned %d (errno %d)" % (r, ctypes.get_errno())
    return True, "PR_SET_DUMPABLE is 0: /proc/<gate>/fd and a debugger's attach are closed to the parcel's processes"


def _group_running(pgid):
    """The processes of a group that have not ended (a zombie has ended and runs nothing), read from /proc (Linux)."""
    out = []
    try:
        names = os.listdir("/proc")
    except OSError:
        return out
    for p in names:
        if not p.isdigit():
            continue
        try:
            with io.open("/proc/%s/stat" % p, "rb") as f:
                rest = f.read().rsplit(b")", 1)[1].split()
        except (OSError, IndexError):
            continue
        if len(rest) > 2 and rest[2] == str(pgid).encode("ascii") and rest[0] != b"Z":
            out.append(int(p))
    return out


def end_group(pgid):
    """brief-GD9 A: kill the whole process group of a tool the gate started, and wait (10 s at most) until none of it
    runs. The group's id is its leader's process id, which the gate recorded when it started it."""
    if os.name == "posix":
        try:
            os.killpg(pgid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        end = time.monotonic() + 10
        while _group_running(pgid) and time.monotonic() < end:
            time.sleep(0.05)
    _LIVE.discard(pgid)


def end_all_groups():
    """Every way out of the gate (run's finally, and the signals it catches) ends every group still live."""
    for g in sorted(_LIVE):
        end_group(g)


def caught_signals():
    """brief-GD10 A.2: every signal a process can catch whose default ends the process, but four: SIGSEGV, SIGBUS, SIGILL
    and SIGFPE, which a fault of the gate's own process raises (a handler that returns would meet the fault again, without
    end), and SIGPIPE and SIGXFSZ, which Python ignores from its start (they do not end the gate). Not here: SIGKILL and
    SIGSTOP (no process can catch them), and the signals whose default does not end a process (SIGCHLD, SIGCONT, SIGURG,
    SIGWINCH, which are ignored; SIGTSTP, SIGTTIN, SIGTTOU, which stop it). The real-time signals are caught."""
    left = ("SIGKILL", "SIGSTOP", "SIGCHLD", "SIGCONT", "SIGURG", "SIGWINCH", "SIGTSTP", "SIGTTIN", "SIGTTOU",
            "SIGSEGV", "SIGBUS", "SIGILL", "SIGFPE", "SIGPIPE", "SIGXFSZ")
    out = set(signal.valid_signals()) if hasattr(signal, "valid_signals") else set()
    for name in left:
        if hasattr(signal, name):
            out.discard(getattr(signal, name))
    return sorted(int(s) for s in out)


CAUGHT = caught_signals()


def signal_name(signum):
    try:
        return signal.Signals(signum).name
    except ValueError:
        rt = getattr(signal, "SIGRTMIN", None)
        return "SIGRTMIN+%d" % (signum - rt) if rt is not None and signum > rt else "signal %d" % signum


class Signalled(BaseException):
    """A signal run() caught: every live group has been ended; run prints the gate's own FAIL and verdict and ends."""

    def __init__(self, signum):
        BaseException.__init__(self, signum)
        self.signum = signum


def _tool_signals():
    """In a tool's process before its program starts (brief-GD10 A.1): the caught signals back to their default and no
    longer held off, so the tool starts as it would have without the gate's hold."""
    for s in CAUGHT:
        signal.signal(s, signal.SIG_DFL)
    signal.pthread_sigmask(signal.SIG_UNBLOCK, CAUGHT)


def tool_run(cmd, cwd=None, timeout=None):
    """Every process the gate starts is started here (brief-GD9 A.1): in a session, and so a process group, of its own
    (iverilog's ivlpp and ivl, Yosys's ABC run inside it); at the limit the whole group is killed and waited for, and
    when the tool ends, whatever it left running in its group is killed too. Returns a CompletedProcess (output and error
    together); raises subprocess.TimeoutExpired at the limit."""
    posix = os.name == "posix"
    # brief-GD10 A.1: the caught signals are held off from before the fork until the new group is recorded, so a signal
    # that lands between the two is taken once the group can be found; the tool itself starts with them as they were
    held = signal.pthread_sigmask(signal.SIG_BLOCK, CAUGHT) if posix else None
    try:
        p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=posix,
                             preexec_fn=_tool_signals if posix else None)
        STARTED.append(p.pid)
        _LIVE.add(p.pid)
    finally:
        if posix:
            signal.pthread_sigmask(signal.SIG_SETMASK, held)
    try:
        out, _ = p.communicate(timeout=timeout)
    except BaseException:
        end_group(p.pid) if posix else p.kill()
        try:
            p.communicate(timeout=10)
        except Exception:
            pass
        raise
    end_group(p.pid)
    return subprocess.CompletedProcess(cmd, p.returncode, out, None)


def _on_signal(signum, frame):
    """brief-GD10 A: a caught signal ends every live group and then the gate (run prints its FAIL and verdict). One
    signal is taken: a second, while the first is handled, or one after the gate's work is done, does nothing."""
    if _TAKEN:
        return
    _TAKEN.append(signum)
    end_all_groups()
    raise Signalled(signum)


def verdict(cid, bad, good, limit=3, note=""):
    """One PASS or FAIL line from a list of failures; note names the pass lines it used."""
    if bad:
        shown = "; ".join(bad[:limit]) + (" (and %d more)" % (len(bad) - limit) if len(bad) > limit else "")
        say("FAIL", cid, shown + note)
    else:
        say("PASS", cid, good + note)


PASS_LINES = ("codes", "disparities", "comma_lock_words", "prbs_sync_words", "max_run_length", "max_running_sum")


class PassLineMissing(Exception):
    pass


def pass_line(targets, name):
    """A pass line of parcel D: spec/targets.json pass_lines.D[name], the one source. Returns (value, note) where note is
    ' [name V, spec/targets.json]'. A line that is not there stops the gate by name (check_pass_lines, in main)."""
    held = targets.get("pass_lines", {}).get("D", {})
    if name not in held:
        raise PassLineMissing("spec/targets.json pass_lines.D has no %s" % name)
    return held[name], " [%s %s, spec/targets.json]" % (name, held[name])


def check_pass_lines(targets, ranges=None):
    """pass_lines.D is read whole, before anything runs (brief-GD8 H6): every line the gate uses is a whole number in the
    range authority.json gate_choices.pass_line_ranges states (with its reason); a key the gate does not know is named;
    rests_on gives a reason for each line and for no other key. True if all holds; otherwise one FAIL line for each fault."""
    if ranges is None:
        ranges = read_json(os.path.join(HERE, "authority.json"))["gate_choices"]["pass_line_ranges"]
    # brief-GD10 D.5: the file and its pass_lines must be objects, or the gate names which is not (P0), not a crash (G0)
    for wrong, text in ((not isinstance(targets, dict), "spec/targets.json is not an object"),
                        (isinstance(targets, dict) and not isinstance(targets.get("pass_lines", {}), dict),
                         "spec/targets.json pass_lines is not an object")):
        if wrong:
            say("FAIL", "P0", text + ", so the gate cannot judge: it stops")
            return False
    held = targets.get("pass_lines", {}).get("D", {})
    bad = []
    if not isinstance(held, dict):
        held = {}
        bad.append("spec/targets.json pass_lines.D is not an object")
    for n in PASS_LINES:
        if n not in held or isinstance(held[n], bool) or not isinstance(held[n], int):
            bad.append("spec/targets.json pass_lines.D has no whole number %s" % n)
        elif not ranges[n]["min"] <= held[n] <= ranges[n]["max"]:
            bad.append("spec/targets.json pass_lines.D %s is %d, outside %d to %d (authority.json gate_choices.pass_line_ranges: %s)" % (
                n, held[n], ranges[n]["min"], ranges[n]["max"], ranges[n]["why"]))
    for k in sorted(held):
        if k not in PASS_LINES and k != "rests_on":
            bad.append("spec/targets.json pass_lines.D has a key the gate does not know: %s" % cut(k, 60))
    why = held.get("rests_on")
    if not isinstance(why, dict):
        bad.append("spec/targets.json pass_lines.D has no rests_on")
    else:
        for n in PASS_LINES:
            if not isinstance(why.get(n), str) or not why[n].strip():
                bad.append("spec/targets.json pass_lines.D rests_on gives no reason for %s" % n)
        for k in sorted(why):
            if k not in PASS_LINES:
                bad.append("spec/targets.json pass_lines.D rests_on has a key the gate does not know: %s" % cut(k, 60))
    for b in bad:
        say("FAIL", "P0", b + ", so the gate cannot judge: it stops")
    return not bad


CACHE = {}        # what the gate rests on, read before the first process that runs anything of the parcel's
FROZEN = [False]
GUARD = {}        # sha256 of the files that processes read later (testbenches, the table, the parcel's sources)


def sha_file(path):
    with io.open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def preload(path):
    """Rule (a): read a file of the gate's now; None if it is not there."""
    path = os.path.normpath(path)
    try:
        with io.open(path, encoding="utf-8") as f:
            CACHE[path] = json.load(f)
    except FileNotFoundError:
        CACHE[path] = None
    return CACHE[path]


def read_json(path):
    path = os.path.normpath(path)
    if path in CACHE:
        return json.loads(json.dumps(CACHE[path]))
    if FROZEN[0]:
        raise RuntimeError("the gate read %s after the first process of the parcel's; it must be read first" % os.path.basename(path))
    return preload(path)


def guard(paths):
    for p in paths:
        GUARD[os.path.normpath(p)] = sha_file(p)


def guard_changed():
    """Names of the guarded files whose content is no longer what it was when the gate read them."""
    out = []
    for p, h in sorted(GUARD.items()):
        try:
            now = sha_file(p)
        except OSError:
            now = None
        if now != h:
            out.append(os.path.basename(p))
    return out


strip_comments = G.strip_comments


def write_hex(path, values, width):
    with io.open(path, "w", newline="\n") as f:
        for v in values:
            f.write(G.hexw(v, width) + "\n")


SimFail = G.SimFail
STUB_DIR = os.path.join(ROOT, "rtl", "gate", "stubs")


class Sims:
    """Compiles the gate's testbenches with the parcel's sources, once per configuration, and runs them. With netlists
    (L3), every testbench is also compiled with the netlists Yosys wrote for the modules it instantiates and the cell
    models, every run is made on both with the same plusargs (the same vectors), and the two outputs are compared
    (gatelib.compare_runs): what differs, and any unknown value, is an L3 failure. The source's output is the one the
    other checks judge; where the two agree it is also the netlist's."""

    def __init__(self, srcs, tmp, cwd, iverilog, vvp, netlists=None, cells=None):
        self.srcs, self.tmp, self.cwd, self.iverilog, self.vvp = srcs, tmp, cwd, iverilog, vvp
        self.netlists, self.cells = netlists, cells
        self.built = {}
        self.net = {}           # source executable -> (netlist executable or None, tag)
        self.n = 0
        self.runs = 0
        self.l3 = []            # L3's failures
        self.l3_runs = 0
        self.l3_skipped = []    # configurations L3 could not judge because L2 failed them

    def compile(self, exe, tb, params, files):
        mon = MONITORS.get(tb)
        cmd = [self.iverilog] + ICARUS_FLAGS + ["-o", exe, "-s", tb] + (["-s", mon] if mon else [])
        cmd += ["-P%s.%s=%s" % (tb, k, v) for k, v in sorted(params.items())]
        cmd += [os.path.join(HERE, "tb", tb + ".v")] + ([os.path.join(HERE, "tb", mon + ".v")] if mon else []) + files
        try:
            r = tool_run(cmd, cwd=self.cwd, timeout=LIMITS["compile_s"])
        except subprocess.TimeoutExpired:
            return "did not compile with iverilog %s: the compile did not finish in %d s (authority.json time_limits_s.compile_s)" % (" ".join(ICARUS_FLAGS), LIMITS["compile_s"])
        if r.returncode:
            # the gate's temporary directory is named at random: shown as <tmp>, so two runs print the same line
            lines = [l.replace(self.tmp, "<tmp>") for l in r.stdout.decode("utf-8", "replace").splitlines() if l.strip()]
            return "did not compile with iverilog " + " ".join(ICARUS_FLAGS) + ": " + shown("\n".join(lines))
        return None

    def build(self, tb, params=None):
        params = params or {}
        key = (tb, tuple(sorted(params.items())))
        if key not in self.built:
            self.n += 1
            exe = os.path.join(self.tmp, "%s_%d.vvp" % (tb, self.n))
            err = self.compile(exe, tb, params, self.srcs)
            self.built[key] = err or exe
            if not err and self.netlists is not None:
                self.net[exe] = self.build_netlist(tb, params)
        if self.built[key].startswith("did not compile"):
            raise SimFail(self.built[key])
        return self.built[key]

    def build_netlist(self, tb, params):
        """The same testbench on the netlists of the modules it instantiates. Returns (executable or None, tag)."""
        tag = tb + "".join(" %s=%d" % kv for kv in sorted(params.items()))
        files = []
        for top, p in tb_modules(tb, params):
            got = self.netlists.get(config_tag(top, p))
            if got is None or got[0] == "missing":
                self.l3.append("%s: no netlist of %s was written (L3 needs L2's run of Yosys)" % (tag, config_tag(top, p)))
                return None, tag
            if got[0] == "l2":
                self.l3_skipped.append(config_tag(top, p))
                return None, tag
            if got[0] == "error":
                self.l3.append("%s: Yosys did not write the netlist of %s: %s" % (tag, config_tag(top, p), got[1]))
                return None, tag
            path = os.path.join(self.tmp, "nl_%s_%d.v" % (top, len(files) + 100 * self.n))
            with io.open(got[1], encoding="utf-8", errors="replace") as f:
                text = f.read()
            try:
                text = G.netlist_with_parameters(text, top, p)
            except ValueError as e:
                self.l3.append("%s: %s" % (tag, e))
                return None, tag
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            files.append(path)
        exe = os.path.join(self.tmp, "%s_%d_net.vvp" % (tb, self.n))
        err = self.compile(exe, tb, params, files + [self.cells])
        if err:
            self.l3.append("%s: the netlist %s" % (tag, err))
            return None, tag
        return exe, tag

    def vvp_run(self, exe, plusargs):
        try:
            r = tool_run([self.vvp, "-n", exe] + list(plusargs), cwd=self.cwd, timeout=LIMITS["simulation_s"])
        except subprocess.TimeoutExpired:
            name = os.path.basename(exe)[:-len(".vvp")]
            name = name[:-len("_net")] if name.endswith("_net") else name
            raise SimFail("the testbench %s %s" % (name.rsplit("_", 1)[0], TIMEOUT_WHY % LIMITS["simulation_s"]))
        changed = guard_changed()
        if changed:
            raise SimFail("a file the gate reads changed while the simulation ran: %s" % ", ".join(cut(c, 60) for c in changed[:4]))
        return r.stdout.decode("utf-8", "replace")

    def run(self, exe, plusargs=()):
        self.runs += 1
        text = self.vvp_run(exe, plusargs)
        nexe, tag = self.net.get(exe, (None, None))
        if nexe is not None:
            self.l3_runs += 1
            try:
                ntext = self.vvp_run(nexe, plusargs)
            except SimFail as e:
                self.l3.append("%s: the netlist's run: %s" % (tag, e))
            else:
                self.l3 += G.compare_runs(text, ntext, tag, TB_NAMES.get(tag.split()[0], {}))
        return text


# ---- the table ----------------------------------------------------------------------------------------------------
def table_checks(auth, targets, table_path, rel_table):
    """T1 to T9. Returns the Table, or None if it could not be used."""
    raw, rows, problems = T.load(table_path)
    want_sha, want_bytes = T.manifest_hash(ROOT, rel_table)
    got_sha = hashlib.sha256(raw).hexdigest()
    if want_sha is None:
        say("FAIL", "T1", "%s is not in third_party/MANIFEST.json" % rel_table)
    elif got_sha != want_sha or len(raw) != want_bytes:
        say("FAIL", "T1", "the table's hash is %s (%d bytes), the manifest has %s (%d bytes)" % (got_sha[:16], len(raw), want_sha[:16], want_bytes))
    else:
        say("PASS", "T1", "the table is the file the manifest names: %d bytes, sha256 %s..." % (len(raw), got_sha[:16]))
    verdict("T2", problems, "268 rows of 30 characters of 0 and 1, 267 newlines, no carriage return")
    if len(rows) != 268:
        say("FAIL", "T3", "only %d rows could be read, so no check that needs the table can be made" % len(rows))
        return None
    names = {n: (ok, d) for n, ok, d in T.check_rows(rows, auth["table"]["control_bytes"])}
    for cid, key in (("T3", "rows"), ("T4", "weights"), ("T5", "unique")):
        ok, d = names[key]
        say("PASS" if ok else "FAIL", cid, d)
    flags = T.flag_report(rows)
    say("report", "T6", "the flag column agrees with the count of ones in %d of 268 rows%s" % (
        268 - len(flags), "" if not flags else "; it differs for " + ", ".join(flags[:6]) + (" and %d more" % (len(flags) - 6) if len(flags) > 6 else "")))
    diff = T.construction_differences(rows, auth["sub_blocks"])
    verdict("T7", diff, "the table equals the standard's 5b/6b and 3b/4b construction for all 268 symbols at both disparities (536 code words)")
    codes, n1 = pass_line(targets, "codes")
    disparities, n2 = pass_line(targets, "disparities")
    n_data = sum(1 for r in rows if r["k"] == 0)
    n_ctl = sum(1 for r in rows if r["k"] == 1)
    bad = []
    if len(rows) != codes:
        bad.append("%d code words, the pass line is %d" % (len(rows), codes))
    if n_ctl != 12 or n_data != 256:
        bad.append("%d data and %d control symbols, the plan says 256 and 12" % (n_data, n_ctl))
    if 2 != disparities:
        bad.append("the table has 2 columns, the pass line is %d disparities" % disparities)
    verdict("T8", bad, "%d code words (%d data, %d control) at %d disparities, as the lines" % (len(rows), n_data, n_ctl, disparities), note=n1 + n2)
    table = T.Table(rows)
    return table


def table_bounds_lines(table, auth, targets):
    """T9 and T10. Returns the pass lines (longest run, largest running sum), as read by pass_line, and their note."""
    max_run, max_sum, false = T.table_bounds(table)
    run_line, n1 = pass_line(targets, "max_run_length")
    sum_line, n2 = pass_line(targets, "max_running_sum")
    bad = []
    if max_run != run_line:
        bad.append("the longest run in any pair of code words is %d, the line is %d" % (max_run, run_line))
    if max_sum != sum_line:
        bad.append("the largest running sum is %d, the line is %d" % (max_sum, sum_line))
    verdict("T9", bad, "from every pair of code words: longest run %d, largest running digital sum %d, as the lines" % (max_run, max_sum), note=n1 + n2)
    first = sorted(set(a for a, _ in false))
    say("report", "T10", "a comma pattern at a position that is not a code word's start occurs in %d pairs of code words, all with %s first" % (len(false), " and ".join(first) if first else "nothing"))
    return (run_line, sum_line), n1 + n2


# ---- the parcel's sources ------------------------------------------------------------------------------------------
def gather(dirs):
    files = {}
    for d in dirs:
        if not os.path.isdir(d):
            stop("no such directory: %s" % cut(d))
        for name in sorted(os.listdir(d)):
            p = os.path.join(d, name)
            if os.path.isfile(p) and name.endswith((".v", ".vh")):
                files[name] = os.path.abspath(p)
    return files


# A module is declared by the keyword module or macromodule (IEEE 1364-2001, 12.1), anywhere on a line, after any text
# that is not part of a name.
MODULE_DECL = re.compile(r"(?<![\w$])(?:macro)?module\s+([A-Za-z_][\w$]*)")


def modules_in(files):
    mods = {}
    for name, p in files.items():
        with io.open(p, encoding="utf-8", errors="replace") as f:
            for m in MODULE_DECL.finditer(strip_comments(f.read())):
                mods.setdefault(m.group(1), []).append(name)
    return mods


# Integer and real literals of Verilog-2001 (IEEE 1364-2001, 3.5), read left to right so that the size and the digits of a
# based literal are one token: sized or unsized, any base, signed or not, with the white space the compiler allows
# between the size, the base and the digits; reals with a point or an exponent; plain decimals. Not inside a name.
LITERAL = re.compile(r"""(?<![\w$.'])(?:
      (?P<size>\d[\d_]*)?\s*'(?P<sign>[sS]?)(?P<base>[bBoOdDhH])\s*(?P<digits>[0-9a-fA-FxXzZ?_]+)
    | (?P<real>\d[\d_]*\.\d[\d_]*(?:[eE][+-]?\d[\d_]*)?|\d[\d_]*[eE][+-]?\d[\d_]*)
    | (?P<dec>\d[\d_]*)
    )""", re.X)


def literals(text):
    """Every literal in the text as (value, size, width): value as the compiler holds it (a sized literal cut to its
    size, a real rounded to the nearest whole number as when it is assigned to a register, None for a literal with an x,
    z or ? digit); size the declared size, None for an unsized literal or a plain decimal, 0 for a real; width the bits the
    literal is held at: its size; for an unsized literal or a plain decimal, 32 or the bits its value needs if more
    (Icarus at plain -g2001 keeps an unsized literal of 1340 hex digits at 5360 bits, with -gstrict-expr-width at 32:
    Literals.test_icarus_keeps_a_wide_unsized_literal_only_without_the_strict_flag; N1 refuses one of 2^31 or more,
    rule 10); 64 for a real. Concatenations and arithmetic are not evaluated (README, N1)."""
    out = []
    for m in LITERAL.finditer(text):
        if m.group("base"):
            b = m.group("base").lower()
            base = {"b": 2, "h": 16, "d": 10, "o": 8}[b]
            size = int(m.group("size").replace("_", "")) if m.group("size") else None
            digits = m.group("digits").replace("_", "")
            try:
                v = int(digits, base)
            except ValueError:
                v = None
            if v is not None and size:
                v &= (1 << size) - 1
            # an unsized literal is held at 32 bits, or at the bits its value needs if more (leading zeros add none:
            # 'h0_0000_0001 reads the same in Icarus and in Yosys's netlist, controls/expr_widths.txt); one with an x,
            # z or ? digit at the bits its digits give
            need = v.bit_length() if v is not None else len(digits) * {"b": 1, "o": 3, "h": 4, "d": 0}[b]
            out.append((v, size, size if size else max(32, need)))
        elif m.group("real"):
            r = float(m.group("real").replace("_", ""))
            out.append((int(r + 0.5) if r < 2 ** 63 else None, 0, 64))
        else:
            v = int(m.group("dec").replace("_", ""))
            out.append((v, None, max(32, v.bit_length())))
    return out


def rule_10_bits():
    """Rule 10's edge: authority.json gate_choices.rule_10.max_bits (brief-GD9 B.2), from the gate's one reading of it."""
    return read_json(os.path.join(HERE, "authority.json"))["gate_choices"]["rule_10"]["max_bits"]


def wide_unsized_literals(text, limit=None):
    """N1's rule 10: the unsized literals (based with no size, or plain decimal) whose value needs more than `limit` bits
    (by default rule_10_bits()), as (text, bits). The bits of a literal with an x, z or ? digit are its digits' (a binary
    digit one, an octal three, a hex four; a decimal one, none)."""
    if limit is None:
        limit = rule_10_bits()
    out = []
    for m in LITERAL.finditer(text):
        if m.group("base") and not m.group("size"):
            b = m.group("base").lower()
            digits = m.group("digits").replace("_", "")
            try:
                value = int(digits, {"b": 2, "h": 16, "d": 10, "o": 8}[b])
            except ValueError:
                value = None
            bits = value.bit_length() if value is not None else len(digits) * {"b": 1, "o": 3, "h": 4, "d": 0}[b]
        elif m.group("dec"):
            bits = int(m.group("dec").replace("_", "")).bit_length()
        else:
            continue
        if bits > limit:
            out.append((m.group(0).strip(), bits))
    return out


# brief-GD10 C.1: a real made by a declaration: the keywords real and realtime (IEEE 1364-2001, 3.9 and 3.10, in a
# variable, a parameter or a localparam) and SystemVerilog's shortreal, as a word, not inside a name
REAL_WORD = re.compile(r"(?<![\w$\\])(real|realtime|shortreal)(?![\w$])")


def real_declarations(text):
    """N1's rule 12 on declarations: every real, realtime or shortreal keyword in the text (give it without comments)."""
    return [m.group(1) for m in REAL_WORD.finditer(text)]


def real_literals(text):
    """N1's rule 12 (brief-GD9 C.2): every real literal, as LITERAL reads one: digits, a point and digits, with or without
    an exponent, or digits and an exponent (e or E, a sign or none, digits), underscores allowed after the first digit."""
    return [m.group(0) for m in LITERAL.finditer(text) if m.group("real")]


def wildcard_literals(text, size=10):
    """The sized literals of the given size with an x, z or ? digit, as (care, value, text): a value v stands for the
    literal when v & care == value. A binary digit is one bit, an octal three, a hex four; a decimal literal of x, z or ?
    stands for every value."""
    out = []
    for m in LITERAL.finditer(text):
        if not m.group("base") or not m.group("size") or int(m.group("size").replace("_", "")) != size:
            continue
        digits = m.group("digits").replace("_", "").lower()
        if not re.search(r"[xz?]", digits):
            continue
        b = m.group("base").lower()
        if b == "d":
            out.append((0, 0, m.group(0)))
            continue
        bits = {"b": 1, "o": 3, "h": 4}[b]
        care = value = 0
        for ch in digits:
            care <<= bits
            value <<= bits
            if ch not in "xz?":
                care |= (1 << bits) - 1
                value |= int(ch, 16)
        full = (1 << size) - 1
        out.append((care & full, value & full, m.group(0)))
    return out


def literal_values(text):
    """The integer value of every literal in the text that has one (literals)."""
    return [v for v, _, _ in literals(text) if v is not None]


def table_word_values(table):
    """The code words of the table as integers, in both bit orders: bit 0 the first bit sent (as the testbenches read a
    word), and bit 9 the first bit sent (the string of the table read as a binary number)."""
    words = set()
    for r in table.rows:
        for s in r["s"]:
            words.add(T.to_int(s))
            words.add(int(s, 2))
    return words


# Icarus's flags for every compile of the gate (the testbenches' on the source and on the netlist, and L1's). Round 6 added
# -gstrict-expr-width; round 7 dropped it on a table of 36 expressions, 10 of which used literals N1 refuses (the verifier
# WD7's finding 8). Round 8 (brief-GD8 H2) remade the table on what N1 lets through (tests/expr_widths.py,
# controls/expr_widths.txt): of 41 expressions, -gstrict-expr-width agrees with Yosys's netlist in 40, plain -g2001 in 38,
# so the flag is kept (the rule, set before the table was remade: more agreement, the strict setting if equal). Where the
# two tools still differ (the table names the one row: an unsized 1 shifted left by 32), L3 sees the difference only where
# it changes a line the testbenches print on the gate's vectors; one that never reaches a printed line is not seen.
ICARUS_FLAGS = ["-g2001", "-gstrict-expr-width"]


def cell_models(yosys_config):
    """L3's cell models: simcells.v of the image's Yosys, in the directory `yosys-config --datdir` names (in the pinned
    image /foss/tools/yosys/share/yosys/simcells.v). Read, never written by the parcel: a path inside the tree (where the
    parcel's directories and the stubs are) is refused. Returns (path, None) or (None, why)."""
    if not yosys_config:
        return None, "yosys-config was not found"
    try:
        r = tool_run([yosys_config, "--datdir"], timeout=LIMITS["compile_s"])
    except subprocess.TimeoutExpired:
        return None, "yosys-config --datdir did not finish in %d s (authority.json gate_choices.time_limits_s.compile_s)" % LIMITS["compile_s"]
    datdir = r.stdout.decode("utf-8", "replace").strip()
    path = os.path.realpath(os.path.join(datdir, "simcells.v"))
    if r.returncode or not os.path.isfile(path):
        return None, "yosys-config --datdir gave %s, which holds no simcells.v" % cut(datdir, 80)
    if (path + os.sep).startswith(os.path.realpath(ROOT) + os.sep):
        return None, "the cell models %s are inside the tree, where the parcel's files are" % cut(path, 120)
    return path, None


# L3's netlist: the same run of Yosys as L2, after L2's checks: the init values of registers are taken away (a register
# starts unknown, as in silicon, so the netlist cannot lean on an initial block), the design is optimised, its memories
# are mapped, it is mapped to Yosys's simple cells (techmap) and reduced by ABC to the cells of simcells.v, and the top
# module alone is written. The marker line tells L2's part of the run from the netlist's.
L3_MARK = "L3-NETLIST-BEGIN"
L3_SCRIPT = ["log " + L3_MARK, "setattr -unset init", "opt", "memory", "opt", "techmap", "opt", "abc", "opt_clean"]


def yosys_script(srcs, top, params, nl_path):
    """The one run of Yosys for a configuration: L2's checks, then (L3) the netlist of the design L2 checked."""
    cmds = ["read_verilog -defer " + " ".join(srcs)]
    cmds.append("hierarchy -check -top " + top + "".join(" -chparam %s %d" % kv for kv in sorted(params.items())))
    # flatten after proc: check -assert looks inside one module at a time, so a loop that runs through a helper
    # module is seen only when the hierarchy is one module (WD2, 2026-12-10)
    cmds += ["proc", "flatten", "opt_clean", "check -assert", "select -assert-none t:$dlatch t:$adlatch t:$dlatchsr"]
    # L3: the same run goes on to write the netlist that is simulated (round 7)
    cmds += L3_SCRIPT + ["hierarchy -top " + top, "write_verilog -noexpr -noattr " + nl_path]
    return cmds


def tb_modules(tb, params):
    """The configurations of the parcel's modules a testbench instantiates, as L2 names them: (module, parameters)."""
    if tb in ("tb_comb", "tb_chain"):
        return [("enc8b10b", {}), ("dec8b10b", {})]
    if tb == "tb_align":
        return [("comma_align", {"W": params["W"]})]
    if tb == "tb_prbs":
        return [("prbs_gen", {"W": params["W"], "ORDER": params["ORDER"]}), ("prbs_chk", {"W": params["W"], "ORDER": params["ORDER"]})]
    raise ValueError(tb)


def config_tag(top, params):
    return top + "".join(" %s=%d" % kv for kv in sorted(params.items()))


TB_NAMES = {"tb_comb": {"E": "enc8b10b", "D": "dec8b10b"},
            "tb_chain": {"C": "enc8b10b", "A": "dec8b10b", "B": "enc8b10b into dec8b10b", "Q": "the running disparity of every symbol"},
            "tb_align": {"A": "comma_align"},
            "tb_prbs": {"G": "prbs_gen", "K": "prbs_chk", "Q": "prbs_gen and prbs_chk"}}
MONITORS = {"tb_chain": "mon_chain", "tb_prbs": "mon_prbs"}
# the module names the gate's testbenches and monitors declare (tb/*.v; a test holds this list to the files): a parcel's
# module of such a name would be declared twice in the compile, so N1 refuses it by name (brief-GD8 H7)
GATE_MODULES = ("tb_comb", "tb_chain", "tb_align", "tb_prbs", "mon_chain", "mon_prbs")


RULES = "the bytes of every source, comments included, hold no $ but $signed and $unsigned, no double quote, no backtick but `timescale and `default_nettype, and no dot outside a named port connection or a number"


def source_scan(files, table, auth, stub):
    """N1. Any system task or function but the allowed names fails, always. Reading or writing out the table fails,
    except in stub mode, where it is reported (the lead's stubs read it)."""
    sc = auth["gate_choices"]["source_scan"]
    allowed = set(sc["allowed_system_names"]) | (set(sc["table_read_names"]) if stub else set())
    tasks, hits = [], []
    words = table_word_values(table)
    # 20 values are a data symbol's word in one bit order and a control symbol's in the other: a value that is a control
    # word with bit 0 the first bit sent (the testbenches' order, the parcel's ports) counts as control; any other
    # value that is a data word in either order counts as data; the rest of the control words in the other order, control
    ctl_first = set(T.to_int(s) for r in table.rows if r["k"] == 1 for s in r["s"])
    data_words = table_word_values(T.Table([r for r in table.rows if r["k"] == 0])) - ctl_first
    ctl_words = table_word_values(T.Table([r for r in table.rows if r["k"] == 1])) - data_words
    rows30 = set()
    for r in table.rows:
        rows30.add(int("".join(str(r["k"])) + format(r["byte"], "08b") + r["s"][0] + r["s"][1] + str(r["flag"]), 2))
    ten, ten_ctl, anyform = set(), set(), set()
    widths = []
    notes = []
    for name, p in sorted(files.items()):
        with io.open(p, "rb") as f:
            data = f.read()
        finds, text = G.scan_source_bytes(data, stub, allowed)
        tasks += ["%s: %s" % (name, x) for x in finds]
        notes += ["%s: %s" % (name, x) for x in G.combinational_findings(text)]
        for m in MODULE_DECL.finditer(strip_comments(text)):
            if m.group(1) in GATE_MODULES:
                tasks.append("%s: a module named %s, which is a name of the gate's own testbenches and monitors (README, What the parcel must provide): rename it" % (name, m.group(1)))
        for task in sc["table_read_names"]:
            if task in text:
                hits.append("%s uses %s" % (name, task))
        for frag in sc["forbidden_text"]:
            if frag in text:
                hits.append("%s contains %s" % (name, frag))
        lits = literals(text)
        ten.update(v for v, size, _ in lits if size == 10 and v in data_words)
        ten_ctl.update(v for v, size, _ in lits if size == 10 and v in ctl_words)
        anyform.update(v for v, _, _ in lits if v is not None and v in words)
        # a ten-bit literal with x, z or ? digits counts once, as a data word if any value it stands for is a data
        # symbol's code word (so a table written as wildcard patterns is counted: brief-GD7 point 5, WD4 finding 12)
        for care, value, lit in wildcard_literals(text):
            key = ("pattern", care, value)
            if any(w & care == value for w in data_words):
                ten.add(key)
                anyform.add(key)
            elif any(w & care == value for w in ctl_words):
                ten_ctl.add(key)
                anyform.add(key)
        if any(v in rows30 for v, _, _ in lits):
            hits.append("%s holds a literal equal to a 30-bit row of the table" % name)
        # rule 10 (round 8, brief-GD8 H1): an unsized literal (a based one with no size, or a plain decimal) whose value
        # needs more than 31 bits. Measured (tests/literal_forms.py, controls/literal_forms.txt): every unsized form of
        # 2^31-1 reads the same in Icarus and in the netlist Yosys writes; from 2^31 up, most forms differ in some context
        # (a 48-bit assignment, a compare or a sum wider than 32 bits), and which do changes with the base, the sign and
        # Icarus's flags, so there is no cleaner edge than the value. Leading zeros add nothing (WD4's honest08).
        for lit, need in wide_unsized_literals(text):
            tasks.append("%s: the unsized literal %s needs %d bits: give it a size (an unsized literal of 2^31 or more is refused: Icarus and Yosys read 'h8000_0000, 'hFFFF_FFFF, 4294967295 and the like differently in some contexts, controls/literal_forms.txt)" % (name, cut(lit, 40), need))
        # rule 12 (brief-GD9 C.2): no real literal. Measured on 14 forms in 5 contexts (README, N1, rule 12): Yosys stops
        # with an internal error on every one in a comparison or a sum, and drops a delay Icarus waits out
        for lit in real_literals(text):
            tasks.append("%s: the real literal %s: no real is allowed (N1's rule 12: Yosys stops on a real in a comparison or a sum, and drops a delay Icarus keeps); write a whole number" % (name, cut(lit, 40)))
        for word in real_declarations(strip_comments(text)):
            tasks.append("%s: a declaration by %s: no real is allowed (N1's rule 12: Yosys stops on a real parameter in a comparison or a sum and does not read a real variable); declare a whole number" % (name, word))
        counted = {}
        for _, _, w in lits:
            counted[w] = counted.get(w, 0) + 1
        widths.append((sum(w for _, _, w in lits), max([w for _, _, w in lits] or [0]), name,
                       sorted((w, c) for w, c in counted.items() if c >= 16)))
    l1 = sc["table_words_limit"]
    if len(ten) >= l1:
        hits.append("the sources write out %d distinct code words of data symbols as sized ten-bit literals (the line is %d)" % (len(ten), l1))
    counts = " [code words of the table: %d data words among sized ten-bit literals (line %d), %d control words among them, %d words among literals of every form]" % (len(ten), l1, len(ten_ctl), len(anyform))
    if stub:
        verdict("N1", tasks, "%s (a stub may also begin $readmemb and $readmemh with a path in quotes)" % RULES, note=counts)
        say("report", "N1 table", "stub mode: the sources read the table, which only the lead's stubs may do (%d findings: %s)" % (len(hits), "; ".join(hits[:3])))
    else:
        verdict("N1", tasks + hits, "%s; and no reading of the table or copy of it: no include, no mention of its path" % RULES, note=counts)
    say("report", "N1 notes", "no pass line (round 7: L3 judges what the netlist does): blocks with no clock where Icarus may hold state the synthesis does not, read in the order of the text: %s" % (
        "%d: %s" % (len(notes), "; ".join(notes[:4]) + (" (and %d more)" % (len(notes) - 4) if len(notes) > 4 else "")) if notes else "none"))
    widths.sort(key=lambda x: (-x[0], x[2]))
    say("report", "N1 widths", "no pass line, for the verifier of parcel D: per source, the sum of the widths of its literals (each at the width it is held at: unsized 32 bits or its digits' if more, real 64), its widest, and each width that occurs 16 or more times, with its count: %s" % (
        "; ".join("%s %d bits (widest %d%s)" % (cut(n, 60), s, w, "".join(", %d of %d bits" % (c, ww) for ww, c in many))
                  for s, w, n, many in widths) if widths else "no sources"))


def stub_dirs_ok(dirs):
    """--stub is for the lead's stubs: every directory must be under rtl/gate/stubs/, and there must be one."""
    if not dirs:
        return False
    base = os.path.realpath(STUB_DIR) + os.sep
    return all((os.path.realpath(d) + os.sep).startswith(base) for d in dirs)


# ---- plain Verilog ---------------------------------------------------------------------------------------------------
def language_checks(files, mods, tools, auth, tmp, cwd, stub):
    srcs = list(files.values())
    missing = [m for m in REQUIRED if m not in mods]
    dup = [m for m, fs in mods.items() if len(fs) > 1]
    wrong_file = [m for m in REQUIRED if m in mods and mods[m] != [m + ".v"] and m not in dup]
    bad = ["module %s is not in any file" % m for m in missing] + ["module %s is defined in %s" % (m, " and ".join(mods[m])) for m in dup]
    bad += ["module %s is in %s, not %s.v" % (m, mods[m][0], m) for m in wrong_file]
    verdict("L0", bad, "the five modules %s are each defined once, each in the file of its name, among %d files" % (", ".join(REQUIRED), len(files)))
    if missing:
        return
    bad = []
    for top in REQUIRED:
        try:
            r = tool_run([tools["iverilog"]] + ICARUS_FLAGS + ["-Wall", "-t", "null", "-s", top] + srcs, cwd=cwd, timeout=LIMITS["compile_s"])
        except subprocess.TimeoutExpired:
            bad.append("%s: the compile did not finish in %d s (authority.json time_limits_s.compile_s)" % (top, LIMITS["compile_s"]))
            continue
        if r.returncode:
            lines = [l for l in r.stdout.decode("utf-8", "replace").splitlines() if l.strip()]
            bad.append("%s: %s" % (top, " | ".join(lines[:2])))
    verdict("L1", bad, "every module elaborates with iverilog %s (Verilog-2001, no SystemVerilog)" % " ".join(ICARUS_FLAGS))
    widths = auth["gate_choices"]["yosys_widths"]
    configs = [("enc8b10b", {}), ("dec8b10b", {})]
    configs += [("comma_align", {"W": w}) for w in widths]
    configs += [(m, {"W": w, "ORDER": o}) for m in ("prbs_gen", "prbs_chk") for w in widths for o in auth["gate_choices"]["prbs"]["orders"]]
    bad = []
    netlists = {}           # L3: config tag -> ("ok", path) | ("l2", why) | ("error", why) | ("missing", why)
    nl_dir = os.path.join(tmp, "netlists")
    os.makedirs(nl_dir, exist_ok=True)
    for top, params in configs:
        tag = config_tag(top, params)
        nl_path = os.path.join(nl_dir, tag.replace(" ", "_").replace("=", "") + ".v")
        cmds = yosys_script(srcs, top, params, nl_path)
        try:
            r = tool_run([tools["yosys"], "-p", "; ".join(cmds)], cwd=cwd, timeout=LIMITS["yosys_s"])
        except subprocess.TimeoutExpired:
            bad.append("%s: yosys did not finish in %d s (authority.json time_limits_s.yosys_s)" % (tag, LIMITS["yosys_s"]))
            netlists[tag] = ("l2", "yosys did not finish")
            continue
        out = r.stdout.decode("utf-8", "replace")
        lines = out.splitlines()
        mark = lines.index(L3_MARK) if L3_MARK in lines else None
        l2_out = "\n".join(lines[:mark]) if mark is not None else out
        latch = re.findall(r"Latch inferred for signal `([^']*)'", l2_out)
        if latch:
            bad.append("%s: latch inferred for %s" % (tag, ", ".join(sorted(set(latch)))))
            netlists[tag] = ("l2", "latch")
        elif mark is None and r.returncode:
            errs = [l for l in out.splitlines() if "ERROR" in l or "Assert" in l]
            bad.append("%s: %s" % (tag, errs[0] if errs else "yosys stopped (exit %d)" % r.returncode))
            netlists[tag] = ("l2", "stopped")
        elif mark is None:
            netlists[tag] = ("missing", "the run did not reach the netlist")
        elif r.returncode or not os.path.isfile(nl_path):
            errs = [l for l in lines[mark:] if "ERROR" in l]
            netlists[tag] = ("error", cut(errs[0] if errs else "yosys stopped (exit %d)" % r.returncode, 300))
        else:
            netlists[tag] = ("ok", nl_path)
    verdict("L2", bad, "Yosys 0.71 reads and synthesises %d configurations (%s at W of %s, ORDER of %s): no latch, check -assert clean on the flattened design, no refused construct " % (
        len(configs), "all five modules", "/".join(str(w) for w in widths), "/".join(str(o) for o in auth["gate_choices"]["prbs"]["orders"])))
    return netlists


def l3_verdict(sims, netlists):
    """L3's line: every simulation the gate ran on the parcel's source was run again, with the same vectors, on the netlist
    Yosys wrote in L2's run; the two must agree on every line and neither may give an unknown value."""
    if sims.l3_runs == 0 and not sims.l3:
        sims.l3.append("no simulation was run on a netlist")
    skipped = sorted(set(sims.l3_skipped))
    note = "" if not skipped else " (not judged on %s, which L2 fails)" % ", ".join(skipped[:6])
    nets = sum(1 for v in netlists.values() if v[0] == "ok")
    verdict("L3", sims.l3, "the netlists Yosys wrote in L2's run (%d configurations; cell models %s), simulated with the same testbenches and the same vectors (%d runs), give the source's output on every line, and neither gives an unknown value" % (
        nets, cut(sims.cells, 80), sims.l3_runs), note=note)


# ---- the sweeps ------------------------------------------------------------------------------------------------------
def sweep_checks(sims, table, groups):
    ids = {"E": ("E1", "E2"), "D": ("D1", "D2", "D3", "D4")}
    try:
        exe = sims.build("tb_comb")
        text = sims.run(exe)
    except SimFail as e:
        for cid in ids["E"] + ids["D"]:
            say("FAIL", cid, str(e))
        return
    name = lambda k, b: T.sym_name(k, b)
    try:
        e_rows = G.parse_prefixed(text, "E", 7, expect=1024, nkey=3)
    except SimFail as e:
        e_rows = None
        for cid in ids["E"]:
            say("FAIL", cid, str(e))
    try:
        d_rows = G.parse_prefixed(text, "D", 8, expect=2048, nkey=2)
    except SimFail as e:
        d_rows = None
        for cid in ids["D"]:
            say("FAIL", cid, str(e))
    if e_rows is not None:
        e1, e2, (nv, ni) = G.judge_encoder(e_rows, table, name)
        verdict("E1", e1, "all %d (symbol, disparity) pairs of the table give its code word and the right next disparity (%d data and control at RD-, same at RD+)" % (nv, nv // 2))
        verdict("E2", e2, "the %d control inputs that are not one of the 12 control symbols are flagged by k_err, and none of the %d valid ones is" % (ni, nv))
    if d_rows is not None:
        res = G.judge_decoder(d_rows, table)
        verdict("D1", res["D1"][0], "%d (word, disparity) pairs valid at their disparity decode to the table's byte and control flag with both error flags 0" % res["D1"][1])
        verdict("D2", res["D2"][0], "%d (word, disparity) pairs whose word is in neither column give code_err and not disp_err" % res["D2"][1])
        verdict("D3", res["D3"][0], "%d pairs whose word is valid only at the other disparity give disp_err (not code_err) and still decode to the table's byte" % res["D3"][1])
        verdict("D4", res["D4"][0], "the next disparity is right for all %d valid pairs" % res["D4"][1])


# ---- streams ---------------------------------------------------------------------------------------------------------
def parse_chain(text, ncyc):
    s = {"C": {}, "A": {}, "B": {}}
    for tok in G.parse_prefixed(text, "C", 5, expect=ncyc):
        s["C"][int(tok[1])] = (G.to_i(tok[2], 16), G.to_i(tok[3], 16), G.to_i(tok[4], 2))
    for key in ("A", "B"):
        for tok in G.parse_prefixed(text, key, 5, expect=ncyc):
            s[key][int(tok[1])] = (G.to_i(tok[2], 16), G.to_i(tok[3], 16), G.to_i(tok[4], 16))
    return s


def stream_checks(sims, table, auth, tmp, bounds, bnote):
    ch = auth["gate_choices"]
    for W in ch["stream_widths_bits"]:
        fails = {"S1": [], "S2": [], "S3": [], "S4": []}
        total = 0
        stats = [0, 0]
        try:
            exe = sims.build("tb_chain", {"W": W})
            for seed in range(ch["stream_seeds"]):
                rng = G.Rng(ch["seed"] * 10 + seed)
                syms, stim, line, _ = G.make_chain_stimulus(table, rng, ch["stream_symbols"], ch["stream_control_one_in"], W)
                n = len(stim)
                sp, lp = os.path.join(tmp, "st_%d_%d.hex" % (W, seed)), os.path.join(tmp, "ln_%d_%d.hex" % (W, seed))
                write_hex(sp, stim, 9 * (W // 10))
                write_hex(lp, line, W)
                text = sims.run(exe, ["+stim=" + sp, "+line=" + lp, "+n=%d" % n])
                samples = parse_chain(text, n)
                r = G.judge_chain(samples, syms, stim, line, W, n)
                for k in ("S1", "S2", "S3"):
                    fails[k] += ["seed %d %s" % (seed, x) for x in r[k]]
                # the properties of the line the parcel's encoder made
                dut = ""
                for t in range(n):
                    v = samples["C"].get(t, (None,))[0]
                    if v is None:
                        fails["S4"].append("seed %d: no line word at cycle %d" % (seed, t))
                        break
                    dut += "".join(G.word_string((v >> (10 * j)) & 1023) for j in range(W // 10))
                bad, run, peak = G.judge_line_stream(dut, bounds[0], bounds[1])
                fails["S4"] += ["seed %d: %s" % (seed, x) for x in bad]
                if len(dut) != n * W:
                    fails["S4"].append("seed %d: the line has %d bits, expected %d" % (seed, len(dut), n * W))
                stats = [max(stats[0], run), max(stats[1], peak)]
                total += len(syms)
        except SimFail as e:
            for k in fails:
                fails[k].append(str(e))
        tag = "W=%d" % W
        verdict("S1 " + tag, fails["S1"], "the encoder's line words equal the table's for %d random symbols (data with control symbols mixed in, %d streams)" % (total, ch["stream_seeds"]))
        verdict("S2 " + tag, fails["S2"], "the decoder, fed the table's line words, gives back all %d symbols with no error flag" % total)
        verdict("S3 " + tag, fails["S3"], "encoder then decoder returns all %d symbols unchanged with no error flag" % total)
        verdict("S4 " + tag, fails["S4"], "on the encoder's line: running disparity -1 or +1 after every code word, running sum at most %d (the line %d), longest run %d (the line %d)" % (stats[1], bounds[1], stats[0], bounds[0]), note=bnote)


# ---- comma alignment ---------------------------------------------------------------------------------------------------
def parse_align(text, count):
    runs = {}
    for tok in G.parse_prefixed(text, "A", 5, expect=count, nkey=2):
        runs.setdefault(int(tok[1]), {})[int(tok[2])] = (G.to_i(tok[3], 2), G.to_i(tok[4], 16))
    return runs


def run_align(sims, runs, W, tmp, tag):
    """Runs a list of run dicts through the aligner; returns a list of lists of sample tuples."""
    nw = len(runs[0]["words"])
    words = []
    for r in runs:
        assert len(r["words"]) == nw
        words += r["words"]
    path = os.path.join(tmp, "al_%s_%d.hex" % (tag, W))
    write_hex(path, words, W)
    exe = sims.build("tb_align", {"W": W})
    text = sims.run(exe, ["+stim=" + path, "+nruns=%d" % len(runs), "+nwords=%d" % nw])
    got = parse_align(text, len(runs) * nw)
    out = []
    for i in range(len(runs)):
        d = got.get(i, {})
        out.append([d.get(t, (None, None)) for t in range(nw)])
    return out


def align_checks(sims, table, auth, tmp, targets):
    ch = auth["gate_choices"]
    al = ch["alignment"]
    lock, lnote = pass_line(targets, "comma_lock_words")
    widths = read_json(os.path.join(ROOT, "spec", "interface.json"))["word_widths_bits"]
    for W in widths:
        for cid, kind, what in (("A1", "K28.5", "K28.5 commas"), ("A2", "K28.1", "K28.1 commas"), ("A3", "data", "no comma at all (data and the other control symbols)")):
            rng = G.Rng(ch["seed"] * 100 + W + len(kind))
            runs = []
            labels = []
            total_bits = (al["words_per_run_bits"] // W) * W
            for drop in range(W):
                for extra in range(W // 10):
                    runs.append(G.make_align_run(table, rng, kind, W, drop, extra, total_bits, al, ch["stream_control_one_in"]))
                    labels.append("offset %d, %d symbols more before the comma" % (drop, extra))
            bad = []
            try:
                got = run_align(sims, runs, W, tmp, cid)
                for lab, run, samples in zip(labels, runs, got):
                    for f in G.judge_align(run, samples, W, lock):
                        bad.append("%s: %s" % (lab, f))
            except SimFail as e:
                bad.append(str(e))
            if kind == "data":
                good = "W=%d: %d runs of %d bits at every bit offset, %s: aligned stays 0 and no realignment" % (W, len(runs), total_bits, what)
            else:
                good = "W=%d: %d runs of %d bits, the line cut at each of the %d bit offsets and the comma at each of the %d positions in a word, %s: aligned within %d words of the comma's last bit, stays aligned, every word out is a window on the comma's code word grid" % (
                    W, len(runs), total_bits, W, W, what, lock)
            verdict("%s W=%d" % (cid, W), bad, good, note=lnote)


# ---- pattern generator and checker ----------------------------------------------------------------------------------------
def prbs_checks(sims, auth, tmp, widths, targets):
    ch = auth["gate_choices"]["prbs"]
    sync, snote = pass_line(targets, "prbs_sync_words")
    cache = {}
    for W in widths:
        for order in ch["orders"]:
            rng = G.Rng(auth["gate_choices"]["seed"] * 7 + W * 100 + order)
            scen = G.prbs_scenarios(W, ch, rng)
            masks = []
            for _, pos, n in scen:
                masks += G.mask_words(pos, n, W)
            mp, lp = os.path.join(tmp, "mk_%d_%d.hex" % (W, order)), os.path.join(tmp, "ln_%d_%d.hex" % (W, order))
            write_hex(mp, masks, W)
            write_hex(lp, [n for _, _, n in scen], 32)
            tag = "W=%d PRBS%d" % (W, order)
            try:
                exe = sims.build("tb_prbs", {"W": W, "ORDER": order})
                text = sims.run(exe, ["+mask=" + mp, "+lens=" + lp, "+nsc=%d" % len(scen)])
            except SimFail as e:
                for cid in ("P1", "P2", "P3"):
                    say("FAIL", "%s %s" % (cid, tag), str(e))
                continue
            nlong = scen[0][2]
            try:
                gen = {}
                for tok in G.parse_prefixed(text, "G", 3, expect=nlong):
                    gen[int(tok[1])] = G.to_i(tok[2], 16)
                rows = {}
                for tok in G.parse_prefixed(text, "K", 5, expect=len(scen)):
                    rows[int(tok[1])] = (G.to_i(tok[2]), G.to_i(tok[3]), G.to_i(tok[4]))
            except SimFail as e:
                for cid in ("P1", "P2", "P3"):
                    say("FAIL", "%s %s" % (cid, tag), str(e))
                continue
            got = [gen.get(t) for t in range(nlong)]
            cache[(W, order)] = got
            bad = G.judge_prbs_generator(got, order, ch["recurrence"], W)
            verdict("P1 " + tag, bad, "the generator's %d words equal the reference pattern (bit n = bit n-%d xor bit n-%d, all ones after reset, bit 0 of a word first)" % (nlong, ch["recurrence"][str(order)][0], order))
            bad, counted, injected = G.judge_prbs_counts({k: v for k, v in rows.items() if k == 0}, scen[:1], sync)
            bad += G.judge_synced_stays(text, nlong)       # brief-GD8 H10: from the monitor's line at every cycle
            verdict("P2 " + tag, bad, "no error injected over %d words: the checker counts %s, is synced by word %d of at most %d, and synced does not fall after it first rose" % (nlong, counted[0], rows.get(0, (0, 0, -1))[2], sync), note=snote)
            bad, counted, injected = G.judge_prbs_counts({k - 1: v for k, v in rows.items() if k >= 1}, scen[1:], sync)
            verdict("P3 " + tag, bad, "k injected, k counted: injected %s, counted %s" % (injected, counted), note=snote)
    return cache


# ---- rate vectors ------------------------------------------------------------------------------------------------------------
def rate_checks(sims, table, auth, tmp, prbs_cache, targets, files_ok):
    rates = read_json(os.path.join(ROOT, "spec", "rates.json"))["rates"]
    widths = read_json(os.path.join(ROOT, "spec", "interface.json"))["word_widths_bits"]
    word_ui = targets["pass_lines"]["M"]["control_step_per_word"]["word_ui"]
    ch = auth["gate_choices"]
    lock, lnote = pass_line(targets, "comma_lock_words")
    bad = []
    vecs = {}
    for i, r in enumerate(rates):
        want = G.build_vector(table, rates, i, widths, word_ui, auth)
        p = G.vector_path(ROOT, r["id"])
        if CACHE.get(os.path.normpath(p)) is None:
            bad.append("%s has no vector file" % r["id"])
            continue
        have = read_json(p)
        if have != want:
            keys = [k for k in want if have.get(k) != want[k]]
            bad.append("%s: the file differs from the vector made from the table (%s)" % (r["id"], ", ".join(keys)))
        vecs[r["id"]] = want
    verdict("R1", bad, "the ten vector files equal what the gate makes from the table (word widths %s)" % ", ".join("%s:%d" % (k, v["word_bits"]) for k, v in vecs.items()))
    maxrun, maxsum, _ = None, None, None
    for r in rates:
        if r["id"] not in vecs:
            say("FAIL", "R2 " + r["id"], "no vector to run")
            continue
        v = vecs[r["id"]]
        W, N = v["word_bits"], v["word_bits"] // 10
        syms = [G.parse_sym_name(s) for s in v["symbols"]]
        line = [int(h, 16) for h in v["line_words_hex"]]
        stim = [G.symbols_word(syms[j:j + N], W) for j in range(0, len(syms), N)]
        bad = []
        try:
            exe = sims.build("tb_chain", {"W": W})
            sp, lp = os.path.join(tmp, "v_st_%s.hex" % r["id"]), os.path.join(tmp, "v_ln_%s.hex" % r["id"])
            write_hex(sp, stim, 9 * N)
            write_hex(lp, line, W)
            text = sims.run(exe, ["+stim=" + sp, "+line=" + lp, "+n=%d" % len(stim)])
            res = G.judge_chain(parse_chain(text, len(stim)), syms, stim, line, W, len(stim))
            for k, what in (("S1", "the encoder gives the vector's line words"), ("S2", "the decoder gives back the vector's symbols from its line words"), ("S3", "encoder then decoder returns the symbols")):
                bad += ["%s: %s" % (what, x) for x in res[k]]
            # receive path: the line cut at the vector's offset, through the aligner
            stream = G.stream_of(G.encode_symbols(table, syms)[0])[v["rx_bit_offset"]:]
            run = {"stream": stream[:(len(stream) // W) * W], "c": v["rx_first_comma_bit"], "words": G.pack_words(stream, W)}
            got = run_align(sims, [run], W, tmp, "v" + r["id"])
            bad += ["aligner at offset %d: %s" % (v["rx_bit_offset"], x) for x in G.judge_align(run, got[0], W, lock)]
        except SimFail as e:
            bad.append(str(e))
        for o in ch["prbs"]["orders"]:
            gen = prbs_cache.get((W, o))
            want = [int(h, 16) for h in v["prbs_first_words_hex"][str(o)]]
            if gen is None or gen[:len(want)] != want:
                bad.append("PRBS%d generator's first %d words differ from the vector's" % (o, len(want)))
        verdict("R2 " + r["id"], bad, "%.3f Gb/s, %d-bit words (%.3f MHz): %d words encode to the vector's line words, decode back, align at a bit offset of %d, and PRBS7 and PRBS31 start as the vector says" % (
            r["line_rate_gbps"], W, v["word_clock_mhz"], len(stim), v["rx_bit_offset"]), note=lnote)


# ---- main ---------------------------------------------------------------------------------------------------------------------
class Parser(argparse.ArgumentParser):
    def error(self, message):
        stop("check.py: error: " + message)


def main(argv):
    ap = Parser(description="The gate of parcel D.")
    ap.add_argument("--rtl", action="append", default=None, help="a directory of the parcel's .v files; may be repeated, a later one replaces files of the same name")
    ap.add_argument("--table", default=os.path.join(ROOT, "third_party", "8b10b", "8b10b_a.mem"))
    ap.add_argument("--only", default=None, help="comma-separated groups from: " + ",".join(GROUPS))
    ap.add_argument("--stub", action="store_true", help="the lead's stubs only: reading the table is reported, not failed, and simulation runs at the root of the tree")
    args = ap.parse_args(argv)
    only = GROUPS if args.only is None else [g.strip() for g in args.only.split(",")]
    for g in only:
        if g not in GROUPS:
            stop("no group named '%s' (there are: %s)" % (cut(g, 40), ", ".join(GROUPS)))
    if args.stub and not stub_dirs_ok(args.rtl):
        stop("--stub is for the lead's stubs: it needs one or more --rtl directories, all under rtl/gate/stubs/. The parcel's own sources (rtl/) are never run in stub mode.")
    dirs = args.rtl or [os.path.join(ROOT, "rtl")]
    t0 = time.time()
    # (c) close the process, (a) read first: before the first process that runs anything of the parcel's exists
    closed, closed_text = close_process()
    if not closed:
        emit("FAIL   C1        the gate's process could not be closed: " + closed_text)
        emit("GATE D: NOT PASSED")
        return 1
    auth = read_json(os.path.join(HERE, "authority.json"))
    try:
        limits = load_settings(auth)
    except BadChoice as e:
        emit("FAIL   C2        %s, so the gate cannot judge: it stops" % e)
        emit("GATE D: NOT PASSED")
        return 1
    LIMITS.clear()
    LIMITS.update(limits)
    targets = read_json(os.path.join(ROOT, "spec", "targets.json"))
    if not check_pass_lines(targets, auth["gate_choices"]["pass_line_ranges"]):
        emit("GATE D: NOT PASSED")
        return 1
    read_json(os.path.join(ROOT, "spec", "interface.json"))
    read_json(os.path.join(ROOT, "spec", "rates.json"))
    vdir = os.path.join(ROOT, "rtl", "gate", "vectors")
    for name in (sorted(os.listdir(vdir)) if os.path.isdir(vdir) else []):
        if name.endswith(".json"):
            read_json(os.path.join(vdir, name))
    for rate in read_json(os.path.join(ROOT, "spec", "rates.json"))["rates"]:
        read_json(G.vector_path(ROOT, rate["id"]))
    tbdir = os.path.join(HERE, "tb")
    guard([os.path.join(tbdir, n) for n in sorted(os.listdir(tbdir)) if n.endswith(".v")] + [args.table])
    FROZEN[0] = True
    emit("gate D  rtl: %s%s" % (", ".join(cut(os.path.relpath(d, ROOT).replace(os.sep, "/"), 120) for d in dirs), "  (stub mode)" if args.stub else ""))
    say("report", "C1", closed_text)
    # brief-GD10: the four programs the gate starts by name are found once, here, before any tool is given a file of the
    # parcel's, each as a real absolute path; PATH is not read for them again
    found = {n: shutil.which(n) for n in ("iverilog", "vvp", "yosys", "yosys-config")}
    found = {n: (os.path.realpath(p) if p else None) for n, p in found.items()}
    tools = {n: found[n] for n in ("iverilog", "vvp", "yosys")}
    miss = [n for n, p in tools.items() if p is None]
    if miss:
        say("FAIL", "V1", "%s not found: this gate runs in the tool image (python -I env/run -- python3 -I rtl/gate/check.py)" % ", ".join(miss))
        emit("GATE D: NOT PASSED")
        return 1
    ver = {}
    for n, flag in (("iverilog", "-V"), ("yosys", "-V")):
        try:
            out = tool_run([tools[n], flag], timeout=LIMITS["compile_s"]).stdout.decode("utf-8", "replace")
        except subprocess.TimeoutExpired:
            out = "%s %s did not finish in %d s" % (n, flag, LIMITS["compile_s"])
        ver[n] = out.splitlines()[0].strip() if out.strip() else ""
    bad = [n for n in ("iverilog", "yosys") if auth["gate_choices"]["tools"][n] not in ver[n]]
    verdict("V1", ["%s is '%s', expected '%s'" % (n, ver[n], auth["gate_choices"]["tools"][n]) for n in bad],
            "%s; %s" % (ver["iverilog"][:48], ver["yosys"][:24]))
    cells, cells_why = cell_models(found["yosys-config"])
    if cells:
        guard([cells])
    rel_table = os.path.relpath(args.table, ROOT).replace(os.sep, "/")
    table = table_checks(auth, targets, args.table, rel_table)     # every group runs under the table's checks
    bounds, bnote = None, ""
    if table is not None:
        bounds, bnote = table_bounds_lines(table, auth, targets)
    files = gather([d for d in dirs])
    guard(list(files.values()))
    mods = modules_in(files)
    tmp = tempfile.mkdtemp(prefix="gateD_")
    cwd = ROOT if args.stub else os.path.join(tmp, "empty")
    os.makedirs(os.path.join(tmp, "empty"), exist_ok=True)
    try:
        if table is None:
            say("FAIL", "T0", "no usable table, so no check that needs it can be made")
        else:
            if "N" in only:
                source_scan(files, table, auth, args.stub)
            netlists = None
            if "L" in only:
                netlists = language_checks(files, mods, tools, auth, tmp, cwd, args.stub)
            l3_on = "L" in only and any(g in only for g in ("E", "D", "S", "A", "P", "R"))
            if l3_on and netlists is None:
                say("FAIL", "L3", "no netlist could be made: L0 did not find the five modules")
                l3_on = False
            if l3_on and cells is None:
                say("FAIL", "L3", "no cell models: %s" % cells_why)
                l3_on = False
            if l3_on and "N" in only and ("FAIL", "N1") in LINES:
                say("not run", "L3", L3_NOT_RUN_N1)       # not a pass: a line marked "not run" gives no pass (gate_verdict)
                l3_on = False
            sims = Sims(list(files.values()), tmp, cwd, tools["iverilog"], tools["vvp"], netlists=netlists if l3_on else None, cells=cells)
            if "E" in only or "D" in only:
                sweep_checks(sims, table, only)
            if "S" in only:
                stream_checks(sims, table, auth, tmp, bounds, bnote)
            if "A" in only:
                align_checks(sims, table, auth, tmp, targets)
            widths = read_json(os.path.join(ROOT, "spec", "interface.json"))["word_widths_bits"]
            cache = {}
            if "P" in only or "R" in only:
                cache = prbs_checks(sims, auth, tmp, widths, targets)
            if "R" in only:
                rate_checks(sims, table, auth, tmp, cache, targets, files)
            if l3_on:
                l3_verdict(sims, netlists)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    changed = guard_changed()
    if changed:
        say("FAIL", "G1", "a file the gate reads changed during the run: %s" % ", ".join(cut(c, 60) for c in changed[:6]))
    else:
        say("PASS", "G1", "the testbenches, the table and the parcel's sources are what they were when the gate read them")
    fails = sum(1 for m, _ in LINES if m == "FAIL")
    passes = sum(1 for m, _ in LINES if m == "PASS")
    reports = sum(1 for m, _ in LINES if m == "report")
    not_run = sum(1 for m, _ in LINES if m == "not run")
    emit("       %d passed, %d failed, %d reports%s in %.0f s" % (passes, fails, reports, ", %d not run" % not_run if not_run else "", time.time() - t0))
    last = gate_verdict(LINES, only)
    emit(last)
    return 0 if last == "GATE D: PASSED" else 1


def gate_verdict(lines, only):
    """The last line. A FAIL, or a check not run (L3 on sources N1 refuses), gives no pass; nor does a part run."""
    if any(m in ("FAIL", "not run") for m, _ in lines):
        return "GATE D: NOT PASSED"
    if only != GROUPS:
        return "GATE D: part run (%s), no pass given" % ",".join(only)
    return "GATE D: PASSED"


def run(argv):
    """main, with a crash turned into a failure the gate prints itself (the text of an exception can hold the parcel's).
    On every way out (a verdict, a refusal, a crash, or a caught signal: CAUGHT) every process group the gate started and
    has not yet ended is killed and waited for (brief-GD9 A.1). After a caught signal the gate prints `FAIL   G2` naming
    it and `GATE D: NOT PASSED`, and returns 128 + the signal's number (brief-GD10 A.3, A.4)."""
    del _TAKEN[:]
    for s in CAUGHT:
        signal.signal(s, _on_signal)
    try:
        return main(argv)
    except SystemExit:
        raise
    except Signalled as e:
        _TAKEN.append(0)
        emit("FAIL   G2        the gate was sent %s: it ended every tool it had started and stops" % signal_name(e.signum))
        emit("GATE D: NOT PASSED")
        return 128 + e.signum
    except BaseException as e:
        _TAKEN.append(0)
        emit("FAIL   G0        the gate stopped on %s: %s" % (type(e).__name__, cut(e, 300)))
        emit("GATE D: NOT PASSED")
        return 1
    finally:
        _TAKEN.append(0)
        end_all_groups()


def cli(argv):
    """The way `check.py` runs: run, then the caught signals held off to the end, so that one sent after the verdict
    (Python gives each its default handling as it shuts down) cannot end the gate by another code."""
    try:
        code = run(argv)
    except SystemExit as e:
        code = e.code
    if os.name == "posix":
        signal.pthread_sigmask(signal.SIG_BLOCK, CAUGHT)
    return code


if __name__ == "__main__":
    sys.exit(cli(sys.argv[1:]))
