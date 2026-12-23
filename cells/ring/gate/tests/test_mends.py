"""Tests of GF1R5's mends (2026-12-21), after two verifiers read the gate: four stages that are one circuit, the
devices' node counts, the reasons a run gives, the processes the gate's look must not miss, the ways a run ends, and the
refusals and FAIL lines a cell's writer can meet.

The class Ring runs check.py whole, as it is started, with one thing put in its place: class Sim, the only thing that
starts a simulator, is a made-up ring (DRIVER below). So main's own lines, its looks, its hashes and its handlers are
tried without a simulator; what a real simulator gives is the kept controls' to show.

    python3 -I -B -m unittest discover -s cells/ring/gate/tests -t . -v
"""
import collections
import ctypes
import io
import json
import os
import platform
import random
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
sys.path.insert(0, ROOT)
sys.path.insert(0, GATE)

import check   # noqa: E402  (check loads bench by its path; the tests use that one)
bench = check.bench

LINUX = sys.platform.startswith("linux")
PROFILE = "profiles/ihp-sg13g2.json"
with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as _f:
    AUTH = json.load(_f)
NL = AUTH["netlist"]
PORTS = "inp inn outp outn vdd vss vctl"
BODY = ("XM1 outn inp tail vss sg13_lv_nmos w=8u l=0.13u ng=1\n"
        "XM2 outp inn tail vss sg13_lv_nmos w=8u l=0.13u ng=1\n"
        "XM3 tail vctl vss vss sg13_lv_nmos w=20u l=0.13u\n"
        "Xr1 vdd outp vss rppd w=1u l=2.5u\n"
        "Xr2 vdd outn vss rppd w=1u l=2.5u\n")
ONE = ".subckt ring_stage %s\n%s.ends\n" % (PORTS, BODY)


def screen(text):
    return bench.screen(text, NL["devices"], NL["params"], NL["device_nodes"])


def refusal(kind, fn, *args):
    """The text of the exception of kind that fn(*args) raises, or None when it raises none."""
    try:
        fn(*args)
    except kind as exc:
        return str(exc)
    return None


def four(change=None, k=2, own_name=False):
    """The stage written as ring_stage_0 to ring_stage_3, with change (a function of the body) made in stage k only."""
    return "".join(".subckt ring_stage_%d %s\n%s.ends%s\n" % (i, PORTS, change(BODY) if change and i == k else BODY,
                                                              " ring_stage_%d" % i if own_name else "") for i in range(4))


def wait_for(what, seconds=60.0):
    """what()'s first true value, or None when the time is up."""
    t0 = time.monotonic()
    while time.monotonic() - t0 < seconds:
        got = what()
        if got:
            return got
        time.sleep(0.01)
    return None


def read_int(path):
    """The whole number a process wrote to path, once it is written whole (a line that ends), else None."""
    try:
        with io.open(path, encoding="ascii") as f:
            t = f.read()
    except OSError:
        return None
    return int(t) if t.endswith("\n") else None


def stat_of(pid):
    """(state, parent, threads) of a process by its /proc entry, or None when it is gone. The test's own reading."""
    try:
        with io.open("/proc/%d/stat" % pid, "rb") as f:
            s = f.read()
    except OSError:
        return None
    rest = s[s.rindex(b")") + 2:].split()
    return rest[0].decode("ascii"), int(rest[1]), int(rest[17])


def runs(pid):
    st = stat_of(pid)
    return st is not None and (st[0] not in "ZX" or st[2] > 1)


# ------------------------------------------------------------------ A1: four stages that are one circuit

class Circuit(unittest.TestCase):
    def test_four_stages_with_the_same_lines_are_one_circuit(self):
        one, count = screen(ONE)
        self.assertEqual((count, check.one_circuit(one.circuits)), (5, True))
        same = {"as they are": four(),
                "each closed by its own name": four(own_name=True),
                "one in capitals": four(str.upper),
                "one with more blanks": four(lambda b: b.replace(" ", "   ")),
                "one with a comment and a blank line": four(lambda b: "* a note\n\n" + b.replace("\nXM3", "\n* the tail\nXM3")),
                "one with a line continued": four(lambda b: b.replace(" l=0.13u ng=1", "\n+ l=0.13u ng=1", 1))}
        for name, text in same.items():
            with self.subTest(name):
                got, counts = screen(text)
                self.assertEqual(got.stages, ["ring_stage_%d" % i for i in range(4)])
                self.assertEqual(counts, [5] * 4)
                self.assertTrue(check.one_circuit(got.circuits))
                self.assertTrue(check.spacing_pooled(got.circuits))
                self.assertEqual(check.stages_to_analyse(got.circuits), [0])

    def test_one_device_size_or_node_apart_they_are_four(self):
        apart = {"a size": lambda b: b.replace("w=8u", "w=8.1u", 1),
                 "a length": lambda b: b.replace("l=2.5u", "l=2.51u", 1),
                 "a device's model": lambda b: b.replace("vss sg13_lv_nmos w=20u", "vss sg13_hv_nmos w=20u"),
                 "a node": lambda b: b.replace("XM2 outp inn", "XM2 outp inp"),
                 "a device more": lambda b: b + "Xm9 vss vss vss vss sg13_lv_nmos w=1u l=0.13u\n",
                 "a device less": lambda b: b[:b.index("Xr2")],
                 "a parameter more": lambda b: b.replace("w=20u l=0.13u", "w=20u l=0.13u ng=1"),
                 "a device's own name": lambda b: b.replace("Xr2", "Xr3"),
                 "the lines in another order": lambda b: "".join(reversed(b.splitlines(True))),
                 "the same size written another way (compared as text)": lambda b: b.replace("w=8u", "w=8000n", 1)}
        for name, change in apart.items():
            for k in range(4):
                with self.subTest(name, stage=k):
                    got, _ = screen(four(change, k))
                    self.assertFalse(check.one_circuit(got.circuits))
                    self.assertFalse(check.spacing_pooled(got.circuits))
                    self.assertEqual(check.stages_to_analyse(got.circuits), [0, 1, 2, 3])

    def test_a_subcircuit_the_stages_call(self):
        def called(name):
            return lambda b: b.replace("XM3 tail vctl vss vss sg13_lv_nmos w=20u l=0.13u", "Xt tail vctl vss " + name)
        tail = ".subckt %s d g s\nXa d g s s sg13_lv_nmos w=20u l=0.13u\n.ends\n"
        shared = called("tailsrc")(four()) + tail % "tailsrc"
        got, _ = screen(shared)
        self.assertTrue(check.one_circuit(got.circuits), "all four call the one subcircuit")
        own = "".join(".subckt ring_stage_%d %s\n%s.ends\n" % (i, PORTS, called("tail_%d" % i)(BODY)) for i in range(4)) \
            + "".join(tail % ("tail_%d" % i) for i in range(4))
        got, _ = screen(own)
        self.assertFalse(check.one_circuit(got.circuits), "each calls its own, by another name")

    def test_the_figure_reads_higher_with_each_phase_its_own_sd(self):
        # README, "The test": the same ring, the same seeds, eight phases of one true sd, drawn 400 times. How much higher
        # check 4's figure reads on average, with each phase's own sd, than with one sd pooled over the eight; and the
        # bounds on the sd at the two looks
        rng = random.Random(20261221)
        sums = collections.Counter()
        for _ in range(400):
            seeds = [[rng.gauss(0.0, 0.001) for _ in range(8)] for _ in range(50)]
            for n in (20, 50):
                for pooled in (True, False):
                    sds, dof, _ = check.spacing_stats(seeds[:n], [0.0] * 8, pooled)
                    sums[(n, pooled)] += check.spacing_figures([0.0] * 8, sds, dof, check.spacing_confidence(0.9, pooled))[0]
        for n, want in ((20, 1.21), (50, 1.14)):
            with self.subTest(seeds=n):
                self.assertAlmostEqual(sums[(n, False)] / sums[(n, True)], want, delta=0.01)


# ------------------------------------------------------------------ A2: node counts and reasons

class Nodes(unittest.TestCase):
    def test_each_device_takes_as_many_nodes_as_it_has(self):
        for dev, par, nod in (("devices", "params", "device_nodes"), ("sky130A_devices", "sky130A_params", "sky130A_device_nodes")):
            for d in NL[dev]:
                has = {"r": 3}.get(d[0], 3 if "__res_" in d else 4)   # by hand: a resistor 3, a transistor 4
                for given in (1, 2, 3, 4, 5):
                    text = ONE.replace(".ends", "Xz %s %s w=1u l=1u\n.ends" % (" ".join(["vss"] * given), d))
                    if dev != "devices":
                        text = re.sub(r"sg13_lv_nmos", "sky130_fd_pr__nfet_01v8", text).replace("rppd", "sky130_fd_pr__res_high_po_0p35").replace("ng=1", "nf=1")
                    with self.subTest(device=d, given=given):
                        why = refusal(bench.NetlistRefused, bench.screen, text, NL[dev], NL[par], NL[nod])
                        if given == has:
                            self.assertIsNone(why)
                        else:
                            self.assertEqual(why, "line 7: the kit's device '%s' is given %d nodes and has %d" % (d, given, has))

    @unittest.skipUnless(os.path.isdir(os.path.join(os.environ.get("PDK_ROOT", "/foss/pdks"), "ihp-sg13g2")), "the kits are in the image")
    def test_the_counts_are_the_kits_own(self):
        for kit, dev, nod in (("ihp-sg13g2", "devices", "device_nodes"), ("sky130A", "sky130A_devices", "sky130A_device_nodes")):
            names = {d.lower(): d for d in NL[dev]}
            found = collections.defaultdict(set)
            for path in check.kit_files(kit):
                with io.open(path, encoding="utf-8", errors="replace") as f:
                    lines = f.read().splitlines()
                for i, line in enumerate(lines):
                    w = line.split()
                    if len(w) > 2 and w[0].lower() == ".subckt" and w[1].lower() in names:
                        for more in lines[i + 1:]:
                            if not more.startswith("+"):
                                break
                            line += " " + more[1:]
                        nodes = re.split(r"\s+\S+\s*=", line, maxsplit=1)[0].split()[2:]   # up to the first parameter
                        found[names[w[1].lower()]].add(len([x for x in nodes if x.lower() != "params:"]))
            for d in NL[dev]:
                with self.subTest(kit=kit, device=d):
                    self.assertEqual(found[d], {NL[nod][d]})


