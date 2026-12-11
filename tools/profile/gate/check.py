#!/usr/bin/env python3
"""The gate of parcel A: the process profile.

    python -I env/run -- python3 -I -B tools/profile/gate/check.py                 the parcel's tool, its committed profiles
    python -I env/run -- python3 -I -B tools/profile/gate/check.py --tool DIR --profiles DIR
    python -I env/run -- python3 -I -B tools/profile/gate/check.py --only 1d,2     some checks only (no verdict is given for a part run)

It runs inside the pinned image (kit files, ngspice). tools/profile/gate/README.md states what the parcel must
provide and what each check does. Pass lines are read from spec/targets.json (pass_lines.A); the hand worksheet,
the corners and the points where a lookup is refused are in authority.json next to this file.

Exit code 0 only if every check ran and none failed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


def path_of_the_gate(path):
    """sys.path as the gate imports by it: Python's own directories first, as they were; every entry in the tree (the
    current directory as '' or '.', the tree's top, the gate's directory, any other) after them; the gate's directory and
    then the tree's top last. A module of Python's own library is then always found in Python's own directories, never
    in a file a parcel's process wrote into the tree (the tree's top is writable by the run's user); a module of the
    gate's (libref, gridpoint) or of the tree it uses (sim, spec) is found under HERE or ROOT, whose files the gate reads
    before anything of the parcel's runs (README, What a parcel's process can reach)."""
    def in_tree(p):
        a = os.path.abspath(p or ".")
        return a == ROOT or a.startswith(ROOT + os.sep)
    own = [p for p in path if p not in ("", ".") and not in_tree(p)]
    tree = [p for p in path if p not in ("", ".") and in_tree(p) and os.path.abspath(p) not in (HERE, ROOT)]
    return own + tree + [HERE, ROOT]


# before any module but os and sys (loaded by the interpreter itself) is imported
sys.path[:] = path_of_the_gate(sys.path)

import argparse    # noqa: E402
import ctypes    # noqa: E402
import hashlib    # noqa: E402  (here, not in sha256_of: every import of the gate's is done before the parcel's first process)
import importlib    # noqa: E402
import importlib.util    # noqa: E402
import io    # noqa: E402
import json    # noqa: E402
import math    # noqa: E402
import re    # noqa: E402
import subprocess    # noqa: E402
import tempfile    # noqa: E402
import time    # noqa: E402

# the two codecs printable() may need are looked up now, not on the first escape after the parcel's processes started
"".encode("unicode_escape").decode("ascii")
# the gate writes no compiled file anywhere, whoever runs it and with whatever flags (gates/run runs it with -B; a run
# without it once left __pycache__/ in the gate's own directory, which the independence watch then named)
sys.dont_write_bytecode = True

import libref   # noqa: E402  (the gate's own reader and its text edits)

ORDER = ["env", "1a", "1b", "1c", "1d", "2", "3a", "3b", "4a", "4b", "4c", "5", "6", "7"]
CALLS_AT = ("H1", "H7")           # the points the two controls read: off the grid and on it, in the reference inverter's cell_rise
LINES = []
# GA11 (WA10's finding 5): whether the header has been printed (a stop after it ends on a FAIL line and the verdict, in
# guarded), and the Tool main started (its run lines are printed then)
STATE = {"header": False, "tools": []}


def printable(text):
    """Text from the parcel's tool shown with every character that is not printable written as an escape, so that
    nothing after a carriage return or a line separator can stand at the start of a line of the gate's output."""
    return "".join(c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in text)


def parcel_text(text, n=200):
    """Text of the parcel's, cut to n characters and escaped."""
    return printable(str(text)[:n])


def emit(text):
    """The one place the gate prints: every line, the verdict included, goes through the escape and a bound."""
    print(printable(text)[:2000])
    sys.stdout.flush()


def time_limits(auth):
    """(GA11, WA10's finding 14) The time a call of the tool and a profile command are given, in s, from `authority.json`
    `time_limits` (the gate-writer's choice, standing assumed): each a finite number from 1 to 3600, or ValueError."""
    t = auth.get("time_limits") if isinstance(auth, dict) else None
    if not isinstance(t, dict):
        raise ValueError("authority.json has no time_limits")
    out = {}
    for key in ("call_s", "profile_command_s"):
        v = t.get(key)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not (1 <= v <= 3600):
            raise ValueError("authority.json time_limits.%s is not a number of seconds from 1 to 3600: %r" % (key, v))
        out[key] = float(v)
    return out


def stop(message):
    """The gate stops with a message that went through the same escape."""
    raise SystemExit(printable(message)[:600])


def say(mark, name, text):
    LINES.append((mark, name))
    emit("%-7s %-3s %s" % (mark, name, text))


def close_to_others():
    """Before anything of the parcel's is started: on Linux the gate's process is made not dumpable (PR_SET_DUMPABLE 0),
    so that a process of the same user cannot open /proc/<gate>/fd/1 and write into the gate's output. It must
    return 0, or the gate stops."""
    if not sys.platform.startswith("linux"):
        return
    got = ctypes.CDLL(None, use_errno=True).prctl(4, 0, 0, 0, 0)
    if got != 0:
        stop("the gate could not close its process to others (prctl PR_SET_DUMPABLE returned %d)" % got)


