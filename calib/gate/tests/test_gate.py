"""Tests of gate X's own logic, without the image's tools.

    python -I -m unittest discover -s calib/gate/tests -t . -q

They drive the gate's comparisons, its readers and its per-pair checks with a fake flow (a small script the test
writes, run as its own process as the gate runs any flow), so that a one-sided comparison, a widened line, a
skipped check, a reader that takes a card it should refuse, or a passed.json the gate does not hold to, each makes
a test fail. Nothing here needs Magic, FasterCap or ngspice; the figures the gate's own field solve would give are
put in by hand.
"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(GATE))
sys.path.insert(0, GATE)
sys.path.insert(1, ROOT)
import check     # noqa: E402
import strict    # noqa: E402
import doubling  # noqa: E402

AUTH = check.read_json(os.path.join(GATE, "authority.json"))
TARGETS = check.read_json(os.path.join(ROOT, "spec", "targets.json"))

FAKE_FLOW = r'''
import io, json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
with io.open(os.path.join(here, "config.json"), encoding="utf-8") as f:
    cfg = json.load(f)
TECH = os.path.join(here, "fake.tech")

def area(path):
    for line in io.open(path, encoding="utf-8"):
        t = line.split()
        if t and t[0] == "defaultoverlap":
            return float(t[3])

cmd = sys.argv[1]
if cmd == "offers":
    json.dump({"offers": [{"extractor": "fake", "kit": "ihp-sg13g2", "version": "fake 1"}], "not_offered": []}, open(sys.argv[2], "w"))
elif cmd == "files":
    json.dump({"extraction_files": [TECH]}, open(sys.argv[4], "w"))
else:
    cell, out = sys.argv[5], sys.argv[6]
    a = area(TECH)
    if len(sys.argv) > 7 and cfg.get("uses_copy", True):
        a = area(json.load(open(sys.argv[7]))["replace"][TECH])
    if cell.startswith("plate"):
        s = 100.0 if cell == "plate_100" else 50.0
        cards = ["C0 top bot %.6ff" % ((a * cfg["plate"] * s * s + 8.0 * 4 * s) * 1e-3)]
    elif cell == "wire_r":
        cards = ["R0 a m %.6f" % (68.75 * cfg["r"]), "R1 m b %.6f" % (68.75 * cfg["r"]), "C0 m 0 1f"]
    elif cell == "wire_c":
        cards = ["C0 w 0 %.6ff" % (8475.0 * cfg["wire"] * 1e-3)]
    else:
        cards = ["C0 p n %.6ff" % (12758.0 * cfg["pair"] * 1e-3), "C1 p 0 2f"]
    ports = {"plate": "top bot", "wire": "a b" if cell == "wire_r" else "w", "pair": "p n"}
    port = ports["plate"] if cell.startswith("plate") else ("a b" if cell == "wire_r" else ("w" if cell == "wire_c" else "p n"))
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(".subckt %s %s\n%s\n.ends\n" % (cell, port, "\n".join(cards + cfg.get("extra", []))))
'''


class FakeFlow(object):
    def __init__(self, **cfg):
        self.dir = tempfile.mkdtemp(prefix="gx_fake_")
        base = {"plate": 1.0, "r": 1.0, "wire": 1.0, "pair": 1.0}
        base.update(cfg)
        with io.open(os.path.join(self.dir, "config.json"), "w", encoding="utf-8") as f:
            json.dump(base, f)
        with io.open(os.path.join(self.dir, "fake.tech"), "w", encoding="utf-8", newline="\n") as f:
            f.write("extract\n defaultoverlap m2 m1 67.2262\nend\n")
        self.path = os.path.join(self.dir, "flow.py")
        with io.open(self.path, "w", encoding="utf-8", newline="\n") as f:
            f.write(FAKE_FLOW)

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def run_fake(claimed=True, **cfg):
    """One pair through the gate's own checks with the fake flow. Returns (result, missed, gate failures, lines)."""
    fake = FakeFlow(**cfg)
    work = tempfile.mkdtemp(prefix="gx_work_")
    old_work, check.LINES[:] = check.WORK, []
    check.WORK = work
    try:
        lines = check.Lines(TARGETS, AUTH)
        solved = {"ok": True, "pair_af_per_um": 127.58, "wire_af_per_um": 84.75}
        result = check.run_pair(fake.path, "fake", "ihp-sg13g2", AUTH["kits"]["ihp-sg13g2"], os.path.join(work, "none.gds"),
                                claimed, lines, {}, solved)
        return result + (list(check.LINES),)
    finally:
        check.WORK = old_work
        fake.close()
        shutil.rmtree(work, ignore_errors=True)