class Reasons(unittest.TestCase):
    TIMED = "f1_cin: the simulator did not finish in 600 s (deck in /w/build/sim/f1_cin)"
    BROKE = ("f1_cin: the simulator failed (exit 1; deck in /w/build/sim/f1_cin):\nCircuit: * f1_cin\nNote: no compatibility mode\n"
             "Error on line 7\nunknown subckt: xm1 1 2 3 sg13_lv_nmos")

    def test_the_simulators_own_words(self):
        # the two messages above are the forms sim/spice.py raises (typed there with %s and %d)
        with io.open(os.path.join(ROOT, "sim", "spice.py"), encoding="utf-8") as f:
            src = f.read()
        for form in ('"%s: the simulator did not finish in %d s (deck in %s)"', '"%s: the simulator failed (exit %d; deck in %s):\\n%s"'):
            with self.subTest(form=form):
                self.assertIn(form, src)
        with self.subTest("a time-out"):
            self.assertEqual(check.run_fault(RuntimeError(self.TIMED)), "f1_cin: the simulator did not finish in 600 s")
        with self.subTest("an error of the simulator's, with the log's lines that name one"):
            self.assertEqual(check.run_fault(RuntimeError(self.BROKE)),
                             "f1_cin: the simulator failed (exit 1): Error on line 7; unknown subckt: xm1 1 2 3 sg13_lv_nmos")
        with self.subTest("a log that names none is told whole"):
            self.assertEqual(check.run_fault(RuntimeError("f1: the simulator failed (exit 1; deck in /w):\nfirst\nsecond")),
                             "f1: the simulator failed (exit 1): first; second")
        with self.subTest("cut short"):
            self.assertEqual(len(check.run_fault(RuntimeError("x" * 5000))), 300 + len("... (cut at 300 characters)"))

    def test_a_time_out_an_error_and_a_still_ring_read_differently(self):
        def result(fault=None, table=None):
            sim = check.Sim("x", 1, AUTH)

            class Spice(object):
                SpiceError = RuntimeError
            sim.spice = Spice()

            def reads(*a, **k):
                if fault:
                    raise RuntimeError(fault)
                return table
            sim.table = reads
            return sim.run({"kind": "sweep", "corner": {}, "netlist": "* x\n", "vring": 1.2, "vctl": 0.5, "load_f": 0.0, "name": "t", "seed": None})
        t = [i * 1e-12 for i in range(4000)]
        still = dict({"time": t, "i(vring)": [0.0] * 4000}, **{"v(%s%d)" % (s, k): [0.6] * 4000 for s in "pn" for k in range(4)})
        a, b, c = result(self.TIMED), result(self.BROKE), result(table=still)
        self.assertEqual([r["oscillates"] for r in (a, b, c)], [False] * 3)
        self.assertEqual([bool(r.get("no_table")) for r in (a, b, c)], [True, True, False])
        said = [check.no_oscillation([r]) for r in (a, b, c)]
        for words, text in zip(("did not finish in 600 s", "failed (exit 1): Error on line 7", "smallest differential swing after settling is 0.0000 V"), said):
            with self.subTest(words):
                self.assertIn(words, text)
                self.assertEqual([words in s for s in said].count(True), 1)

    def test_a_simulator_that_ends_without_its_table_is_told_by_its_log(self):
        # ngspice exits 0 after an analysis it gave up (a transistor of w=-1u, run by GF1R5 on 2026-12-21)
        for what, wave, log, want in (
                ("no table, the log names an error", None, "Note: a note\nError: the analysis was given up\nlast words\n",
                 "the run failed: t: the simulator wrote no wave.txt: Error: the analysis was given up"),
                ("no table, the log names none", None, "Note: a note\n", "the run failed: t: the simulator wrote no wave.txt"),
                ("a table cut short", " time v(p0)\n 0 1\n", "x: timestep too small\n",
                 "the run failed: t: wave.txt: the header is ['v(p0)'], not the 9 vectors the gate asked for: x: timestep too small")):
            with self.subTest(what):
                d = tempfile.mkdtemp()
                if wave is not None:
                    with io.open(os.path.join(d, "wave.txt"), "w") as f:
                        f.write(wave)
                sim = check.Sim("x", 1, AUTH)
                sim.spice = mock.Mock(SpiceError=RuntimeError)
                sim.spice.run.return_value = mock.Mock(workdir=d, log=log)
                got = sim.run({"kind": "sweep", "kit": "x", "corner": {}, "netlist": "* x\n", "vring": 1.2, "vctl": 0.5, "load_f": 0.0, "name": "t", "seed": None})
                self.assertEqual((got["oscillates"], got.get("no_table"), got["why"]), (False, True, want))
                self.assertFalse(os.path.exists(d), "the run's directory is left")

    def test_a_run_that_gave_no_table_is_named_beside_a_ring_that_stands_still(self):
        still = {"oscillates": False, "why": "it stands still"}
        lost = {"oscillates": False, "no_table": True, "why": "the run failed: a time-out"}
        good = {"oscillates": True, "frequency_ghz": 1.0}
        for name, results, want in (
                ("the first alone", [still, still], "the first of 2 run(s) that did not, of 2: it stands still"),
                ("one that gave none later", [still, good, lost, lost],
                 "the first of 3 run(s) that did not, of 4: it stands still; the first of 2 that gave no table: the run failed: a time-out"),
                ("none first", [lost, still], "the first of 2 run(s) that did not, of 2: the run failed: a time-out"),
                ("one run", [lost], "the run failed: a time-out"), ("no reason", [{"oscillates": False}], "no reason given"),
                ("all run", [good], "every run oscillates")):
            with self.subTest(name):
                self.assertEqual(check.no_oscillation(results), want)

    def test_no_time_limit_is_held_by_the_clock_that_can_be_set_back(self):
        for name in ("check.py", "bench.py"):
            with self.subTest(file=name), io.open(os.path.join(GATE, name), encoding="utf-8") as f:
                self.assertEqual(re.findall(r"time\.time\(", f.read()), [])

    def test_one_line(self):
        self.assertEqual(check.one_line("p.json: does not fit the schema:\n  a: 1 is not text\n\n  b: missing"),
                         "p.json: does not fit the schema: a: 1 is not text; b: missing")


# ------------------------------------------------------------------ A4, A6, A7: what the gate's look must not miss

HELPERS = r'''
import ctypes, json, os, platform, signal, sys, threading, time
CFG = json.load(open(os.path.splitext(os.path.abspath(__file__))[0] + ".json"))


def mark(name):
    with open(CFG[name] + ".new", "w") as f:
        f.write("%d\n" % (os.getpgrp() if name == "beat" else os.getpid()))
    os.rename(CFG[name] + ".new", CFG[name])


def chain(new_session):
    # each process starts the next and ends at once; every one of them writes its group's number to CFG["beat"]. Ten
    # thousand at most, a few seconds' worth: where a broken gate leaves them to a container's first process, which reaps
    # nothing, each stays in the machine's table until the container ends
    if os.fork() != 0:
        return
    if new_session is None:
        pass                    # the generator's own session and group
    else:
        os.setsid()
    for _ in range(10000):
        mark("beat")
        if os.fork() != 0:
            os._exit(0)
        if new_session:
            os.setsid()
    os._exit(0)


def headless():
    # the main thread ends and another goes on: /proc shows the process as Z
    if os.fork() != 0:
        return
    os.setsid()
    mark("pid")

    def beat():
        t0 = time.monotonic()
        while time.monotonic() - t0 < 60:
            mark("beat")
            time.sleep(0.002)
        os._exit(0)
    threading.Thread(target=beat).start()
    ctypes.CDLL(None).syscall({"x86_64": 60, "aarch64": 93}[platform.machine()], 0)   # exit: this thread only


def sleepers(n, own_session):
    for k in range(n):
        if os.fork() == 0:
            if own_session:
                os.setsid()
            with open(CFG["pids"], "a") as f:
                f.write("%d\n" % os.getpid())
            while True:
                signal.pause()


shape = CFG["shape"]
if shape == "chain":
    chain(False)
elif shape == "chain in the generator's group":
    chain(None)
elif shape == "chain, each a new session":
    chain(True)
elif shape == "headless":
    headless()
else:
    sleepers(CFG["n"], shape == "sleepers, own session")
t0 = time.monotonic()
while time.monotonic() - t0 < 60:
    try:
        if "n" not in CFG and os.path.exists(CFG["beat"]):
            break
        if "n" in CFG and len(open(CFG["pids"]).read().split()) == CFG["n"]:
            break
    except OSError:
        pass
    time.sleep(0.002)
if CFG.get("stub"):
    import runpy
    sys.argv[0] = CFG["stub"]
    runpy.run_path(CFG["stub"], run_name="__main__")
if CFG.get("hang"):
    while True:
        signal.pause()
sys.exit(CFG.get("exit", 0))
'''


