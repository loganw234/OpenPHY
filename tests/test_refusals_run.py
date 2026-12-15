"""Tests that hold the refusals of the one command, gates/run, that tests/test_run.py does not hold.

A verifier removed each refusal of gates/run in turn and ran tests/test_run.py: for some the tests still passed.
Each test here breaks one thing in a copy of the tree, runs the command there, and looks for the failure by its
words, and for what must NOT be printed beside it (an ok for the check that failed, a pass, a control that "did
as it must"). The command is run with --no-tests unless the test is about the tests themselves.

The gates in these tests are made-up ones of a few lines (a script under each gate's directory in the copy), so a run takes
seconds and does not depend on parcel M's work; none of them needs the image unless the test says so (the registry
says parcel M's does, and the copy drops that). Test names say what is wrong in the tree. A few tests are controls
that hold that what is in order is not refused (the made-up gates alone, a test vector that is there, a kit with
no profile before its parcel is merged, a file that is not text): a refusal that always fired would fail them.
The tests marked TR3 were added after a verifier (WTR, 2026-12-10) found refusals that no test held.
"""
import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from tests.test_run import Copy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = shutil.ignore_patterns(".git", ".ledger", "build", "__pycache__", "*.pyc", "*.raw", "*.log", ".env-run-argv.json")

# What a made-up gate prints and the exit code it ends with, by mode.
MODES = {
    "passed": (["PASS  x 1.25", "GATE M: PASSED"], 0),
    "notpassed": (["BAD   x 1.25", "GATE M: NOT PASSED"], 1),
    "passed_but_exits_1": (["PASS  x 1.25", "GATE M: PASSED"], 1),
    "notpassed_but_exits_0": (["BAD   x 1.25", "GATE M: NOT PASSED"], 0),
    "crash_exits_1": (["a gate that stopped:", "ValueError: boom"], 1),
    "other_last_line_exits_0": (["PASS  x 1.25", "all is well"], 0),
    "silent_exits_0": ([], 0),
}
FAKE_GATE = ("import sys\n"
             "MODES = %r\n"
             "lines, code = MODES[sys.argv[1]]\n"
             "for line in lines:\n"
             "    print(line)\n"
             "sys.exit(code)\n") % (MODES,)


class Tree(Copy):
    """A copy of the tree as tests/test_run.py makes one (no registered parcel's work in it, no parcel marked
    merged, and no run of it able to start a container or reach another machine), with the command run on the
    arguments exactly as given: --no-tests is added by the helper below, not here."""

    def __init__(self):
        Copy.__init__(self, skip=SKIP)
        self.rehash = False

    def hashes_follow_the_gates(self):
        """From now on, before each run of the command, each registered gate's hash in the registry is made the
        hash of its files as they are (TR6: since the one command's fifth round, R3, a control's script and kept
        run must be files under its gate's directory, and so under its hash; tests/test_run.py does the same for
        its own copies, with --hash). A test about a gate's files changing does not call this."""
        self.rehash = True

    def hashes_fixed(self):
        """(TR7) The gates' hashes registered now, and no longer followed: for a test that then breaks the
        registry on purpose, which --hash could not read."""
        self.register_hashes()
        self.rehash = False

    def env(self):
        """The command's environment (README item 19): OPENPHY_IN_IMAGE and OPENPHY_ENV_HOST taken away and
        OPENPHY_NO_DOCKER set, so the image's and the other machine's branches are reached only by a test that
        passes its own environment."""
        env = dict(os.environ)
        env.pop("OPENPHY_IN_IMAGE", None)      # the command as run outside the image, wherever these tests run
        env["OPENPHY_NO_DOCKER"] = "1"         # no test here may start a container or reach another machine
        env.pop("OPENPHY_ENV_HOST", None)
        return env

    def register_hashes(self):
        """Each registered gate's hash made the one `gates/run --hash` prints. (TR7: WTR6's finding 12) A --hash
        that fails is a failure of the test, by name, with what --hash printed."""
        p = subprocess.run([sys.executable, "-I", "-B", self.path("gates/run"), "--hash"], stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, cwd=self.root, env=self.env())
        if p.returncode != 0:
            raise AssertionError("the fixture's gates/run --hash failed (exit %d), so no hash was registered: %s"
                                 % (p.returncode, p.stdout.decode("utf-8", "replace")))
        hashes = dict(l.split() for l in p.stdout.decode("utf-8").splitlines() if len(l.split()) == 2)
        reg = self.json("gates/parcels.json")
        changed = False
        for q in reg.get("registered", []):
            if isinstance(q, dict) and q.get("id") in hashes and q.get("gate_sha256") != hashes[q["id"]]:
                q["gate_sha256"] = hashes[q["id"]]
                changed = True
        if changed:
            self.put_json("gates/parcels.json", reg)

    def run(self, *args, **more):
        """The command on exactly these arguments, by `python -I -B` (TR6: no longer through Copy.run, whose child
        has no -B, and which adds --no-tests of its own)."""
        if self.rehash and "--hash" not in args:
            self.register_hashes()
        env = self.env()
        env.update(more.get("env", {}))
        p = subprocess.run([sys.executable, "-I", "-B", self.path("gates/run")] + list(args),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=self.root, env=env)
        return p.returncode, p.stdout.decode("utf-8", "replace")