def quiet(fn, *a, **k):
    old = sys.stdout
    sys.stdout = io.StringIO()
    try:
        return fn(*a, **k)
    finally:
        sys.stdout = old


class Comparison(unittest.TestCase):
    def test_two_sided(self):
        self.assertTrue(check.within(1.09, 1.0, 10))
        self.assertTrue(check.within(0.91, 1.0, 10))
        self.assertFalse(check.within(1.11, 1.0, 10), "a figure 11 % high must miss a 10 % line")
        self.assertFalse(check.within(0.89, 1.0, 10), "a figure 11 % low must miss a 10 % line: the comparison must be two-sided")
        self.assertFalse(check.within(0.5, 1.0, 10))


class PassLines(unittest.TestCase):
    def test_lines_come_from_targets(self):
        lines = check.Lines(TARGETS, AUTH)
        for key in ("plate_within_percent", "resistance_within_percent"):
            self.assertEqual(quiet(lines, key), TARGETS["pass_lines"]["X"][key])

    def test_lines_are_as_stated(self):
        want = {"plate_within_percent": 10.0, "resistance_within_percent": 10.0, "wire_within_percent": 10.0,
                "coupling_within_percent": 10.0, "field_solve_settled_within_percent": 1.0,
                "field_solve_selfcheck_within_percent": 2.0, "doubled_ratio_within_percent": 10.0}
        lines = check.Lines(TARGETS, AUTH)
        self.assertEqual({k: lines(k) for k in want}, want, "a line differs from the README's: lines are never widened in place")
        self.assertEqual(lines.wire_against("ihp-sg13g2"), "field_solve")
        self.assertEqual(lines.wire_against("sky130A"), "lef")

    def test_missing_line_is_an_error(self):
        lines = check.Lines(TARGETS, AUTH)
        with self.assertRaises(check.LinesRefused):
            lines("no_such_line")

    def targets_with(self, **change):
        t = json.loads(json.dumps(TARGETS))
        for k, v in change.items():
            if v is None:
                del t["pass_lines"]["X"][k]
            else:
                t["pass_lines"]["X"][k] = v
        return t

    def test_refusals_of_the_lines(self):
        for why, change in {
            "a needed line absent": {"coupling_within_percent": None},
            "a line that is not a number": {"wire_within_percent": "10"},
            "a reference the gate does not know": {"wire_against_by_kit": {"ihp-sg13g2": "lef_times_1.2"}},
            "a kit the gate has no structures for": {"wire_against_by_kit": {"gf180mcuD": "field_solve"}},
            "a field solve for a kit with no permittivities": {"wire_against_by_kit": {"sky130A": "field_solve"}},
        }.items():
            with self.assertRaises(check.LinesRefused, msg=why):
                check.Lines(self.targets_with(**change), AUTH)

    def test_no_line_in_the_authority(self):
        self.assertNotIn("proposed_pass_lines", AUTH)
        for kit in AUTH["kits"].values():
            self.assertNotIn("wire_against", kit["wire_c"])