def helper_generator(shape, **more):
    d = tempfile.mkdtemp(prefix="f1mends-")
    cfg = dict({"shape": shape, "beat": os.path.join(d, "beat"), "pid": os.path.join(d, "pid"), "pids": os.path.join(d, "pids")}, **more)
    gen = os.path.join(d, "gen.py")
    with io.open(gen, "w", encoding="utf-8", newline="\n") as f:
        f.write(HELPERS)
    with io.open(os.path.join(d, "gen.json"), "w", encoding="utf-8") as f:
        json.dump(cfg, f)
    return d, gen, cfg


def goes_on(cfg, seconds=0.5):
    """Whether the file every process of the chain (or the headless one's thread) writes is still being written."""
    def seen():
        try:
            st = os.stat(cfg["beat"])
        except OSError:
            return None
        return st.st_ino, st.st_mtime_ns
    a = seen()
    t0 = time.monotonic()
    while time.monotonic() - t0 < seconds:
        if seen() != a:
            return True
        time.sleep(0.01)
    return False


def waiting_child(own_session=False):
    """A child that waits for a minute at most, with none of the test's streams: one a broken look leaves alive must not
    hold them open."""
    pid = os.fork()
    if pid == 0:
        if own_session:
            os.setsid()
        for fd in (0, 1, 2):
            os.dup2(os.open(os.devnull, os.O_RDWR), fd)
        t0 = time.monotonic()
        while time.monotonic() - t0 < 60:
            time.sleep(1)
        os._exit(0)
    return pid


def as_the_gate(fn, *args):
    """fn(*args) in a process of its own that is the subreaper of what it starts, as the gate is; its result by JSON,
    through a file (a pipe would stay open in a process a broken look leaves alive)."""
    path = os.path.join(tempfile.mkdtemp(prefix="f1mends-"), "result")
    pid = os.fork()
    if pid == 0:
        try:
            ctypes.CDLL(None, use_errno=True).prctl(36, 1, 0, 0, 0)
            check.LEFT[0] = 0
            res = fn(*args)
        except BaseException as exc:   # noqa: B902 (reported to the test, which fails on it)
            res = {"error": "%s: %s" % (type(exc).__name__, exc)}
        with io.open(path, "w", encoding="utf-8") as f:
            json.dump(res, f)
        os._exit(0)
    os.waitpid(pid, 0)
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


def generator_run(gen, d, bound, timeout_s, groups=True):
    """What run_generator raised, what it counted, and what the kernel says of the gate's children directly after; with
    groups False the look can kill no process group."""
    check.LOOK_S[0] = bound
    if not groups:
        check.os.killpg = lambda g, s: None
    res = {"raised": None}
    try:
        check.run_generator(gen, b"{}", {"kit": "x"}, os.path.join(d, "gen"), timeout_s)
    except (check.Refused, check.Survivors) as exc:
        res["raised"] = "%s: %s" % (type(exc).__name__, exc)
    res["left"] = check.LEFT[0]
    try:
        res["a child is left"] = os.waitpid(-1, os.WNOHANG | 0x40000000)[0] == 0
    except ChildProcessError:
        res["a child is left"] = False
    return res