def read_json(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


# the time limits, read with the rest of the gate's own files before anything of the parcel's runs (GA11)
LIMITS = time_limits(read_json(os.path.join(HERE, "authority.json")))


def pct(got, want):
    """Signed difference of got from want, in percent of want."""
    return 100.0 * (got - want) / abs(want)


def finite(v):
    """A number that is not NaN, inf or -inf (a bool is not a number here; nor is an integer too large for a float, such as
    10**400, which JSON can hold and math.isfinite cannot take)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return False
    try:
        return math.isfinite(v)
    except OverflowError:
        return False


def within(d, bound):
    """True only for a finite d whose size is at most a finite bound. Every comparison of a figure with a line or a bound
    in the gate is written with this or with apart(): a figure that is NaN, inf or -inf is never within and never apart,
    so it fails by construction, whichever way round a comparison is put."""
    return finite(d) and finite(bound) and abs(d) <= bound


def apart(d, bound):
    """True only for a finite d whose size is more than a finite bound: NaN, inf and -inf are never apart."""
    return finite(d) and finite(bound) and abs(d) > bound


PASS_KEYS = ("lookup_within_percent", "spice_within_percent", "spice_against_by_kit", "chain_within_percent", "spice_report_only", "rests_on")
WITHDRAWN_KEYS = {"spice_within_percent_by_kit": "it was withdrawn on 2026-12-10 with the by-kit line of 20 (SG13G2 is held at the table's grid points instead, spice_against_by_kit)"}
AGAINST = ("chain", "grid_points")      # what a kit's SPICE is held to: the chain against gate_delay_ps, or the table at its grid points


def pass_line_faults(lines, kit_ids, authority_report_only):
    """spec/targets.json pass_lines.A read whole: only the keys this gate knows (a withdrawn key is refused by its name),
    each line a number above 0, a kit named only if it is a kit of env/kits.json, each value of spice_against_by_kit one
    this gate knows, a kit in at most one of spice_against_by_kit and spice_report_only, each key with its reason in
    rests_on; and the kits that spice_report_only names are the kits authority.json keeps a reason for (authority.json
    decides nothing: a kit named in one and not the other is a fault). Returns a list of texts."""
    if not isinstance(lines, dict):
        return ["it is not a table"]
    bad = []

    def number(v):
        return finite(v) and v > 0
    for key in sorted(set(lines) - set(PASS_KEYS)):
        if key in WITHDRAWN_KEYS:
            bad.append("%s is a line this gate no longer takes: %s" % (key, WITHDRAWN_KEYS[key]))
        else:
            bad.append("%s is a line this gate does not know" % key)
    for key in ("lookup_within_percent", "spice_within_percent", "chain_within_percent"):
        if not number(lines.get(key)):
            bad.append("%s is not a number above 0" % key)
    by = lines.get("spice_against_by_kit", {})
    if not isinstance(by, dict):
        bad.append("spice_against_by_kit is not a table of kit and comparison")
        by = {}
    for kit in sorted(by):
        if kit not in kit_ids:
            bad.append("spice_against_by_kit names %s, which is not a kit of env/kits.json" % kit)
        if by[kit] not in AGAINST:
            bad.append("spice_against_by_kit %s is %r, a comparison this gate does not know (it knows: %s)" % (kit, by[kit], ", ".join(AGAINST)))
    only = lines.get("spice_report_only", [])
    if not isinstance(only, list) or not all(isinstance(x, str) for x in only):
        bad.append("spice_report_only is not a list of kit names")
        only = []
    for kit in sorted(set(only)):
        if kit not in kit_ids:
            bad.append("spice_report_only names %s, which is not a kit of env/kits.json" % kit)
    if len(set(only)) != len(only):
        bad.append("spice_report_only names a kit twice")
    for kit in sorted(set(only) & set(by)):
        bad.append("%s is named in spice_against_by_kit and in spice_report_only" % kit)
    rests = lines.get("rests_on")
    for key in sorted(k for k in lines if k != "rests_on"):
        if not (isinstance(rests, dict) and rests.get(key)):
            bad.append("%s has no reason under rests_on" % key)
    for kit in sorted(set(only) ^ set(authority_report_only)):
        bad.append("%s is named in %s and not in %s" % (kit, "spec/targets.json spice_report_only" if kit in only else "authority.json spice_report_only",
                                                        "authority.json spice_report_only" if kit in only else "spec/targets.json spice_report_only"))
    return bad


def numbers_in(text):
    return [float(x) for x in re.findall(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?", text)]


class Tool(object):
    """The parcel's tool. Its liberty.py is never imported here: each call runs in a process of its own
    (toolworker.py) and the gate reads only the result file that process is named to write."""

    def __init__(self, tool_dir, scratch=None):
        self.dir = os.path.abspath(tool_dir)
        if not os.path.isfile(os.path.join(self.dir, "liberty.py")):
            stop("there is no liberty.py in %s" % tool_dir)
        close_to_others()
        # the working directory of every process of the tool's, under build/: what a tool writes unasked lands there
        if scratch is None:
            os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
            scratch = tempfile.mkdtemp(prefix="gateA_tool_", dir=os.path.join(ROOT, "build"))
        self.scratch = os.path.abspath(scratch)
        os.makedirs(self.scratch, exist_ok=True)
        self.stood_on = []      # what the tool's processes touched of the gate's own Python files (toolworker.py watches)
        self.started = []       # (what started it, its command): every process the tool's code started, as the worker saw it
        self.unwatched = []     # a call or profile command whose worker left no whole record of what it saw (see read_record)
        STATE["tools"].append(self)
        r = self.ask("probe", [])
        if not r["ok"]:
            stop("%s/liberty.py: %s" % (tool_dir, parcel_text(r["message"])))

    def ask(self, op, args):
        args = list(args)
        if args:
            args[0] = os.path.abspath(args[0])   # the worker runs in a scratch directory; the path is the gate's own
        req = os.path.join(self.scratch, "request.json")
        res = os.path.join(self.scratch, "result.json")
        if os.path.exists(res):
            os.remove(res)
        with open(req, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"op": op, "args": list(args)}, f)
        try:
            subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "toolworker.py"), self.dir, req, res], cwd=self.scratch,
                           stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=LIMITS["call_s"])
        except subprocess.TimeoutExpired:
            self.note_unwatched("a %s call did not finish in %g s" % (op, LIMITS["call_s"]))
            return {"ok": False, "outside": False, "type": "Timeout", "message": "the call did not finish in %g s" % LIMITS["call_s"]}
        got, why = read_record(res)
        if got is None:
            self.note_unwatched("a %s call: %s" % (op, why))
            return {"ok": False, "outside": False, "type": "NoAnswer", "message": "the call left no readable result (%s)" % why}
        try:
            self.note_stands(got.get("stands_on"))
            self.note_started(got.get("started"), "lookup" if op != "probe" else "probe")
            # GA11 (WA10's finding 16): an answer is ok only when ok is the JSON true
            if got["ok"] is True:
                got["value"] = float(got["value"])
            else:
                got["ok"] = False
                got["type"] = str(got.get("type", ""))[:60]
                got["message"] = str(got.get("message", ""))[:300]
                got["outside"] = got.get("outside") is True
            return got
        except Exception:
            return {"ok": False, "outside": False, "type": "NoAnswer", "message": "the call left no readable result"}

    def note_stands(self, items):
        """What a worker says the tool touched of the gate's own files: kept, each cut and escaped, at most 8 in all."""
        if isinstance(items, list):
            for x in items:
                t = parcel_text(x, 120)
                if t not in self.stood_on and len(self.stood_on) < 8:
                    self.stood_on.append(t)

    def note_unwatched(self, text):
        """A worker that left no whole record: what the tool did in it is not known, so check_independence fails by name."""
        if text not in self.unwatched and len(self.unwatched) < 8:
            self.unwatched.append(text)

    def note_started(self, items, kind):
        """The processes a worker saw the tool start: kept, each cut and escaped, at most 8 in all, printed as report lines
        of the run (check_independence); which of them fail is the worker's to say, in stands_on."""
        if isinstance(items, list):
            for x in items:
                t = (kind, parcel_text(x, 120))
                if t not in self.started and len(self.started) < 8:
                    self.started.append(t)

    def value(self, op, args):
        r = self.ask(op, args)
        if not r["ok"]:
            raise RuntimeError("%s: %s" % (r["type"], r["message"]))
        return r["value"]

    def lookup(self, path, cell, out_pin, rel_pin, table, slew_ps, load_ff):
        return self.value("lookup", [path, cell, out_pin, rel_pin, table, slew_ps, load_ff])

    def pin_cap(self, path, cell, pin):
        return self.value("pin_cap", [path, cell, pin])


# ------------------------------------------------------------------ the worksheet

class Kit(object):
    def __init__(self, kit_id, auth, pdk, work):
        self.id = kit_id
        self.a = auth["kits"][kit_id]
        self.pdk = pdk
        self.work = work
        self.inv = self.a["reference_inverter"]
        self.nand = self.a["second_cell"]

    def path(self, corner):
        return os.path.join(self.pdk, self.id, self.a["corners"][corner]["file"])

    def hand(self, hid):
        return next(r for r in self.a["hand_lookups"] if r["id"] == hid)

    def call(self, tool, r, path=None):
        return tool.lookup(path or self.path(r["corner"]), r["cell"], r["output_pin"], r["related_pin"], r["table"],
                           r["input_transition_ps"], r["load_ff"])


SNAP = {}
SNAP_ROOTS = []


def tree_hashes(roots):
    """sha256 of every file under the roots (a root may be a file), without compiled files and build output."""
    out = {}
    for root in roots:
        if os.path.isfile(root):
            out[os.path.abspath(root)] = sha256_of(root)
            continue
        for d, dirs, names in os.walk(root):
            dirs[:] = sorted(x for x in dirs if x not in ("__pycache__", "build", ".git"))
            for n in sorted(names):
                p = os.path.join(d, n)
                out[os.path.abspath(p)] = sha256_of(p)
    return out


def freeze(roots):
    """Everything the gate rests on and reads from disk later is hashed before the first process of the parcel's exists."""
    SNAP_ROOTS[:] = list(roots)
    SNAP.clear()
    SNAP.update(tree_hashes(SNAP_ROOTS))


def verify_frozen():
    """The paths that are not what freeze saw (changed, new, gone), sorted."""
    now = tree_hashes(SNAP_ROOTS)
    return sorted(p for p in set(SNAP) | set(now) if SNAP.get(p) != now.get(p))


def file_lines(cache, path):
    if path not in cache:
        cache[path] = libref.read_lines(path)
    return cache[path]


def sha256_of(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


MANIFESTS = {}


def manifest_of(kit_id):
    if kit_id in MANIFESTS:
        return MANIFESTS[kit_id]
    out = {}
    with io.open(os.path.join(ROOT, "env", "manifests", "%s.txt" % kit_id), encoding="utf-8") as f:
        for line in f:
            h, _n, p = line.rstrip("\n").split("  ", 2)
            out[p] = h
    MANIFESTS[kit_id] = out
    return out


def confirm_quote(lines, quotes):
    """Every quoted line is at its line number, with its text. Returns a list of what is wrong."""
    bad = []
    for q in quotes:
        n = q["line"]
        if n < 1 or n > len(lines):
            bad.append("line %d is past the end of the file" % n)
        elif lines[n - 1].strip() != q["text"]:
            bad.append("line %d is now %r, the worksheet quotes %r" % (n, lines[n - 1].strip()[:60], q["text"][:60]))
    return bad


def confirm_lookup_place(lines, r):
    """The quoted lines sit in one cell, one output pin, one timing group, one table; the rows are the table's rows."""
    bad = []
    q = {i: x for i, x in enumerate(r["quote"])}
    cell_l, pin_l, rel_l, tab_l = q[0]["line"], q[1]["line"], q[2]["line"], q[3]["line"]
    rows = [x for x in r["quote"] if "row" in x]
    if not (cell_l < pin_l < tab_l):
        bad.append("the cell, pin and table lines are not in file order")
    between = [i for i in range(cell_l, tab_l) if re.match(r"^\s*cell\s*\(", lines[i])]
    if between:
        bad.append("another cell starts at line %d between the cell and the table" % (between[0] + 1))
    pins = [i for i in range(pin_l, tab_l) if re.match(r"^\s*pin\s*\(", lines[i])]
    if pins:
        bad.append("another pin starts at line %d between the output pin and the table" % (pins[0] + 1))
    for x in r["quote"]:
        if x["text"].startswith("variable_1") and "input_net_transition" not in x["text"]:
            bad.append("variable_1 is not input_net_transition")
        if x["text"].startswith("variable_2") and "total_output_net_capacitance" not in x["text"]:
            bad.append("variable_2 is not total_output_net_capacitance")

    def last_timing(n):
        return max(i for i in range(0, n) if re.match(r"^\s*timing\s*\(", lines[i]))
    if last_timing(tab_l - 1) != last_timing(rel_l - 1):
        bad.append("the related_pin line and the table are in different timing groups")
    if not re.match(r"^\s*%s\s*\(" % r["table"], lines[tab_l - 1]):
        bad.append("line %d is not the header of %s" % (tab_l, r["table"]))
    if not re.search(r"\b%s\b" % re.escape(r["related_pin"]), lines[rel_l - 1]):
        bad.append("the related_pin line does not name %s" % r["related_pin"])
    if not re.search(r"\b%s\b" % re.escape(r["cell"]), lines[cell_l - 1]):
        bad.append("the cell line does not name %s" % r["cell"])
    for x in rows:
        first = x["line"] - x["row"]
        if not ("values" in lines[first - 1] or "values" in lines[first - 2]):
            bad.append("row %d at line %d is not row %d of a values group" % (x["row"], x["line"], x["row"]))
    return bad


def confirm_pin_place(lines, x, pin, cell):
    """A quoted capacitance line is the capacitance of the named pin of the named cell: the cell line, the pin line and the
    capacitance line are in that order, no other cell or pin starts between them, and the lines name the cell and the pin."""
    bad = []
    cl, pl, nl = x["cell_line"], x["pin_line"], x["line"]
    if not (1 <= cl < pl < nl <= len(lines)):
        return ["pin %s: the cell, pin and capacitance lines are not in file order" % pin]
    if [i for i in range(cl, nl - 1) if re.match(r"^\s*cell\s*\(", lines[i])]:
        bad.append("pin %s: another cell starts between the cell line and the capacitance" % pin)
    if [i for i in range(pl, nl - 1) if re.match(r"^\s*pin\s*\(", lines[i])]:
        bad.append("pin %s: another pin starts between the pin line and the capacitance" % pin)
    if not re.search(r"\b%s\b" % re.escape(cell), lines[cl - 1]):
        bad.append("pin %s: the cell line does not name %s" % (pin, cell))
    # the pin's name bare or in a pair of quotes (GA10: one quote alone is not a pin line of the file's)
    if not re.match(r"^\s*pin\s*\(\s*(?:\"%s\"|%s)\s*\)" % (re.escape(pin), re.escape(pin)), lines[pl - 1]):
        bad.append("pin %s: the pin line does not name it" % pin)
    if not re.match(r"^\s*capacitance\s*:", lines[nl - 1]):
        bad.append("pin %s: line %d is not a capacitance" % (pin, nl))
    return bad


def worksheet_numbers(r):
    """The numbers the worksheet quotes, read back out of its own quoted text: (index_1, index_2, {row: values})."""
    ix = [x for x in r["quote"] if x["text"].startswith("index_")]
    a1 = [float(v) for v in re.search(r"\"([^\"]*)\"", ix[0]["text"]).group(1).split(",")]
    a2 = [float(v) for v in re.search(r"\"([^\"]*)\"", ix[1]["text"]).group(1).split(",")]
    rows = {}
    for x in r["quote"]:
        if "row" in x:
            rows[x["row"]] = [float(v) for v in re.search(r"\"([^\"]*)\"", x["text"]).group(1).split(",")]
    return a1, a2, rows


def re_add(r):
    """Redo the worksheet's arithmetic from the numbers in its quoted text. Returns (ps, list of what is wrong)."""
    h = r["hand"]
    a1, a2, rows = worksheet_numbers(r)
    bad = []
    a, a1i, b, b1 = h["row_a"], h["row_a1"], h["col_b"], h["col_b1"]
    if (a1[a], a1[a1i], a2[b], a2[b1]) != (h["x0"], h["x1"], h["y0"], h["y1"]):
        bad.append("the worksheet's axis entries are not the quoted index entries")
    if (rows[a][b], rows[a][b1], rows[a1i][b], rows[a1i][b1]) != (h["f00"], h["f01"], h["f10"], h["f11"]):
        bad.append("the worksheet's four table entries are not the quoted ones")
    x, y = h["x_ns"], h["y_pf"]
    if not (h["x0"] <= x <= h["x1"] and h["y0"] <= y <= h["y1"]):
        bad.append("the point is not between its axis entries")
    on_grid = a == a1i and b == b1 or (x == h["x0"] and y == h["y0"])
    if on_grid:
        t = u = 0.0
    else:
        t = (x - h["x0"]) / (h["x1"] - h["x0"])
        u = (y - h["y0"]) / (h["y1"] - h["y0"])
    top = h["f00"] + u * (h["f01"] - h["f00"])
    bot = h["f10"] + u * (h["f11"] - h["f10"])
    res = (top + t * (bot - top)) * 1000.0
    if not within(res - r["expected_ps"], 1e-6 * abs(res)):
        bad.append("re-added %.9g ps, the worksheet says %.9g ps" % (res, r["expected_ps"]))
    if not (within(x * 1000.0 - r["input_transition_ps"], 1e-6) and within(y * 1000.0 - r["load_ff"], 1e-6)):
        bad.append("the point in ps and fF is not the point in ns and pF")
    return res, bad


# ------------------------------------------------------------------ checks

def check_env():
    # run in an empty directory of its own, not the tree's top, which a parcel's process can write: a second guard for any
    # Python child env/inside.py starts (on the seam it starts its own with -I); held by nothing_the_parcel_writes_is_imported
    p = subprocess.run([sys.executable, "-I", "-B", os.path.join(ROOT, "env", "inside.py"), "check"], cwd=tempfile.mkdtemp(prefix="gateA_env_"),
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = p.stdout.decode("utf-8", "replace").strip().splitlines()
    last = out[-1].strip() if out else ""
    if p.returncode == 0 and last == "ENVIRONMENT: as pinned":
        ngs = next((l for l in out if l.startswith("tool   ngspice")), "")
        m = re.search(r"ngspice-\d+", ngs)
        say("PASS", "env", "the image and the kit files are as pinned (%s)" % (m.group(0) if m else "ngspice"))
    else:
        say("FAIL", "env", "env/inside.py check did not end 'ENVIRONMENT: as pinned' (it ended %r)" % last)


def check_1a(kits, auth, cache):
    """The worksheet's quoted lines are still in the pinned files."""
    for k in kits:
        man = manifest_of(k.id)
        bad = []
        quoted = 0
        for cname, c in k.a["corners"].items():
            path = k.path(cname)
            if man.get(c["file"]) != c["sha256"]:
                bad.append("the manifest's hash for %s is not the worksheet's" % c["file"])
            if not os.path.isfile(path):
                bad.append("%s is not in the image" % path)
                continue
            if sha256_of(path) != c["sha256"]:
                bad.append("%s: the file's hash is not the worksheet's" % c["file"])
            lines = file_lines(cache, path)
            bad += confirm_quote(lines, c["header_quote"])
            heads = " ".join(q["text"] for q in c["header_quote"])
            nv = re.search(r"nom_voltage\s*:\s*([-0-9.eE+]+)", heads)
            nt = re.search(r"nom_temperature\s*:\s*([-0-9.eE+]+)", heads)
            if not nv or not within(float(nv.group(1)) - c["supply_v"], 1e-9) or not nt or not within(float(nt.group(1)) - c["temperature_c"], 1e-9):
                bad.append("%s: the file's own header does not say %g V and %g C" % (cname, c["supply_v"], c["temperature_c"]))
            if not re.search(r"time_unit\s*:\s*\"?1ns", heads) or not re.search(r"capacitive_load_unit\s*\(\s*1(\.0*)?\s*,\s*\"?pf", heads):
                bad.append("%s: the file's units are not ns and pF" % cname)
            quoted += len(c["header_quote"])
        if not os.path.isfile(k.path("slow")):
            # the worksheet's lookups and pin capacitances are quoted from the slow file: nothing more can be read
            say("FAIL", "1a", "%s: %s" % (k.id, "; ".join(bad)))
            continue
        slow = file_lines(cache, k.path("slow"))
        for r in k.a["hand_lookups"]:
            bad += confirm_quote(slow, r["quote"])
            bad += confirm_lookup_place(slow, r)
            quoted += len(r["quote"])
        pc = k.a["pin_capacitance"]
        bad += confirm_quote(slow, [{"line": pc["line"], "text": pc["text"]}, {"line": pc["pin_line"], "text": pc["pin_text"]},
                                    {"line": pc["cell_line"], "text": pc["cell_text"]}])
        quoted += 3
        bad += confirm_pin_place(slow, pc, k.inv["input_pin"], k.inv["cell"])
        npins = k.a["second_cell_pin_capacitance"]
        if [x["pin"] for x in npins] != list(k.nand["input_pins"]):
            bad.append("the worksheet's NAND pins %s are not the second cell's input pins %s" % ([x["pin"] for x in npins], k.nand["input_pins"]))
        for x in npins:
            bad += confirm_quote(slow, [{"line": x["line"], "text": x["text"]}, {"line": x["pin_line"], "text": x["pin_text"]},
                                        {"line": x["cell_line"], "text": x["cell_text"]}])
            bad += confirm_pin_place(slow, x, x["pin"], k.nand["cell"])
            quoted += 3
        lef = k.a["lef"]
        lpath = os.path.join(k.pdk, k.id, lef["file"])
        if man.get(lef["file"]) != lef["sha256"] or not os.path.isfile(lpath) or sha256_of(lpath) != lef["sha256"]:
            bad.append("the technology LEF %s is not the pinned file" % lef["file"])
        else:
            lq = [{"line": lef["layer_line"], "text": "LAYER %s" % lef["layer"]}] + [{"line": lef[f]["line"], "text": lef[f]["text"]} for f in ("min_width_um", "thickness_um", "sheet_resistance_ohm_sq")]
            with io.open(lpath, encoding="utf-8", newline="") as f:
                bad += confirm_quote(f.read().split("\n"), lq)
            quoted += len(lq)
        if bad:
            say("FAIL", "1a", "%s: the worksheet has drifted from the pinned files: %s" % (k.id, "; ".join(bad[:4])))
        else:
            say("PASS", "1a", "%s: all %d quoted lines are at their line numbers in the three pinned timing files and the LEF (hashes match the manifest; units ns and pF; the headers say %s)"
                % (k.id, quoted, ", ".join("%g V %g C" % (c["supply_v"], c["temperature_c"]) for c in k.a["corners"].values())))


def check_1b(kits, auth):
    """The worksheet's arithmetic, re-added from its own quoted numbers."""
    for k in kits:
        worst = 0.0
        bad = []
        for r in k.a["hand_lookups"]:
            res, b = re_add(r)
            bad += ["%s: %s" % (r["id"], x) for x in b]
            worst = max(worst, abs(res - r["expected_ps"]) / abs(res))
        fo = k.a["hand_fo4_slow"]
        h1, h2 = k.hand("H1")["expected_ps"], k.hand("H2")["expected_ps"]
        if not within(0.5 * (h1 + h2) - fo["delay_ps"], 1e-6 * fo["delay_ps"]):
            bad.append("the slow corner's gate delay is not the mean of H1 and H2")
        if not within(4 * k.a["pin_capacitance"]["value_pf"] - fo["load_pf"], 1e-9):
            bad.append("the load is not four input capacitances")
        for hid, key in (("H3", "rise_slew_ps"), ("H4", "fall_slew_ps")):
            got, want = k.hand(hid)["expected_ps"], fo[key]
            if not within(got - want, 2e-5 * want):
                bad.append("%s does not close the fixed point (%.6f against %.6f ps)" % (hid, got, want))
        if bad:
            say("FAIL", "1b", "%s: the worksheet does not add up: %s" % (k.id, "; ".join(bad[:3])))
        else:
            say("PASS", "1b", "%s: %d worksheets re-added from the quoted numbers (largest difference %.1e relative); the fixed point closes (H3 %.5f, H4 %.5f ps against %.5f, %.5f); gate delay %.5f ps"
                % (k.id, len(k.a["hand_lookups"]), worst, k.hand("H3")["expected_ps"], k.hand("H4")["expected_ps"], fo["rise_slew_ps"], fo["fall_slew_ps"], fo["delay_ps"]))


def check_1c(kits, line):
    """The gate's own reader agrees with the hand worksheet, so it can be trusted at the other corners."""
    for k in kits:
        lib = libref.Lib(k.path("slow"))
        worst, where, ds = 0.0, "", []
        for r in k.a["hand_lookups"]:
            got = 1000.0 * lib.lookup_ns(r["cell"], r["output_pin"], r["related_pin"], r["table"], r["input_transition_ps"] / 1000.0, r["load_ff"] / 1000.0)
            d = abs(pct(got, r["expected_ps"]))
            ds.append(d)
            if finite(worst) and (not finite(d) or d > worst):     # a figure that is not a number is the worst there is
                worst, where = d, r["id"]
        fo = lib.fixed_point_fo4(k.inv["cell"], k.inv["input_pin"], k.inv["output_pin"])
        dd = pct(fo[0], k.a["hand_fo4_slow"]["delay_ps"])
        ok = all(within(d, line) for d in ds) and within(dd, line)
        say("PASS" if ok else "FAIL", "1c", "%s: the gate's own reader against the hand worksheet: 7 lookups, worst %.5f percent (%s); gate delay %.5f ps against the hand's %.5f (%+.5f percent); line %g percent"
            % (k.id, worst, where, fo[0], k.a["hand_fo4_slow"]["delay_ps"], dd, line))


def check_1d(kits, tool, line):
    """The tool's lookups against the hand worksheet; the tool's pin capacitance against the quoted line."""
    for k in kits:
        for r in k.a["hand_lookups"]:
            try:
                got = k.call(tool, r)
            except Exception as exc:     # a tool that stops is a failure of this lookup, named
                say("FAIL", "1d", "%s %s: the tool raised %s: %s" % (k.id, r["id"], type(exc).__name__, str(exc)[:120]))
                continue
            d = pct(got, r["expected_ps"])
            say("PASS" if within(d, line) else "FAIL", "1d", "%s %s %s %s %s at %.6g ps, %.6g fF: tool %.6g ps, hand %.6g ps (%+.4f percent, line %g)"
                % (k.id, r["id"], r["cell"].split("__")[-1], r["related_pin"], r["table"], r["input_transition_ps"], r["load_ff"], got, r["expected_ps"], d, line))
        pc = k.a["pin_capacitance"]
        try:
            got = tool.pin_cap(k.path("slow"), k.inv["cell"], k.inv["input_pin"])
        except Exception as exc:
            say("FAIL", "1d", "%s pin capacitance: the tool raised %s: %s" % (k.id, type(exc).__name__, str(exc)[:120]))
            continue
        want = pc["value_pf"] * 1000.0
        d = pct(got, want)
        say("PASS" if within(d, line) else "FAIL", "1d", "%s pin capacitance of %s %s: tool %.6g fF, file %.6g fF (%+.4f percent, line %g)"
            % (k.id, k.inv["cell"].split("__")[-1], k.inv["input_pin"], got, want, d, line))
        # a pin that tells: the two inputs of the two-input cell differ in the file (by 0.5 to 7 percent), so a tool that
        # answers for the cell, or for the first pin, or for any pin, is seen on the second
        for x in k.a["second_cell_pin_capacitance"]:
            try:
                got = tool.pin_cap(k.path("slow"), k.nand["cell"], x["pin"])
            except Exception as exc:
                say("FAIL", "1d", "%s pin capacitance of %s %s: the tool raised %s: %s" % (k.id, k.nand["cell"].split("__")[-1], x["pin"], type(exc).__name__, str(exc)[:120]))
                continue
            want = x["value_pf"] * 1000.0
            d = pct(got, want)
            say("PASS" if within(d, line) else "FAIL", "1d", "%s pin capacitance of %s %s: tool %.6g fF, file %.6g fF (%+.4f percent, line %g)"
                % (k.id, k.nand["cell"].split("__")[-1], x["pin"], got, want, d, line))


AXES = ("input_net_transition", "total_output_net_capacitance")
NEAR_RATIO = 0.02      # a near case is within 2 percent of the end it passes; a far case is 1.4 times the last entry or more, or 0.6 times the first or less


def refusal_misses(msg, cell, table, axis, value, end):
    """What a refusal's message lacks of what the README requires (the contract of check 2): the cell, the table, the variable
    of the axis that was passed, the value asked for and the end of that axis it passed (numbers in the units of the call,
    each to 1e-4 of itself), and nothing that names the other axis. Returns the list of what is wrong."""
    nums = numbers_in(msg.replace(cell, " ").replace(table, " "))     # the digits of a cell's name are not figures of the message
    miss = []
    for what, token in (("the cell", cell), ("the table", table), ("the axis variable", axis)):
        if token not in msg:
            miss.append(what)
    for what, want in (("the value asked for", value), ("the end of the axis it passed", end)):
        if not any(within(n - want, 1e-4 * abs(want)) for n in nums):
            miss.append(what)
    for other in AXES:
        if other != axis and other in msg:
            miss.append("only the axis passed (it also names %s)" % other)
    return miss


def case_faults(k):
    """What is wrong with the authority's cases for check 2: each end of each axis, near and far, once; each limit the end
    of the axis the worksheet quotes (checked against the file by 1a); each point beyond that end and no more than the
    near or far ratio; the other coordinate inside its axis. Returns a list of texts."""
    r1 = k.hand("H1")
    a1, a2, _rows = worksheet_numbers(r1)
    ends = {"input_net_transition": (a1[0] * 1000.0, a1[-1] * 1000.0), "total_output_net_capacitance": (a2[0] * 1000.0, a2[-1] * 1000.0)}
    bad = []
    seen = {}
    for c in k.a["outside"]["cases"]:
        key = (c["axis"], c["side"], c["beyond"])
        seen[key] = seen.get(key, 0) + 1
        if c["axis"] not in ends or c["side"] not in ("above", "below"):
            bad.append("%s is on no axis or no side" % c["id"])
            continue
        lo, hi = ends[c["axis"]]
        limit = hi if c["side"] == "above" else lo
        if not within(c["limit_ps_or_ff"] - limit, 1e-9 * abs(limit)):
            bad.append("%s says the axis ends at %g, the quoted index says %g" % (c["id"], c["limit_ps_or_ff"], limit))
        slew, load = c["input_transition_ps"], c["load_ff"]
        if not (finite(slew) and finite(load)):
            bad.append("%s: its point (%r ps, %r fF) is not a pair of finite numbers" % (c["id"], slew, load))
            continue
        value, other = (slew, load) if c["axis"] == AXES[0] else (load, slew)
        olo, ohi = ends[AXES[1] if c["axis"] == AXES[0] else AXES[0]]
        if not (olo <= other <= ohi):
            bad.append("%s: the other coordinate %g is outside its own axis" % (c["id"], other))
        ratio = value / limit
        past = ratio > 1.0 if c["side"] == "above" else ratio < 1.0
        if not past:
            bad.append("%s: %g is not %s %g" % (c["id"], value, c["side"], limit))
        elif c["beyond"] == "near" and not within(ratio - 1.0, NEAR_RATIO):
            bad.append("%s: %g is not just beyond %g" % (c["id"], value, limit))
        elif c["beyond"] == "far" and not (ratio >= 1.4 or ratio <= 0.6):
            bad.append("%s: %g is not far beyond %g" % (c["id"], value, limit))
        elif c["beyond"] not in ("near", "far"):
            bad.append("%s is neither near nor far" % c["id"])
    for axis in AXES:
        for side in ("above", "below"):
            for beyond in ("near", "far"):
                if seen.get((axis, side, beyond)) != 1:
                    bad.append("%d cases %s the %s axis, %s (one is needed)" % (seen.get((axis, side, beyond), 0), side, axis, beyond))
    return bad


def check_2(kits, tool):
    """A lookup beyond either axis, just beyond and far beyond each end, is refused by name, and the message says which axis
    was passed, by what value and at which end, and no other axis."""
    for k in kits:
        r1 = k.hand("H1")
        faults = case_faults(k)
        if faults:
            say("FAIL", "2", "%s: the authority's cases for check 2 are not what it needs: %s" % (k.id, "; ".join(faults[:3])))
        else:
            say("PASS", "2", "%s: the %d cases hold each end of each axis, just beyond (1.01 and 0.99 times) and far beyond, at the quoted ends of the axes"
                % (k.id, len(k.a["outside"]["cases"])))
        for c in k.a["outside"]["cases"]:
            args = (k.path("slow"), r1["cell"], r1["output_pin"], r1["related_pin"], r1["table"], c["input_transition_ps"], c["load_ff"])
            value = c["input_transition_ps"] if c["axis"] == "input_net_transition" else c["load_ff"]
            label = "%s %s: %s %s the axis, %g (the axis ends at %g)" % (k.id, c["id"], c["axis"], c["side"], value, c["limit_ps_or_ff"])
            r = tool.ask("lookup", args)
            if r["ok"]:
                say("FAIL", "2", "%s: the tool answered %.6g ps instead of refusing" % (label, r["value"]))
            elif not r["outside"]:
                say("FAIL", "2", "%s: refused as %s, not by the name OutsideTableError" % (label, r["type"]))
            else:
                msg = r["message"]
                miss = refusal_misses(msg, r1["cell"], r1["table"], c["axis"], value, c["limit_ps_or_ff"])
                if miss:
                    say("FAIL", "2", "%s: refused by name, but the message does not give %s: %s" % (label, ", ".join(miss), msg[:100]))
                else:
                    say("PASS", "2", "%s: refused by OutsideTableError, the message names the cell, table, the axis passed (only), its value and its end" % label)


def naive_in_file_order(lines, cell, out_pin, rel_pin, table, slew_ns, load_pf):
    """What a reader gets that takes the axes in file order and ignores which variable each is."""
    t = libref.find_table(lines, cell, out_pin, rel_pin, table)
    _name, _v1, _v2, i1, i2, rows = libref.table_at(lines, t)
    try:
        return libref.bilinear(i1, i2, rows, slew_ns, load_pf)
    except ValueError:
        return None


def check_3a(kits, tool, line, work):
    """Control: the named table of the named inverter at the named corner, doubled, must double that figure and nothing else."""
    for k in kits:
        base = libref.read_lines(k.path("slow"))
        h1, h7 = k.hand("H1"), k.hand("H7")
        new = libref.double_table(base, h1["cell"], h1["output_pin"], h1["related_pin"], "cell_rise")
        changed = sum(1 for a, b in zip(base, new) if a != b)
        out = os.path.join(work, "%s_cell_rise_doubled.lib.gz" % k.id)
        libref.write_lines(out, new)
        rows = len(libref.table_at(base, libref.find_table(base, h1["cell"], h1["output_pin"], h1["related_pin"], "cell_rise"))[5])
        bad = []
        if len(new) != len(base) or changed != rows:
            bad.append("the control copy is wrong: %d lines changed, the table has %d rows" % (changed, rows))
        msgs = []
        try:
            for r in (h1, h7):
                got = k.call(tool, r, out)
                d = pct(got, 2.0 * r["expected_ps"])
                msgs.append("%s %.6g ps (twice the hand's %.6g: %+.4f%%)" % (r["id"], got, 2.0 * r["expected_ps"], d))
                if not within(d, line):
                    bad.append("%s did not double" % r["id"])
            for hid in ("H2", "H5", "H3"):
                r = k.hand(hid)
                got = k.call(tool, r, out)
                d = pct(got, r["expected_ps"])
                msgs.append("%s unchanged %+.4f%%" % (hid, d))
                if not within(d, line):
                    bad.append("%s changed although its table was not touched" % hid)
        except Exception as exc:
            bad.append("the tool raised %s: %s" % (type(exc).__name__, str(exc)[:100]))
        say("FAIL" if bad else "PASS", "3a", "%s: cell_rise of %s doubled at the slow corner (%d lines of the file changed): %s; line %g percent%s"
            % (k.id, h1["cell"].split("__")[-1], changed, "; ".join(msgs), line, "  PROBLEM: " + "; ".join(bad) if bad else ""))


def check_3b(kits, tool, line, work):
    """Control: one table's axes in the other order must still read right."""
    for k in kits:
        base = libref.read_lines(k.path("slow"))
        h1, h7 = k.hand("H1"), k.hand("H7")
        new = libref.exchange_axes(base, h1["cell"], h1["output_pin"], h1["related_pin"], "cell_rise")
        out = os.path.join(work, "%s_cell_rise_axes_exchanged.lib.gz" % k.id)
        libref.write_lines(out, new)
        bad = []
        msgs = []
        # the copy must be a real exchange: read in file order it gives a different answer at the on-grid point
        naive = naive_in_file_order(new, h7["cell"], h7["output_pin"], h7["related_pin"], "cell_rise", h7["hand"]["x_ns"], h7["hand"]["y_pf"])
        if naive is None:
            how = "would find the point outside the table"
        else:
            naive *= 1000.0
            dn = pct(naive, h7["expected_ps"])
            how = "would get %.6g ps at H7, %+.1f%% off" % (naive, dn)
            if not apart(dn, 1.0):
                bad.append("the control does not discriminate: a reader in file order gets %.6g ps, within 1 percent of the right %.6g" % (naive, h7["expected_ps"]))
        try:
            for r in (h1, h7):
                got = k.call(tool, r, out)
                d = pct(got, r["expected_ps"])
                msgs.append("%s %.6g ps (hand %.6g: %+.4f%%)" % (r["id"], got, r["expected_ps"], d))
                if not within(d, line):
                    bad.append("%s reads wrong with the axes exchanged" % r["id"])
        except Exception as exc:
            bad.append("the tool raised %s: %s" % (type(exc).__name__, str(exc)[:100]))
        say("FAIL" if bad else "PASS", "3b", "%s: cell_rise of %s with its axes in the other order (a reader in file order %s): %s; line %g percent%s"
            % (k.id, h1["cell"].split("__")[-1], how, "; ".join(msgs), line, "  PROBLEM: " + "; ".join(bad) if bad else ""))


# ------------------------------------------------------------------ the profile

def read_record(path):
    """A worker's record (result.json of a call, stands_on_<kit>.json of a profile command): (the dict, "") when it is
    whole, else (None, why). Whole means a JSON object that the worker marked complete, with stands_on and started as lists; the worker writes it last, after the
    tool's code has ended, so a tool that exits, kills or cuts the worker before that leaves no whole record."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except FileNotFoundError:
        return None, "the worker wrote no record of what it saw (the tool's code ended the worker first)"
    except Exception as exc:
        return None, "the worker's record could not be read (%s)" % type(exc).__name__
    if not data.strip():
        return None, "the worker's record is empty"
    try:
        got = json.loads(data.decode("utf-8"))
    except Exception:
        return None, "the worker's record is cut short or is not JSON"
    if not isinstance(got, dict) or got.get("complete") is not True:
        return None, "the worker's record is not one it finished"
    if not isinstance(got.get("stands_on"), list) or not isinstance(got.get("started"), list):
        return None, "the worker's record has no list of what it saw"
    return got, ""


def write_profiles(kits, tool, work):
    """Run the tool's command for each kit. Returns {kit: (path or None, message)}."""
    out = {}
    for k in kits:
        dest = os.path.abspath(os.path.join(work, "%s.profile.json" % k.id))
        if os.path.exists(dest):
            os.remove(dest)
        stands = os.path.join(tool.scratch, "stands_on_%s.json" % k.id)
        if os.path.exists(stands):
            os.remove(stands)
        # GA11 (WA10's findings 10 and 11): the command's output goes to a file, so the gate waits for the worker's end and
        # not for every process that holds the output; the record is read at once after that end
        said = os.path.join(tool.scratch, "output_%s.txt" % k.id)
        try:
            with open(said, "wb") as said_f:
                # the command is write_profile.py run as __main__ by toolworker.py, which watches what it touches of the gate's files
                p = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "toolworker.py"), "--profile", tool.dir, k.id, dest, stands],
                                   cwd=tool.scratch, stdin=subprocess.DEVNULL,
                                   stdout=said_f, stderr=subprocess.STDOUT, timeout=LIMITS["profile_command_s"])
        except subprocess.TimeoutExpired:
            tool.note_unwatched("the profile command for %s did not finish in %g s" % (k.id, LIMITS["profile_command_s"]))
            out[k.id] = (None, "the command did not finish in %g s" % LIMITS["profile_command_s"])
            continue
        seen, why = read_record(stands)
        if seen is None:
            tool.note_unwatched("the profile command for %s: %s" % (k.id, why))
        else:
            tool.note_stands(seen.get("stands_on"))
            tool.note_started(seen.get("started"), "profile command")
        with open(said, "rb") as said_f:
            text = said_f.read().decode("utf-8", "replace")
        if p.returncode != 0 or not os.path.isfile(dest):
            out[k.id] = (None, "the command exited %d: %s" % (p.returncode, re.sub(r"[^ -~]", "?", " | ".join(text.strip().splitlines()[-3:]))[:200]))
        else:
            out[k.id] = (dest, "")
    return out