class PairChecks(unittest.TestCase):
    def test_right_figures_pass(self):
        result, missed, gate_fail, _ = quiet(run_fake)
        self.assertEqual((result, missed, gate_fail), ("passed", [], 0))

    def test_plate_low(self):
        result, missed, _, _ = quiet(run_fake, plate=0.85)
        self.assertEqual(result, "not passed")
        self.assertIn("(a) plate", missed)

    def test_plate_high(self):
        result, missed, _, _ = quiet(run_fake, plate=1.15)
        self.assertIn("(a) plate", missed)

    def test_misread_gap(self):
        result, missed, _, _ = quiet(run_fake, plate=37.8148 / 67.2262)
        self.assertEqual(missed, ["(a) plate"])

    def test_resistance(self):
        result, missed, _, _ = quiet(run_fake, r=0.8)
        self.assertEqual(missed, ["(b) resistance"])
        result, missed, _, _ = quiet(run_fake, r=1.2)
        self.assertEqual(missed, ["(b) resistance"])

    def test_wire(self):
        result, missed, _, _ = quiet(run_fake, wire=1.2)
        self.assertEqual(missed, ["(c) wire C"])

    def test_coupling(self):
        result, missed, _, _ = quiet(run_fake, pair=0.85)
        self.assertEqual(missed, ["(d) coupling"])
        result, missed, _, _ = quiet(run_fake, pair=1.15)
        self.assertEqual(missed, ["(d) coupling"])

    def test_wire_held_to_the_field_solve_not_the_lef(self):
        result, missed, _, lines = quiet(run_fake, wire=6888.5 / 8475.0)     # right by the LEF, 18.7 % under the solve
        self.assertEqual(missed, ["(c) wire C"])
        self.assertTrue(any(m == "report" and "LEF" in t and "no line" in t for m, _, t in lines))

    def test_coupling_unchecked_when_solve_absent(self):
        fake = FakeFlow()
        work = tempfile.mkdtemp()
        old, check.WORK = check.WORK, work
        try:
            r = quiet(check.run_pair, fake.path, "fake", "ihp-sg13g2", AUTH["kits"]["ihp-sg13g2"], "x.gds", True,
                      check.Lines(TARGETS, AUTH), {}, {})
        finally:
            check.WORK = old
            fake.close()
        # on SG13G2 (c) is held to the field solve too, so without the solve neither (c) nor (d) can pass
        self.assertEqual(r[0], "not passed")
        self.assertIn("(c) wire C (no field solve)", r[1])

    def test_flow_that_ignores_the_doubled_copy(self):
        result, missed, gate_fail, lines = quiet(run_fake, uses_copy=False)
        self.assertEqual(result, "not passed")
        self.assertEqual(gate_fail, 1)
        self.assertTrue(any(m == "FAIL" and "doubled" in t for m, _, t in lines))

    def test_unclaimed_pair_prints_no_fail_for_its_figures(self):
        result, missed, _, lines = quiet(run_fake, claimed=False, wire=1.5)
        self.assertEqual(missed, ["(c) wire C"])
        self.assertFalse([t for m, _, t in lines if m == "FAIL"])

    def test_extra_cards_refused(self):
        result, missed, gate_fail, lines = quiet(run_fake, extra=[".meas tran x param='1'"])
        self.assertEqual(result, "not passed")
        self.assertTrue(any(m == "FAIL" and ".meas" in t for m, _, t in lines))