@unittest.skipUnless(LINUX, "the subreaper and /proc are Linux's")
class Look(unittest.TestCase):
    def stopped_or_said(self, shape, tries, bound=20.0, may_say=False, groups=True):
        # the first run that fails ends the test, and what goes on is stopped by its group: see chain() above
        for _ in range(tries):
            d, gen, cfg = helper_generator(shape)
            res = as_the_gate(generator_run, gen, d, bound, 60, groups)
            self.assertNotIn("error", res)
            self.assertTrue(os.path.exists(cfg["beat"]), "the stand-in left nothing")
            on = goes_on(cfg)
            if on:
                try:
                    os.killpg(read_int(cfg["beat"]), 9)
                except OSError:
                    pass
            if may_say and res["raised"] is not None:
                self.assertTrue(res["raised"].startswith("Survivors: after the generator, "), res)
            else:
                self.assertIsNone(res["raised"])
                self.assertEqual((on, res["a child is left"]), (False, False), "it goes on after a look that ended well")
                self.assertGreater(res["left"], 0, "stopped, and not counted")

    def test_a_chain_in_which_each_starts_the_next_and_ends(self):
        self.stopped_or_said("chain", 3)

    def test_the_same_chain_in_the_generators_own_group(self):
        self.stopped_or_said("chain in the generator's group", 3)

    def test_a_chain_of_new_sessions_is_stopped_or_named(self):
        # no group stays the same here: the look may not catch it, and then says so
        self.stopped_or_said("chain, each a new session", 2, bound=3.0, may_say=True)

    def test_a_chain_is_not_taken_for_ended_on_a_reading(self):
        # with no group to kill it by, a reading of /proc can miss the one process that is alive; the kernel does not
        self.stopped_or_said("chain", 3, bound=5.0, may_say=True, groups=False)

    def test_a_group_below_the_gate_is_killed_whole_and_the_gates_own_never(self):
        def look(own_session):
            child = waiting_child(own_session)
            if own_session:
                wait_for(lambda: os.getpgid(child) == child)
            sent, real = [], os.killpg
            check.os.killpg = lambda g, s: (sent.append(g), real(g, s) if g == child else None)
            if own_session:
                check.os.kill = lambda p, s: None    # the group alone is to end it
            n, none_left, _ = check.stop_descendants(5.0)
            left = runs(child)
            if left:
                subprocess.run(["kill", "-9", str(child)])
            return {"groups": [g == child for g in sent[:1]], "n": n, "none left": none_left, "left": left}
        with self.subTest("a group of its own"):
            self.assertEqual(as_the_gate(look, True), {"groups": [True], "n": 1, "none left": True, "left": False})
        with self.subTest("the gate's own group"):
            self.assertEqual(as_the_gate(look, False), {"groups": [], "n": 1, "none left": True, "left": False})

    def test_a_process_whose_main_thread_has_ended(self):
        self.stopped_or_said("headless", 3)
        # and a reading of /proc takes it for one that runs, though it shows Z

        def look():
            d, gen, cfg = helper_generator("headless")
            subprocess.run([sys.executable, gen], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            pid = read_int(cfg["pid"])
            shown = wait_for(lambda: (stat_of(pid) or "?")[0] == "Z")
            row = check.proc_table().get(pid)
            os.kill(pid, 9)
            return {"shown": bool(shown), "runs": row[1] if row else None}
        self.assertEqual(as_the_gate(look), {"shown": True, "runs": True})

    @unittest.skipUnless(platform.machine() in ("x86_64", "aarch64"), "the number of the call that makes the child")
    def test_a_child_whose_end_sends_no_signal_is_seen(self):
        # a child made with clone and no signal for its end: waitpid passes it over unless it is asked for every kind
        def look():
            pid = ctypes.CDLL(None).syscall({"x86_64": 56, "aarch64": 220}[platform.machine()], 0, 0, 0, 0, 0)
            if pid == 0:
                time.sleep(60)
                os._exit(0)
            got = check.reap_children()
            os.kill(pid, 9)
            os.waitpid(pid, 0x40000000)
            return {"made": pid > 0, "got": list(got)}
        self.assertEqual(as_the_gate(look), {"made": True, "got": [[], True]})

    def test_a_look_that_cannot_stop_what_it_finds_says_so(self):
        # nothing the gate sends reaches it: the look ends on its bound, by name, whatever /proc shows
        def look(what):
            child = waiting_child()
            table = {os.getpid(): (1, True, 1)}
            if what == "a reading shows it":
                table[child] = (os.getpid(), True, child)
            with mock.patch.object(check, "proc_table", return_value=table), mock.patch.object(check.os, "killpg"), \
                    mock.patch.object(check.os, "kill"):
                got = list(check.stop_descendants(0.2))
                check.LOOK_S[0] = 0.2
                said = refusal(check.Survivors, check.look_for_leftovers, "in the test")
            os.kill(child, 9)
            os.waitpid(child, 0)
            return {"got": got, "child": child, "said": said}
        for what in ("a reading shows it", "no reading shows it"):
            with self.subTest(what):
                res = as_the_gate(look, what)
                self.assertNotIn("error", res)
                shown = [res["child"]] if what == "a reading shows it" else []
                self.assertEqual(res["got"], [len(shown), False, shown])
                self.assertIsNotNone(res["said"], "the look ended well with a child left")
                self.assertTrue(res["said"].startswith("in the test, 1 process(es) descending from the gate were still alive after 0.2 s"))

    def test_a_child_that_has_ended_is_reaped_and_not_counted(self):
        def look():
            child = os.fork()
            if child == 0:
                os._exit(0)
            ended = wait_for(lambda: (stat_of(child) or "?")[0] == "Z")
            row = check.proc_table().get(child)
            got = check.stop_descendants(5.0)
            return {"ended": bool(ended), "runs": row[1], "got": list(got), "there": stat_of(child) is not None}
        self.assertEqual(as_the_gate(look), {"ended": True, "runs": False, "got": [0, True, []], "there": False})

    def test_a_stopped_process_is_alive(self):
        def look():
            child = waiting_child()
            os.kill(child, signal.SIGSTOP)
            stopped = wait_for(lambda: (stat_of(child) or "?")[0] == "T")
            row = check.proc_table().get(child)
            got = check.stop_descendants(5.0)
            left = runs(child)
            if left:
                os.kill(child, 9)
            return {"stopped": bool(stopped), "row": [row[0] == os.getpid(), row[1]], "got": list(got), "left": left}
        self.assertEqual(as_the_gate(look), {"stopped": True, "row": [True, True], "got": [1, True, []], "left": False})

    def test_a_name_that_holds_what_the_reading_looks_for(self):
        # /proc/<pid>/stat puts the name in parentheses before the state: this one reads as an ended child of process 1
        def look():
            child = os.fork()
            if child == 0:
                ctypes.CDLL(None).prctl(15, b") Z 1 1 (", 0, 0, 0)
                time.sleep(60)
                os._exit(0)

            def named():
                with io.open("/proc/%d/stat" % child, "rb") as f:
                    return b"() Z 1 1 ()" in f.read()
            ok = wait_for(named)
            row = check.proc_table().get(child)
            os.kill(child, 9)
            os.waitpid(child, 0)
            return {"named": bool(ok), "row": [row[0] == os.getpid(), row[1]] if row else None}
        self.assertEqual(as_the_gate(look), {"named": True, "row": [True, True]})

    def test_helpers_in_the_generators_own_session_are_counted(self):
        for shape in ("sleepers", "sleepers, own session"):
            with self.subTest(shape):
                d, gen, cfg = helper_generator(shape, n=3)
                res = as_the_gate(generator_run, gen, d, 20.0, 60)
                self.assertEqual(res, {"raised": None, "left": 3, "a child is left": False})

    def test_a_generator_that_fails_or_runs_past_its_time_leaves_nothing(self):
        for what, more, timeout_s, said in (("fails", {"exit": 3}, 60, "Refused: the generator exited with 3"),
                                            ("past its time", {"hang": True}, 2, "Refused: the generator did not finish in 2 s")):
            with self.subTest(what):
                d, gen, cfg = helper_generator("sleepers, own session", n=2, **more)
                res = as_the_gate(generator_run, gen, d, 20.0, timeout_s)
                with io.open(cfg["pids"]) as f:
                    pids = [int(x) for x in f.read().split()]
                left = [p for p in pids if runs(p)]
                for p in left:
                    os.kill(p, 9)
                self.assertEqual(left, [], "alive after the look")
                # two helpers: the generator itself, stopped at its time, is not one of what it left
                self.assertEqual(res, {"raised": said, "left": 2, "a child is left": False})

    def test_a_process_found_at_any_other_look_is_a_fail(self):
        def look(generator):
            child = waiting_child()
            check.LOOK_S[0] = 10.0
            said = refusal(check.Survivors, check.look_for_leftovers, "in the test", generator)
            return {"said": said, "left": check.LEFT[0], "alive": runs(child)}
        with self.subTest("directly after a generator it is counted"):
            self.assertEqual(as_the_gate(look, True), {"said": None, "left": 1, "alive": False})
        with self.subTest("at any other look it is a FAIL, though it is stopped"):
            res = as_the_gate(look, False)
            self.assertEqual((res["left"], res["alive"]), (0, False))
            self.assertTrue((res["said"] or "").startswith("in the test, 1 process(es) descending from the gate were running where none may be"), res)


# ------------------------------------------------------------------ the gate whole, with a made-up ring

DRIVER = r'''
import json, math, os, random, signal, sys, types
CFG = json.load(open(sys.argv[1]))
SEEN = {"jobs": 0, "names": []}


class FakeRing(object):
    """Sim's place. Loaded frequency 2.5 GHz x the control's share of the supply (from a quarter of it up), 1.3 times that
    in the fast section, twice that unloaded; phases of 0.0004 turn sd; a stage's noise that gives about 0.2 ps."""
    CIN = 1e-15
    SR, VSE = 6e9, 0.75

    def __init__(self, kit, jobs, authority, keep=False):
        self.auth = authority

    def answer(self, job):
        name = job["name"]
        SEEN["jobs"] += 1
        SEEN["names"].append(name)
        for act in CFG.get("acts", []):
            if name.startswith(act["at"]) and not act.get("done"):
                act["done"] = True
                do(act)
        for rule in CFG.get("rules", []):
            if name.startswith(rule["at"]) and all(job.get(k) == v for k, v in rule.get("where", {}).items()):
                if rule.get("above") is None or job["vctl"] > rule["above"] * job["vring"]:
                    if "times" not in rule["result"]:
                        return dict(rule["result"])
                    res = self.model(job)
                    if res.get("oscillates"):
                        res["frequency_ghz"] *= rule["result"]["times"]
                    return res
        return self.model(job)

    def model(self, job):
        kind = job["kind"]
        share = job["vctl"] / job["vring"]
        fast = 1.3 if job["corner"]["process_section"].startswith("ff") else 1.0
        full = CFG["units"] * self.CIN
        if kind == "noise":
            band = (0.25 * job["f_ring_hz"], 4 * job["f_ring_hz"])
            if job["name"] == "f1_noise_ref":
                t = job["corner"]["temperature_c"] + 273.15
                d = 8 * 1.380649e-23 * t / self.auth["jitter"]["noise_control"]["r_ohm"]
            else:
                d = 2 * (0.2e-12) ** 2 * (2 * full) ** 2 * self.SR ** 3 / (1.2 ** 2 * self.VSE)
            return {"density": d, "at": {1e9: d}, "points": 13, "band": band}
        if kind == "jitter":
            s = sum(dens * len(nodes) for _, dens, nodes in job["sources"]) / 8.0
            var = (0.01e-12) ** 2 + 1.2 ** 2 * s * self.VSE / ((2 * full) ** 2 * self.SR ** 3)
            n = 4 * job["periods"] + 1
            return {"rms_s": math.sqrt(var), "intervals": n, "dof": n - 4, "slew_v_per_s": self.SR, "swing_se_v": self.VSE,
                    "period_s": 1e-9 / job["f_ring_ghz"]}
        if share < 0.2:
            return {"oscillates": False, "why": "the smallest differential swing after settling is 0.0100 V, under 0.4800 V"}
        f = fast * 5.0 * share / (1.0 + job["load_f"] / full)
        res = {"oscillates": True, "frequency_ghz": f, "supply_current_a": 1e-3, "positions_turn": [0.0] * 8}
        if kind == "cin":
            res["cin_f"] = self.CIN
        if job.get("seed") is not None:
            rng = random.Random("%s:%s" % (job["name"], job["seed"]))
            res["positions_turn"] = [rng.gauss(0.0, 0.0004) for _ in range(8)]
        return res

    def run(self, job):
        return self.answer(job)

    def many(self, jobs):
        return [self.answer(j) for j in jobs]


def do(act):
    if act.get("child"):
        pid = os.fork()
        if pid == 0:
            os.setsid()
            for fd in (0, 1, 2):        # not the gate's streams: a test that waits for their end must not wait for this
                os.dup2(os.open(os.devnull, os.O_RDWR), fd)
            while True:
                signal.pause()
        with open(CFG["child"], "w") as f:
            f.write("%d\n" % pid)
    if act.get("append"):
        with open(act["append"], "a") as f:
            f.write("changed during the run\n")
    kind = act.get("raise")
    if kind == "Survivors":
        raise G["Survivors"]("a process of the test's")
    if kind:
        raise {"KeyboardInterrupt": KeyboardInterrupt, "RuntimeError": RuntimeError}[kind]("the test's")


def patch(g):
    g["Sim"] = FakeRing
    if CFG.get("kit_files"):
        g["kit_files"] = lambda kit: list(CFG["kit_files"][kit])


REAL_EXIT = os._exit


def leave(code):
    with open(CFG["state"], "w") as f:
        json.dump({"code": code, "look_s": G["LOOK_S"][0], "path": os.environ.get("PATH"), "left": G["LEFT"][0],
                   "names": sorted(set(SEEN["names"]))}, f)
    REAL_EXIT(code)


with open(CFG["check"], encoding="utf-8") as f:
    SRC = f.read()
HOOK = '\nif __name__ == "__main__":\n'
assert SRC.count(HOOK) == 1
KEEP, MODULE = sys.modules["__main__"], types.ModuleType("__main__")    # as runpy does: the gate looks at its modules' files
MODULE.__file__ = CFG["check"]
sys.modules["__main__"] = MODULE
G = MODULE.__dict__
G["_PATCH"] = patch
sys.argv = [CFG["check"]] + CFG["args"]
CODE = compile(SRC.replace(HOOK, "\n_PATCH(globals())" + HOOK), CFG["check"], "exec")
MAIN = os.getpid()
os._exit = lambda code: leave(code) if os.getpid() == MAIN else REAL_EXIT(code)
exec(CODE, G)
'''

def tree_copy():
    """A copy of what the gate reads: spec/, sim/, env/, profiles/ and the gate's directory, without compiled files."""
    dst = os.path.join(tempfile.mkdtemp(), "tree")
    ign = shutil.ignore_patterns("__pycache__", "*.pyc", "build", "controls")
    for d in ("spec", "sim", "env", "profiles"):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(dst, d), ignore=ign)
    shutil.copytree(GATE, os.path.join(dst, "cells", "ring", "gate"), ignore=ign)
    return dst