def check_4a(kits, written, profile_mod):
    loaded = {}
    for k in kits:
        dest, msg = written[k.id]
        if dest is None:
            say("FAIL", "4a", "%s: no profile written: %s" % (k.id, msg))
            continue
        try:
            loaded[k.id] = profile_mod.load(dest)
        except Exception as exc:
            say("FAIL", "4a", "%s: spec/profile.py does not load it (%s): %s" % (k.id, type(exc).__name__, str(exc).replace("\n", " ")[:200]))
            continue
        say("PASS", "4a", "%s: written by write_profile.py and loaded by spec/profile.py (kit %s; corners %s)" % (k.id, loaded[k.id].kit, ", ".join(sorted(loaded[k.id].data["corners"]))))
    return loaded


def check_4b(kits, loaded, line):
    for k in kits:
        prof = loaded.get(k.id)
        if prof is None:
            say("FAIL", "4b", "%s: there is no loaded profile to check" % k.id)
            continue
        d = prof.data
        bad = []
        if d["kit"] != k.id:
            bad.append("kit is '%s'" % d["kit"])
        for cname, c in k.a["corners"].items():
            got = d["corners"].get(cname)
            if got is None:
                bad.append("no corner '%s'" % cname)
                continue
            for key in ("process_section", "supply_v", "temperature_c"):
                if got[key] != c[key]:
                    bad.append("corner %s %s is %r, the contract says %r" % (cname, key, got[key], c[key]))
        try:
            core = prof.supply("core_v").value()
            if not within(core - k.a["corners"]["typical"]["supply_v"], 1e-9):
                bad.append("core_v is %g V, the typical corner's supply is %g V" % (core, k.a["corners"]["typical"]["supply_v"]))
        except Exception as exc:
            bad.append("core_v: %s" % str(exc)[:80])
        man = manifest_of(k.id)
        listed = {f["path"]: f["sha256"] for f in d["files"]}
        for cname, c in k.a["corners"].items():
            if listed.get(c["file"]) != c["sha256"]:
                bad.append("files does not list %s with its hash" % c["file"])
        for p, h in listed.items():
            if p in man and man[p] != h:
                bad.append("files: the hash of %s is not the manifest's" % p)
            if p not in man:
                bad.append("files: %s is not in env/manifests/%s.txt" % (p, k.id))
        ref = d.get("reference_inverter")
        if not ref or ref.get("cell") != k.inv["cell"] or ref.get("library") != k.a["library"]:
            bad.append("reference_inverter is not %s of %s" % (k.inv["cell"], k.a["library"]))
        else:
            cap = ref.get("input_cap_ff")
            want = k.a["pin_capacitance"]["value_pf"] * 1000.0
            if not cap or "value" not in cap or not finite(cap["value"]) or not within(pct(cap["value"], want), line) or cap.get("unit") != "fF" or cap.get("corner") != "slow":
                bad.append("reference_inverter.input_cap_ff is not the slow file's %.6g fF as a value in fF with corner 'slow'" % want)
        for cname in ("slow", "typical", "fast"):
            q = d["gate_delay_ps"].get(cname)
            if q is None:
                bad.append("no gate_delay_ps for '%s'" % cname)
            elif "value" not in q or q.get("unit") != "ps" or q.get("corner", cname) != cname:
                bad.append("gate_delay_ps.%s is not one value in ps for its corner" % cname)
        chain = d.get("chain_delay_ps")
        for cname in ("slow", "typical", "fast"):
            cq = chain.get(cname) if isinstance(chain, dict) else None
            if cq is None:
                bad.append("no chain_delay_ps for '%s'" % cname)
            elif "value" not in cq or cq.get("unit") != "ps" or cq.get("corner", cname) != cname:
                bad.append("chain_delay_ps.%s is not one value in ps for its corner" % cname)
        if bad:
            say("FAIL", "4b", "%s: the profile does not meet the contract: %s" % (k.id, "; ".join(bad[:4])))
        else:
            say("PASS", "4b", "%s: kit, the three corners, core supply, the three timing files with their hashes, the reference inverter and its input capacitance, the three gate delays and the three chain delays are as the contract says" % k.id)