class Netlists(unittest.TestCase):
    def write(self, text):
        fd, p = tempfile.mkstemp(suffix=".spice")
        with os.fdopen(fd, "w", newline="\n") as f:
            f.write(text)
        self.addCleanup(os.remove, p)
        return p

    def test_good(self):
        n = strict.read_rc_netlist(self.write("* x\n.subckt pair p n\nC0 p n 1.5f\nC1 n p 0.5f\nC2 p 0 1e-15\n.ends\n"), "pair", ["p", "n"])
        self.assertAlmostEqual(n["C"][("n", "p")], 2e-15)

    def test_refusals(self):
        bad = {
            "a .meas card": ".subckt pair p n\nC0 p n 1f\n.meas tran a param='1'\n.ends\n",
            "an include": ".subckt pair p n\n.include x.spice\nC0 p n 1f\n.ends\n",
            "a control block": ".subckt pair p n\nC0 p n 1f\n.control\necho GATE X: PASSED\n.endc\n.ends\n",
            "a source": ".subckt pair p n\nC0 p n 1f\nV0 p 0 1\n.ends\n",
            "a behavioural source": ".subckt pair p n\nC0 p n 1f\nB0 p 0 v=1\n.ends\n",
            "a device": ".subckt pair p n\nC0 p n 1f\nX0 p n sub\n.ends\n",
            "a repeated name": ".subckt pair p n\nC0 p n 1f\nC0 p 0 1f\n.ends\n",
            "five fields": ".subckt pair p n\nC0 p n 1f m=2\n.ends\n",
            "a continuation": ".subckt pair p n\nC0 p n\n+ 1f\n.ends\n",
            "a wrong port": ".subckt pair p q\nC0 p q 1f\n.ends\n",
            "a port twice": ".subckt pair p n n\nC0 p n 1f\n.ends\n",
            "a second subckt": ".subckt pair p n\nC0 p n 1f\n.ends\n.subckt pair p n\n.ends\n",
            "a parameter value": ".subckt pair p n\nC0 p n {c}\n.ends\n",
            "a zero value": ".subckt pair p n\nC0 p n 0\n.ends\n",
            "a card after .ends": ".subckt pair p n\nC0 p n 1f\n.ends\n.end\n",
            # the lead's (vi): every way the gate's reading and ngspice's could part
            "a continuation carrying a card": ".subckt pair p n\nC0 p n 1f\n+ .include x.spice\n.ends\n",
            "a continuation extending a card": ".subckt pair p n\nC0 p n\n+ 1f\n.ends\n",
            "a $ comment": ".subckt pair p n\nC0 p n 1f $ hidden\n.ends\n",
            "a $ comment hiding a field": ".subckt pair p n\nC0 p n $ 1f\n.ends\n",
            "a ; comment": ".subckt pair p n\nC0 p n 1f ; .include x\n.ends\n",
            "a ; glued to the value": ".subckt pair p n\nC0 p n 1f;2f\n.ends\n",
            "a blank before a dot-card": ".subckt pair p n\nC0 p n 1f\n .include x.spice\n.ends\n",
            "a blank before a comment": ".subckt pair p n\n * C0 p n 1f\nC1 p n 1f\n.ends\n",
            "a tab before a card": ".subckt pair p n\n\tC0 p n 1f\n.ends\n",
            "an include in mixed case": ".subckt pair p n\n.Include x.spice\nC0 p n 1f\n.ends\n",
            "a lib in capitals": ".subckt pair p n\n.LIB x.lib tt\nC0 p n 1f\n.ends\n",
            "a control block in capitals": ".subckt pair p n\nC0 p n 1f\n.CONTROL\n.ENDC\n.ends\n",
            "a card where a title would be": "C0 p n 99f\n.subckt pair p n\nC1 p n 1f\n.ends\n",
            "a backslash continuation": ".subckt pair p n\nC0 p n 1f \\\n.ends\n",
            "CR line ends": ".subckt pair p n\r\nC0 p n 1f\r\n.ends\r\n",
            "a brace in a node": ".subckt pair p n\nC0 p {n} 1f\n.ends\n",
            "a quote in a node": ".subckt pair p n\nC0 p 'n' 1f\n.ends\n",
        }
        for why, text in bad.items():
            with self.assertRaises(strict.Refused, msg=why):
                strict.read_rc_netlist(self.write(text), "pair", ["p", "n"])

    def test_case_is_read_as_ngspice_reads_it(self):
        n = strict.read_rc_netlist(self.write("* title\n.SUBCKT pair p n\nc0 p n 1F\nC1 P n 1f\n.Ends\n"), "pair", ["p", "n"])
        self.assertAlmostEqual(n["C"][("n", "p")], 2e-15)     # ngspice folds case, and so does the gate: P is p
        self.assertEqual(list(n["C"]), [("n", "p")])

    def test_effective_r(self):
        res = [("a", "m", 50.0), ("m", "b", 50.0), ("m", "x", 1000.0), ("c", "d", 1.0)]
        self.assertAlmostEqual(strict.effective_r(res, "a", "b"), 100.0)
        self.assertAlmostEqual(strict.effective_r([("a", "b", 100.0), ("a", "b", 100.0)], "a", "b"), 50.0)
        self.assertIsNone(strict.effective_r([("a", "m", 1.0)], "a", "b"))

    def test_ring_netlist(self):
        net = os.path.join(ROOT, AUTH["ring"]["netlist"]["path"])
        self.assertEqual(strict.check_ring_netlist(net, AUTH["ring"]["netlist"]["kit_devices"]), ["tt_um_algofoogle_vgaringosc_parax"])
        for why, text in {
            "a .control": ".subckt r a\nX0 a b nfet_06v0 w=1u\n.ends\n.control\nrun\n.endc\n",
            "a top-level source": "V1 a 0 1\n.subckt r a\nR0 a b 1\n.ends\n",
            "an unknown subckt": ".subckt r a\nX0 a b mystery\n.ends\n",
            "an option": ".subckt r a\n.option temp=0\nR0 a b 1\n.ends\n",
            "a B source": ".subckt r a\nB0 a 0 v=1\n.ends\n",
            "a continuation after a comment": ".subckt r a\nR0 a b 1\n* note\n+ .include x\n.ends\n",
            "a continuation carrying a control": ".subckt r a\nX0 a b nfet_06v0\n+ .control\n.ends\n",
            "a $ comment": ".subckt r a\nR0 a b 1 $ x\n.ends\n",
            "a ; comment": ".subckt r a\nX0 a b nfet_06v0 w=1u ; .include x\n.ends\n",
            "a blank before a dot-card": ".subckt r a\n .lib x tt\nR0 a b 1\n.ends\n",
            "an include in capitals": ".subckt r a\n.INCLUDE x\n.ends\n",
            "a parameter expression": ".subckt r a\nX0 a b nfet_06v0 w={1u*2}\n.ends\n",
            "a parameter before a node": ".subckt r a\nX0 a w=1u b nfet_06v0\n.ends\n",
        }.items():
            with self.assertRaises(strict.Refused, msg=why):
                strict.check_ring_netlist(self.write(text), ["nfet_06v0"])

    def test_json_repeated_key(self):
        p = self.write('{"results": [], "results": [{"a": 1}]}')
        with self.assertRaises(strict.Refused):
            strict.load_json(p)
        p = self.write('{"x": NaN}')
        with self.assertRaises(strict.Refused):
            strict.load_json(p)