class Refusals(unittest.TestCase):
    def setUp(self):
        self.c = Tree()
        self.addCleanup(self.c.close)

    # --- helpers

    def refuses(self, words, *args, absent=(), code=1, traceback_ok=False):
        """The command, with --no-tests unless the arguments say otherwise, fails with these words and none of these."""
        if "--tests" in args:
            args = tuple(a for a in args if a != "--tests")
            code_out = self.c.run(*args)
        else:
            code_out = self.c.run("--no-tests", *args)
        got, out = code_out
        self.assertEqual(got, code, out)
        for w in ([words] if isinstance(words, str) else words):
            self.assertIn(w, out)
        for w in ([absent] if isinstance(absent, str) else absent):
            self.assertNotIn(w, out)
        if not traceback_ok:
            self.assertNotIn("Traceback", out)
        return out

    def gate_copy(self, gate="passed", controls=(("notpassed", "fail"), ("passed", "pass")), work=True):
        """Parcel M's gate and controls made into made-up ones that reach their verdict in a second, with kept runs.
        (TR6) Each made-up script and kept run is a file under its gate's own directory, as the one command's fifth
        round (R3) demands before anything runs, and the registry's hashes follow the gates' files from then on.
        self.fake is M's made-up script and self.kept(i) its control i's kept run, as the registry names them."""
        g = self.c.json("gates/parcels.json")["registered"][0]["gate"].rstrip("/")
        self.fake = g + "/fake_gate.py"
        self.kept = lambda i: "%s/kept_%d.txt" % (g, i)
        self.c.write(self.fake, FAKE_GATE)
        if work:
            self.c.write("model/loop.py", "# stands for the parcel's work\n")
        reg = self.c.json("gates/parcels.json")
        m = reg["registered"][0]
        m.pop("in_image", None)         # the registry now says M needs the image; a test that wants that says so
        m["command"] = [self.fake, gate]
        m["controls"] = []
        for i, (mode, must) in enumerate(controls):
            self.c.write(self.kept(i), "".join(l + "\n" for l in MODES[mode][0]))
            m["controls"].append({"name": "c-" + must, "command": [self.fake, mode], "must": must, "kept": self.kept(i)})
        # Every other registered gate is made a made-up one too, with controls that do as they must and need no
        # image: these tests are about parcel M's gate, and a run with --controls runs every gate's controls.
        # Their controls have names of their own, so that a line about them is never taken for one about M's.
        for p in reg["registered"][1:]:
            said = {"pass": p["verdicts"]["passed"], "fail": p["verdicts"]["not_passed"]}
            rel = "%s/fake_gate_%s.py" % (p["gate"].rstrip("/"), p["id"])
            self.c.write(rel, "import sys\nsaid = %r\nprint(said[sys.argv[1]])\nsys.exit(0 if sys.argv[1] == 'pass' else 1)\n" % (said,))
            p.pop("in_image", None)
            p["command"] = [rel, "pass"]
            p["controls"] = []
            for must in ("fail", "pass"):
                kept = "%s/kept_%s_%s.txt" % (p["gate"].rstrip("/"), p["id"], must)
                self.c.write(kept, said[must] + "\n")
                p["controls"].append({"name": "other-" + must, "command": [rel, must], "must": must, "kept": kept})
        self.c.put_json("gates/parcels.json", reg)
        self.c.hashes_follow_the_gates()
        return reg

    # --- (TR6) the copy's command, and its hashes

    def test_the_command_is_run_as_given_by_python_with_dash_i_dash_b(self):
        with mock.patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 7, b"said\n")) as run:
            self.assertEqual(self.c.run("--no-tests", "--controls"), (7, "said\n"))
        argv = run.call_args[0][0]
        self.assertEqual(argv, [sys.executable, "-I", "-B", self.c.path("gates/run"), "--no-tests", "--controls"])
        self.assertEqual(run.call_args[1]["env"]["OPENPHY_NO_DOCKER"], "1")
        self.assertNotIn("OPENPHY_ENV_HOST", run.call_args[1]["env"])

    def test_the_made_up_gates_files_are_under_their_gates_and_registered_with_their_hashes(self):
        reg = self.gate_copy()
        for p in reg["registered"]:
            g = p["gate"].rstrip("/") + "/"
            words = [p["command"][0]] + [x for c in p["controls"] for x in (c["command"][0], c["kept"])]
            self.assertEqual([w for w in words if not w.startswith(g)], [], p["id"])
        code, out = self.c.run("--no-tests")
        hashes = dict(l.split() for l in self.c.run("--hash")[1].splitlines() if len(l.split()) == 2)
        self.assertEqual({p["id"]: p["gate_sha256"] for p in self.c.json("gates/parcels.json")["registered"]}, hashes)
        self.assertNotIn("before anything was run", out)
        self.assertNotIn("has changed", out)

    def test_the_fixture_fails_by_name_when_its_hash_cannot_be_taken(self):
        # (TR7: WTR6's finding 12, register_hashes returned in silence) a registry --hash cannot read
        self.gate_copy()
        reg = self.c.json("gates/parcels.json")
        del reg["registered"][0]["gate"]
        self.c.put_json("gates/parcels.json", reg)
        with self.assertRaisesRegex(AssertionError, r"the fixture's gates/run --hash failed \(exit [1-9]\d*\), so no hash was registered"):
            self.c.register_hashes()
        with self.assertRaisesRegex(AssertionError, r"the fixture's gates/run --hash failed"):
            self.c.run("--no-tests")

    def test_a_made_up_gate_changed_between_two_runs_is_registered_again_before_the_second(self):
        # (TR7: WTR6's FB6, the hashes taken once before the first run only, was caught by nothing) the hashes are
        # taken again before every run: the script changed after the first run passes the second as registered
        self.gate_copy()
        code, out = self.c.run("--no-tests")
        self.assertIn("ok    gate M passes", out)
        self.c.write(self.fake, FAKE_GATE + "# changed after the first run\n")
        code, out = self.c.run("--no-tests")
        self.assertIn("ok    gate M passes", out)
        self.assertNotIn("not the registered ones", out)
        self.assertNotIn("FAIL", out)

    # --- the made-up gates are themselves clean

    def test_the_made_up_gates_alone_give_no_failure(self):
        self.gate_copy()
        code, out = self.c.run("--no-tests", "--controls")
        self.assertNotIn("FAIL", out)
        self.assertIn("gate M passes", out)
        self.assertIn("control 'c-fail': not passed, as it must", out)
        self.assertIn("control 'c-pass': passed, as it must", out)
        self.assertEqual(code, 3, out)

    # --- the parcel's gate: what it says and how it exits (the central ones)

    def test_a_gate_that_ends_not_passed_is_a_failure_and_no_pass(self):
        self.gate_copy("notpassed")
        self.refuses("FAIL  gate M does not pass", absent=["gate M passes", "reached no verdict"])

    def test_a_gate_that_stops_with_no_last_line_of_its_own_reaches_no_verdict(self):
        self.gate_copy("crash_exits_1")
        self.refuses("FAIL  gate M reached no verdict (it stopped or crashed)", absent=["gate M passes", "gate M does not pass"])

    def test_a_gate_that_prints_passed_and_exits_non_zero_reaches_no_verdict(self):
        self.gate_copy("passed_but_exits_1")
        self.refuses("FAIL  gate M reached no verdict (it stopped or crashed)", absent=["gate M passes", "gate M does not pass"])

    def test_a_gate_that_prints_not_passed_and_exits_zero_reaches_no_verdict(self):
        self.gate_copy("notpassed_but_exits_0")
        self.refuses("FAIL  gate M reached no verdict (it stopped or crashed)", absent=["gate M passes", "gate M does not pass"])

    def test_a_gate_that_exits_zero_with_another_last_line_reaches_no_verdict(self):
        self.gate_copy("other_last_line_exits_0")
        self.refuses("FAIL  gate M reached no verdict (it stopped or crashed)", absent=["gate M passes", "gate M does not pass"])

    def test_a_gate_that_prints_nothing_and_exits_zero_reaches_no_verdict(self):
        self.gate_copy("silent_exits_0")
        self.refuses("FAIL  gate M reached no verdict (it stopped or crashed)", absent=["gate M passes"])

    def test_a_gate_that_dies_with_a_traceback_is_not_a_not_passed(self):
        self.gate_copy("crash_exits_1")
        out = self.c.run("--no-tests")[1]
        self.assertIn("ValueError: boom", out)          # what the gate printed is shown
        self.assertNotIn("gate M does not pass", out)

    def test_a_gate_whose_work_is_not_there_is_not_run(self):
        self.gate_copy("notpassed", work=False)
        code, out = self.c.run("--no-tests")
        self.assertIn("note  gate M not run: the parcel's work (model/loop.py) does not exist yet", out)
        self.assertNotIn("does not pass", out)
        self.assertNotIn("FAIL", out)

    # --- controls: a control that must fail and passes, and the other way

    def test_a_control_that_must_fail_and_passes(self):
        self.gate_copy(controls=(("passed", "fail"), ("passed", "pass")))
        self.refuses("FAIL  gate M, control 'c-fail': it must fail and it did not", "--controls",
                     absent=["control 'c-fail': passed, as it must", "control 'c-fail': not passed, as it must",
                             "control 'c-fail': the kept run"])

    def test_a_control_that_must_pass_and_does_not(self):
        self.gate_copy(controls=(("notpassed", "fail"), ("notpassed", "pass")))
        self.refuses("FAIL  gate M, control 'c-pass': it must pass and it did not", "--controls",
                     absent=["control 'c-pass': not passed, as it must", "control 'c-pass': passed, as it must",
                             "control 'c-pass': the kept run"])

    def test_a_control_that_reaches_no_verdict_is_not_also_a_control_that_did_as_it_must(self):
        self.gate_copy(controls=(("crash_exits_1", "fail"), ("passed", "pass")))
        self.refuses("FAIL  gate M, control 'c-fail': the gate reached no verdict (it stopped or crashed), so the control shows nothing",
                     "--controls", absent=["control 'c-fail': not passed, as it must", "control 'c-fail': the kept run",
                                       "control 'c-fail': it must fail and it did not"])

    def test_a_control_with_no_kept_run_is_not_also_compared_with_one(self):
        # (TR6) A kept run missing before the run is refused before anything runs since the fifth round (R3: the
        # next test). Here it is there when the run starts and the control itself removes it while it runs, so
        # the run reaches the comparison with no kept run.
        reg = self.gate_copy()
        script = self.fake.replace("fake_gate.py", "removes_its_kept_run.py")
        self.c.write(script, "import os, sys\nos.remove(%r)\nprint('BAD   x 1.25')\nprint('GATE M: NOT PASSED')\nsys.exit(1)\n"
                     % self.kept(0))
        reg["registered"][0]["controls"][0]["command"] = [script]
        self.c.put_json("gates/parcels.json", reg)
        self.refuses("FAIL  gate M, control 'c-fail': there is no kept run (%s)" % self.kept(0), "--controls",
                     absent=["control 'c-fail': the kept run"])
        self.assertFalse(os.path.exists(self.c.path(self.kept(0))))

    def test_a_control_whose_kept_run_is_missing_is_refused_before_anything_runs(self):
        # (TR6) what the test before held until the fifth round
        self.gate_copy()
        os.remove(self.c.path(self.kept(0)))
        out = self.refuses("FAIL  before anything was run: registry: parcel M, control 'c-fail': its kept run (%s) is not a "
                           "regular file under the gate's directory" % self.kept(0), "--controls",
                           absent=["gate M, control", "gate M passes", "ok    registry"])
        self.assertTrue(out.rstrip().endswith("FAILED"), out)

    def test_a_control_whose_kept_run_differs_names_the_kept_run_and_the_line(self):
        self.gate_copy()
        self.c.write(self.kept(1), "PASS  x 9.99\nGATE M: PASSED\n")
        self.refuses("FAIL  gate M, control 'c-pass': the kept run %s is not what the gate prints now (first difference at line 1)" % self.kept(1),
                     "--controls", absent=["control 'c-pass': the kept run %s is what the gate prints now" % self.kept(1)])

    def test_controls_are_not_run_unless_asked_for(self):
        # (TR4) The control that must fail runs a gate that passes, so a run of it would be a failure; its kept run
        # ends with the verdict its must calls for, as the registry check (the one command's third round) demands
        # of every control in every run. A plain run checks the entry ("registry: parcel M, control ...") and runs
        # no control: no control's own line ("gate M, control ...") and no failure.
        self.gate_copy(controls=(("passed", "fail"), ("passed", "pass")))
        self.c.write(self.kept(0), "".join(l + "\n" for l in MODES["notpassed"][0]))
        code, out = self.c.run("--no-tests")
        self.assertNotIn("gate M, control", out)
        self.assertNotIn("FAIL", out)
        self.assertEqual(code, 3, out)

    def test_a_registry_that_cannot_be_read_stops_the_gates_being_run(self):
        # (TR7) Since the one command's sixth round a registered entry with no gate is named before anything runs.
        self.gate_copy()
        self.c.hashes_fixed()
        reg = self.c.json("gates/parcels.json")
        del reg["registered"][0]["gate"]
        self.c.put_json("gates/parcels.json", reg)
        self.refuses("FAIL  before anything was run: registry: a registered parcel (M) has no gate written as a path",
                     absent=["ok    registry", "gates could not be checked", "gate M passes", "GATE M:"])

    # --- the exit code of the command

    def test_a_failure_gives_exit_code_1_and_counts_the_failures(self):
        self.c.write("zzz/a.txt", "x\n")
        out = self.refuses("1 FAILED", absent=["all checks passed", "part run"])
        self.assertTrue(out.rstrip().endswith("1 FAILED"), out)

    def test_a_part_run_with_no_failure_gives_exit_code_3_and_no_pass(self):
        code, out = self.c.run("--no-tests")
        self.assertEqual(code, 3, out)
        self.assertIn("part run (the tests were not run): no pass given", out)
        self.assertNotIn("all checks passed", out)

    def test_an_argument_it_does_not_know_gives_exit_code_2_and_the_usage(self):
        code, out = self.c.run("--nonsense")
        self.assertEqual(code, 2, out)
        # (TR4) the usage as the one command's third round writes it, its three forms
        for form in ("python -I gates/run [--no-tests] [--gate-tests]",
                     "python -I gates/run --controls[=ID[,ID...]] [--jobs N] [--no-tests] [--gate-tests]",
                     "python -I gates/run --hash"):
            self.assertIn(form, out)
        self.assertNotIn("ok    ", out)

    def test_a_part_run_with_a_failure_is_a_failure_and_not_a_part_run(self):
        self.c.write("zzz/a.txt", "x\n")
        self.refuses("FAILED", absent="part run")

    def test_the_hash_flag_prints_and_checks_nothing(self):
        self.c.write("zzz/a.txt", "x\n")
        code, out = self.c.run("--hash")
        self.assertEqual(code, 0, out)
        self.assertIn("M pass_lines ", out)
        self.assertNotIn("FAIL", out)

    # --- the lead's tests

    def copy_with_one_test(self, body):
        """The copy's tests/ holds one test file, and nothing else is run."""
        for name in os.listdir(self.c.path("tests")):
            if name.startswith("test_") and name.endswith(".py"):
                os.remove(self.c.path("tests/" + name))
        self.c.write("tests/test_only.py", "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_it(self):\n        %s\n" % body)
        # A run with tests also runs each gate's own tests, and some of those need the image: no gate in this copy
        # has tests of its own, and the registry's hashes are brought up to date for that.
        reg = self.c.json("gates/parcels.json")
        for p in reg["registered"]:
            shutil.rmtree(self.c.path(p["gate"] + "/tests"), ignore_errors=True)
        hashes = dict(l.split() for l in self.c.run("--hash")[1].splitlines() if len(l.split()) == 2)
        for p in reg["registered"]:
            p["gate_sha256"] = hashes[p["id"]]
        self.c.put_json("gates/parcels.json", reg)

    def test_the_lead_s_tests_fail(self):
        self.copy_with_one_test("self.assertEqual(1, 2)")
        self.refuses("FAIL  the lead's tests (tests/) do not pass", "--tests", absent="the lead's tests (tests/) pass", traceback_ok=True)

    def test_the_lead_s_tests_pass_and_nothing_else_fails_so_the_command_passes(self):
        self.copy_with_one_test("self.assertEqual(1, 1)")
        code, out = self.c.run()
        self.assertEqual(code, 0, out)
        self.assertIn("ok    the lead's tests (tests/) pass", out)
        self.assertIn("all checks passed", out)
        self.assertNotIn("FAIL", out)

    def test_the_lead_s_tests_are_run_unless_the_command_is_told_not_to(self):
        self.copy_with_one_test("self.assertEqual(1, 2)")
        code, out = self.c.run("--no-tests")
        self.assertNotIn("the lead's tests", out)

    def test_the_lead_s_tests_that_fail_are_not_a_pass_even_when_nothing_else_fails(self):
        self.copy_with_one_test("self.assertEqual(1, 2)")
        code, out = self.c.run()
        self.assertEqual(code, 1, out)
        self.assertNotIn("all checks passed", out)

    # (TR3) judge_tests: each of the three ways a run of tests is not a pass that no test held

    def test_the_lead_s_tests_that_stop_before_their_count_are_not_counted(self):
        # The process ends, with exit code 0, before unittest prints how many tests ran.
        self.copy_with_one_test("import os; os._exit(0)")
        self.refuses("FAIL  the lead's tests (tests/) did not get as far as their count", "--tests",
                     absent=["the lead's tests (tests/) pass", "the lead's tests (tests/) do not pass", "all checks passed"])

    def test_the_lead_s_tests_that_say_ok_and_exit_non_zero_do_not_pass(self):
        # unittest prints its count and OK; something the tests left behind then ends the process with exit code 1.
        self.copy_with_one_test("import atexit, os; atexit.register(os._exit, 1)")
        self.refuses("FAIL  the lead's tests (tests/) do not pass", "--tests",
                     absent=["the lead's tests (tests/) pass", "all checks passed"])

    def test_the_lead_s_tests_whose_last_count_is_none_are_not_a_pass_though_ok_follows(self):
        # What unittest before Python 3.12 printed for a directory in which no test ran (3.12 says NO TESTS RAN and
        # exits 5): a count of none, OK after it, and exit code 0. Here it is printed after the real run's own lines.
        self.copy_with_one_test("import atexit, sys; atexit.register(lambda: sys.stderr.write('\\nRan 0 tests in 0.000s\\n\\nOK\\n'))")
        self.refuses("FAIL  the lead's tests (tests/): no test ran, which shows nothing", "--tests",
                     absent=["the lead's tests (tests/) pass", "all checks passed"])

    def test_the_lead_s_tests_that_exit_zero_with_a_count_but_no_ok_after_it_do_not_pass(self):
        # (TR3) unittest prints its count and FAILED, and then the process is made to exit 0: an exit code of zero
        # and a count are not enough, and the FAILED after the count is not unittest saying OK.
        self.copy_with_one_test("import atexit, os; atexit.register(lambda: os._exit(0)); self.fail('it fails')")
        self.refuses("FAIL  the lead's tests (tests/) do not pass", "--tests", traceback_ok=True,    # the test's own, behind the mark
                     absent=["the lead's tests (tests/) pass", "all checks passed"])

    # (TR3) which runs run the gates' own tests: a whole run does, --no-tests alone does not, with --gate-tests it does

    def m_has_tests_of_its_own(self, in_image=False):
        """After copy_with_one_test: parcel M's gate gets one passing test of its own, the registry's hash with it."""
        self.c.write("model/gate/tests/__init__.py", "")
        self.c.write("model/gate/tests/test_fake.py", "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n        pass\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["in_image"] = in_image
        self.c.put_json("gates/parcels.json", reg)
        hashes = dict(l.split() for l in self.c.run("--hash")[1].splitlines() if len(l.split()) == 2)
        for p in reg["registered"]:
            p["gate_sha256"] = hashes[p["id"]]
        self.c.put_json("gates/parcels.json", reg)

    GATE_TESTS_PASS = "ok    gate M's own tests (model/gate/tests) pass: 1 tests"

    def test_a_whole_run_runs_the_gates_own_tests(self):
        self.copy_with_one_test("self.assertEqual(1, 1)")
        self.m_has_tests_of_its_own()
        code, out = self.c.run()
        self.assertIn(self.GATE_TESTS_PASS, out)
        self.assertIn("all checks passed", out)
        self.assertEqual(code, 0, out)

    def test_a_run_with_no_tests_alone_does_not_run_the_gates_own_tests(self):
        self.copy_with_one_test("self.assertEqual(1, 1)")
        self.m_has_tests_of_its_own()
        code, out = self.c.run("--no-tests")
        self.assertNotIn("own tests", out)
        self.assertEqual(code, 3, out)

    def test_a_run_with_no_tests_and_gate_tests_runs_the_gates_own_tests(self):
        self.copy_with_one_test("self.assertEqual(1, 1)")
        self.m_has_tests_of_its_own()
        code, out = self.c.run("--no-tests", "--gate-tests")
        self.assertIn(self.GATE_TESTS_PASS, out)
        self.assertEqual(code, 3, out)

    def test_inside_the_image_a_gate_s_own_tests_are_run_directly_and_not_through_env_run(self):
        self.copy_with_one_test("self.assertEqual(1, 1)")
        self.m_has_tests_of_its_own(in_image=True)
        self.c.write("env/inside.py", "import sys\nprint('ENVIRONMENT: as pinned')\nsys.exit(0)\n")
        self.c.write("env/run", "import sys\nprint('env/run was called inside the image')\nsys.exit(9)\n")
        code, out = self.c.run("--no-tests", "--gate-tests", env={"OPENPHY_IN_IMAGE": "1"})
        self.assertIn("environment: as pinned (env/inside.py check, run inside the image)", out)
        self.assertIn(self.GATE_TESTS_PASS, out)
        self.assertNotIn("env/run was called", out)

    def test_a_gate_s_own_tests_that_need_the_image_are_named_as_not_run_when_the_environment_is_not_as_pinned(self):
        # (TR3) The environment's own failure is printed either way; this line is the one that says which tests
        # were left out, and a made-up env/run leaves a mark if anything is run through it.
        self.copy_with_one_test("self.assertEqual(1, 1)")
        self.m_has_tests_of_its_own(in_image=True)
        self.c.write("env/run", "import sys\n"
                                "if sys.argv[1:] == ['--check']:\n"
                                "    print('ENVIRONMENT: NOT AS PINNED')\n"
                                "    sys.exit(1)\n"
                                "open('tests-were-run.txt', 'w').write('x')\n"
                                "sys.exit(0)\n")
        self.refuses("FAIL  gate M's own tests (model/gate/tests) were not run: they need the image", "--gate-tests",
                     absent=self.GATE_TESTS_PASS)
        self.assertFalse(os.path.exists(self.c.path("tests-were-run.txt")), "the gate's tests were run through env/run")

    # (TR3) a registry that could not be read: neither the gates nor their own tests are run

    def registry_that_cannot_be_checked(self):
        """The registry loses rate_vectors: the registry check stops on it, though every gate could still be run."""
        reg = self.c.json("gates/parcels.json")
        del reg["rate_vectors"]
        self.c.put_json("gates/parcels.json", reg)

    def test_a_registry_that_cannot_be_checked_stops_the_gates_being_run(self):
        self.gate_copy()
        self.registry_that_cannot_be_checked()
        self.refuses("FAIL  registry could not be checked: an entry is missing or has the wrong shape (KeyError: 'rate_vectors')",
                     absent=["gate M passes", "gate M does not pass", "gate M reached no verdict"])

    def test_a_registry_that_cannot_be_checked_stops_the_gates_own_tests_being_run(self):
        self.copy_with_one_test("self.assertEqual(1, 1)")
        self.m_has_tests_of_its_own()
        self.registry_that_cannot_be_checked()
        self.refuses("FAIL  registry could not be checked: an entry is missing or has the wrong shape (KeyError: 'rate_vectors')",
                     "--gate-tests", absent="own tests")

    # --- the environment

    def in_image(self, env_run_source):
        """Parcel M's gate made one that needs the image, with a made-up env/run."""
        self.gate_copy()
        self.c.write("env/run", env_run_source)
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["in_image"] = True
        self.c.put_json("gates/parcels.json", reg)

    def test_an_environment_check_that_says_nothing_and_exits_zero_is_not_as_pinned(self):
        self.in_image("import sys\nsys.exit(0)\n")
        self.refuses("FAIL  environment: not as pinned, or it could not be reached (env/run --check); no gate that needs the image was run",
                     absent=["gate M passes", "environment: as pinned"])

    def test_an_environment_check_that_ends_with_another_line_is_not_as_pinned(self):
        self.in_image("import sys\nprint('image  a made-up one')\nprint('all is well')\nsys.exit(0)\n")
        self.refuses("FAIL  environment: not as pinned", absent=["gate M passes", "environment: as pinned"])

    def test_an_environment_check_that_says_as_pinned_and_exits_non_zero_is_not_as_pinned(self):
        self.in_image("import sys\nprint('ENVIRONMENT: as pinned')\nsys.exit(1)\n")
        self.refuses("FAIL  environment: not as pinned", absent=["gate M passes", "environment: as pinned"])

    def test_a_gate_that_needs_the_image_is_not_run_when_the_environment_is_not_as_pinned(self):
        # (TR3) The check comes before the gate is run: here a run of the gate (through env/run) would leave a mark
        # in the tree, and no mark is there. A check made after the gate has run would print the same failure.
        self.in_image("import subprocess, sys\n"
                      "a = sys.argv[1:]\n"
                      "if a == ['--check']:\n"
                      "    print('ENVIRONMENT: NOT AS PINNED')\n"
                      "    sys.exit(1)\n"
                      "open('gate-was-run.txt', 'w').write('x')\n"
                      "cmd = a[a.index('--') + 1:]\n"
                      "sys.exit(subprocess.call([sys.executable, '-I', '-B'] + cmd[3:]))\n")
        self.refuses("FAIL  environment: not as pinned, or it could not be reached (env/run --check); no gate that needs the image was run",
                     absent=["gate M passes", "environment: as pinned"])
        self.assertFalse(os.path.exists(self.c.path("gate-was-run.txt")), "the gate was run")

    def test_the_environment_is_asked_once_for_all_the_gates_and_controls(self):
        self.gate_copy()
        self.c.write("env/run", "import subprocess, sys\n"
                                "a = sys.argv[1:]\n"
                                "if a == ['--check']:\n"
                                "    import os\n"
                                "    os.makedirs('build', exist_ok=True)\n"
                                "    open('build/asked.txt', 'a').write('x')\n"
                                "    print('ENVIRONMENT: as pinned')\n"
                                "    sys.exit(0)\n"
                                "cmd = a[a.index('--') + 1:]\n"
                                "sys.exit(subprocess.call([sys.executable, '-I', '-B'] + cmd[3:]))\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["in_image"] = True
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.c.run("--no-tests", "--controls")
        self.assertNotIn("FAIL", out)
        # (TR7) the mark is written under build/, the one place a step of a run may change (the one command's
        # sixth round compares the tree's other files after every step)
        self.assertEqual(self.c.read("build/asked.txt"), "x")

    # --- no ok beside a failure

    def test_a_file_with_crlf_is_not_followed_by_an_ok_for_the_line_endings(self):
        self.c.write_bytes("docs/note.md", b"one\r\ntwo\r\n")
        self.refuses("FAIL  line endings: docs/note.md has CRLF; every text file here is LF", absent="ok    line endings")

    def test_a_bare_carriage_return_is_not_followed_by_an_ok_for_the_line_endings(self):
        self.c.write_bytes("docs/note.md", b"one\rtwo\n")
        self.refuses("FAIL  line endings: docs/note.md has a bare carriage return; every text file here is LF", absent="ok    line endings")

    def test_a_file_with_crlf_is_counted_once(self):
        self.c.write_bytes("docs/note.md", b"one\r\ntwo\r\nthree\rfour\r\n")
        out = self.refuses("docs/note.md has CRLF", absent="bare carriage return")
        self.assertEqual(out.count("line endings:"), 1)

    def test_a_changed_fetched_file_is_not_followed_by_an_ok_for_the_fetched_files(self):
        self.c.write("third_party/8b10b/8b10b_a.mem", self.c.read("third_party/8b10b/8b10b_a.mem").replace("0", "1", 1))
        self.refuses("as fetched: third_party/8b10b/8b10b_a.mem is not the file that was fetched", absent="ok    as fetched")

    def test_a_fetched_file_nobody_listed_is_named_and_not_hashed(self):
        self.c.write("third_party/8b10b/extra.txt", "x\n")
        self.refuses("as fetched: third_party/8b10b/extra.txt is not in third_party/MANIFEST.json; a fetched file is listed with its source and hash",
                     absent=["ok    as fetched", "could not be checked", "is not the file that was fetched"])

    def test_a_missing_fetched_file_is_not_followed_by_an_ok_for_the_fetched_files(self):
        os.remove(self.c.path("third_party/8b10b/LICENSE"))
        self.refuses("as fetched: third_party/MANIFEST.json lists third_party/8b10b/LICENSE, which is not in the tree", absent="ok    as fetched")

    def test_a_fetched_directory_is_left_alone_by_the_line_ending_check(self):
        self.c.write_bytes("third_party/8b10b/extra.txt", b"a\r\nb\r\n")
        out = self.refuses("as fetched: third_party/8b10b/extra.txt is not in third_party/MANIFEST.json")
        self.assertNotIn("extra.txt has CRLF", out)

    def test_a_file_that_holds_a_nul_byte_is_not_text(self):
        self.c.write_bytes("docs/data.bin", b"\x00\x01\r\n\x02")
        code, out = self.c.run("--no-tests")
        self.assertNotIn("docs/data.bin", out)
        self.assertEqual(code, 3, out)

    def test_a_file_of_a_binary_type_is_not_text_whatever_it_holds(self):
        self.c.write_bytes("docs/a.PNG", b"abc\r\ndef\r\n")
        code, out = self.c.run("--no-tests")
        self.assertNotIn("docs/a.PNG", out)
        self.assertEqual(code, 3, out)

    # --- spec/rates.json

    def rates(self, change):
        data = self.c.json("spec/rates.json")
        change(data)
        self.c.put_json("spec/rates.json", data)

    def test_two_rates_with_one_id(self):
        self.rates(lambda d: d["rates"][1].update(id=d["rates"][0]["id"]))
        self.refuses("FAIL  spec/rates.json: two rates share an id", absent="ok    spec/rates.json")

    def test_nine_rates_where_the_plan_has_ten(self):
        self.rates(lambda d: d["rates"].pop())
        self.refuses("FAIL  spec/rates.json: 9 rates, the plan has ten", absent="ok    spec/rates.json")

    def test_a_divider_that_is_not_one_of_the_dividers(self):
        self.rates(lambda d: [r.update(divider=3) for r in d["rates"] if r["id"] == "3g0"])
        self.refuses("FAIL  spec/rates.json 3g0: divider 3 is not one of", absent=["3g0: 3 Gb/s is not", "ok    spec/rates.json"])

    def test_a_rate_whose_arithmetic_is_wrong_is_not_followed_by_an_ok_for_the_rates(self):
        self.rates(lambda d: [r.update(line_rate_gbps=3.1) for r in d["rates"] if r["id"] == "3g0"])
        self.refuses("FAIL  spec/rates.json 3g0: 3.1 Gb/s is not 4 x 1.5 / 2", absent="ok    spec/rates.json")

    def test_an_oscillator_outside_the_band_is_not_also_an_arithmetic_error(self):
        def out_of_band(d):
            for r in d["rates"]:
                if r["id"] == "6g0":
                    r["f_osc_ghz"], r["line_rate_gbps"] = 1.7, 6.8
        self.rates(out_of_band)
        self.refuses("FAIL  spec/rates.json 6g0: oscillator 1.7 GHz is outside the band", absent=["6g0: 6.8 Gb/s is not", "ok    spec/rates.json"])

    def test_the_committed_alternative_whose_arithmetic_is_wrong(self):
        self.rates(lambda d: d["committed_alternative"].update(line_rate_gbps=2.4))
        self.refuses("FAIL  spec/rates.json committed_alternative: 2.4 Gb/s is not 4 x 0.625 / 1", absent="ok    spec/rates.json")

    def test_the_committed_alternative_with_a_divider_that_is_not_one_of_the_dividers(self):
        self.rates(lambda d: d["committed_alternative"].update(divider=3))
        self.refuses("FAIL  spec/rates.json committed_alternative: 2.5 Gb/s is not 4 x 0.625 / 3")

    def test_the_committed_alternative_inside_the_band_is_named_and_is_not_followed_by_an_ok(self):
        def inside(d):
            d["committed_alternative"].update(f_osc_ghz=1.25, line_rate_gbps=5.0)
        self.rates(inside)
        self.refuses("FAIL  spec/rates.json committed_alternative: 1.25 GHz is not below the band; the alternative is the one below it",
                     absent="ok    spec/rates.json")

    # --- standings, targets, interface

    def test_a_standing_outside_the_list_is_not_followed_by_an_ok_for_the_standings(self):
        spec = self.c.json("spec/interface.json")
        spec["services"][0]["figures"][0]["standing"] = "fairly sure"
        self.c.put_json("spec/interface.json", spec)
        self.refuses("standings: spec/interface.json.services[0].figures[0] is 'fairly sure', which is not a word of spec/standings.json",
                     absent="ok    standings")

    def test_a_schema_list_of_standings_that_is_not_the_list_is_not_followed_by_an_ok(self):
        words = self.c.json("spec/standings.json")
        words["words"]["rumoured"] = "somebody said so"
        self.c.put_json("spec/standings.json", words)
        self.refuses("FAIL  standings: spec/profile.schema.json lists", absent="ok    standings")

    def test_targets_that_are_not_what_the_budget_writes_are_not_followed_by_an_ok(self):
        self.c.write("spec/targets.json", self.c.read("spec/targets.json").replace('"bit_error_ratio": 1e-12', '"bit_error_ratio": 1e-11'))
        self.refuses("FAIL  spec/targets.json is not what spec/budget.py writes", absent="ok    spec/targets.json")

    def test_a_word_width_said_twice_in_the_words_of_the_document(self):
        self.c.write("docs/interface.md", self.c.read("docs/interface.md") + "\nThe word is 10 bits wide.\n")
        self.refuses("FAIL  docs/interface.md must say once, in these words, 'The word is ... bits wide'; it says it 2 times",
                     absent="ok    docs/interface.md")

    def test_a_word_width_not_said_in_the_words_of_the_document(self):
        doc = self.c.read("docs/interface.md")
        self.c.write("docs/interface.md", doc.replace("The word is 10, 20\nor 40 bits wide.", "Words are 10, 20 or 40 bits."))
        self.refuses("it says it 0 times", absent="gives the word widths as")

    def test_word_widths_that_differ_are_not_followed_by_an_ok_for_the_interface(self):
        spec = self.c.json("spec/interface.json")
        spec["word_widths_bits"] = [10, 20]
        self.c.put_json("spec/interface.json", spec)
        self.refuses("FAIL  docs/interface.md gives the word widths as [10, 20, 40]; spec/interface.json has [10, 20]",
                     absent="ok    docs/interface.md")

    def test_the_first_bit_on_the_line_said_twice_in_the_words_of_the_document(self):
        self.c.write("docs/interface.md", self.c.read("docs/interface.md") + "\nBit 0 of a word is the first bit on the line.\n")
        self.refuses("FAIL  docs/interface.md must say once, in these words, 'Bit N of a word is the first bit on the line'; it says it 2 times",
                     absent="ok    docs/interface.md")

    def test_the_first_bit_on_the_line_that_is_true_and_not_a_number(self):
        spec = self.c.json("spec/interface.json")
        spec["bit_order"]["first_on_the_line"] = True
        self.c.put_json("spec/interface.json", spec)
        self.refuses("FAIL  spec/interface.json: bit_order.first_on_the_line must say which bit of a word is first on the line, as a whole number",
                     absent=["ok    docs/interface.md", "says bit 1 of a word"])

    def test_the_first_bit_on_the_line_that_is_a_fraction(self):
        spec = self.c.json("spec/interface.json")
        spec["bit_order"]["first_on_the_line"] = 0.0
        self.c.put_json("spec/interface.json", spec)
        self.refuses("FAIL  spec/interface.json: bit_order.first_on_the_line must say which bit of a word is first on the line, as a whole number")

    def test_two_services_of_one_id(self):
        spec = self.c.json("spec/interface.json")
        spec["services"].append(dict(spec["services"][0]))
        self.c.put_json("spec/interface.json", spec)
        self.refuses("FAIL  spec/interface.json: two services share an id", absent="ok    docs/interface.md")

    def test_a_service_with_two_rows_in_the_table(self):
        doc = self.c.read("docs/interface.md")
        row = [l for l in doc.splitlines() if l.startswith("| `signal_detect` |")][0]
        self.c.write("docs/interface.md", doc.replace(row + "\n", row + "\n" + row + "\n", 1))
        self.refuses("FAIL  docs/interface.md's table has 2 rows for the service 'signal_detect' of spec/interface.json; it must have one",
                     absent="ok    docs/interface.md")

    def test_a_service_in_the_table_that_the_owning_file_does_not_have_is_not_followed_by_an_ok(self):
        doc = self.c.read("docs/interface.md")
        self.c.write("docs/interface.md", doc.replace("| `signal_detect` |", "| `signal_detect` | x |\n| `made_up` |", 1))
        self.refuses("FAIL  docs/interface.md's table names a service 'made_up' that spec/interface.json does not have", absent="ok    docs/interface.md")

    # --- a file that is not there, and the one that is not JSON

    def test_a_file_that_is_not_there_is_named(self):
        os.remove(self.c.path("spec/standings.json"))
        self.refuses("FAIL  standings: spec/standings.json does not exist")

    def test_the_registry_that_is_not_there_is_named_and_the_rest_still_runs(self):
        os.remove(self.c.path("gates/parcels.json"))
        out = self.refuses("FAIL  gates/parcels.json: gates/parcels.json does not exist")
        self.assertIn("spec/rates.json", out)

    def test_an_entry_that_is_missing_is_not_a_crash(self):
        rates = self.c.json("spec/rates.json")
        del rates["rates"][0]["divider"]
        self.c.put_json("spec/rates.json", rates)
        self.refuses("FAIL  spec/rates.json could not be checked: an entry is missing or has the wrong shape (KeyError: 'divider')")

    def test_a_file_in_a_tree_that_sits_inside_another_repository_is_found_by_walking_not_by_git(self):
        if shutil.which("git") is None:
            self.skipTest("git is not here")
        # the outer repository ignores zzz/; the tree's own rules do not, so only the walk finds the file
        subprocess.check_call(["git", "init", "-q", self.c.base], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.c.write("../.gitignore", "zzz/\n")
        self.c.write("zzz/a.txt", "x\n")
        self.refuses("FAIL  registry: zzz/a.txt is under no parcel's directories and not the lead's")

    def test_a_gitignore_rule_of_a_shape_the_command_does_not_read_fails_the_tree_list_by_name(self):
        """TR8 (OC7, A and C): the copy's top .gitignore (copied with the tree; only .git is left out of a copy) is read
        in three shapes only, 'name/', '/name/' and '*.ending'. A rule of any other shape is the one failure, by name,
        and nothing after the tree's list is checked. One case for each way out of the two patterns: a '!', a path
        with a '/' inside, a '*' not at the front of an ending, a '**' path, a '?'; and (TR9, OC8 A.2: a line is read
        as it stands, its name printable with no white space) a space before a rule, a space inside an ending, a
        space before a directory rule's '/'. Then (OC8 A.1) a NUL and a byte that is not UTF-8, each by its words."""
        base = self.c.read(".gitignore")
        for rule in ("!zz.txt", "docs/zz/", "zz*.txt", "**/zz/", "z?/", " *.py", "*.p y", "zz /"):
            with self.subTest(rule=rule):
                self.c.write(".gitignore", base + rule + "\n")
                out = self.refuses("FAIL  the tree's list: .gitignore has the rule '%s', which is not one this command "
                                   "reads ('name/', '/name/' or '*.ending'), so the tree is not listed" % rule,
                                   absent=("ok    line endings", "ok    spec/rates.json"))
                self.assertTrue(out.rstrip("\n").endswith("\n\n1 FAILED"), out)
        for extra, words in ((b"zz\0/\n", "FAIL  the tree's list: .gitignore holds a NUL byte, so the tree is not listed"),
                             (b"# \xff\n", "FAIL  the tree's list: .gitignore is not UTF-8 (")):
            with self.subTest(extra=extra):
                self.c.write_bytes(".gitignore", base.encode("utf-8") + extra)
                out = self.refuses(words, absent=("ok    line endings", "ok    spec/rates.json"))
                self.assertTrue(out.rstrip("\n").endswith("\n\n1 FAILED"), out)
        self.c.write(".gitignore", base)

    # --- the registry

    def reg(self, change):
        reg = self.c.json("gates/parcels.json")
        change(reg)
        self.c.put_json("gates/parcels.json", reg)

    def test_a_parcel_id_that_appears_twice(self):
        self.reg(lambda r: r["reserved"][0].update(id="M"))
        self.refuses("FAIL  registry: a parcel id appears twice", absent="ok    registry")

    def test_a_gate_that_is_not_under_the_parcel_s_first_directory(self):
        self.reg(lambda r: r["registered"][0].update(directories=["zzz/"]))
        self.refuses("FAIL  registry: parcel M's gate model/gate is not under its first directory zzz/", absent="ok    registry")

    def test_a_parcel_with_no_gate_is_not_also_hashed(self):
        shutil.rmtree(self.c.path("model/gate"))
        self.refuses("FAIL  registry: parcel M has no gate at model/gate", absent=["has changed", "could not be checked"])

    def test_a_gate_that_changed_is_not_followed_by_an_ok_for_the_registry(self):
        self.c.write("model/gate/extra.json", "{}\n")
        self.refuses("FAIL  registry: parcel M's gate has changed (now ", absent="ok    registry")

    def test_a_parcel_that_does_not_say_what_its_gate_ends_with(self):
        def blank(r):
            r["registered"][0]["verdicts"] = {"passed": "GATE M: PASSED", "not_passed": ""}
        self.reg(blank)
        self.refuses("FAIL  registry: parcel M does not say what its gate's last line is when it has not passed",
                     absent=["when it has passed", "ok    registry"])

    def test_a_parcel_that_does_not_say_what_its_gate_ends_with_when_it_passes(self):
        def blank(r):
            r["registered"][0]["verdicts"] = {"not_passed": "GATE M: NOT PASSED"}
        self.reg(blank)
        self.refuses("FAIL  registry: parcel M does not say what its gate's last line is when it has passed",
                     absent=["when it has not passed", "ok    registry"])

    def test_a_parcel_with_a_control_that_must_pass_and_none_that_must_fail(self):
        self.reg(lambda r: r["registered"][0].update(controls=[c for c in r["registered"][0]["controls"] if c["must"] == "pass"]))
        self.refuses("FAIL  registry: parcel M's gate needs a control that must fail and one that must pass", absent="ok    registry")

    def test_a_parcel_with_a_control_that_must_fail_and_none_that_must_pass(self):
        self.reg(lambda r: r["registered"][0].update(controls=[c for c in r["registered"][0]["controls"] if c["must"] == "fail"]))
        self.refuses("FAIL  registry: parcel M's gate needs a control that must fail and one that must pass", absent="ok    registry")

    def test_a_gate_nobody_registered_is_not_followed_by_an_ok_for_the_registry(self):
        self.c.write("spec/gate/check.py", "pass\n")
        self.refuses("FAIL  registry: there is a gate at spec/gate and no registered parcel owns it", absent="ok    registry")

    def test_a_test_vector_due_with_a_parcel_that_does_not_exist(self):
        self.reg(lambda r: r["rate_vectors"].update({"3g0": {"due_with": "Z"}}))
        self.refuses("FAIL  registry: rate 3g0's test vector is due with 'Z', which is no parcel", absent="ok    registry")

    def test_a_test_vector_due_with_a_parcel_that_is_merged_and_has_no_path(self):
        self.gate_copy()
        def merged(r):
            r["registered"][0]["merged"] = True
            r["rate_vectors"]["3g0"] = {"due_with": "M"}
        self.reg(merged)
        self.refuses("FAIL  registry: rate 3g0's test vector was due with parcel M, which is merged, and there is no path", absent="ok    registry")

    def test_a_test_vector_listed_for_a_rate_that_does_not_exist(self):
        self.reg(lambda r: r["rate_vectors"].update({"9g9": {"due_with": "D"}}))
        self.refuses("FAIL  registry: a test vector is listed for '9g9', which is no rate", absent="ok    registry")

    def test_a_test_vector_with_a_path_that_is_there_is_not_a_failure(self):
        self.c.write("tb/vectors/3g0.txt", "x\n")
        self.reg(lambda r: r["rate_vectors"].update({"3g0": {"path": "tb/vectors/3g0.txt"}}))
        out = self.c.run("--no-tests")[1]
        self.assertNotIn("test vector", out.replace("rate test vectors not yet due", ""))

    def test_a_kit_with_no_list_of_its_files_once_the_image_is_pinned(self):
        kits = self.c.json("env/kits.json")
        self.assertTrue(kits["image"]["digest"])
        del kits["kits"][0]["manifest"]
        kits["kits"][1]["manifest"] = "env/manifests/absent.txt"
        self.c.put_json("env/kits.json", kits)
        self.refuses(["FAIL  registry: the image is pinned and kit %s has no list of its files and their hashes" % kits["kits"][0]["id"],
                      "FAIL  registry: the image is pinned and kit %s has no list of its files and their hashes" % kits["kits"][1]["id"]],
                     absent="ok    registry")

    def test_a_kit_with_no_profile_before_its_parcel_is_merged_is_a_note_and_not_a_failure(self):
        self.c.drop_profiles()          # MADM: the case is made in the copy, not taken from the tree
        code, out = self.c.run("--no-tests")
        self.assertIn("note  kits without a profile yet (due with parcel A)", out)
        self.assertNotIn("FAIL", out)

    def test_a_parcel_marked_merged_with_no_work_is_not_followed_by_an_ok_for_the_registry(self):
        self.reg(lambda r: r["registered"][0].update(merged=True))
        self.refuses("FAIL  registry: parcel M is marked merged and its work (model/loop.py) does not exist", absent="ok    registry")

    def test_a_reserved_place_that_holds_files_is_not_followed_by_an_ok_for_the_registry(self):
        self.c.write("cells/ring/a.txt", "x\n")
        self.refuses("but parcel F1 is not registered, so it has no gate", absent="ok    registry")

    def test_a_file_under_no_owner_is_not_followed_by_an_ok_for_the_registry(self):
        self.c.write("zzz/a.txt", "x\n")
        self.refuses("FAIL  registry: zzz/a.txt is under no parcel's directories and not the lead's", absent="ok    registry")

    def test_two_owners_of_one_place_are_named_with_their_owners(self):
        other = self.c.json("gates/parcels.json")["reserved"][0]["id"]       # whichever parcel is first among the reserved
        self.reg(lambda r: r["reserved"][0]["directories"].append("model/extra/"))
        self.refuses("FAIL  registry: model/ (parcel M) and model/extra/ (parcel %s) overlap" % other, absent="ok    registry")

    def test_a_parent_listed_after_its_child_is_an_overlap_named_with_their_owners(self):
        # (TR3) the other direction: the lead's directories come first, so a child of model/ there is listed
        # before parcel M's model/.
        self.reg(lambda r: r["lead_directories"].append("model/extra/"))
        self.refuses("FAIL  registry: model/extra/ (the lead) and model/ (parcel M) overlap", absent="ok    registry")

    def test_a_directory_with_a_backslash_is_not_written_from_the_root(self):
        self.reg(lambda r: r["lead_directories"].append("notes\\x/"))
        self.refuses("FAIL  registry: the directory 'notes\\x/' (the lead) must be written from the root with a slash at its end")

    def test_a_directory_that_starts_with_a_slash_is_not_written_from_the_root(self):
        self.reg(lambda r: r["lead_directories"].append("/notes/"))
        self.refuses("FAIL  registry: the directory '/notes/' (the lead) must be written from the root with a slash at its end")

    def test_a_pass_line_changed_is_not_followed_by_an_ok_for_the_registry(self):
        self.reg(lambda r: r["registered"][0].update(pass_lines_sha256="0" * 64))
        self.refuses("FAIL  registry: parcel M's pass lines in spec/targets.json are not the ones its gate was registered with",
                     absent="ok    registry")

    # --- what is printed is shown: a note, a line of the environment check

    def test_a_note_that_holds_a_form_feed_is_written_out_and_does_not_start_a_line(self):
        self.gate_copy(work=False)
        self.reg(lambda r: r["registered"][0].update(work="model/lo\x0cop.py"))
        code, out = self.c.run("--no-tests")
        self.assertIn("note  gate M not run: the parcel's work (model/lo\\x0cop.py) does not exist yet", out)
        self.assertNotIn("\x0c", out)

    def test_a_line_of_the_environment_check_that_holds_an_escape_is_written_out(self):
        self.gate_copy()
        self.c.write("env/run", "import subprocess, sys\n"
                                "a = sys.argv[1:]\n"
                                "if a == ['--check']:\n"
                                "    print('image  a\\x1b[2Kb')\n"
                                "    print('ENVIRONMENT: as pinned')\n"
                                "    sys.exit(0)\n"
                                "cmd = a[a.index('--') + 1:]\n"
                                "sys.exit(subprocess.call([sys.executable, '-I', '-B'] + cmd[3:]))\n")
        self.reg(lambda r: r["registered"][0].update(in_image=True))
        code, out = self.c.run("--no-tests")
        self.assertIn("        image  a\\x1b[2Kb\n", out.replace("\r\n", "\n"))
        self.assertNotIn("\x1b", out)
        self.assertIn("gate M passes", out)

    # (TR4) a gate's line, a FAIL and an ok are shown as the note and the environment's line are

    def test_a_line_of_a_gate_s_output_that_holds_an_escape_is_written_out(self):
        self.gate_copy()
        self.c.write(self.fake, "import sys\nprint('PASS  a\\x1b[2Kb')\nprint('GATE M: PASSED')\nsys.exit(0)\n")
        code, out = self.c.run("--no-tests")
        self.assertIn("\nPASS  a\\x1b[2Kb\n", out.replace("\r\n", "\n"))
        self.assertNotIn("\x1b", out)
        self.assertIn("gate M passes", out)

    def test_a_failure_whose_words_hold_a_form_feed_is_written_out_and_does_not_start_a_line(self):
        self.c.write("zzz/a\x0cb.txt", "x\n")
        out = self.refuses("FAIL  registry: zzz/a\\x0cb.txt is under no parcel's directories and not the lead's")
        self.assertNotIn("\x0c", out)

    def test_an_ok_whose_words_hold_an_escape_is_written_out(self):
        reg = self.gate_copy()
        reg["registered"][0]["controls"][1]["name"] = "c-\x1b[2Kpass"
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.c.run("--no-tests", "--controls=M")
        self.assertIn("ok    gate M, control 'c-\\x1b[2Kpass': passed, as it must\n", out.replace("\r\n", "\n"))
        self.assertNotIn("\x1b", out)

    # (TR4) the one command's third round: a control's entry is checked in a plain run, here its command

    def test_a_control_whose_command_is_not_a_list_of_words_is_named_in_a_plain_run(self):
        reg = self.gate_copy()
        # (TR6) since the fifth round (R3) it is named before anything runs, and nothing runs
        for bad in (self.fake + " passed", [], [self.fake, 3]):
            reg["registered"][0]["controls"][1]["command"] = bad
            self.c.put_json("gates/parcels.json", reg)
            out = self.refuses("FAIL  before anything was run: registry: parcel M, control 'c-pass': its command is not a list of words",
                               absent=["ok    registry", "gate M passes"])
            self.assertNotIn("gate M, control", out)

    def test_a_control_entry_that_is_a_list_a_string_a_number_or_null_is_named_before_anything_runs(self):
        # (TR7: WTR6's M9 made "not an object" mean None only, and no test noticed) registry_faults' rule is
        # `not isinstance(c, dict)`; one case for each JSON value that is not an object
        reg = self.gate_copy()
        for bad in ([self.fake, "passed"], "c-pass", 7, None):
            reg["registered"][0]["controls"][1] = bad
            self.c.put_json("gates/parcels.json", reg)
            out = self.refuses("FAIL  before anything was run: registry: parcel M, control #2: the entry is not an object",
                               absent=["ok    registry", "gate M passes"])
            self.assertNotIn("gate M, control", out)

    def test_a_control_with_a_faulty_command_and_a_missing_kept_run_is_named_for_both(self):
        # (TR7: WTR6's M6, the kept run checked only when the command has no fault, survived) both faults of one
        # control, each named before anything runs
        self.gate_copy()
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["controls"][1]["command"] = [self.fake, 3]
        self.c.put_json("gates/parcels.json", reg)
        os.remove(self.c.path(self.kept(1)))
        out = self.refuses(["FAIL  before anything was run: registry: parcel M, control 'c-pass': its command is not a list of words",
                            "FAIL  before anything was run: registry: parcel M, control 'c-pass': its kept run (%s) is not a "
                            "regular file under the gate's directory" % self.kept(1)],
                           absent=["ok    registry", "gate M passes"])
        self.assertNotIn("gate M, control", out)

    def test_a_kept_run_that_differs_after_its_first_line_is_named_at_that_line(self):
        # (TR7: WTR6's M3, the kept run compared on its first line only, survived the test above, whose difference
        # is at line 1) the same first line, a line more at line 2, and the verdict last
        self.gate_copy()
        self.c.write(self.kept(1), "PASS  x 1.25\nPASS  x 9.99\nGATE M: PASSED\n")
        self.refuses("FAIL  gate M, control 'c-pass': the kept run %s is not what the gate prints now (first difference at line 2)" % self.kept(1),
                     "--controls", absent=["control 'c-pass': the kept run %s is what the gate prints now" % self.kept(1)])

    def test_an_empty_kept_run_is_named_in_a_plain_run_and_the_run_does_not_pass(self):
        # (TR7: H174's check is gone, the empty kept run now reaches the last-line comparison with "") an empty
        # kept-run file is named in a plain run, with the verdict it lacks, and the run fails (exit 1); the gate
        # itself is still run, as for every entry check of check_controls, and no control is
        self.gate_copy()
        self.c.write(self.kept(1), "")
        out = self.refuses("FAIL  registry: parcel M, control 'c-pass': its kept run %s does not end with 'GATE M: PASSED', "
                           "the verdict a control that must pass ends with" % self.kept(1), absent=["ok    registry"])
        self.assertNotIn("gate M, control", out)

    # --- compiled files are cleared before a gate is run

    def test_a_pycache_beside_a_source_and_one_beside_none_are_gone_after_a_run_by_either_clearing_neither_held_alone(self):
        # (TR6, WOC4's finding 15: the name said "a compiled file beside its source", which the test no longer
        # planted.) What it plants: model/__pycache__ holding the compiled file of model/loop.py, which is there,
        # and a __pycache__ whose file has no source beside it. (OC4) tests/stray.pyc was taken out: since the
        # fourth round a .pyc outside a __pycache__ is refused, beside its source or not, and the run does not
        # pass; the next test holds that it is removed and named. (TR6) The second is no longer under the gate:
        # since the fifth round a gate's hash covers a compiled file under it, --hash (which then cleared nothing)
        # took it in, and the run's first clearing then changes the gate, so the gate is not run. (TR7: WTR6's finding
        # 2) Both clearings would remove what is planted here, main's before anything runs and run_one's before the
        # gate: a removal of either alone leaves the other to do it, so this test holds the two only together
        # (WTR6's H65 and H240, now H64 and H238, survive it), and its name says so; README item 20. Since the sixth round --hash clears the
        # tree first (OC6, M): the hashes are taken here, before the plants, and not again, or the fixture's own
        # --hash would be what removed them.
        self.gate_copy()
        self.c.hashes_fixed()
        self.assertTrue(os.path.isfile(self.c.path("model/loop.py")))
        self.c.write("model/__pycache__/loop.cpython-312.pyc", "x")
        self.c.write("model/no_source/__pycache__/s.cpython-312.pyc", "x")
        self.assertFalse(os.path.exists(self.c.path("model/no_source/s.py")))
        self.assertTrue(os.path.isfile(self.c.path("model/__pycache__/loop.cpython-312.pyc")))
        self.assertTrue(os.path.isfile(self.c.path("model/no_source/__pycache__/s.cpython-312.pyc")))
        code, out = self.c.run("--no-tests")
        self.assertIn("gate M passes", out)
        self.assertNotIn("FAIL", out)
        self.assertFalse(os.path.exists(self.c.path("model/__pycache__")), "the directory is left")
        self.assertFalse(os.path.exists(self.c.path("model/no_source/__pycache__")), "the directory is left")

    def test_a_compiled_file_is_cleared_before_anything_is_run_even_when_no_gate_is_run(self):
        # (OC4) was: not cleared when no gate is run. The fourth round clears before anything runs (D1c), and a
        # compiled file outside a __pycache__, beside its source or not, is removed and refused there by name.
        self.c.write("tests/stray.py", "")
        self.c.write("tests/stray.pyc", "x")
        self.c.write("tests/bare.pyc", "x")
        code, out = self.c.run("--no-tests")
        self.assertFalse(os.path.exists(self.c.path("tests/stray.pyc")))
        self.assertFalse(os.path.exists(self.c.path("tests/bare.pyc")))
        self.assertNotEqual(code, 0)
        self.assertIn("tests/stray.pyc (", out)
        self.assertIn("FAIL  before anything was run: Python would load these in place of a source", out)
        self.assertIn("tests/bare.pyc (a compiled file outside a __pycache__", out)

    def test_a_source_file_named_for_a_compiled_one_is_left_alone(self):
        self.gate_copy()
        self.c.write("model/notes.pyc.txt", "x\n")
        self.c.run("--no-tests")
        self.assertTrue(os.path.exists(self.c.path("model/notes.pyc.txt")))


class KeepOut(unittest.TestCase):
    """The command closes its own process to others where the system has a way to. gates/run is loaded as a module and the
    system call is replaced by a made-up one, so that this can be held on any machine."""

    def load(self):
        loader = importlib.machinery.SourceFileLoader("gates_run_under_test", os.path.join(ROOT, "gates", "run"))
        mod = importlib.util.module_from_spec(importlib.util.spec_from_loader("gates_run_under_test", loader))
        loader.exec_module(mod)
        return mod

    def keep_out(self, platform, returns):
        mod = self.load()
        lib = mock.Mock()
        lib.prctl.return_value = returns
        with mock.patch.object(mod.sys, "platform", platform), mock.patch("ctypes.CDLL", return_value=lib) as cdll, \
                mock.patch("ctypes.get_errno", return_value=13):
            try:
                mod.keep_out()
                error = None
            except SystemExit as exc:
                error = str(exc)
        return lib, cdll, error

    def test_on_linux_the_process_is_made_not_dumpable(self):
        lib, cdll, error = self.keep_out("linux", 0)
        self.assertIsNone(error)
        lib.prctl.assert_called_once_with(4, 0, 0, 0, 0)

    def test_on_linux_a_refusal_of_the_system_stops_the_command_by_name(self):
        lib, cdll, error = self.keep_out("linux", -1)
        self.assertEqual(error, "gates/run could not close its own process to others (prctl failed, errno 13)")

    def test_where_there_is_no_way_nothing_is_asked(self):
        lib, cdll, error = self.keep_out("win32", -1)
        self.assertIsNone(error)
        cdll.assert_not_called()

    def test_the_command_closes_itself_before_it_does_anything_else(self):
        mod = self.load()
        seen = []
        buf = io.StringIO()
        with mock.patch.object(mod, "keep_out", side_effect=lambda: seen.append("closed")), contextlib.redirect_stdout(buf):
            code = mod.main(["--hash"])
        self.assertEqual(code, 0)
        self.assertEqual(seen, ["closed"])
        self.assertIn("M pass_lines ", buf.getvalue())

    def test_an_argument_the_command_does_not_know_is_refused_before_it_closes_itself(self):
        mod = self.load()
        with mock.patch.object(mod, "keep_out", side_effect=AssertionError("closed first")), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(mod.main(["--nonsense"]), 2)


if __name__ == "__main__":
    unittest.main()