def check_4c(kits, written, profiles_dir):
    for k in kits:
        dest, _ = written[k.id]
        want = os.path.join(profiles_dir, "%s.json" % k.id)
        shown = os.path.relpath(want, ROOT).replace(os.sep, "/") if want.startswith(ROOT) else want
        if not os.path.isfile(want):
            say("FAIL", "4c", "%s: there is no committed profile at %s" % (k.id, shown))
        elif dest is None:
            say("FAIL", "4c", "%s: the tool wrote no profile to compare with %s" % (k.id, shown))
        else:
            with open(want, "rb") as f1, open(dest, "rb") as f2:
                same = f1.read() == f2.read()
            say("PASS" if same else "FAIL", "4c", "%s: %s %s what write_profile.py writes now" % (k.id, shown, "is" if same else "is NOT"))


def check_5(kits, loaded, line):
    """gate_delay_ps against the contract's definition: the hand worksheet at the slow corner, the gate's reader at all three."""
    refs = {}
    for k in kits:
        prof = loaded.get(k.id)
        for cname in ("slow", "typical", "fast"):
            if prof is None:
                say("FAIL", "5", "%s %s: there is no loaded profile" % (k.id, cname))
                continue
            try:
                got = prof.gate_delay_ps(cname).value()
            except Exception as exc:
                say("FAIL", "5", "%s %s: %s" % (k.id, cname, str(exc)[:120]))
                continue
            key = (k.id, cname)
            if key not in refs:
                refs[key] = libref.Lib(k.path(cname)).fixed_point_fo4(k.inv["cell"], k.inv["input_pin"], k.inv["output_pin"])
            ref = refs[key]
            d1 = pct(got, ref[0])
            ok = within(d1, line)
            text = "%s %s: profile %.5g ps; the gate's reader %.5g ps (%+.4f percent; steady slews %.4g rise, %.4g fall ps; load %.5g fF)" % (k.id, cname, got, ref[0], d1, ref[1], ref[2], ref[3])
            if cname == "slow":
                hand = k.a["hand_fo4_slow"]["delay_ps"]
                d2 = pct(got, hand)
                ok = ok and within(d2, line)
                text += "; the hand's %.5g ps (%+.4f percent)" % (hand, d2)
            say("PASS" if ok else "FAIL", "5", text + "; line %g percent" % line)