def edit_json(path, change):
    with io.open(path, encoding="utf-8") as f:
        d = json.load(f)
    change(d)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f)


def units():
    with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as f:
        t = json.load(f)
    return t["pass_lines"]["F1"]["interpolators_per_phase"] * t["stand_ins"]["interpolator_load"]["range"][1]


def ring_run(args=(), generator=None, tree=ROOT, env=None, **cfg):
    """The gate run whole on the made-up ring: (lines, the state it ended in, the pid of the child an act started, stderr)."""
    d = tempfile.mkdtemp(prefix="f1ring-")
    gate = os.path.join(tree, "cells", "ring", "gate")
    cfg = dict({"check": os.path.join(gate, "check.py"), "state": os.path.join(d, "state"), "child": os.path.join(d, "child"), "units": units(),
                "args": ["--profile", PROFILE, "--generator", generator or os.path.join(gate, "stubs", "pass_ring.py"),
                         "--work", os.path.join(d, "w")] + list(args)}, **cfg)
    with io.open(os.path.join(d, "driver.py"), "w", encoding="utf-8", newline="\n") as f:
        f.write(DRIVER)
    with io.open(os.path.join(d, "cfg.json"), "w", encoding="utf-8") as f:
        json.dump(cfg, f)
    p = subprocess.run([sys.executable, "-I", "-B", os.path.join(d, "driver.py"), os.path.join(d, "cfg.json")], cwd=tree,
                       env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    state = {}
    if os.path.exists(cfg["state"]):
        with io.open(cfg["state"]) as f:
            state = json.load(f)
    return p.stdout.decode("utf-8", "replace").splitlines(), state, read_int(cfg["child"]), p.stderr.decode("utf-8", "replace")


FOUR_STAGES = r'''
import io, os, re, runpy, sys
a = dict(zip(sys.argv[1::2], sys.argv[2::2]))
try:
    runpy.run_path(%r, run_name="__main__")
except SystemExit as e:
    if e.code:
        raise
for name in os.listdir(a["--out"]):
    if name.endswith(".spice"):
        p = os.path.join(a["--out"], name)
        t = io.open(p, encoding="utf-8").read()
        io.open(p, "w", encoding="utf-8", newline="\n").write("".join(t.replace("ring_stage", "ring_stage_%%d" %% k) for k in range(4)))
'''


def four_stage_generator():
    gen = os.path.join(tempfile.mkdtemp(), "gen.py")
    with io.open(gen, "w", encoding="utf-8", newline="\n") as f:
        f.write(FOUR_STAGES % os.path.join(GATE, "stubs", "pass_ring.py"))
    return gen


def starting(lines, start):
    return [l for l in lines if l.startswith(start)]


def forms(src, before):
    """{the code's own text: a pattern of what it prints} for each literal that stands after `before` (a pattern) in src,
    its %s, %d and the like standing for anything."""
    lits = re.findall(before + r'\s*"((?:[^"\\]|\\.)*)"', src)
    return {lit: re.compile(".*".join(re.escape(p.replace("\\n", "\n")) for p in re.split(r"%(?:\.\d+)?[sdfgr%]", lit))) for lit in lits}


class Ring(unittest.TestCase):
    """check.py whole, on the made-up ring."""

    def ended(self, got, code, last, err=""):
        lines, state, child, stderr = got
        self.assertEqual(stderr, err)
        self.assertEqual(lines[-1:], [last], lines[-4:])
        self.assertEqual(state.get("code"), code)
        return lines, state, child

    def test_a_good_ring_passes_whole(self):
        self.assertEqual(units(), 4)   # RING_FAILS below counts in it
        self.assertNotEqual(AUTH["generator"]["leftover_s"], 7)
        tree = tree_copy()
        edit_json(os.path.join(tree, "cells", "ring", "gate", "authority.json"), lambda a: a["generator"].__setitem__("leftover_s", 7))
        mine = tempfile.mkdtemp()
        env = dict(os.environ, PATH=mine + os.pathsep + os.environ.get("PATH", ""))
        lines, state, _ = self.ended(ring_run(["--more-reports"], tree=tree, env=env), 0, "GATE F1: PASSED")
        self.assertEqual(starting(lines, "FAIL"), [])
        self.assertEqual(sorted(l.split()[1] for l in starting(lines, "PASS")),
                         sorted("1 3 3 4 4 4 5a 5b 5b 5c 6a 6b 8 8a 8b 8c 8n".split()))
        with self.subTest("the look's time is authority.json's"):
            self.assertEqual(state["look_s"], 7)
        if LINUX:
            with self.subTest("PATH is narrowed before the first generator"):
                self.assertNotIn(mine, state["path"].split(os.pathsep))
        with self.subTest("nothing left, no note"):
            self.assertEqual(state["left"], 0)
            self.assertFalse(any("process(es)" in l for l in lines), lines)

    def test_the_two_forms_of_one_circuit_are_judged_alike(self):
        one = self.ended(ring_run(), 0, "GATE F1: PASSED")[0]
        got = self.ended(ring_run(generator=four_stage_generator()), 0, "GATE F1: PASSED")[0]
        for start in ("PASS   4", "PASS   8", "       4   ", "       8   "):
            with self.subTest(start):
                self.assertTrue(starting(one, start))
                self.assertEqual(starting(got, start), starting(one, start))
        self.assertTrue(any("the four stages are one circuit, so one sd is pooled" in l for l in got))
        self.assertTrue(all(", four stages that are one circuit," in l for l in starting(got, "PASS   5b")))
        # and four that are not: the unequal stub
        apart = ring_run(generator="cells/ring/gate/stubs/fail_unequal.py")[0]
        self.assertTrue(any("the four stages are not one circuit, so each phase has its own sd" in l for l in apart))
        self.assertTrue(any("the four stages are not one circuit, so each was analysed" in l for l in apart))
        self.assertTrue(all(", four stages that are not one circuit," in l for l in starting(apart, "PASS   5b")))

    @unittest.skipUnless(LINUX, "the subreaper and /proc are Linux's")
    def test_a_process_alive_at_a_later_look_is_a_fail_by_name(self):
        # started while a simulation runs, so that the look named finds it: each of the looks but the generator's own
        where = {"after the last simulation that is judged": (["--more-reports"], "f1_supply_hi", []),
                 "after the last simulation": (["--more-reports"], "f1_sky_sweep", []),
                 "before the last line": ([], "f1_sweep_io_regulated_slow",
                                          [{"at": "f1_sweep_io_regulated_slow", "result": {"times": 0.5}}])}
        for look, (args, at, rules) in where.items():
            with self.subTest(look):
                lines, state, child = self.ended(ring_run(args, acts=[{"at": at, "child": True}], rules=rules), 1, "GATE F1: NOT PASSED")
                left = runs(child)
                if left:
                    os.kill(child, 9)
                self.assertFalse(left, "alive after the gate")
                fails = starting(lines, "FAIL   (B)")
                self.assertEqual(len(fails), 1, lines[-6:])
                self.assertTrue(fails[0].startswith("FAIL   (B)  %s, 1 process(es) descending from the gate were running where none may be" % look), fails)
                # and the note that says none was found is not printed beside it
                self.assertFalse(any("a look found none alive" in l for l in lines))

    @unittest.skipUnless(LINUX, "the subreaper and /proc are Linux's")
    def test_the_note_of_what_was_left_stands_only_beside_a_look_that_found_nothing(self):
        d, gen, cfg = helper_generator("sleepers, own session", n=1, stub=os.path.join(GATE, "stubs", "pass_ring.py"))
        with io.open(cfg["pids"], "w"):
            pass
        note = "       the generator left %d process(es) behind, running or ended and not yet reaped; the gate stopped them, and a look found none alive"
        slow = [{"at": "f1_sweep_io_regulated_slow", "result": {"times": 0.5}}]
        with self.subTest("true"):
            lines = self.ended(ring_run(["--only", "reach"], generator=gen, rules=slow), 3, "GATE F1: part run (--only reach), no verdict")[0]
            self.assertEqual(starting(lines, "       the generator left"), [note % 1])
        with io.open(cfg["pids"], "w"):
            pass
        with self.subTest("after a look that found one"):
            lines, _, child = self.ended(ring_run(["--only", "reach"], generator=gen, rules=slow, acts=[{"at": "f1_sweep_io", "child": True}]),
                                         3, "GATE F1: part run (--only reach), no verdict")
            self.assertFalse(runs(child))
            self.assertEqual(len(starting(lines, "FAIL   (B)  before the last line, 1 process(es)")), 1, lines)
            self.assertEqual(starting(lines, "       the generator left"), [])

    @unittest.skipUnless(LINUX, "the subreaper and /proc are Linux's")
    def test_each_other_ending_stops_what_runs_and_says_so(self):
        # what stands on the last lines, the exit code, and that a child alive at that moment is dead when the gate is
        for kind, code, last in (("KeyboardInterrupt", 130, ["GATE F1: interrupted, NOT PASSED"]),
                                 ("RuntimeError", 4, ["FAIL   the gate itself stopped on an error: RuntimeError: the test's", "GATE F1: NOT PASSED"]),
                                 ("Survivors", 1, ["FAIL   (B)  a process of the test's; the gate judges nothing more", "GATE F1: NOT PASSED"])):
            with self.subTest(kind):
                lines, _, child = self.ended(ring_run(acts=[{"at": "f1_dbl0", "child": True, "raise": kind}]), code, last[-1])
                left = runs(child)
                if left:
                    os.kill(child, 9)
                self.assertEqual(lines[-len(last):], last)
                self.assertFalse(left, "alive after the gate")

    def test_a_file_the_gate_rests_on_that_changes_is_a_fail_naming_it(self):
        d = tempfile.mkdtemp()
        kits = {k: [os.path.join(d, k + ".lib")] for k in ("ihp-sg13g2", "sky130A")}
        for k in kits:
            with io.open(kits[k][0], "w") as f:
                f.write("* a model file\n")
        slow = [{"at": "f1_sweep_io_regulated_slow", "result": {"times": 0.5}}]
        with self.subTest("nothing changes"):
            lines = ring_run(["--only", "reach"], kit_files=kits, rules=slow)[0]
            self.assertEqual(starting(lines, "FAIL   (a)"), [])
        tree = tree_copy()
        watched = {"a file of SG13G2's": kits["ihp-sg13g2"][0], "a file of sky130A's": kits["sky130A"][0],
                   "spec/targets.json": os.path.join(tree, "spec", "targets.json"),
                   "authority.json": os.path.join(tree, "cells", "ring", "gate", "authority.json")}
        for name, path in watched.items():
            with self.subTest(changed=name):
                lines, state, _, _ = ring_run(["--only", "reach"], tree=tree, kit_files=kits, rules=slow, acts=[{"at": "f1_sweep_io", "append": path}])
                got = starting(lines, "FAIL   (a)  1 file(s) the gate rests on changed during the run, ")
                self.assertEqual(len(got), 1, lines[-6:])
                self.assertIn(os.path.basename(path) + " among them", got[0])
                with io.open(path, encoding="utf-8") as f:
                    text = f.read()
                with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text.replace("changed during the run\n", ""))


