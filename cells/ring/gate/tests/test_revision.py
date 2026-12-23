"""Tests of what the revision round of 2026-12-10 added to gate F1: the lines read whole, the authority's values,
the one test of finiteness, the children's flags, the gate's own FAIL line on an unexpected error, and check 8 (the
adjacent-edge random jitter): its measurement on tables the test writes, its hand model and its decisions.

    python -I -m unittest discover -s cells/ring/gate/tests -t . -q
"""
import contextlib
import copy
import io
import json
import math
import os
import random
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
sys.path.insert(0, ROOT)
sys.path.insert(0, GATE)

import check   # noqa: E402  (check loads bench by its path; the tests use that one)
bench = check.bench

with io.open(os.path.join(ROOT, "spec", "targets.json"), encoding="utf-8") as _f:
    TARGETS = json.load(_f)
with io.open(os.path.join(GATE, "authority.json"), encoding="utf-8") as _f:
    AUTH = json.load(_f)
LINES = TARGETS["pass_lines"]["F1"]


def printed(fn, *args):
    buf = io.StringIO()
    before = dict(check.OUT)
    with contextlib.redirect_stdout(buf):
        r = fn(*args)
    check.OUT.update(before)
    return r, buf.getvalue()


class Lines(unittest.TestCase):
    def test_the_file_as_it_stands_has_no_fault(self):
        self.assertEqual(check.line_faults(LINES), [])
        self.assertEqual(check.other_faults(TARGETS), [])

    def test_every_key_absent_is_a_fault_naming_it(self):
        for key, _, _ in check.LINE_KEYS:
            with self.subTest(key):
                lines = copy.deepcopy(LINES)
                del lines[key]
                faults = check.line_faults(lines)
                self.assertIn((key, "absent"), faults)

    def test_every_key_of_the_wrong_shape_is_a_fault_naming_it(self):
        for key, _, _ in check.LINE_KEYS:
            with self.subTest(key):
                lines = copy.deepcopy(LINES)
                lines[key] = [float("nan")] if not isinstance(LINES[key], list) else "a text"
                faults = check.line_faults(lines)
                self.assertTrue(any(k == key and w.startswith("not ") for k, w in faults), faults)

    def test_shapes_inside_the_lines(self):
        cases = {
            "a NaN line": ("ring_adjacent_edge_random_ps_rms_line", {"5": float("nan")}),
            "a line at another rate": ("ring_adjacent_edge_random_ps_rms_line", {"5": 0.569, "2.5": 1.0}),
            "a band upside down": ("covers_band_at_fast_corner_ghz", [1.62, 1.25]),
            "a spacing table keyed by a word": ("phase_spacing_ps_pp_at_ghz", {"fast": 5.0}),
            "a zero line": ("schematic_line_ghz", 0),
            "a bool for a count": ("interpolators_per_phase", True),
        }
        for name, (key, value) in cases.items():
            with self.subTest(name):
                lines = copy.deepcopy(LINES)
                lines[key] = value
                self.assertTrue(any(k == key for k, _ in check.line_faults(lines)))

    def test_a_key_the_gate_does_not_know_is_a_fault(self):
        lines = copy.deepcopy(LINES)
        lines["ring_jitter_new"] = 1.0
        self.assertTrue(any(k == "ring_jitter_new" and "does not know" in w for k, w in check.line_faults(lines)))

    def test_a_line_with_no_reason_is_a_fault(self):
        lines = copy.deepcopy(LINES)
        del lines["rests_on"]["ring_adjacent_edge_random_ps_rms_line"]
        self.assertIn(("ring_adjacent_edge_random_ps_rms_line", "has no reason under rests_on"), check.line_faults(lines))

    def test_the_rate_and_the_stand_in(self):
        t = copy.deepcopy(TARGETS)
        k = check.rate_5(t)[0]
        self.assertEqual(check.rate_5(t)[1:], (1.25, 200.0))
        with self.subTest("no rate at 5 Gb/s"):
            t2 = copy.deepcopy(t)
            t2["rates"][k]["line_rate_gbps"] = 5.5
            self.assertTrue(check.other_faults(t2))
        with self.subTest("a divider that is not a whole number"):
            t2 = copy.deepcopy(t)
            t2["rates"][k]["divider"] = 1.5
            self.assertTrue(check.other_faults(t2))
        with self.subTest("the stand-in's range absent"):
            t2 = copy.deepcopy(t)
            del t2["stand_ins"]["interpolator_load"]["range"]
            self.assertIn(("stand_ins.interpolator_load.range", "absent"), check.other_faults(t2))


class Authority(unittest.TestCase):
    def test_the_file_as_it_stands_has_no_fault(self):
        self.assertEqual(check.authority_faults(AUTH), [])

    def test_every_value_that_decides_a_verdict_absent_is_a_fault(self):
        for path, _ in check.AUTHORITY_NUMBERS:
            with self.subTest(path):
                a = copy.deepcopy(AUTH)
                parent = check.at_path(a, path.rsplit(".", 1)[0])
                del parent[path.rsplit(".", 1)[1]]
                self.assertIn((path, "absent"), check.authority_faults(a))

    def test_every_value_not_a_number_is_a_fault(self):
        for path, _ in check.AUTHORITY_NUMBERS:
            with self.subTest(path):
                a = copy.deepcopy(AUTH)
                parent = check.at_path(a, path.rsplit(".", 1)[0])
                parent[path.rsplit(".", 1)[1]] = float("nan")
                self.assertTrue(any(p == path for p, _ in check.authority_faults(a)))

    def test_a_value_with_no_reason_beside_it_is_a_fault(self):
        a = copy.deepcopy(AUTH)
        for k in ("about", "standing", "what"):
            a["jitter"]["control"].pop(k, None)
        self.assertTrue(any(p.startswith("jitter.control.") and "no reason" in w for p, w in check.authority_faults(a)))


class Finite(unittest.TestCase):
    def test_a_figure_that_is_not_finite_fails_by_name(self):
        for name, value in (("NaN", float("nan")), ("infinity", float("inf")), ("None", None), ("a text", "1.0")):
            with self.subTest(name):
                ok, text = printed(check.finite, "8  ", "the jitter", value)
                self.assertFalse(ok)
                self.assertTrue(text.startswith("FAIL   8    the jitter is not a finite number"), text)

    def test_a_finite_figure_passes_silently(self):
        ok, text = printed(check.finite, "8  ", "the jitter", 0.5)
        self.assertTrue(ok)
        self.assertEqual(text, "")


class Children(unittest.TestCase):
    def test_the_generator_command_carries_I_and_B(self):
        cmd = check.generator_command("g.py", "p.json", "s.json", "out")
        self.assertEqual(cmd[1:3], ["-I", "-B"])

    def test_every_child_the_gate_starts_carries_I_and_B(self):
        seen = []

        class Recorder(object):
            def __init__(self, cmd, **kw):
                seen.append(list(cmd))
                self.pid = os.getpid()
                self.returncode = 0

            def wait(self, timeout=None):
                return 0
        real_popen, real_killpg = check.POPEN, getattr(check.os, "killpg", None)
        check.POPEN = Recorder
        if real_killpg is not None:
            check.os.killpg = lambda pid, sig: None
        try:
            d = tempfile.mkdtemp()
            check.run_generator("g.py", b"{}", {"kit": "x"}, os.path.join(d, "gen"), 5)
        finally:
            check.POPEN = real_popen
            if real_killpg is not None:
                check.os.killpg = real_killpg
        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0][0], sys.executable)
        self.assertEqual(seen[0][1:3], ["-I", "-B"])