CORNERS = ("slow", "typical", "fast")
GRID_WHY = ("held instead at the table's grid points (spec/targets.json spice_against_by_kit; below): the chain's gap is how the "
            "table is read between its entries, not the SPICE setup (README, What the SPICE check found)")


def check_6(kits, loaded, lines, tag, report_only, chain_line=None):
    """One gate chain in SPICE per kit and corner (sim/chain.py), against the profile's gate_delay_ps and, with
    chain_line, the profile's chain_delay_ps against the chain. lines maps a kit to its SPICE line in percent from
    spec/targets.json, or to None where the kit's chain is not held to gate_delay_ps (spice_report_only, or a kit held
    at the table's grid points instead): report_only[kit] then says why, and the chain is reported with no line."""
    chain = importlib.import_module("sim.chain")
    for k in kits:
        prof = loaded.get(k.id)
        line = lines[k.id]
        chains = {}
        for cname in CORNERS:
            if prof is None:
                say("FAIL", "6", "%s %s: there is no loaded profile" % (k.id, cname))
                continue
            try:
                want = float(prof.gate_delay_ps(cname).value())
                if not (math.isfinite(want) and 0.0 < want < 1.0e6):
                    raise ValueError("the profile's delay %r is not a number of ps between 0 and a million" % (want,))
                # the deck's corner is the gate's own (authority.json); nothing in the profile reaches a deck but this number
                corner = {key: k.a["corners"][cname][key] for key in ("process_section", "supply_v", "temperature_c")}
                r = chain.chain_delay(k.id, corner, want, "gateA_%s_%s_%s" % (tag, k.id, cname), "twolevel")
            except Exception as exc:
                say("FAIL", "6", "%s %s: %s" % (k.id, cname, str(exc).replace("\n", " ")[:200]))
                continue
            chains[cname] = r["mean_ps"]
            ratio = r["mean_ps"] / want
            off = 100.0 * (ratio - 1.0)
            what = "%s %s (%s, %g V, %g C): SPICE chain %.5g ps against the profile's %.5g ps, ratio %.3f (%+.1f percent" % (
                k.id, cname, corner["process_section"], corner["supply_v"], corner["temperature_c"], r["mean_ps"], want, ratio, off)
            if line is None:
                say("report", "6", what + "; no line: %s)" % report_only[k.id])
            else:
                ok = within(off, line)
                say("PASS" if ok else "FAIL", "6", what + ", line %g)" % line)
            say("report", "6", "%s %s: the chain's rising stage %.5g ps, falling stage %.5g ps; the stages read are 5 and 6 of nine, each stage's three copies driving three more; stages 3, 4 and 7 differ from them by at most %.2f percent"
                % (k.id, cname, r["rise_ps"], r["fall_ps"], r["settled_pct"]))
            check_6_arcs(k, cname, r)
            if chain_line is not None:
                check_6_chain_delay(k, prof, cname, r["mean_ps"], chain_line)
        check_6_resolving(k, chains, line)