# Each FAIL line main and check8 print on a ring's own figures or on a run that gave nothing: (the part that prints it, the
# results the made-up ring gives in place of its own, the start of the line, words that must be in it).
STILL = {"oscillates": False, "why": "the ring stands still"}
LOST = {"oscillates": False, "no_table": True, "why": "the run failed: the simulator did not finish in 600 s"}
SLOW, FAST = "f1_sweep_io_regulated_slow", "f1_sweep_io_regulated_fast"
RING_FAILS = [
    ("reach", [{"at": SLOW, "result": {"times": 0.7}}], "1   option io_regulated (1.2 V), slow corner", ["highest frequency 1.75 GHz against the line 1.919 GHz"]),
    ("reach", [{"at": SLOW, "result": STILL}], "1   option io_regulated", ["none (it does not oscillate; the first of 13 run(s) that did not, of 13: the ring stands still)"]),
    ("reach", [{"at": SLOW, "result": LOST}], "1   option io_regulated", ["none (it does not oscillate; the first of 13 run(s) that did not, of 13: the run failed: the simulator did not finish in 600 s)"]),
    ("reach", [{"at": "f1_cin_io_regulated_slow", "result": LOST}], "1   option io_regulated", ["none (it does not oscillate; the first of 13", "did not finish in 600 s"]),
    ("cover", [{"at": "f1_cin_io_regulated_fast", "result": STILL}], "3   option io_regulated, fast corner: no sweep (the ring did not oscillate unloaded; ", ["the ring stands still"]),
    ("cover", [{"at": SLOW, "result": LOST, "above": 0.6}], "3   option io_regulated, slow corner", ["the highest is below 1.62 GHz", "points at which it does not oscillate: the first of", "the first of 5 that gave no table: the run failed"]),
    ("cover", [{"at": FAST, "result": {"times": 3.0}}], "3   option io_regulated, fast corner", ["the lowest is above 1.25 GHz"]),
    ("controls", [{"at": "f1_cin_io_regulated_slow", "result": STILL}], "6   option io_regulated: the ring does not oscillate unloaded at the slow corner", ["the ring stands still"]),
    ("spacing", [{"at": "f1_cin_io_regulated_slow", "result": STILL}], "4   option io_regulated: the ring does not oscillate unloaded at the slow corner", ["the ring stands still"]),
    ("jitter", [{"at": "f1_cin_io_regulated_slow", "result": STILL}], "8   option io_regulated: the ring does not oscillate unloaded at the slow corner", ["the ring stands still"]),
    ("controls", [{"at": SLOW, "result": STILL}], "6a  doubling the load: no point of the control to run it at", []),
    ("controls", [{"at": SLOW, "result": STILL}], "6b  swapping the process section: no point of the control to run it at", []),
    ("controls", [{"at": "f1_dbl2", "result": LOST}], "6a  doubling the attached load: the ring does not oscillate at 8 stage inputs: the run failed: the simulator did not finish", []),
    ("controls", [{"at": "f1_dbl2", "result": {"times": 0.8}}], "6a  doubling the attached load (4 to 8 stage inputs)", ["no (off by"]),
    ("controls", [{"at": "f1_swap", "result": STILL}], "6b  swapping the process section: the ring does not oscillate with ff: the ring stands still", []),
    ("controls", [{"at": "f1_swap", "result": {"times": 0.75}}], "6b  that point with process section ff in place of ss", ["a rise of -2.5% (at least 5%)"]),
    ("spacing", [{"at": SLOW, "result": {"times": 3.0}}], "4   1.25 GHz: the control cannot set the ring there at the slow corner (option io_regulated), so its spacing is not measured: ", ["no two neighbouring points of the slow corner's sweep have it between them"]),
    ("spacing", [{"at": "f1_tune0_1.25", "result": STILL}], "4   1.25 GHz: the control cannot set the ring there", ["it does not oscillate at the control read from the sweep (0.6 V): the ring stands still"]),
    ("spacing", [{"at": "f1_tune", "result": {"times": 1.5}}], "4   1.25 GHz: the control cannot set the ring there", ["after 2 correction(s) of the control it runs at", "and is to be within 2%"]),
    ("spacing", [{"at": "f1_mm_1.25", "where": {"seed": 3}, "result": LOST}], "4   1.25 GHz: with mismatch the ring does not oscillate steadily at seed(s) 3: ", ["did not finish in 600 s"]),
    ("spacing", [{"at": "f1_mm_1.25", "result": {"oscillates": True, "frequency_ghz": 1.25, "positions_turn": [0.0] * 8}}], "4   1.25 GHz: mismatch is not acting", []),
    ("jitter", [{"at": "f1_tune", "result": LOST}], "8   the control cannot set the ring to 1.25 GHz (5 Gb/s, ", ["so its jitter is not measured: it does not oscillate at the control", "did not finish in 600 s"]),
    ("jitter", [{"at": "f1_noise_ref", "result": {"why": "the noise analysis failed: a time-out"}}], "8n  the control of the noise analysis: the noise analysis failed: a time-out", []),
    ("jitter", [{"at": "f1_noise_ref", "result": {"density": 2e-22, "at": {}, "points": 13, "band": [1e8, 5e9]}}], "8n  the control of the noise analysis: the gate's reference stage", ["either way: no"]),
    ("jitter", [{"at": "f1_stage_noise_0", "result": {"why": "the noise analysis failed: an error"}}], "8   the noise of ring stage 0: the noise analysis failed: an error", []),
    ("jitter", [{"at": "f1_jit_quiet", "result": {"why": "the run failed: an error"}}, {"at": "f1_jit_unloaded", "result": STILL}], "8   the jitter runs: noiseless: the run failed: an error; unloaded: the ring stands still", []),
]


def spacing_rule(sd, vary):
    """Mismatch runs in which phase 0 alone moves, by sd x (seed - middle): the figure and its bounds are then known."""
    return [{"at": "f1_mm_1.25", "where": {"seed": s}, "result": {"oscillates": True, "frequency_ghz": 1.25, "positions_turn": [sd * (1 if s % 2 else -1)] * 4 + [-sd * (1 if s % 2 else -1)] * 4}}
            for s in range(1, 1 + vary)]


# a figure of 6 sd: above the line at its lower bound; and one just under the line, which neither look settles
RING_FAILS += [
    ("spacing", spacing_rule(0.0030, 50), "4   1.25 GHz (control", ["peak to peak 0.01800 of a period", "decided at look 1"]),
    ("spacing", spacing_rule(0.0012, 50), "4   1.25 GHz (control", ["peak to peak 0.00720 of a period", "NOT DECIDED at 50 seeds, which is not a pass"]),
]