class UnexpectedError(unittest.TestCase):
    def test_an_error_the_gate_does_not_expect_ends_on_its_own_fail_line(self):
        d = tempfile.mkdtemp()
        blocker = os.path.join(d, "a_file")
        with io.open(blocker, "w", encoding="utf-8") as f:
            f.write("x")
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"),
                            "--profile", "profiles/ihp-sg13g2.json",
                            "--generator", "cells/ring/gate/stubs/pass_ring.py", "--work", blocker],
                           cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        out = p.stdout.decode("utf-8", "replace").splitlines()
        self.assertEqual(p.stderr, b"")
        self.assertNotIn("Traceback", p.stdout.decode("utf-8", "replace"))
        self.assertEqual(out[-1], "GATE F1: NOT PASSED")
        self.assertTrue(any(l.startswith("FAIL   the gate itself stopped on an error: FileExistsError") for l in out), out[-3:])
        self.assertEqual(p.returncode, 4)


def edge_list(intervals_by_kind, deviations):
    """Clock edges with the four kinds of interval and a deviation added to each interval in turn."""
    t = [0.0]
    for k, dv in enumerate(deviations):
        t.append(t[-1] + intervals_by_kind[k % 4] + dv)
    return t


class Jitter(unittest.TestCase):
    def test_adjacent_rms_of_known_deviations(self):
        # deviations +-d alternating within each kind: each kind's mean is its interval; the rms is d
        d = 0.5e-12
        devs = [d if (k // 4) % 2 else -d for k in range(400)]
        e = edge_list([200e-12, 201e-12, 199e-12, 200e-12], devs)
        rms, n, dof = bench.adjacent_rms(e)
        self.assertEqual(n, 400)
        self.assertEqual(dof, 396)
        self.assertAlmostEqual(rms / d, math.sqrt(400 / 396.0), places=6)

    def test_the_static_spacing_is_not_counted_as_jitter(self):
        e = edge_list([200e-12, 203e-12, 197e-12, 200e-12], [0.0] * 400)
        rms, _, _ = bench.adjacent_rms(e)
        self.assertLess(rms, 1e-18)

    def test_clock_edges_of_a_ring(self):
        tab = ring_table_jitter(1.25)
        e = bench.clock_edges(tab, 2e-9)
        steps = [b - a for a, b in zip(e, e[1:])]
        self.assertTrue(all(abs(s - 200e-12) < 0.05e-12 for s in steps), (min(steps), max(steps)))
        rms, _, _ = bench.adjacent_rms(e)
        self.assertLess(rms, 0.01e-12)

    def test_clock_edges_out_of_order_are_refused(self):
        tab = ring_table_jitter(1.25)
        tab["v(p2)"], tab["v(n2)"] = tab["v(n2)"], tab["v(p2)"]
        with self.assertRaises(bench.BenchError):
            bench.clock_edges(tab, 2e-9)

    def test_node_figures(self):
        tab = ring_table_jitter(1.25, swing=0.8)
        sr, vse = bench.node_figures(tab, 2e-9)
        # d = 0.8 sin(2 pi f t): slope at a crossing 0.8 x 2 pi f; p = 0.6 + d/2 swings 0.8 peak to peak
        self.assertAlmostEqual(sr / (0.8 * 2 * math.pi * 1.25e9), 1.0, delta=0.01)
        self.assertAlmostEqual(vse, 0.8, delta=0.01)

    def test_noise_sources(self):
        # 1e-18 A^2/Hz one-sided, a value every 10 ps: sd sqrt(1e-18 / (2 x 10 ps)) = 2.236e-4 A
        srcs = pwl_sources(bench.noise_sources("k", 1e-18, 10.0, seed=1, tstop_ns=40.0))
        self.assertEqual(sorted(srcs), sorted(sum(bench.phase_nodes(), [])))
        t, v = srcs["p0"]
        with self.subTest("a value every step, from 0 past the end"):
            self.assertEqual(t[:3], [0.0, 10e-12, 20e-12])
            self.assertTrue(all(abs((b - a) - 10e-12) < 1e-18 for a, b in zip(t, t[1:])))
            self.assertGreaterEqual(t[-1], 40e-9)
        with self.subTest("the sd sets the density (a one-sided density: 2 x sd^2 x step)"):
            sd = math.sqrt(sum(x * x for x in v) / len(v))
            self.assertAlmostEqual(2 * sd * sd * 10e-12 / 1e-18, 1.0, delta=0.08)
        with self.subTest("each node its own values"):
            u = srcs["n0"][1]
            r = sum(a * b for a, b in zip(u, v)) / math.sqrt(sum(a * a for a in u) * sum(b * b for b in v))
            self.assertLess(abs(r), 0.1)
        with self.subTest("the same seed repeats; another seed gives others"):
            again = pwl_sources(bench.noise_sources("k", 1e-18, 10.0, seed=1, tstop_ns=40.0))
            self.assertEqual(again["p0"][1], v)
            other = pwl_sources(bench.noise_sources("k", 1e-18, 10.0, seed=2, tstop_ns=40.0))
            self.assertNotEqual(other["p0"][1], v)
        self.assertEqual(bench.noise_sources("k", 0.0, 10.0), [])
        with self.subTest("another tag at the same node and seed gives other values (the control's against the stage's)"):
            other_tag = pwl_sources(bench.noise_sources("known", 1e-18, 10.0, seed=1, tstop_ns=40.0))["p0"][1]
            r = sum(a * b for a, b in zip(other_tag, v)) / math.sqrt(sum(a * a for a in other_tag) * sum(b * b for b in v))
            self.assertLess(abs(r), 0.1)
            self.assertNotEqual(bench.noise_values("own", "p0", 1, 5), bench.noise_values("known", "p0", 1, 5))
        with self.subTest("on the nodes named only"):
            self.assertEqual(sorted(pwl_sources(bench.noise_sources("k", 1e-18, 10.0, bench.stage_outputs(2), 1, 1.0))), ["n2", "p2"])

    def test_the_sources_reach_the_deck(self):
        # sources never put in: every source asked for is a line of the transient's deck
        src = [["own", 3e-22, sum(bench.phase_nodes(), [])], ["known", 4e-20, ["p0", "n0"]]]
        extra = bench.noise_lines(src, 10.0, 1, 2.0)
        self.assertEqual(sorted(pwl_sources(extra)), sorted(sum(bench.phase_nodes(), [])))
        self.assertEqual(len([l for l in extra if l.startswith("I")]), 10)
        deck = bench.ring_deck("* x\n", 1.2, 0.5, 1e-13, 1.0, 10.0, "wave.txt", maxstep_ps=5.0, extra_lines=extra)
        self.assertIn("\n".join(extra), deck)

    def test_the_jitter_run_carries_its_seeded_sources(self):
        # the gate's own jitter run (Sim.jitter), its simulator replaced by one that keeps the deck
        decks = []

        class KeepDeck(object):
            SpiceError = RuntimeError

            def run(self, kit, corner, body, name, **kw):
                decks.append(body)
                raise RuntimeError("not run")
        sim = check.Sim("x", 1, AUTH)
        sim.spice = KeepDeck()
        src = [["own", 3e-22, sum(bench.phase_nodes(), [])]]
        job = {"kind": "jitter", "kit": "x", "corner": {}, "netlist": "* x\n", "vring": 1.2, "vctl": 0.5, "load_f": 1e-13,
               "f_ring_ghz": 1.25, "periods": 2, "sources": src, "seed": 7, "name": "t"}
        self.assertIn("why", sim.run(job))
        tstop = AUTH["jitter"]["settle_ns"] + 3 / 1.25
        self.assertIn("\n".join(bench.noise_lines(src, AUTH["jitter"]["noise_step_ps"], 7, tstop)), decks[0])
        with self.subTest("the deck's first value on p0 is the one seed 7 gives, worked out here"):
            step = AUTH["jitter"]["noise_step_ps"]
            first = random.Random("7:own:p0").gauss(0.0, 1.0) * math.sqrt(3e-22 / (2.0 * step * 1e-12))
            lines = decks[0].splitlines()
            k = lines.index("Iown_p0 p0 0 dc 0 pwl(")
            self.assertTrue(lines[k + 1].startswith("+ 0p %.6g " % first), (lines[k + 1][:60], "%.6g" % first))

    def test_band_density_reads_a_density_from_amplitudes(self):
        # wrdata writes onoise_spectrum as an amplitude, A/sqrt(Hz): 1e-11 is a density of 1e-22 A^2/Hz
        fr = [1e8, 1e9, 2e9, 4e9, 1e10]
        amp = [5e-11, 1e-11, 1e-11, 1e-11, 5e-11]
        d, n = bench.band_density(fr, amp, 1e9, 4e9)
        self.assertEqual(n, 3)
        self.assertAlmostEqual(d / 1e-22, 1.0, places=9)
        self.assertEqual(bench.band_density(fr, amp, 2e10, 3e10)[1], 0)

    def test_noise_control(self):
        for name, args, want in (("on the hand figure", (8.8e-22, 8.8e-22, 1.1), True),
                                 ("5 percent above", (1.05 * 8.8e-22, 8.8e-22, 1.1), True),
                                 ("5 percent below", (8.8e-22 / 1.05, 8.8e-22, 1.1), True),
                                 ("twice (one output sensed, or a factor lost)", (2 * 8.8e-22, 8.8e-22, 1.1), False),
                                 ("half", (0.5 * 8.8e-22, 8.8e-22, 1.1), False),
                                 ("NaN", (float("nan"), 8.8e-22, 1.1), False),
                                 # each edge, on it and the next float either side (the expected figure 1, so the ratio is the read one)
                                 ("on 1/factor", (1.0 / 1.1, 1.0, 1.1), True),
                                 ("the float above 1/factor", (math.nextafter(1.0 / 1.1, 2.0), 1.0, 1.1), True),
                                 ("the float below 1/factor", (math.nextafter(1.0 / 1.1, 0.0), 1.0, 1.1), False),
                                 ("on factor", (1.1, 1.0, 1.1), True),
                                 ("the float below factor", (math.nextafter(1.1, 0.0), 1.0, 1.1), True),
                                 ("the float above factor", (math.nextafter(1.1, 2.0), 1.0, 1.1), False),
                                 ("between 1/factor^2 and 1/factor", (0.85, 1.0, 1.1), False),
                                 ("on 1/factor^2", (1.0 / 1.21, 1.0, 1.1), False)):
            with self.subTest(name):
                self.assertEqual(check.noise_control_ok(*args)[0], want)

    def test_the_hand_model(self):
        # the probe's figures of 2026-12-10 (ledger): 2.75 ps for 1e-18 A^2/Hz
        self.assertAlmostEqual(check.model_rms(1e-18, 0.7536, 615.2e-15, 6.414e9) * 1e12, 2.75, delta=0.01)
        self.assertTrue(math.isnan(check.model_rms(1e-18, 0.7536, 0.0, 6.414e9)))

    def test_jitter_verdict(self):
        # the lead's ruling: a pass at or under half the line, a fail above twice it, NOT DECIDED between
        L = 0.569
        for name, args, want in (("pass when the upper bound is under half the line", (0.25, 0.23, 0.28, L), "pass"),
                                 ("pass with the upper bound at half the line", (0.26, 0.24, L / 2, L), "pass"),
                                 ("undecided with the upper bound just above half", (0.27, 0.25, 0.29, L), "undecided"),
                                 ("undecided under the line (the first revision passed it)", (0.4, 0.37, 0.44, L), "undecided"),
                                 ("undecided above the line (the first revision failed it)", (0.7, 0.64, 0.77, L), "undecided"),
                                 ("undecided with the lower bound at twice the line", (1.2, 2 * L, 1.3, L), "undecided"),
                                 ("fail when the lower bound is above twice the line", (1.3, 1.2, 1.4, L), "fail"),
                                 ("bounds swapped fail", (0.25, 0.28, 0.23, L), "fail"),
                                 ("NaN fails", (float("nan"), 0.1, 0.2, L), "fail"),
                                 ("a figure just above 0 passes", (1e-9, 5e-10, 2e-9, L), "pass"),
                                 ("a figure of 0 is refused", (0.0, 0.0, 0.1, L), "refused"),
                                 ("a negative figure is refused", (-0.1, -0.2, 0.1, L), "refused"),
                                 ("a lower bound of 0 is refused", (0.1, 0.0, 0.2, L), "refused"),
                                 ("a line of 0 is refused", (0.1, 0.05, 0.2, 0.0), "refused"),
                                 ("a negative line is refused", (0.1, 0.05, 0.2, -L), "refused")):
            with self.subTest(name):
                self.assertEqual(check.jitter_verdict(*(args + (0.5, 2.0))), want)
        for name, ruling, want in (("pass share just below the fail multiple", (0.5, 0.5000001), "pass"),
                                   ("pass share equal to the fail multiple", (0.5, 0.5), "refused"),
                                   ("pass share above the fail multiple", (2.0, 0.5), "refused")):
            with self.subTest(name):
                self.assertEqual(check.jitter_verdict(0.25, 0.23, 0.28, L, *ruling), want)
                if want == "refused":
                    self.assertIn("not below", check.jitter_refusal(0.25, 0.23, 0.28, L, *ruling))

    def test_rms_bounds(self):
        # 40 periods: 161 intervals, 157 degrees of freedom
        lo, hi = check.rms_bounds(1.0, 157, 0.95)
        self.assertAlmostEqual(hi, 1.10, delta=0.01)
        self.assertAlmostEqual(lo, 0.92, delta=0.01)
        with self.subTest("a confidence of 0.5 gives no width"):
            lo5, hi5 = check.rms_bounds(1.0, 157, 0.5)
            self.assertLess(hi5 - lo5, 0.01)

    def test_floor(self):
        with self.subTest("a floor of a tenth passes"):
            self.assertTrue(check.floor_ok(0.05, 0.5, 0.1)[0])
        with self.subTest("a floor of half the figure fails"):
            self.assertFalse(check.floor_ok(0.25, 0.5, 0.1)[0])
        with self.subTest("NaN fails"):
            self.assertFalse(check.floor_ok(float("nan"), 0.5, 0.1)[0])
        with self.subTest("a floor of 0 passes"):
            self.assertTrue(check.floor_ok(0.0, 0.5, 0.1)[0])
        with self.subTest("a negative floor fails"):
            self.assertFalse(check.floor_ok(-0.01, 0.5, 0.1)[0])

    def test_control(self):
        for name, args, want in (("on the model", (0.6, 0.569, 2.0), True),
                                 ("twice the model", (1.138, 0.569, 2.0), True),
                                 ("more than twice", (1.2, 0.569, 2.0), False),
                                 ("less than half", (0.25, 0.569, 2.0), False),
                                 ("NaN", (float("nan"), 0.569, 2.0), False)):
            with self.subTest(name):
                self.assertEqual(check.control_ok(*args)[0], want)

    def test_scaling(self):
        for name, args, want in (("twice for four times", (0.5, 1.0, 4.0, 0.1), True),
                                 ("1.05 times twice", (0.5, 1.05, 4.0, 0.1), True),
                                 ("0.95 times twice", (0.5, 0.95, 4.0, 0.1), True),
                                 ("0.85 times twice", (0.5, 0.85, 4.0, 0.1), False),
                                 ("1.15 times twice", (0.5, 1.15, 4.0, 0.1), False),
                                 ("four times for four times (not a square root)", (0.5, 2.0, 4.0, 0.1), False),
                                 ("unmoved", (0.5, 0.5, 4.0, 0.1), False),
                                 ("NaN", (0.5, float("nan"), 4.0, 0.1), False)):
            with self.subTest(name):
                self.assertEqual(check.scale_ok(*args)[0], want)

    def test_added_rms(self):
        self.assertAlmostEqual(check.added_rms(5.0, 3.0), 4.0)
        self.assertTrue(math.isnan(check.added_rms(3.0, 5.0)))


def pwl_sources(lines):
    """{node: (times in s, values in A)} of the gate's piecewise-linear noise sources, read back from their lines."""
    out = {}
    node = None
    for l in lines:
        if l.startswith("I"):
            node = l.split()[1]
            out[node] = []
        elif l.startswith("+ ") and l != "+ )":
            out[node] += l[2:].split()
    res = {}
    for node, words in out.items():
        t = [float(w[:-1]) * 1e-12 for w in words[0::2]]
        res[node] = (t, [float(w) for w in words[1::2]])
    return res


def ring_table_jitter(freq_ghz, swing=0.5, dt_ps=1.0, ns=8.0):
    n = int(ns * 1000 / dt_ps)
    t = [i * dt_ps * 1e-12 for i in range(n)]
    tab = {"time": t}
    for k in range(4):
        d = [swing * math.sin(2 * math.pi * (freq_ghz * 1e9 * x - k / 8.0)) for x in t]
        tab["v(p%d)" % k] = [0.6 + y / 2 for y in d]
        tab["v(n%d)" % k] = [0.6 - y / 2 for y in d]
    return tab


class NoiseDeck(unittest.TestCase):
    """The text of the .noise deck: what the control of check 8n cannot hold (the operating point the stage is
    analysed at, and which stage), and what it holds again (both outputs sensed)."""

    def deck(self, k):
        net = bench.Screened("* four stages\n", ["sa", "sb", "sc", "sd"])
        return bench.stage_noise_deck(net, 1.2, 0.5, "noise.txt", 1e6, 1e11, 10, test_stage=k).split("\n")

    def test_both_outputs_are_sensed(self):
        d = self.deck(2)
        self.assertEqual([l for l in d if l.startswith("noise ")], ["noise v(tsp,tsn) vtip dec 10 1e+06 1e+11"])
        self.assertIn("Hsp tsp 0 Vsp 1", d)
        self.assertIn("Hsn tsn 0 Vsn 1", d)

    def test_the_stage_analysed_is_the_one_asked(self):
        for k, name in enumerate(["sa", "sb", "sc", "sd"]):
            with self.subTest(stage=k):
                d = self.deck(k)
                self.assertEqual([l.split()[-1] for l in d if l.startswith("Xtest ")], [name])

    def test_inputs_and_outputs_are_held_at_that_stages_balance(self):
        p, n = bench.phase_nodes()
        for k in range(4):
            with self.subTest(stage=k):
                d = self.deck(k)
                in_p, in_n = (n[3], p[3]) if k == 0 else (p[k - 1], n[k - 1])
                for l in ("let vinp = v(%s)" % in_p, "let vinn = v(%s)" % in_n, "let voutp = v(%s)" % p[k],
                          "let voutn = v(%s)" % n[k], "alter vtip dc = $&vinp", "alter vtin dc = $&vinn",
                          "alter vtobp dc = $&voutp", "alter vtobn dc = $&voutn"):
                    self.assertIn(l, d)
                # the outputs are held by those sources, each output by its own
                self.assertIn("Vsp top tobp 0", d)
                self.assertIn("Vsn ton tobn 0", d)
                self.assertLess(d.index("op"), d.index("alter vtobp dc = $&voutp"))
                self.assertLess(d.index("alter vtobn dc = $&voutn"), [i for i, l in enumerate(d) if l.startswith("noise ")][0])

    def test_the_reference_stage(self):
        r = bench.reference_stage(50.0)
        body = [l for l in r.split("\n") if l and not l.startswith("*")]
        self.assertEqual(body[0], ".subckt %s inp inn outp outn vdd vss vctl" % bench.STAGE_NAME)
        self.assertEqual(sorted(body[1:3]), ["Rref_n vdd outn 50", "Rref_p vdd outp 50"])
        self.assertEqual(r.stages, [bench.STAGE_NAME] * 4)


BOLTZ = 1.380649e-23


class FakeSim(object):
    """Check 8's simulator for tests: it records every job and answers from a model. The ring's figure is
    sqrt(floor^2 + (ratio x hand model)^2), the hand model taken at the mean density a node of the job's sources;
    the reference stage reads ref_ratio times 2 x 4kT/R; ring stage k reads densities[k]."""
    SR, VSE, PER1, F_UNL = 6e9, 0.75, 800e-12, 2.5

    def __init__(self, densities, ratio=1.2, floor_s=0.01e-12, ref_ratio=1.0, scaled_gain=1.0):
        self.densities, self.ratio, self.floor_s, self.ref_ratio = densities, ratio, floor_s, ref_ratio
        self.scaled_gain = scaled_gain   # the known source of the scaled control acts this many times its density
        self.jobs = []

    def run(self, job):
        self.jobs.append(job)
        if job["kind"] == "noise":
            band = (0.25 * job["f_ring_hz"], 4 * job["f_ring_hz"])
            if job["name"] == "f1_noise_ref":
                t = job["corner"]["temperature_c"] + 273.15
                d = self.ref_ratio * 8 * BOLTZ * t / AUTH["jitter"]["noise_control"]["r_ohm"]
            else:
                d = self.densities[job["test_stage"]]
            return {"density": d, "at": {1e9: d}, "points": 13, "band": band}
        if job["kind"] == "sweep":
            return {"oscillates": True, "frequency_ghz": self.F_UNL}
        s_mean = sum(dens * len(nodes) * (self.scaled_gain if job.get("name") == "f1_jit_ctl_scaled" and tag == "known" else 1.0)
                     for tag, dens, nodes in job["sources"]) / 8.0
        var = self.floor_s ** 2 + self.ratio ** 2 * s_mean * self.VSE / (CAP ** 2 * self.SR ** 3)
        intervals = 4 * job["periods"] + 1
        return {"rms_s": math.sqrt(var), "intervals": intervals, "dof": intervals - 4, "slew_v_per_s": self.SR,
                "swing_se_v": self.VSE, "period_s": self.PER1}

    def many(self, jobs):
        return [self.run(j) for j in jobs]


LOAD = 100e-15
CAP = LOAD + LOAD * (1e-9 / FakeSim.F_UNL) / (FakeSim.PER1 - 1e-9 / FakeSim.F_UNL)   # C_self = load here: 200 fF
LINE_J = LINES["ring_adjacent_edge_random_ps_rms_line"]["5"]


def density_for(rms_ps, ratio=1.2):
    """The stage density (the difference's) at which FakeSim's ring has the figure rms_ps (floor aside)."""
    return 2 * (rms_ps * 1e-12) ** 2 * CAP ** 2 * FakeSim.SR ** 3 / (ratio ** 2 * FakeSim.VSE)


def run_check8(sim, stage_ks=(0,), auth=None):
    base = {"kit": None, "corner": {"process_section": "x", "supply_v": 1.2, "temperature_c": 125.0}, "netlist": "x",
            "vring": 1.2, "vctl": 0.5, "load_f": LOAD, "f_ring_ghz": 1.25, "seed": 1}
    ctx = {"base": base, "unloaded": {"kind": "sweep", "name": "f1_jit_unloaded"}, "load_f": LOAD, "line": LINE_J,
           "report": LINES["ring_adjacent_edge_report"]["5"], "ui_ps": 200.0, "stage_ks": list(stage_ks)}
    _, text = printed(check.check8, sim, AUTH if auth is None else auth, ctx)
    return text.splitlines()


def verdict_8(lines):
    v = [l for l in lines if l[7:].startswith("8   adjacent-edge")]
    return v[0] if len(v) == 1 else "none or several: %r" % (v,)


class Check8(unittest.TestCase):
    """Check 8's assembly, on FakeSim: what it sends to the simulator and how it judges what comes back."""

    def test_a_ring_well_under_half_the_line_passes(self):
        out = run_check8(FakeSim({0: density_for(0.2)}))
        self.assertTrue(verdict_8(out).startswith("PASS   8   adjacent-edge"), out)
        for part in ("8n ", "8a ", "8b ", "8c "):
            with self.subTest(part):
                self.assertTrue(any(l.startswith("PASS   " + part) for l in out), out)

    def test_the_stage_noise_goes_half_on_each_node(self):
        # each node half the difference's density, its own source on every one of the eight nodes
        d = density_for(0.2)
        sim = FakeSim({0: d})
        run_check8(sim)
        own = [j for j in sim.jobs if j.get("name") == "f1_jit_own"][0]
        self.assertEqual(len(own["sources"]), 1)
        tag, dens, nodes = own["sources"][0]
        self.assertAlmostEqual(dens / (d / 2), 1.0, places=12)
        self.assertEqual(sorted(nodes), sorted(sum(bench.phase_nodes(), [])))

    def test_distinct_stages_each_analysed_and_each_on_its_own_outputs(self):
        ds = {0: density_for(0.15), 1: density_for(0.2), 2: density_for(0.18), 3: density_for(0.22)}
        sim = FakeSim(ds)
        try:
            out = run_check8(sim, stage_ks=(0, 1, 2, 3))
        except Exception as exc:   # noqa: B902 (a failure of this test, not an error)
            self.fail("check 8 stopped on %r with four distinct stages" % (exc,))
        noise = [j["test_stage"] for j in sim.jobs if j["kind"] == "noise" and j["name"] != "f1_noise_ref"]
        self.assertEqual(noise, [0, 1, 2, 3])
        own = [j for j in sim.jobs if j.get("name") == "f1_jit_own"][0]
        got = sorted((tuple(nodes), dens) for _, dens, nodes in own["sources"])
        want = sorted((tuple(bench.stage_outputs(k)), ds[k] / 2) for k in range(4))
        self.assertEqual(got, want)
        self.assertTrue(verdict_8(out).startswith("PASS"), out)

    def test_the_known_source_is_sized_by_the_hand_model(self):
        sim = FakeSim({0: density_for(0.2)})
        run_check8(sim)
        want = (AUTH["jitter"]["control"]["move_in_lines"] * LINE_J * 1e-12) ** 2 * CAP ** 2 * FakeSim.SR ** 3 / FakeSim.VSE
        ctl = [j for j in sim.jobs if j.get("name") == "f1_jit_ctl"][0]
        known = [s for s in ctl["sources"] if s[0] == "known"]
        self.assertEqual(len(known), 1)
        self.assertAlmostEqual(known[0][1] / want, 1.0, places=9)
        self.assertEqual(sorted(known[0][2]), sorted(sum(bench.phase_nodes(), [])))
        with self.subTest("the scaled control at scale times the known density"):
            ctl2 = [j for j in sim.jobs if j.get("name") == "f1_jit_ctl_scaled"][0]
            k2 = [s for s in ctl2["sources"] if s[0] == "known"][0][1]
            self.assertAlmostEqual(k2 / (AUTH["jitter"]["control"]["scale"] * want), 1.0, places=9)

    def test_between_half_the_line_and_the_line_is_not_decided(self):
        # 0.4 ps against 0.569: the first revision passed it; judged against twice the line it would pass
        out = run_check8(FakeSim({0: density_for(0.4)}))
        v = verdict_8(out)
        self.assertTrue(v.startswith("FAIL   8   adjacent-edge"), v)
        self.assertIn("NOT DECIDED", v)

    def test_a_figure_just_under_half_the_line_is_not_passed_at_confidence_one_half(self):
        # 0.27 ps: under half the line (0.2845) by the estimate, over it by the 95 percent bound
        v = verdict_8(run_check8(FakeSim({0: density_for(0.27)})))
        self.assertIn("NOT DECIDED", v)
        self.assertFalse(v.startswith("PASS"))

    def test_above_twice_the_line_fails(self):
        v = verdict_8(run_check8(FakeSim({0: density_for(1.4)})))
        self.assertTrue(v.startswith("FAIL   8   adjacent-edge"), v)
        self.assertNotIn("NOT DECIDED", v)
        self.assertNotIn("NOT JUDGED", v)

    def test_a_failed_control_stops_the_judgement(self):
        for name, sim, part in (("8a: the conversion three times the model", FakeSim({0: density_for(0.2, 3.0)}, ratio=3.0), "8a "),
                                ("8c: a floor of half the figure", FakeSim({0: density_for(0.2)}, floor_s=0.12e-12), "8c "),
                                ("8n: the reference read at twice its density", FakeSim({0: density_for(0.2)}, ref_ratio=2.0), "8n "),
                                ("8n: the reference read at half its density", FakeSim({0: density_for(0.2)}, ref_ratio=0.5), "8n ")):
            with self.subTest(name):
                out = run_check8(sim)
                self.assertTrue(any(l.startswith("FAIL   " + part) for l in out), out)
                v = verdict_8(out)
                self.assertTrue(v.startswith("FAIL"), v)
                self.assertIn("NOT JUDGED", v)

    def test_a_failed_8b_stops_the_judgement(self):
        # the scaled control's source acts at twice its density: it moves the figure sqrt(2) x sqrt(scale) as far
        out = run_check8(FakeSim({0: density_for(0.2)}, scaled_gain=2.0))
        for part, word in (("8a ", "PASS   "), ("8c ", "PASS   "), ("8n ", "PASS   "), ("8b ", "FAIL   ")):
            with self.subTest(part):
                self.assertTrue(any(l.startswith(word + part) for l in out), out)
        v = verdict_8(out)
        self.assertTrue(v.startswith("FAIL"), v)
        self.assertIn("NOT JUDGED", v)

    def test_the_rulings_numbers_come_from_authority_json(self):
        # W16: a ring at 0.35 of the line passes at the file's pass_share of 0.5; at 0.2 it is not decided
        a = copy.deepcopy(AUTH)
        a["jitter"]["pass_share"] = 0.2
        v = verdict_8(run_check8(FakeSim({0: density_for(0.2)}), auth=a))
        self.assertIn("NOT DECIDED", v)
        # a fail_multiple of 1.01: a ring at 1.3 times the line fails, where at 2 it is not decided
        a = copy.deepcopy(AUTH)
        a["jitter"]["fail_multiple"] = 1.01
        v = verdict_8(run_check8(FakeSim({0: density_for(0.75)}), auth=a))
        self.assertTrue(v.startswith("FAIL") and "NOT DECIDED" not in v and "NOT JUDGED" not in v, v)

    def test_8n_factor_comes_from_authority_json(self):
        # W17: a reference read 1.05 times the hand figure passes 8n at the file's factor 1.1, fails at 1.02
        a = copy.deepcopy(AUTH)
        a["jitter"]["noise_control"]["factor"] = 1.02
        out = run_check8(FakeSim({0: density_for(0.2)}, ref_ratio=1.05), auth=a)
        self.assertTrue(any(l.startswith("FAIL   8n ") for l in out), out)
        self.assertIn("NOT JUDGED", verdict_8(out))
        out = run_check8(FakeSim({0: density_for(0.2)}, ref_ratio=1.05))
        self.assertTrue(any(l.startswith("PASS   8n ") for l in out), out)


def edit_lines(key, value):
    lines = copy.deepcopy(LINES)
    lines[key] = value
    return [w for k, w in check.line_faults(lines) if k == key]


def edit_auth(changes):
    a = copy.deepcopy(AUTH)
    for path, value in changes.items():
        parent = check.at_path(a, path.rsplit(".", 1)[0])
        parent[path.rsplit(".", 1)[1]] = value
    return check.authority_faults(a)


# Each authority value that decides a verdict: values just inside its guard and values outside it, on each side the
# guard has (zero and a negative for every value that must be above 0).
ABOVE_0 = ([1e-3, 7.5], [0, -1.0])
# guarded by check.supply_faults and check.netlist_faults (their own kinds), listed in the README with the numbers
SUPPLY_AND_NETLIST = ["supply_options.order", "supply_options.core_regulated.slow_v", "supply_options.core_regulated.fast_v",
                      "supply_options.core_regulated.also_reported_at_slow_v", "netlist.devices", "netlist.params",
                      "netlist.sky130A_devices", "netlist.sky130A_params", "netlist.device_nodes", "netlist.sky130A_device_nodes"]
AUTH_EDGES = {
    "control.sweep_points": ([3, 9], [2, 0, -3, 3.5, 13.0]),
    "oscillation.run_ns": ABOVE_0,
    "oscillation.settle_fraction": ([0.01, 0.99], [0, -0.5, 1, 1.5]),
    "oscillation.min_cycles": ([2], [1, 0, -2, 2.5, 2.0]),
    "oscillation.max_period_spread": ([1e-3, 0.2], [0, -0.02, 0.21, 1e9]),
    "oscillation.max_swing_growth": ([1e-3, 0.5], [0, -0.05, 0.51, 1e9]),
    "oscillation.time_step_ps": ([1e-3, 2], [0, -1.0, 2.01, 1e9]),
    "oscillation.max_step_factor": ([1, 5, 10], [0.99, 0, -5, 10.01, 1e9]),
    "oscillation.spice_timeout_s": ABOVE_0,
    "spacing.first_seed": ([1], [0, -1, 1.5]),
    "spacing.seeds_first_look": ([3], [2, 0, -3, 3.5, 10.0]),
    "spacing.seeds_second_look": ([3], [2, 0, -3, 3.5, 10.0]),
    "spacing.run_ns": ABOVE_0,
    "spacing.settle_fraction": ([0.01, 0.99], [0, -0.5, 1, 1.5]),
    "spacing.time_step_ps": ([1e-3, 2], [0, -1.0, 2.01, 1e9]),
    "spacing.max_step_factor": ([1, 5, 10], [0.99, 0, -5, 10.01, 1e9]),
    "spacing.tune_tolerance": ([1e-3, 0.1], [0, -0.02, 0.11, 1e9]),
    "spacing.tune_corrections": ([0, 2], [-1, 0.5, 2.0]),
    "spacing.confidence": ([0.9, 0.99], [0.89, 0.5, 0, -0.9, 1, 1.5]),
    "spacing.mismatch_acting_min_sd_turn": ABOVE_0,
    "jitter.periods": ([10], [9, 0, -40, 10.5, 40.0]),
    "jitter.settle_ns": ABOVE_0,
    "jitter.time_step_ps": ([1e-3, 2], [0, -1.0, 2.01, 1e9]),
    "jitter.noise_step_ps": ([1e-3, 10], [0, -1.0, 10.000001, 200.0]),
    "jitter.seed": ([1], [0, -1, 1.5, 1.0, True]),
    "jitter.confidence": ([0.9, 0.99], [0.89, 0.5, 0, -0.9, 1, 1.5]),
    "jitter.floor_share_max": ([0.01, 0.25], [0, -0.1, 0.26, 1, 1.5]),
    "jitter.control.move_in_lines": ([0.5, 1.0, 1e3], [0.49, 0, -1.0]),
    "jitter.quiet_periods": ([3], [2, 0, -10, 3.5, 3.0]),
    "jitter.max_step_factor": ([1, 5, 10], [0.99, 0, -5, 10.01, 1e9]),
    "jitter.stage_noise.f_lo_hz": ([1.0, 1e6], [0, -1e6]),
    "jitter.stage_noise.f_hi_hz": ([2e6, 1e12], [0, -1e11]),
    "jitter.stage_noise.points_per_decade": ([1, 10], [0, -10, 2.5, 10.0]),
    "jitter.stage_noise.white_from_f_ring": ([0.01, 0.25], [0, -0.25]),
    "jitter.stage_noise.white_to_f_ring": ([0.5, 4.0], [0, -4.0]),
    "jitter.control.model_factor": ([1.01, 2.0, 4], [1, 0, -2, 4.01, 1e9]),
    "jitter.control.scale": ([2, 4.0, 1e3], [1.99, 1, 0, -4]),
    "jitter.control.scale_tolerance": ([0.01, 0.3], [0, -0.1, 0.31, 1, 1.5]),
    "jitter.pass_share": ([0.01, 0.5], [0, -0.5, 0.51, 1, 1.01]),
    "jitter.fail_multiple": ([1, 2], [0.99, 0, -2]),
    "jitter.noise_control.r_ohm": ([1e-3, 50.0], [0, -50.0]),
    "jitter.noise_control.factor": ([1.01, 1.1, 1.5], [1, 0, -1.1, 1.51, 1e9]),
    "controls.doubling.tolerance": ([1e-3, 0.1, 0.5], [0, -0.1, 0.51, 1e9]),
    "controls.process_swap.min_rise": ([0.01, 0.05, 1e3], [0.0099, 0, -0.05, 1e-12]),
    "generator.profile_scale": ([1.01, 2.0], [1, 0, -2]),
    "generator.timeout_s": ABOVE_0,
    "generator.leftover_s": ABOVE_0,
    "generator.prediction_tolerance": ([0.01, 0.1], [0, -0.1, 0.11, 1, 1.5]),
    "proposed_pass_lines.min_swing_of_supply.value": ([0.2, 0.99], [0.19, 0, -0.5, 1, 1.5]),
    "supply_sensitivity.step_v": ABOVE_0,
    "phase_noise.offset_hz": ABOVE_0,
}


# The pairs that must be in order, typed here (README, "The gate's own lines"), not taken from check.AUTHORITY_ORDERED.
ORDERED_PAIRS = (("jitter.stage_noise.f_lo_hz", "jitter.stage_noise.f_hi_hz"),
                 ("jitter.stage_noise.white_from_f_ring", "jitter.stage_noise.white_to_f_ring"),
                 ("jitter.pass_share", "jitter.fail_multiple"))


def supply_faults_for(change):
    a = copy.deepcopy(AUTH)
    change(a["supply_options"])
    return check.authority_faults(a)


def netlist_faults_for(key, value):
    a = copy.deepcopy(AUTH)
    if value is ABSENT:
        del a["netlist"][key]
    else:
        a["netlist"][key] = value
    return [w for p, w in check.authority_faults(a) if p == "netlist." + key]


ABSENT = object()


def here_list(key):
    return list(AUTH["netlist"][key])


def readme_lines_list():
    """The dotted paths README.md lists as all of the gate's own lines (the paragraph 'These are all ...')."""
    import re
    with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
        text = f.read()
    start = text.index("These are all of the gate's own lines")
    end = text.index("Three pairs must be in order", start)
    found = re.findall(r"`([A-Za-z_0-9]+(?:\.[A-Za-z_0-9]+)+)`", text[start:end])
    return sorted(set(p for p in found if p.split(".")[0] in AUTH))   # not the names of tests or of the code


class Guards(unittest.TestCase):
    """Every guard on what the gate reads, tried on each side: values just inside it are taken, and values outside
    it (zero and a negative wherever a value must be above 0, and the far side where there is one) are refused by
    name."""

    def test_every_authority_value_has_its_cases(self):
        self.assertEqual(sorted(AUTH_EDGES), sorted(p for p, _ in check.AUTHORITY_NUMBERS))

    def test_the_readme_lists_every_one(self):
        listed = readme_lines_list()
        want = sorted([p for p, _ in check.AUTHORITY_NUMBERS] + SUPPLY_AND_NETLIST)
        self.assertEqual(listed, want)
        with io.open(os.path.join(GATE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        start = text.index("These are all of the gate's own lines")
        self.assertIn("`kit`", text[start:text.index("Three pairs must be in order", start)])   # a name with no dot

    def test_supply_options_on_each_side(self):
        def put(name, key, value):
            def f(so):
                if value is ABSENT:
                    del so[name][key]
                else:
                    so[name][key] = value
            return f
        core = "supply_options.core_regulated."
        cases = [
            ("slow_v just above 0", put("core_regulated", "slow_v", 1e-3), None),
            ("slow_v equal to fast_v", put("core_regulated", "slow_v", 1.0), None),
            ("slow_v absent", put("core_regulated", "slow_v", ABSENT), core + "slow_v"),
            ("slow_v 0", put("core_regulated", "slow_v", 0), core + "slow_v"),
            ("slow_v negative", put("core_regulated", "slow_v", -0.9), core + "slow_v"),
            ("slow_v as text", put("core_regulated", "slow_v", "0.9"), core + "slow_v"),
            ("slow_v true", put("core_regulated", "slow_v", True), core + "slow_v"),
            ("slow_v NaN", put("core_regulated", "slow_v", float("nan")), core + "slow_v"),
            ("slow_v above fast_v", put("core_regulated", "slow_v", 1.01), core + "slow_v"),
            ("fast_v at the most", put("core_regulated", "fast_v", 3.6), None),
            ("fast_v just above the most", put("core_regulated", "fast_v", 3.61), core + "fast_v"),
            ("fast_v absent", put("core_regulated", "fast_v", ABSENT), core + "fast_v"),
            ("fast_v 0", put("core_regulated", "fast_v", 0), core + "fast_v"),
            ("fast_v negative", put("core_regulated", "fast_v", -1.0), core + "fast_v"),
            ("fast_v as text", put("core_regulated", "fast_v", "1.0"), core + "fast_v"),
            ("also_reported_at_slow_v just above 0", put("core_regulated", "also_reported_at_slow_v", 1e-3), None),
            ("also_reported_at_slow_v at the most", put("core_regulated", "also_reported_at_slow_v", 3.6), None),
            ("also_reported_at_slow_v absent", put("core_regulated", "also_reported_at_slow_v", ABSENT), core + "also_reported_at_slow_v"),
            ("also_reported_at_slow_v 0", put("core_regulated", "also_reported_at_slow_v", 0), core + "also_reported_at_slow_v"),
            ("also_reported_at_slow_v negative", put("core_regulated", "also_reported_at_slow_v", -1.0), core + "also_reported_at_slow_v"),
            ("also_reported_at_slow_v above the most", put("core_regulated", "also_reported_at_slow_v", 3.61), core + "also_reported_at_slow_v"),
            ("also_reported_at_slow_v as text", put("core_regulated", "also_reported_at_slow_v", "1.0"), core + "also_reported_at_slow_v"),
            ("a standing absent", put("core_regulated", "standing", ABSENT), core + "standing"),
            ("a profile supply absent", put("io_regulated", "from_profile_supply", ""), "supply_options.io_regulated.from_profile_supply"),
            ("a profile supply and volts both", put("io_regulated", "slow_v", 1.2), "supply_options.io_regulated.slow_v"),
            ("a profile supply and fast_v both", put("io_regulated", "fast_v", 1.2), "supply_options.io_regulated.fast_v"),
            ("order without core_regulated", lambda so: so.__setitem__("order", ["io_regulated"]), "supply_options.order"),
            ("order exchanged", lambda so: so.__setitem__("order", ["io_regulated", "core_regulated"]), None),
            ("order absent", lambda so: so.__delitem__("order"), "supply_options.order"),
            ("order empty", lambda so: so.__setitem__("order", []), "supply_options.order"),
            ("order as text", lambda so: so.__setitem__("order", "core_regulated"), "supply_options.order"),
            ("order with a name twice", lambda so: so.__setitem__("order", ["core_regulated", "core_regulated"]), "supply_options.order"),
            ("order naming an option not there", lambda so: so.__setitem__("order", ["core_regulated", "nothing"]), "supply_options.nothing"),
        ]
        for name, change, path in cases:
            with self.subTest(name):
                faults = [p for p, _ in supply_faults_for(change)]
                if path is None:
                    self.assertEqual([p for p in faults if p.startswith("supply_options")], [])
                else:
                    self.assertIn(path, faults)

    def test_netlist_lists_on_each_side(self):
        for key in ("devices", "params", "sky130A_devices", "sky130A_params"):
            here = list(AUTH["netlist"][key])
            for name, value, ok in (("as it stands", here, True), ("one name more", here + ["extra_name"], True),
                                    ("one name", here[:1], True), ("absent", ABSENT, False), ("empty", [], False),
                                    ("a text", "w", False), ("a number in it", here + [1], False),
                                    ("a name twice", here + here[:1], False), ("a name with a space", here + ["a b"], False),
                                    ("a name with an equals sign", here + ["w=1"], False)):
                with self.subTest(key=key, case=name):
                    self.assertEqual(not netlist_faults_for(key, value), ok)
        for key in ("params", "sky130A_params"):
            for bad in ("as", "ad", "ps", "pd", "nrd", "nrs", "mm_ok", "rfmode", "pre_layout", "trise", "z1", "z2", "AS", "Rfmode"):
                with self.subTest(key=key, refused=bad):
                    self.assertTrue(netlist_faults_for(key, list(AUTH["netlist"][key]) + [bad]))

    def test_the_kit_on_each_side(self):
        for name, value, ok in (("as it stands", AUTH["kit"], True), ("another kit's name", "sky130A", True), ("absent", ABSENT, False),
                                ("empty", "", False), ("blank", "  ", False), ("a number", 130, False), ("null", None, False),
                                ("a list", ["ihp-sg13g2"], False)):
            with self.subTest(name):
                a = copy.deepcopy(AUTH)
                if value is ABSENT:
                    del a["kit"]
                else:
                    a["kit"] = value
                self.assertEqual([p for p, _ in check.authority_faults(a) if p == "kit"], [] if ok else ["kit"])

    def test_node_counts_on_each_side(self):
        for key, of in (("device_nodes", "devices"), ("sky130A_device_nodes", "sky130A_devices")):
            here = dict(AUTH["netlist"][key])
            one = sorted(here)[0]
            for name, value, where in (
                    ("as it stands", here, None), ("another number", dict(here, **{one: 5}), None), ("two nodes", dict(here, **{one: 2}), None),
                    ("absent", ABSENT, key), ("empty", {}, key), ("a list", sorted(here), key),
                    ("a device less", {k: v for k, v in here.items() if k != one}, key), ("a device more", dict(here, extra=4), key),
                    ("one node", dict(here, **{one: 1}), key + "." + one), ("0", dict(here, **{one: 0}), key + "." + one),
                    ("a negative", dict(here, **{one: -4}), key + "." + one), ("not whole", dict(here, **{one: 4.0}), key + "." + one),
                    ("true", dict(here, **{one: True}), key + "." + one), ("a text", dict(here, **{one: "4"}), key + "." + one)):
                with self.subTest(key=key, case=name):
                    a = copy.deepcopy(AUTH)
                    if value is ABSENT:
                        del a["netlist"][key]
                    else:
                        a["netlist"][key] = value
                    self.assertEqual([p for p, _ in check.authority_faults(a)], [] if where is None else ["netlist." + where])
            with self.subTest(key=key, case="a device list with no numbers for it"):
                self.assertTrue(any(p == "netlist." + key for p, _ in edit_auth({"netlist." + of: here_list(of) + ["extra"]})))

    def test_authority_values_on_each_side(self):
        for path, (oks, bads) in sorted(AUTH_EDGES.items()):
            for v in oks:
                with self.subTest(path=path, value=v, side="inside"):
                    self.assertEqual([w for p, w in edit_auth({path: v}) if p == path], [])
            for v in bads:
                with self.subTest(path=path, value=v, side="outside"):
                    self.assertTrue([w for p, w in edit_auth({path: v}) if p == path], (path, v))

    def test_pairs_exchanged_are_refused(self):
        with self.subTest(what="in order, as the file stands"):
            self.assertFalse(any("not below" in w for _, w in edit_auth({})))
        for low, high in ORDERED_PAIRS:
            a, b = check.at_path(AUTH, low), check.at_path(AUTH, high)
            if low == "jitter.pass_share":
                # exchanged, each would be outside its own range, a fault of its own. Equal is possible only at 1, which is
                # inside fail_multiple's range and above pass_share's (at most 0.5), so that fault stands beside this one
                cases = (("equal", {low: 1, high: 1}),)
            else:
                cases = (("exchanged", {low: b, high: a}), ("equal", {low: b, high: b}))
            for what, change in cases:
                with self.subTest(pair=low, what=what):
                    self.assertTrue(any(p == low and "not below" in w for p, w in edit_auth(change)))

    def test_tables_of_numbers_above_zero(self):
        for key in ("phase_spacing_ps_pp_at_ghz", "reported_lines_ghz"):
            good_k = sorted(LINES[key])[0]
            for name, table, ok in (("as it stands", copy.deepcopy(LINES[key]), True),
                                    ("an entry just above 0", {good_k: 1e-6}, True),
                                    ("an entry of 0", {good_k: 0}, False),
                                    ("a negative entry", {good_k: -1.0}, False),
                                    ("a key of 0", {"0": 1.0}, False),
                                    ("a negative key", {"-1.25": 1.0}, False),
                                    ("empty", {}, False)):
                with self.subTest(key=key, case=name):
                    self.assertEqual(not edit_lines(key, table), ok)

    def test_numbers_above_zero_inside_the_lines(self):
        rep = LINES["ring_adjacent_edge_report"]["5"]
        cases = [("schematic_line_ghz", 1e-3, True), ("schematic_line_ghz", 0, False), ("schematic_line_ghz", -1.9, False),
                 ("phase_spacing_turn_pp", 1e-6, True), ("phase_spacing_turn_pp", 0, False), ("phase_spacing_turn_pp", -0.0075, False),
                 ("interpolators_per_phase", 1, True), ("interpolators_per_phase", 0, False), ("interpolators_per_phase", -2, False),
                 ("ring_adjacent_edge_random_ps_rms_line", {"5": 1e-3}, True),
                 ("ring_adjacent_edge_random_ps_rms_line", {"5": 0}, False),
                 ("ring_adjacent_edge_random_ps_rms_line", {"5": -0.569}, False),
                 ("covers_band_at_fast_corner_ghz", [1e-3, 1.62], True),
                 ("covers_band_at_fast_corner_ghz", [0, 1.62], False),
                 ("covers_band_at_fast_corner_ghz", [-1.25, 1.62], False),
                 ("covers_band_at_fast_corner_ghz", [1.25, 0], False),
                 ("covers_band_at_fast_corner_ghz", [1.62, 1.25], False),
                 ("covers_band_at_fast_corner_ghz", [1.25, 1.25], False)]
        for k in ("assumed_ps_rms", "line_ps_rms", "line_ui_rms", "nothing_left_for_the_stage_ps_rms"):
            for v, ok in ((1e-3, True), (0, False), (-1.0, False)):
                r = dict(rep)
                r[k] = v
                cases.append(("ring_adjacent_edge_report", {"5": r}, ok))
        for key, value, ok in cases:
            with self.subTest(key=key, value=value):
                self.assertEqual(not edit_lines(key, value), ok)

    def test_the_rate_and_the_stand_in_on_each_side(self):
        k = check.rate_5(TARGETS)[0]
        cases = [(("stand_ins", "interpolator_load", "range"), [1e-3, 2.0], True),
                 (("stand_ins", "interpolator_load", "range"), [0, 2.0], False),
                 (("stand_ins", "interpolator_load", "range"), [-1.0, 2.0], False),
                 (("stand_ins", "interpolator_load", "range"), [2.0, 1.0], False),
                 (("rates", k, "divider"), 1, True), (("rates", k, "divider"), 0, False), (("rates", k, "divider"), -2, False),
                 (("rates", k, "ui_ps"), 1e-3, True), (("rates", k, "ui_ps"), 0, False), (("rates", k, "ui_ps"), -200.0, False)]
        for path, value, ok in cases:
            with self.subTest(path=".".join(path), value=value):
                t = copy.deepcopy(TARGETS)
                d = t
                for p in path[:-1]:
                    d = d[p]
                d[path[-1]] = value
                self.assertEqual(not check.other_faults(t), ok)


class Endings(unittest.TestCase):
    """A run that asks for no check ends as the README says: --help on a line of its own saying no verdict; an unknown
    option, an unknown --only name and a bad --jobs, on GATE F1: NOT PASSED; nothing on standard error. (An --only that
    names nothing: test_round4.OnlyNothing.)"""

    def gate(self, *args):
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py")] + list(args),
                           cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        return p.returncode, p.stdout.decode("utf-8", "replace").splitlines(), p.stderr

    def test_help(self):
        code, out, err = self.gate("--help")
        self.assertEqual((code, err), (0, b""))
        self.assertEqual(out[-1], "GATE F1: no run (--help), no verdict")

    def test_an_unknown_part(self):
        code, out, err = self.gate("--profile", "profiles/ihp-sg13g2.json",
                                   "--generator", "cells/ring/gate/stubs/pass_ring.py", "--only", "nothing_of_the_kind",
                                   "--work", os.path.join(tempfile.mkdtemp(), "w"))
        self.assertEqual((code, err), (2, b""))
        self.assertEqual(out[-1], "GATE F1: NOT PASSED")
        self.assertTrue(any("--only takes" in l for l in out), out)
        self.assertFalse(any("stopped on an error" in l for l in out), out)

    def test_an_unknown_option_and_a_value_of_the_wrong_kind(self):
        for args, word in ((["--reach-only"], "unrecognized arguments"), (["--jobs", "two"], "--jobs"), (["--line-ghz"], "--line-ghz")):
            with self.subTest(args=args):
                code, out, err = self.gate(*args)
                self.assertEqual((code, err), (2, b""))
                self.assertEqual(out[-1], "GATE F1: NOT PASSED")
                self.assertEqual(len(out), 2)
                self.assertTrue(out[0].startswith("gate F1: ") and word in out[0], out)

    def test_no_jobs(self):
        code, out, err = self.gate("--profile", "profiles/ihp-sg13g2.json",
                                   "--generator", "cells/ring/gate/stubs/pass_ring.py", "--jobs", "0",
                                   "--work", os.path.join(tempfile.mkdtemp(), "w"))
        self.assertEqual((code, err), (2, b""))
        self.assertEqual(out[-1], "GATE F1: NOT PASSED")
        self.assertEqual(out[-2], "gate F1: --jobs must be 1 or more")

    def test_a_part_run(self):
        code, out, err = self.gate("--profile", "profiles/ihp-sg13g2.json",
                                   "--generator", "cells/ring/gate/stubs/pass_ring.py", "--only", "generator",
                                   "--work", os.path.join(tempfile.mkdtemp(), "w"))
        self.assertEqual((code, err), (3, b""))
        self.assertEqual(out[-1], "GATE F1: part run (--only generator), no verdict")


class Mark(unittest.TestCase):
    def test_a_run_at_a_given_line_marks_every_line(self):
        # the gate itself, at a line that is not F1's: every line it prints carries the mark, the verdict included
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"),
                            "--profile", "profiles/ihp-sg13g2.json",
                            "--generator", "cells/ring/gate/stubs/pass_ring.py", "--line-ghz", "1.5",
                            "--only", "generator", "--work", os.path.join(tempfile.mkdtemp(), "w")],
                           cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        out = p.stdout.decode("utf-8", "replace").splitlines()
        self.assertEqual(p.stderr, b"")
        self.assertGreater(len(out), 5)
        unmarked = [l for l in out if not l.startswith("GIVEN LINE 1.5 GHZ, NOT F1'S: ")]
        self.assertEqual(unmarked, [])
        self.assertTrue(any("PASS   5a" in l for l in out), out)


if __name__ == "__main__":
    unittest.main()