def check_6_arcs(k, cname, r):
    """Each arc of the chain against its own Liberty figure at the fixed point (the gate's reader): the rising stage against
    cell_rise(s_f, L), the falling stage against cell_fall(s_r, L). A report with no line: the chain's line holds the mean of
    the two, so a kit whose arcs are off in opposite directions (sky130) is blind there to anything that trades rise against
    fall (README)."""
    try:
        inv = k.inv
        lib = libref.Lib(k.path(cname))
        _d, sr, sf, load = lib.fixed_point_fo4(inv["cell"], inv["input_pin"], inv["output_pin"])
        rise = 1000.0 * lib.lookup_ns(inv["cell"], inv["output_pin"], inv["input_pin"], "cell_rise", sf / 1000.0, load / 1000.0)
        fall = 1000.0 * lib.lookup_ns(inv["cell"], inv["output_pin"], inv["input_pin"], "cell_fall", sr / 1000.0, load / 1000.0)
    except Exception as exc:
        say("report", "6", "%s %s: the arcs against Liberty could not be read: %s" % (k.id, cname, str(exc)[:120]))
        return
    say("report", "6", "%s %s: each arc against Liberty at the fixed point (no line): rising output %.5g ps against cell_rise %.5g ps (%+.1f percent); falling output %.5g ps against cell_fall %.5g ps (%+.1f percent)"
        % (k.id, cname, r["rise_ps"], rise, pct(r["rise_ps"], rise), r["fall_ps"], fall, pct(r["fall_ps"], fall)))


def check_6_chain_delay(k, prof, cname, chain_ps, line):
    """The profile's chain_delay_ps at a corner against the gate's own chain there (pass_lines.A.chain_within_percent),
    for every kit. The chain is sim/chain.py: a tool that calls it is compared with the same code (README)."""
    try:
        got = float(prof.chain_delay_ps(cname).value())
        if not (math.isfinite(got) and 0.0 < got < 1.0e6):
            raise ValueError("the profile's chain delay %r is not a number of ps between 0 and a million" % (got,))
    except Exception as exc:
        say("FAIL", "6", "%s %s chain_delay_ps: %s" % (k.id, cname, parcel_text(str(exc).replace("\n", " "))))
        return
    off = pct(got, chain_ps)
    say("PASS" if within(off, line) else "FAIL", "6", "%s %s: the profile's chain_delay_ps %.5g ps against the gate's chain %.5g ps (%+.3f percent, line %g)"
        % (k.id, cname, got, chain_ps, off, line))


GRID_RULES = ("at_least_counted", "tune_within_percent", "self_check_margin", "rounds", "sweep")


def grid_rules(auth):
    """The gate's own values that decide the grid-point part of check 6, from authority.json's grid_points: each a value
    with its reason and who decided it. They are covered by the gate's hash, not by the pass-line hash. A file without
    them, or with one that is not what the code can use, is refused (ValueError)."""
    g = auth.get("grid_points")
    if not isinstance(g, dict):
        raise ValueError("authority.json has no grid_points (the values that decide check 6's grid-point part)")
    out = {}
    for key in GRID_RULES:
        e = g.get(key)
        if not isinstance(e, dict) or "value" not in e or not e.get("reason") or not e.get("decided_by"):
            raise ValueError("authority.json grid_points.%s is not a value with its reason and who decided it" % key)
        out[key] = e["value"]
    # what each value takes (README, The gate's own lines): a value outside is refused by name, before anything runs
    whole = lambda v: isinstance(v, int) and not isinstance(v, bool)
    if not (whole(out["at_least_counted"]) and 4 <= out["at_least_counted"] <= 8):
        raise ValueError("authority.json grid_points.at_least_counted is not a whole number from 4 to 8")
    if not (finite(out["tune_within_percent"]) and 0.1 <= out["tune_within_percent"] <= 3.0):
        raise ValueError("authority.json grid_points.tune_within_percent is not a number from 0.1 to 3")
    if not (finite(out["self_check_margin"]) and 1.0 <= out["self_check_margin"] <= 3.0):
        raise ValueError("authority.json grid_points.self_check_margin is not a number from 1 to 3")
    if not (whole(out["rounds"]) and 2 <= out["rounds"] <= 20):
        raise ValueError("authority.json grid_points.rounds is not a whole number from 2 to 20")
    sw = out["sweep"]
    if not (isinstance(sw, list) and 3 <= len(sw) <= 20 and all(finite(x) for x in sw) and sw[0] == 0
            and all(b > a for a, b in zip(sw, sw[1:])) and sw[-1] <= 20.0):
        raise ValueError("authority.json grid_points.sweep is not 3 to 20 strictly rising multiples from 0 to at most 20")
    return out