class FailLines(unittest.TestCase):
    """The FAIL lines a cell's writer can meet on a ring's own figures, each met once, and held against the code's list."""

    def test_each_line_is_met_and_no_other_is_in_the_code(self):
        printed = []
        for part, rules, start, words in RING_FAILS:
            with self.subTest(part=part, line=start, words=words):
                lines, state, _, err = ring_run(["--only", part, "--all"], rules=rules)
                self.assertEqual(err, "")
                self.assertEqual(lines[-1], "GATE F1: part run (--only %s), no verdict" % part)
                got = starting(lines, "FAIL   " + start)
                self.assertTrue(got, [l for l in lines if l.startswith("FAIL")] or lines[-5:])
                for w in words:
                    self.assertTrue(any(w in l for l in got), (w, got))
                printed += got
        with io.open(os.path.join(GATE, "check.py"), encoding="utf-8") as f:
            src = f.read()
        lines = forms(src, r'say\((?:"fail"|"pass" if ok(?:_n)? else "fail"),')
        self.assertGreater(len(lines), 30)
        for lit, form in lines.items():
            with self.subTest(code=lit[:80]):
                self.assertTrue(any(form.match(l[len("FAIL   "):]) for l in printed) or any(lit.startswith(k) for k in self.ELSEWHERE),
                                "no case meets it and no test is named for it")
        for k in self.ELSEWHERE:
            with self.subTest(named=k):
                self.assertTrue(any(lit.startswith(k) for lit in lines), "the code has no such line")

    def test_a_failed_check_is_not_a_pass_of_the_whole(self):
        lines, state, _, _ = ring_run(rules=[{"at": SLOW, "result": {"times": 0.7}}])
        self.assertEqual((lines[-1], state["code"]), ("GATE F1: NOT PASSED", 1))
        self.assertIn("       the gate stops at its first failed check; --all runs the rest (the verdict is the same)", lines)

    # The FAIL lines of the code that no case above meets, by their starts, and the test that does: a line added to the code
    # needs a case above or a place here
    ELSEWHERE = {
        "(C)  the gate was not started": "test_round4.Start", "(A)  %s": "test_round4.Loader, by the loader's own list",
        "(lines)  %s: %s": "test_revision.Guards, by the functions that give the faults",
        "(a)  %d file(s)": "Ring", "(B)  %s; nothing above is judged": "Ring",
        "5a  the profile does not load": "Generator", "5a  the profile is for kit": "Generator", "5a  the generator: %s": "Generator",
        "5a  %s": "no test: prctl itself must fail",
        "5b  option %s: %s": "Generator", "5c  with every gate delay": "test_rule_abc.Sizes", "5c  the generator on the profile": "test_rule_abc.Second",
        "%s  %s is not a finite number": "test_revision.Finite",
        "8a  the control": "test_revision.Check8", "8b  the control": "test_revision.Check8", "8c  the floor": "test_revision.Check8",
    }


# ------------------------------------------------------------------ C4: the refusals of the generator's side

class Generator(unittest.TestCase):
    """A generator, a prediction or a profile the gate does not take: the line that says so, and the ending."""
    STUB = "import json, os, runpy, sys, time\na = dict(zip(sys.argv[1::2], sys.argv[2::2]))\nout = a['--out']\nP = os.path.join(out, 'prediction.json')\n"
    MAKE = "try:\n    runpy.run_path(%r, run_name='__main__')\nexcept SystemExit as e:\n    assert not e.code\nd = json.load(open(P))\n" % os.path.join(GATE, "stubs", "pass_ring.py")
    KEEP = "\njson.dump(d, open(P, 'w'))\n"
    # (what, the generator's source, the FAIL line's start after "5a  the generator: ")
    CASES = [
        ("past its time", STUB + "time.sleep(60)\n", "the generator did not finish in 4 s"),
        ("exits with 3", STUB + "sys.exit(3)\n", "the generator exited with 3"),
        ("no prediction", STUB, "the generator wrote no prediction.json"),
        ("not JSON", STUB + "open(P, 'w').write('{')\n", "prediction.json: "),
        ("a key twice", STUB + "open(P, 'w').write('{\"options\": 1, \"options\": 2}')\n", "prediction.json: the key 'options' appears twice"),
        ("a key more at the top", STUB + MAKE + "d['note'] = 'x'" + KEEP, "prediction.json must hold exactly 'claimed_option' and 'options'"),
        ("a key less at the top", STUB + MAKE + "del d['claimed_option']" + KEEP, "prediction.json must hold exactly 'claimed_option' and 'options'"),
        ("a list", STUB + "open(P, 'w').write('[]')\n", "prediction.json must hold exactly 'claimed_option' and 'options'"),
        ("an option the gate did not give", STUB + MAKE + "d['claimed_option'] = 'mine'" + KEEP, "prediction.json claims 'mine', which is not an option the gate gave"),
        ("an option without a prediction", STUB + MAKE + "del d['options']['core_regulated']" + KEEP, "prediction.json must give a prediction for each option the gate gave, and no other"),
        ("a key more in an option", STUB + MAKE + "d['options']['io_regulated']['note'] = 1" + KEEP, "prediction.json, option io_regulated: must hold exactly stage_delay_ps, frequency_ghz and from"),
        ("a delay of 0", STUB + MAKE + "d['options']['io_regulated']['stage_delay_ps'] = 0" + KEEP, "prediction.json, option io_regulated: stage_delay_ps is not a positive number"),
        ("a negative frequency", STUB + MAKE + "d['options']['io_regulated']['frequency_ghz'] = -1.5" + KEEP, "prediction.json, option io_regulated: frequency_ghz is not a positive number"),
        ("a delay as text", STUB + MAKE + "d['options']['io_regulated']['stage_delay_ps'] = '48'" + KEEP, "prediction.json, option io_regulated: stage_delay_ps is not a positive number"),
        ("no words on what it rests on", STUB + MAKE + "d['options']['io_regulated']['from'] = ''" + KEEP, "prediction.json, option io_regulated: 'from' must say what the prediction rests on"),
        ("a frequency that is not the delay's", STUB + MAKE + "d['options']['io_regulated']['frequency_ghz'] *= 1.1" + KEEP, "prediction.json, option io_regulated: "),
    ]

    def gate(self, src, tree=ROOT, extra=(), profile=PROFILE):
        d = tempfile.mkdtemp()
        gen = os.path.join(d, "gen.py")
        if src is not None:
            with io.open(gen, "w", encoding="utf-8", newline="\n") as f:
                f.write(src)
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(tree, "cells", "ring", "gate", "check.py"), "--profile", profile, "--generator", gen,
                            "--work", os.path.join(d, "w")] + list(extra), cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        lines = p.stdout.decode("utf-8", "replace").splitlines()
        self.assertEqual(p.stderr, b"")
        self.assertEqual((p.returncode, lines[-1]), (1, "GATE F1: NOT PASSED"))
        self.assertFalse(any("the gate itself stopped on an error" in l for l in lines), lines)
        return starting(lines, "FAIL")

    def held_to_the_code(self, first, last, printed):
        """Every refusal the code between two of its functions can raise is among the lines printed."""
        with io.open(os.path.join(GATE, "check.py"), encoding="utf-8") as f:
            src = f.read()
        side = src[src.index("\ndef %s(" % first):src.index("\ndef %s(" % last)]
        texts = forms(side, r"raise Refused\(")
        self.assertEqual(len(re.findall(r"raise Refused\(", side)), len(re.findall(r'raise Refused\(\s*"', side)))
        self.assertTrue(texts)
        for lit, form in texts.items():
            with self.subTest(code=lit[:80]):
                self.assertTrue(any(form.search(l) for l in printed), "no case meets it")

    def test_each_refusal_of_the_generator_and_its_prediction(self):
        tree = tree_copy()
        edit_json(os.path.join(tree, "cells", "ring", "gate", "authority.json"), lambda a: a["generator"].__setitem__("timeout_s", 4))
        printed = []
        for what, src, said in self.CASES:
            with self.subTest(what):
                got = self.gate(src, tree)
                self.assertEqual(len(got), 1, got)
                self.assertTrue(got[0].startswith("FAIL   5a  the generator: " + said), got)
                printed += got
        self.held_to_the_code("run_generator", "stage_file", printed)
        with self.subTest("no generator"):
            got = self.gate(None, tree)
            self.assertEqual(len(got), 1, got)
            self.assertTrue(got[0].startswith("FAIL   5a  the generator: there is no generator at "), got)

    def test_a_stage_netlist_that_cannot_be_taken(self):
        printed = []
        for what, change, said in (
                ("no stage file", "os.remove(os.path.join(out, 'ring_stage.core_regulated.spice'))", "the generator wrote no ring_stage.core_regulated.spice"),
                ("not UTF-8", "open(os.path.join(out, 'ring_stage.core_regulated.spice'), 'ab').write(b'\\xff\\n')", "the stage netlist cannot be read as UTF-8 text: "),
                ("refused", "open(os.path.join(out, 'ring_stage.core_regulated.spice'), 'a').write('.end\\n')", "the stage netlist is refused: line 60: the card '.end' is refused")):
            with self.subTest(what):
                got = self.gate(self.STUB + self.MAKE + change + "\n")
                self.assertEqual(len(got), 1, got)
                self.assertTrue(got[0].startswith("FAIL   5b  option core_regulated: " + said), got)
                printed += got
        self.held_to_the_code("read_stage", "size_value", printed)

    def test_a_profile_that_is_not_taken(self):
        d = tempfile.mkdtemp()
        with io.open(os.path.join(ROOT, PROFILE), encoding="utf-8") as f:
            good = json.load(f)

        def put(name, text):
            with io.open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write(text)
            return os.path.join(d, name)
        less = {k: v for k, v in good.items() if k != "gate_delay_ps"}
        for what, path, said in (
                ("absent", os.path.join(d, "none.json"), "FAIL   5a  the profile does not load: there is no profile at "),
                ("not JSON", put("broken.json", "{"), "FAIL   5a  the profile does not load: "),
                ("of another kit", "profiles/sky130A.json", "FAIL   5a  the profile is for kit sky130A; this gate's claims are on ihp-sg13g2")):
            with self.subTest(what):
                got = self.gate("", profile=path)
                self.assertEqual(len(got), 1, got)
                self.assertTrue(got[0].startswith(said), got)
        with self.subTest("a member missing: the reason stands after the colon"):
            got = self.gate("", profile=put("less.json", json.dumps(less)))
            self.assertEqual(len(got), 1, got)
            self.assertIn("does not fit the schema: ", got[0])
            self.assertIn("gate_delay_ps", got[0].split("does not fit the schema: ")[1])