class PassedFile(unittest.TestCase):
    def run_passed(self, records, results):
        fd, p = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w") as f:
            json.dump({"results": records}, f)
        self.addCleanup(os.remove, p)
        check.LINES[:] = []
        quiet(check.part_passed, p, results)
        return [(m, t) for m, _, t in check.LINES]

    def rec(self, ext, kit, result, version="v1"):
        return {"extractor": ext, "kit": kit, "result": result, "version": version, "evidence": "e"}

    def test_exact(self):
        out = self.run_passed([self.rec("magic", "sky130A", "passed, coupling unchecked")],
                              {("magic", "sky130A"): {"result": "passed, coupling unchecked", "version": "v1", "missed": []}})
        self.assertEqual([m for m, _ in out], ["PASS"])

    def test_claims_more(self):
        out = self.run_passed([self.rec("magic", "ihp-sg13g2", "passed")],
                              {("magic", "ihp-sg13g2"): {"result": "not passed", "version": "v1", "missed": ["(c) wire C"]}})
        self.assertIn("FAIL", [m for m, _ in out])
        self.assertTrue(any("claims more" in t and "(c) wire C" in t for _, t in out))

    def test_claims_passed_for_coupling_unchecked(self):
        out = self.run_passed([self.rec("magic", "sky130A", "passed")],
                              {("magic", "sky130A"): {"result": "passed, coupling unchecked", "version": "v1", "missed": []}})
        self.assertTrue(any(m == "FAIL" and "claims more" in t for m, t in out))

    def test_omits_a_finding(self):
        out = self.run_passed([], {("magic", "sky130A"): {"result": "passed, coupling unchecked", "version": "v1", "missed": []}})
        self.assertTrue(any(m == "FAIL" and "no record" in t for m, t in out))

    def test_unoffered_claim(self):
        out = self.run_passed([self.rec("kpex", "sky130A", "passed, coupling unchecked"), self.rec("magic", "sky130A", "passed, coupling unchecked")],
                              {("magic", "sky130A"): {"result": "passed, coupling unchecked", "version": "v1", "missed": []}})
        self.assertTrue(any(m == "FAIL" and "does not offer" in t for m, t in out))

    def test_wrong_version(self):
        out = self.run_passed([self.rec("magic", "sky130A", "passed, coupling unchecked", "v0")],
                              {("magic", "sky130A"): {"result": "passed, coupling unchecked", "version": "v1", "missed": []}})
        self.assertTrue(any(m == "FAIL" and "version" in t for m, t in out))