def check_6_grid(kits, against, line, tag, measure=None, corners=CORNERS, rules=None):
    """The grid-point part of check 6 (gridpoint.py): at each corner, the eight table entries around the fixed point,
    each simulated with a driver-made input edge and an ideal load, against the entry itself. against maps a kit to
    'grid_points' (held: every counted entry within line, at least four counted at each corner, and the neighbour
    self-check), 'chain' or None (printed as reports, no line)."""
    import gridpoint
    measure = measure or gridpoint.measure
    if rules is None:
        rules = grid_rules(read_json(os.path.join(HERE, "authority.json")))
    least = rules["at_least_counted"]
    for k in kits:
        held = against[k.id] == "grid_points"
        inv = k.inv
        libs = {c: libref.Lib(k.path(c)) for c in CORNERS}
        t0 = time.time()
        got = {}
        for cname in corners:
            corner = {key: k.a["corners"][cname][key] for key in ("process_section", "supply_v", "temperature_c")}
            try:
                res = measure(k.id, corner, libs[cname], inv, "gateA_grid_%s_%s_%s" % (tag, k.id, cname), rules=rules)
            except Exception as exc:
                say("FAIL" if held else "report", "6", "%s %s at the table's grid points: %s" % (k.id, cname, str(exc).replace("\n", " ")[:200]))
                continue
            got[cname] = res
            for arc in ("rise", "fall"):
                es = [e for e in res if e["arc"] == arc]
                if not es:
                    continue
                parts = []
                for e in es:
                    head = "slew %.4g ps, load %.4g fF: table %.5g ps" % (e["slew_ps"], e["load_ff"], e["table_ps"])
                    if e["reached"]:
                        parts.append("%s, SPICE %.5g ps (%+.1f%%; input %.4g ps, %+.2f%%, driver load %.3g fF)" % (head, e["spice_ps"], e["off_pct"], e["slew_in_ps"], e["tune_pct"], e["c_drv_ff"]))
                    else:
                        why = ("SPICE gave no finite figure" if e.get("no_figure") else
                               "the deck with no load added gave no finite figure, and every deck with load is slower than the entry" if e.get("no_load_missing")
                               else "not settled in the rounds allowed" if e.get("unsettled")
                               else "faster than the driver makes with no load added")
                        parts.append("%s, NOT COUNTED: %s (closest input %.4g ps, %+.1f%%)" % (head, why, e["slew_in_ps"], e["tune_pct"]))
                say("report", "6", "%s %s grid %s (%s around slew %.4g ps, load %.4g fF): %s" % (k.id, cname, es[0]["table"], es[0]["table"], es[0]["fixed_slew_ps"], es[0]["fixed_load_ff"], "; ".join(parts)))
            counted = [e for e in res if e["reached"]]
            gone = ["%s at %.4g ps, %.4g fF" % (e["table"], e["slew_ps"], e["load_ff"]) for e in res if not e["reached"]]
            if counted:
                worst = max(counted, key=lambda e: abs(e["off_pct"]))
                tune = max(abs(e["tune_pct"]) for e in counted)
                text = "%s %s at the table's grid points: %d of %d entries counted%s; worst %+.1f percent (%s at %.4g ps, %.4g fF); inputs within %.2f percent of their entries" % (
                    k.id, cname, len(counted), len(res), " (not counted: %s)" % ", ".join(gone) if gone else "", worst["off_pct"], worst["table"], worst["slew_ps"], worst["load_ff"], tune)
            else:
                text = "%s %s at the table's grid points: no entry counted (%s)" % (k.id, cname, ", ".join(gone))
            if held:
                ok = len(counted) >= least and all(within(e["off_pct"], line) for e in counted)
                say("PASS" if ok else "FAIL", "6", text + "; line %g, at least %d counted%s" % (line, least, "" if len(counted) >= least else ": FEWER THAN %d COUNTED" % least))
            else:
                say("report", "6", text + "; no line (%s)" % ("this kit's SPICE is held to the chain" if against[k.id] == "chain" else "this kit is reported only"))
        # the time ends the line as " in N s", the one form gates/run masks (a kept run is compared with a fresh one)
        say("report", "6", "%s: the grid-point part ran in %.0f s" % (k.id, time.time() - t0))
        check_6_grid_resolving(k, libs, got, line, held, rules["self_check_margin"])


def check_6_grid_resolving(k, libs, got, line, held, margin=None):
    """At the entries of each corner, the same table of the neighbouring corner's file against this corner's: the smallest
    difference over the four pairs of neighbouring corners must be more than the line, or the line cannot tell a corner
    from its neighbour (NO PASS, for a kit held at the grid points; a report for the others)."""
    import gridpoint
    if margin is None:
        margin = grid_rules(read_json(os.path.join(HERE, "authority.json")))["self_check_margin"]
    best = None
    for here, there in (("slow", "typical"), ("typical", "slow"), ("typical", "fast"), ("fast", "typical")):
        if here not in got:
            continue
        try:
            diffs = gridpoint.neighbour_tables(libs[here], libs[there], k.inv, got[here])
        except Exception as exc:
            say("FAIL" if held else "report", "6", "%s: the neighbour self-check could not read the %s table at the %s entries: %s" % (k.id, there, here, str(exc)[:120]))
            return
        for e, dv in zip(got[here], diffs):
            # a difference that is not a number is the smallest there is: it can tell nothing apart
            if best is None or (finite(best[0]) and (not finite(dv) or abs(dv) < abs(best[0]))):
                best = (dv, here, there, e)
    if best is None:
        if held:
            say("FAIL", "6", "%s: NO PASS: the neighbour self-check has no corner to read" % k.id)
        return
    dv, here, there, e = best
    say("report", "6", "%s: at the grid points, the smallest difference of a neighbouring corner's table is %+.1f percent (the %s file's %s at %.4g ps, %.4g fF against the %s file's entry); the line is %g percent"
        % (k.id, dv, there, e["table"], e["slew_ps"], e["load_ff"], here, line))
    if held and not apart(dv, margin * line):
        say("FAIL", "6", "%s: NO PASS: the line of %g percent cannot tell a corner's table from its neighbour's at the grid points (smallest difference %.1f percent; it must be over %g times the line)" % (k.id, line, abs(dv), margin))


def neighbour_effect(k, chains):
    """The smallest |SPICE(corner) / delay(neighbouring corner) - 1| over the four pairs of neighbouring corners, in
    percent, with the pair. The delays are the gate's own reader's (the contract's definition, libref.py), not the
    profile's: this is about what the line can tell apart, not about the tool."""
    inv = k.inv
    ref = {c: libref.Lib(k.path(c)).fixed_point_fo4(inv["cell"], inv["input_pin"], inv["output_pin"])[0] for c in ("slow", "typical", "fast")}
    best = None
    for spice_corner, delay_corner in (("slow", "typical"), ("typical", "slow"), ("typical", "fast"), ("fast", "typical")):
        if spice_corner not in chains:
            continue
        eff = 100.0 * (chains[spice_corner] / ref[delay_corner] - 1.0)
        if best is None or (finite(best[0]) and (not finite(eff) or abs(eff) < abs(best[0]))):
            best = (eff, spice_corner, delay_corner)
    return best


def check_6_resolving(k, chains, line):
    """A kit's line must be under the smallest effect of a delay taken at the neighbouring corner, or it cannot tell a
    corner from its neighbour. Printed as a report; a line that is not under it is a NO PASS."""
    if line is None or len(chains) < 3:
        return
    eff, spice_corner, delay_corner = neighbour_effect(k, chains)
    say("report", "6", "%s: the smallest effect of a delay taken at the neighbouring corner is %+.1f percent (the %s chain against the %s corner's delay, the gate's reader's delays); the line is %g percent"
        % (k.id, eff, spice_corner, delay_corner, line))
    if not apart(eff, line):
        say("FAIL", "6", "%s: NO PASS: the line of %g percent cannot tell a corner from its neighbour (the smallest effect of a neighbouring corner's delay is %.1f percent)" % (k.id, line, abs(eff)))


def check_7(kits, loaded):
    """T6's delays beside the tool's, and the metal figures beside the technology LEF's. Reports; no pass line."""
    for k in kits:
        prof = loaded.get(k.id)
        t6 = k.a["t6"]
        parts = []
        for cname, key in (("typical", "typical_ps"), ("slow", "slow_ps")):
            lo, hi = t6[key]
            try:
                got = prof.gate_delay_ps(cname).value() if prof else None
            except Exception:
                got = None
            rng = "%g" % lo if lo == hi else "%g to %g" % (lo, hi)
            parts.append("%s: T6 %s ps, tool %s ps" % (cname, rng, "%.4g" % got if got is not None else "none"))
        say("report", "7", "%s T6 against the tool (T6 recorded no file hashes; no pass line): %s" % (k.id, "; ".join(parts)))
    for k in kits:
        prof = loaded.get(k.id)
        lef = k.a["lef"]
        parts = []
        for field, unit in (("min_width_um", "um"), ("thickness_um", "um"), ("sheet_resistance_ohm_sq", "ohm/sq")):
            want = lef[field]["value"]
            try:
                got = prof.metal(lef["layer"])[field].value()
                parts.append("%s %.4g (LEF line %d: %g, %+.2f%%)" % (field, got, lef[field]["line"], want, pct(got, want)))
            except Exception as exc:
                parts.append("%s: %s" % (field, str(exc)[:60]))
        say("report", "7", "%s metal %s against the technology LEF's own text (no pass line): %s" % (k.id, lef["layer"], "; ".join(parts)))