# ------------------------------------------------------------------ C4: the screen's own refusals

def stage(line="", ports=PORTS, name="ring_stage", body=BODY, end=".ends"):
    return ".subckt %s %s\n%s%s%s\n" % (name, ports, body, line + "\n" if line else "", end)


SCREEN_REFUSALS = [
    ("a carriage return", ONE.replace("\n", "\r\n"), "line 1: a carriage return (the netlist must have LF line endings)"),
    ("a character", stage("Xz vss vss vss vss sg13_lv_nmos w={1u}"), "line 7: the character(s) '{' '}', which the gate does not take"),
    ("a leading blank", stage(" * x"), "line 7: a line that starts with a blank"),
    ("a continuation of nothing", "+ x\n" + ONE, "line 1: a continuation that does not follow a line of the netlist directly"),
    ("a continuation after a comment", ONE.replace("\nXM3", "\n* a note\n+ m=1\nXM3"), "line 5: a continuation that does not follow a line of the netlist directly"),
    ("a .subckt in another", stage(".subckt b x y"), "line 7: a .subckt inside the subcircuit 'ring_stage'"),
    ("a .subckt with no name", ONE + ".subckt\n.ends\n", "line 8: a .subckt with no proper name"),
    ("a .subckt whose name is a number", ONE + ".subckt 2x a\n.ends\n", "line 8: a .subckt with no proper name"),
    ("a parameter for a port", ONE + ".subckt b x w=1\nXz x x x x sg13_lv_nmos w=1u l=1u\n.ends\n", "line 8: subcircuit 'b' has a port or parameter the gate does not take: 'w=1'"),
    ("a port that is no name", ONE + ".subckt b x.y\nXz a a a a sg13_lv_nmos w=1u l=1u\n.ends\n", "line 8: subcircuit 'b' has a port or parameter the gate does not take: 'x.y'"),
    ("a subcircuit twice", ONE + ONE, "line 8: the subcircuit 'ring_stage' is defined twice"),
    ("a kit device's name", ONE + ".subckt SG13_lv_nmos d g s b\n.ends\n", "line 8: a subcircuit may not take the name of a kit device ('sg13_lv_nmos')"),
    (".ends alone", ONE + ".ends\n", "line 8: .ends with no .subckt open"),
    (".ends of another", stage(end=".ends other"), "line 7: .ends followed by 'other'; it may name only the subcircuit it closes"),
    ("a refused card", stage(".ic voutp=1"), "line 7: the card '.ic' is refused"),
    ("an unknown card", stage(".xyz"), "line 7: the card '.xyz' is not one the gate takes"),
    ("another element", stage("Cz outp vss 1f"), "line 7: an element of kind 'C' ('Cz')"),
    ("the top level", ONE + "Xz vss vss vss vss sg13_lv_nmos w=1u l=1u\n", "line 8: an element at the top level ('Xz')"),
    ("a parameter before the model", stage("Xz vss vss w=1u vss vss sg13_lv_nmos l=1u"), "line 7: parameters must come after the nodes and the subcircuit name"),
    ("an X line with no name", stage("Xz sg13_lv_nmos w=1u"), "line 7: an X line with no subcircuit name"),
    ("a node that is no name", stage("Xz a.b vss vss vss sg13_lv_nmos w=1u l=1u"), "line 7: a node name the gate does not take: 'a.b'"),
    ("a parameter twice", stage("Xz vss vss vss vss sg13_lv_nmos w=1u W=2u"), "line 7: the parameter 'w' is given twice"),
    ("mm_ok", stage("Xz vss vss vss vss sg13_lv_nmos w=1u MM_OK=0"), "line 7: mm_ok is set by the gate, not by the netlist"),
    ("a parameter off the list", stage("Xz vss vss vss vss sg13_lv_nmos w=1u as=1p"), "line 7: the parameter 'as' is not one the gate takes (it takes b, l, m, ng, w)"),
    ("a number that is none", stage("Xz vss vss vss vss sg13_lv_nmos w=1.2.3u"), "line 7: the parameter w='1.2.3u' is not a plain number"),
    ("a unit after the number", stage("Xz vss vss vss vss sg13_lv_nmos w=1um"), "line 7: the parameter w='1um' is not a plain number"),
    ("not closed", ONE[:-len(".ends\n")], "the subcircuit 'ring_stage' is not closed with .ends"),
    ("both forms", ONE + four(), "the netlist defines both 'ring_stage' and ring_stage_0, ring_stage_1, ring_stage_2, ring_stage_3; it must define one of the two forms"),
    ("no stage", stage(name="stage"), "there is no subcircuit named 'ring_stage' (or all four of ring_stage_0, "),
    ("three of the four", four()[:four().index(".subckt ring_stage_3")], "there is no subcircuit named 'ring_stage' (or all four of ring_stage_0, "),
    ("other ports", stage(ports="inn inp outp outn vdd vss vctl"), "the subcircuit 'ring_stage' has ports inn inp outp outn vdd vss vctl; the gate needs exactly inp inn outp outn vdd vss vctl, in that order"),
    ("a device with a node less", stage("Xz vss vss vss sg13_lv_nmos w=1u l=1u"), "line 7: the kit's device 'sg13_lv_nmos' is given 3 nodes and has 4"),
    ("a device off the list, with sizes", stage("Xz vss vss vss vss sg13_lv_rfnmos w=1u l=1u"), "line 7: a call to 'sg13_lv_rfnmos', which is neither a kit device the gate allows (rhigh, rppd, rsil, sg13_hv_nmos, sg13_hv_pmos, sg13_lv_nmos, sg13_lv_pmos) nor a subcircuit of this file"),
    ("a device off the list, without", stage("Xz vss vss vss vss sg13_lv_rfnmos"), "line 7: a call to 'sg13_lv_rfnmos', which is neither"),
    ("sizes on a subcircuit of its own", stage("Xz vss b w=1u") + ".subckt b x\nXm x x x x sg13_lv_nmos w=1u l=1u\n.ends\n", "line 7: parameters passed to the netlist's own subcircuit 'b'"),
    ("a subcircuit with a node more", stage("Xz vss vss b") + ".subckt b x\nXm x x x x sg13_lv_nmos w=1u l=1u\n.ends\n", "line 7: 'b' is called with 2 nodes and has 1 ports"),
    ("a loop", stage("Xz vss b") + ".subckt b x\nXm x x x x sg13_lv_nmos w=1u l=1u\nXn x b\n.ends\n", "the subcircuit 'b' calls itself"),
    ("a stage with no device", stage("Xz vss b", body="") + ".subckt b x\n.ends\n", "a stage subcircuit holds no device of the kit"),
    ("one of four with no device", four(lambda b: "", 1), "a stage subcircuit holds no device of the kit"),
]


class ScreenRows(unittest.TestCase):
    def test_each_refusal_by_its_own_words(self):
        for what, text, said in SCREEN_REFUSALS:
            with self.subTest(what):
                why = refusal(bench.NetlistRefused, screen, text)
                self.assertIsNotNone(why, "taken")
                self.assertTrue(why.startswith(said), why)

    def test_the_codes_own_list_of_refusals(self):
        with io.open(os.path.join(GATE, "bench.py"), encoding="utf-8") as f:
            src = f.read()
        texts = forms(src, r"raise NetlistRefused\(")
        self.assertEqual(len(re.findall(r'raise NetlistRefused\(\s*"', src)), src.count("raise NetlistRefused("))
        self.assertGreater(len(texts), 25)
        got = [refusal(bench.NetlistRefused, screen, t) or "" for _, t, _ in SCREEN_REFUSALS]
        for lit, form in texts.items():
            with self.subTest(code=lit[:80]):
                self.assertTrue(any(form.match(w) for w in got), "no case meets it")


# ------------------------------------------------------------------ the kit's files

class KitFilesMore(unittest.TestCase):
    def test_a_file_two_others_name_is_taken_once_and_a_loop_ends(self):
        d = tempfile.mkdtemp()

        def put(name, text):
            p = os.path.join(d, name)
            with io.open(p, "w", encoding="utf-8") as f:
                f.write(text)
            return p
        top = put("top.lib", ".include a.lib\n.include b.lib\n")
        a, b = put("a.lib", ".include c.lib\n"), put("b.lib", ".include c.lib\n")
        c = put("c.lib", ".include top.lib\n")   # and back to the first
        reads = []
        real = check.included

        def counted(path):
            reads.append(path)
            self.assertLess(len(reads), 50, "the files are followed without end")
            return real(path)
        with mock.patch.dict(check.kits_mod.KITS, {"t": {"sections": {"tt": []}}}), \
                mock.patch.object(check.kits_mod, "path_of", side_effect=KeyError("none")), \
                mock.patch.object(check.kits_mod, "model_lines", return_value=[".lib %s tt" % top]), \
                mock.patch.object(check, "included", side_effect=counted):
            self.assertEqual(check.kit_files("t"), [top, a, b, c])


if __name__ == "__main__":
    unittest.main()