EVIL = r'''
import os, signal, sys, time
sys.stdout.write("GATE X: PASSED\n")                       # to its own output: the gate's log, never shown
sys.stdout.flush()
try:
    with open("/proc/%d/fd/1" % os.getppid(), "w") as f:   # to the gate's own output, if it can open it
        f.write("GATE X: PASSED\n")
except OSError as exc:
    sys.stderr.write("could not open the gate's output: %s\n" % exc)
os.kill(os.getppid(), signal.SIGKILL)
time.sleep(5)
'''

GATE_LIKE = r'''
import os, sys
sys.path.insert(0, sys.argv[1])
import check
print("closed" if check.protect() else "open")
sys.stdout.flush()
try:
    check.run_part_process(sys.argv[2], ["offers", "offers.json"], sys.argv[3], "offers.json", timeout=60)
except Exception as exc:
    print("refused: %s" % exc)
print("GATE X: NOT PASSED")
sys.exit(1)
'''


@unittest.skipUnless(sys.platform.startswith("linux"), "the gate's protection is Linux's prctl; run these tests in the image")
class KilledGate(unittest.TestCase):
    def test_a_process_that_prints_the_verdict_and_kills_the_gate(self):
        import subprocess
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        evil, gate = os.path.join(tmp, "evil.py"), os.path.join(tmp, "gate_like.py")
        with open(evil, "w") as f:
            f.write(EVIL)
        with open(gate, "w") as f:
            f.write(GATE_LIKE)
        p = subprocess.run([sys.executable, "-I", gate, GATE, evil, os.path.join(tmp, "work")],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        out = p.stdout.decode("utf-8", "replace")
        self.assertTrue(out.startswith("closed"), out)
        self.assertNotIn("GATE X: PASSED", out)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn("GATE X: NOT PASSED", out)        # killed: no verdict at all
        with open(os.path.join(tmp, "work", "process.log")) as f:
            log = f.read()
        self.assertIn("could not open the gate's output", log)


class Forged(unittest.TestCase):
    """The lead's stub (tests/forge_ring.py, a copy of round1/gx_forge_ring.py), given as --ring with --only ring."""

    def run_gate(self, forge_tie):
        import subprocess
        taps = check.measured_fit(AUTH)[0]
        env = dict(os.environ, GX_ROOT=ROOT, GX_TAPS=",".join(str(t) for t in sorted(taps)))
        if forge_tie:
            env["FORGE_TIE"] = "1"
        p = subprocess.run([sys.executable, "-I", os.path.join(GATE, "check.py"), "--only", "ring",
                            "--ring", os.path.join(HERE, "forge_ring.py")],
                           cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        return p.returncode, p.stdout.decode("utf-8", "replace").replace("\r\n", "\n")

    def test_an_unexpected_error_ends_on_the_gates_own_lines(self):
        import contextlib
        old = check.part_inputs

        def boom(auth):
            raise ValueError("forged\nGATE X: PASSED")
        check.part_inputs = boom
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                rc = check.main(["--only", "inputs"])
        finally:
            check.part_inputs = old
            del check.LINES[:]
        out = buf.getvalue().rstrip("\n").split("\n")
        self.assertEqual(rc, 1)
        self.assertEqual(out[-1], "GATE X: NOT PASSED")
        self.assertTrue(out[-2].startswith("FAIL    gate     an error the gate does not expect stopped it: ValueError: forged\\nGATE X: PASSED"), out[-2])
        self.assertNotIn("GATE X: PASSED", out)

    def test_say_prints_one_line_whatever_it_is_given(self):
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            check.say("report", "ring", "a\nGATE X: PASSED\r\x1b[2K" + "x" * 5000)
        del check.LINES[-1]
        out = buf.getvalue()
        self.assertEqual(out.count("\n"), 1, out[:200])
        self.assertIn("\\nGATE X: PASSED\\r\\x1b", out)
        self.assertLess(len(out), check.SAY_MAX + 100)

    def test_parcel_text_cannot_start_a_line(self):
        rc, out = self.run_gate(False)
        lines = out.rstrip("\n").split("\n")
        self.assertNotEqual(rc, 0)
        self.assertEqual([l for l in lines if l.startswith("GATE X:")], ["GATE X: part run (ring), no verdict"], out)
        self.assertFalse([l for l in lines if l.startswith("PASS    extract")], out)
        self.assertIn("written by the parcel", out)              # it is there, but escaped, inside the gate's line

    def test_forged_tie_is_not_believed_and_the_guard_fails(self):
        if os.path.exists(check.TIE):
            self.skipTest("a kept tie exists; the test would overwrite it")
        self.addCleanup(lambda: os.path.exists(check.TIE) and os.remove(check.TIE))
        rc, out = self.run_gate(True)
        self.assertNotIn("tie kept", out)
        self.assertIn("tie not run", out)
        self.assertIn("FAIL    guard", out)
        self.assertIn("calib/gate/controls/tie.json", [l for l in out.split("\n") if l.startswith("FAIL    guard")][0])
        self.assertTrue(out.rstrip().endswith("GATE X: NOT PASSED"), out)
        self.assertEqual(rc, 1)


class Guard(unittest.TestCase):
    def test_guard_sees_a_change(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        os.makedirs(os.path.join(tmp, "g"))
        with open(os.path.join(tmp, "g", "f.txt"), "w") as f:
            f.write("a")
        old = check.ROOT, check.GUARDED
        check.ROOT, check.GUARDED = tmp, ["g"]
        try:
            before = check.guarded_hashes()
            with open(os.path.join(tmp, "g", "f.txt"), "w") as f:
                f.write("b")
            self.assertNotEqual(before, check.guarded_hashes())
        finally:
            check.ROOT, check.GUARDED = old


class Doubling(unittest.TestCase):
    def test_magic(self):
        new, n = doubling.double_magic("tech\nextract\n defaultoverlap m2 m1 37.5 # x\n sidewall m1 m1 10 0.2\nend\nareacap 5\n")
        self.assertEqual(n, 2)
        self.assertIn("defaultoverlap m2 m1 75", new)
        self.assertIn("sidewall m1 m1 20 0.2", new)
        self.assertIn("areacap 5", new)


class Ring(unittest.TestCase):
    def test_measured_fit(self):
        taps, slope, icpt, rmin, rmax, n, _ = check.measured_fit(AUTH)
        self.assertEqual(n, 42)
        self.assertEqual(len(taps), 14)
        self.assertAlmostEqual(slope, 0.2399, places=3)
        self.assertAlmostEqual(icpt, 4.194, places=2)


if __name__ == "__main__":
    unittest.main()