def check_independence(tool):
    """The tool must not stand on the gate's own reader: toolworker.py watched every call and every profile command and
    wrote what each touched of the gate's Python files (a module, a source or compiled file opened, the gate's directory
    on sys.path). Any of it fails the gate, by name; so does a worker that left no whole record of what it saw (the
    watch's word is then missing, and is not taken as nothing seen)."""
    if tool.unwatched:
        say("FAIL", "run", "a worker of the tool's left no whole record of what the tool did, so what it stood on is not known: %s" % "; ".join(tool.unwatched))
    if tool.stood_on:
        say("FAIL", "run", "the tool stands on the gate's own files, so the gate's reader and the tool's are not two readers: %s" % "; ".join(tool.stood_on))
    elif not tool.unwatched:
        say("PASS", "run", "the tool's calls and profile commands touched no Python file of the gate's (no module of it, no source or compiled file of it opened, its directory not on the path)")
    # every process the tool's code started, as the worker saw it (a tripwire, not a wall: README, "What the independence
    # check is"); a Python child, a child naming the gate's directory, or any process of a lookup is on the FAIL line above
    for kind, cmd in tool.started:
        say("report", "run", "the tool's %s started a process: %s" % (kind, cmd))


# ------------------------------------------------------------------ main

def main(argv):
    STATE["header"], STATE["tools"] = False, []
    close_to_others()
    ap = argparse.ArgumentParser(description="The gate of parcel A.")
    ap.add_argument("--tool", default=os.path.join(ROOT, "tools", "profile"), help="the directory with liberty.py and write_profile.py")
    ap.add_argument("--profiles", default=os.path.join(ROOT, "profiles"), help="the directory of committed profiles, <kit>.json")
    ap.add_argument("--work", default=os.path.join(ROOT, "build", "gate-A"), help="where the control copies and fresh profiles go")
    ap.add_argument("--only", default=None, help="comma-separated checks from: " + ",".join(ORDER))
    args = ap.parse_args(argv)
    only = ORDER if args.only is None else [c.strip() for c in args.only.split(",")]
    for c in only:
        if c not in ORDER:
            stop("no check named '%s' (there are: %s)" % (c, ", ".join(ORDER)))

    targets = read_json(os.path.join(ROOT, "spec", "targets.json"))
    lines = targets.get("pass_lines", {}).get("A") if isinstance(targets, dict) and isinstance(targets.get("pass_lines"), dict) else None
    if lines is None:
        say("FAIL", "run", "spec/targets.json has no pass_lines.A: the gate has no line to hold anything to")
        emit("GATE A: NOT PASSED")
        return 1
    auth = read_json(os.path.join(HERE, "authority.json"))
    kit_ids = [k["id"] for k in read_json(os.path.join(ROOT, "env", "kits.json"))["kits"]]
    # the pass lines of A, whole, before anything else runs; a fault in them is a FAIL line and the gate does not go on
    faults = pass_line_faults(lines, kit_ids, auth["spice_report_only"])
    if faults:
        for f in faults:
            say("FAIL", "run", "spec/targets.json pass_lines.A: " + f)
        emit("GATE A: NOT PASSED")
        return 1
    look_line = lines["lookup_within_percent"]
    # what each kit's SPICE is held to comes from spec/targets.json only: the chain against gate_delay_ps (a kit not named
    # in spice_against_by_kit), the table at its grid points (a kit named there as grid_points), or nothing for a kit that
    # spice_report_only names (authority.json keeps that kit's reason and decides nothing); the line is spice_within_percent
    by_kit = lines.get("spice_against_by_kit", {})
    report_only = lines.get("spice_report_only", [])
    against = {k: (None if k in report_only else by_kit.get(k, "chain")) for k in kit_ids}
    spice_line = lines["spice_within_percent"]
    chain_line = lines["chain_within_percent"]
    spice_lines = {k: (spice_line if against[k] == "chain" else None) for k in kit_ids}
    why = dict(auth["spice_report_only"])
    for k in kit_ids:
        if against[k] == "grid_points":
            why[k] = GRID_WHY
    # the gate's own values for the grid-point part (authority.json grid_points), read before anything runs
    try:
        rules = grid_rules(auth)
    except ValueError as exc:
        say("FAIL", "run", str(exc))
        emit("GATE A: NOT PASSED")
        return 1
    pdk = os.environ.get("PDK_ROOT", "/foss/pdks")
    os.makedirs(args.work, exist_ok=True)
    kits = [Kit(i, auth, pdk, args.work) for i in kit_ids]
    absent = ["%s %s: %s" % (k.id, c, k.path(c)) for k in kits for c in CORNERS if not os.path.isfile(k.path(c))]
    if absent:
        for a in absent:
            say("FAIL", "run", "a timing file the gate reads is not in the image: %s" % a)
        emit("GATE A: NOT PASSED")
        return 1
    # read first: everything the gate rests on is read, imported or hashed before the first process of the parcel's exists
    # every module the gate will use, imported now: no import of the gate's happens after the parcel's first process
    # (scenario nothing_the_parcel_writes_is_imported)
    importlib.import_module("sim.chain")
    importlib.import_module("sim.kits")
    importlib.import_module("sim.spice")
    import gridpoint   # noqa: F401
    from spec import profile as profile_mod
    for k in kits:
        manifest_of(k.id)
    freeze([os.path.join(ROOT, d) for d in ("spec", "sim", "env")] + [HERE, os.path.abspath(args.profiles)])

    shown = lambda p: os.path.relpath(p, ROOT).replace(os.sep, "/") if os.path.abspath(p).startswith(ROOT) else p
    emit("gate A  tool: %s  profiles: %s" % (shown(os.path.abspath(args.tool)), shown(os.path.abspath(args.profiles))))
    # the interpreter alone on its line: gates/run masks a line that begins "python " whole, so nothing else goes on it
    emit("        python %s" % sys.version.split()[0])
    STATE["header"] = True
    emit("        lookup line %g percent; SPICE line %g percent, held to (none = reported only) %s; chain_delay_ps line %g percent" % (
        look_line, spice_line, ", ".join("%s %s" % (k, "none" if v is None else v) for k, v in sorted(against.items())), chain_line))
    t0 = time.time()
    cache = {}
    if "env" in only:
        check_env()
    tool = Tool(args.tool, os.path.join(args.work, "tool_cwd"))   # the first process of the parcel's starts here
    if "1a" in only:
        check_1a(kits, auth, cache)
    if "1b" in only:
        check_1b(kits, auth)
    if "1c" in only:
        check_1c(kits, look_line)
    if "1d" in only:
        check_1d(kits, tool, look_line)
    if "2" in only:
        check_2(kits, tool)
    if "3a" in only:
        check_3a(kits, tool, look_line, args.work)
    if "3b" in only:
        check_3b(kits, tool, look_line, args.work)
    need_profiles = any(c in only for c in ("4a", "4b", "4c", "5", "6", "7"))
    loaded, written = {}, {}
    if need_profiles:
        written = write_profiles(kits, tool, args.work)
        loaded = check_4a(kits, written, profile_mod) if "4a" in only else {}
        if "4a" not in only:
            for k in kits:
                if written[k.id][0]:
                    loaded[k.id] = profile_mod.load(written[k.id][0])
    if "4b" in only:
        check_4b(kits, loaded, look_line)
    if "4c" in only:
        check_4c(kits, written, os.path.abspath(args.profiles))
    if "5" in only:
        check_5(kits, loaded, look_line)
    if "6" in only:
        check_6(kits, loaded, spice_lines, os.path.basename(os.path.abspath(args.work)), why, chain_line)
        check_6_grid(kits, against, spice_line, os.path.basename(os.path.abspath(args.work)), rules=rules)
    if "7" in only:
        check_7(kits, loaded)
    check_independence(tool)
    changed = verify_frozen()
    if changed:
        say("FAIL", "run", "a file the gate rests on is not what it was before the parcel's processes started (%d): %s" % (
            len(changed), ", ".join(os.path.relpath(p, ROOT).replace(os.sep, "/") for p in changed[:5])))
    fails = sum(1 for m, _ in LINES if m == "FAIL")
    passes = sum(1 for m, _ in LINES if m == "PASS")
    reports = sum(1 for m, _ in LINES if m == "report")
    emit("        %d passed, %d failed, %d reports with no pass line, in %.0f s" % (passes, fails, reports, time.time() - t0))
    if fails:
        emit("GATE A: NOT PASSED")
        return 1
    if only != ORDER:
        emit("GATE A: part run (%s), no verdict given" % ",".join(only))
        return 1
    emit("GATE A: PASSED")
    return 0


def guarded(argv):
    """main, with an error that is not a SystemExit shown through the same escape and ending the gate on NOT PASSED; and
    (GA11, WA10's finding 5) a stop after the header (the probe's refusal or no answer, no liberty.py, the process not
    closed) ended the same way: a FAIL line of run with the stop's message, then the run lines of the Tool started (a
    worker that left no whole record is named there), then the verdict. A stop before the header (an unknown check, an
    option argparse refuses, --help) ends as before, with its message and no verdict."""
    try:
        return main(argv)
    except SystemExit as exc:
        if not STATE["header"]:
            raise
        say("FAIL", "run", "the gate stopped: %s" % parcel_text(exc.code, 600))
        for t in STATE["tools"]:
            check_independence(t)
        emit("GATE A: NOT PASSED")
        return 1
    except (KeyboardInterrupt, GeneratorExit) as exc:
        # an exception that is no Exception (a SIGINT's KeyboardInterrupt): after the header, the same FAIL line and verdict
        if not STATE["header"]:
            raise
        say("FAIL", "run", "the gate stopped on %s" % type(exc).__name__)
        emit("GATE A: NOT PASSED")
        return 1
    except Exception as exc:
        say("FAIL", "run", "the gate stopped on %s: %s" % (type(exc).__name__, parcel_text(exc, 300)))
        emit("GATE A: NOT PASSED")
        return 1


if __name__ == "__main__":
    sys.exit(guarded(sys.argv[1:]))
