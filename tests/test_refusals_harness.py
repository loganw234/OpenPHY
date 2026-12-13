"""The removal harness's own tests (tests/fixtures/refusals/mutate.py).

The harness removes each refusal in turn and says which removals the tests do not catch. These tests hold what
it must not get wrong, by its behaviour and not by its text:
  - what a removal's word is (verdict): a catch is a test that passed on the unbroken tree and now fails; a module
    that could not be loaded, an exit code with no test named, a failing test that did not pass on the unbroken
    tree are not; a removal in CENTRAL is caught only by the tests CENTRAL names for it;
  - that the runner runs every test to the end and takes each result from its own file, not from what is printed;
  - that every removal chosen is in the total (tally, and a whole run with a stand-in runner that raises);
  - that the unbroken tree, the harness's own tests with it, must pass before anything is removed;
  - that a run's record says which tree it is of, and a record of another tree is refused;
  - that two removals of one text, or a removal that changes nothing, are refused;
  - that a run not asked for exactly starts nothing;
  - (TR5) that the unbroken run is made twice for every group and its names compared in every group; that the date
    is the time in UTC; that a LIMITED name of no removal or of two is refused by `run` as by `list`, that LIMITED's
    tests are run on the unbroken tree in every mode, and that a part run goes before LIMITED; that a removal in
    NOT_REFUSALS is left out of the count; that an exit code is a return of main's; that a match's cases are walked;
    that --names-for runs each removal on its own tests; and that a CENTRAL test the run does not run is named.
Only one test starts a process (a run of the runner on two made-up tests, a second or so); the rest replace the
runner, the copy of the tree and the temporary directory with stand-ins. No removal is made in the real tree.
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B, C = "tests.test_x.T.test_a", "tests.test_x.T.test_b", "tests.test_x.T.test_c"
NOT_LOADED = "unittest.loader._FailedTest.tests.test_x"


def harness():
    path = os.path.join(ROOT, "tests", "fixtures", "refusals", "mutate.py")
    spec = importlib.util.spec_from_file_location("refusals_mutate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Verdict(unittest.TestCase):
    def setUp(self):
        self.m = harness()

    def test_tests_that_pass_with_the_refusal_gone_are_survived(self):
        self.assertEqual(self.m.verdict(0, [("ok", A), ("ok", B)], {A, B}), "SURVIVED")

    def test_a_test_that_passed_on_the_unbroken_tree_and_fails_is_caught(self):
        self.assertEqual(self.m.verdict(1, [("FAIL", A), ("ok", B)], {A, B}), "CAUGHT")

    def test_a_test_that_passed_on_the_unbroken_tree_and_errors_is_caught(self):
        self.assertEqual(self.m.verdict(1, [("ERROR", A)], {A, B}), "CAUGHT")

    def test_a_failing_test_that_did_not_pass_on_the_unbroken_tree_is_not_a_catch(self):
        self.assertEqual(self.m.verdict(1, [("FAIL", C), ("ok", A)], {A, B}), "UNNAMED")

    def test_a_module_that_could_not_be_loaded_is_a_word_of_its_own(self):
        self.assertEqual(self.m.verdict(1, [("ERROR", NOT_LOADED)], {A, B}), "UNLOADED")

    def test_an_error_that_names_no_test_method_is_not_a_catch(self):
        self.assertEqual(self.m.verdict(1, [("ERROR", "setUpClass (tests.test_x.T)")], {A, B}), "UNNAMED")

    def test_a_bad_exit_code_that_names_no_test_is_not_caught(self):
        self.assertEqual(self.m.verdict(1, [], {A}), "UNNAMED")
        self.assertEqual(self.m.verdict(-9, [("ok", A)], {A}), "UNNAMED")

    def test_a_run_that_did_not_end_is_a_timeout(self):
        self.assertEqual(self.m.verdict(None, [("FAIL", A)], {A}), "TIMEOUT")

    def test_a_central_removal_is_caught_only_by_the_test_named_for_it(self):
        self.assertEqual(self.m.verdict(1, [("FAIL", A)], {A, B}, (B,)), "MISSED")
        self.assertEqual(self.m.verdict(1, [("FAIL", A), ("FAIL", B)], {A, B}, (B,)), "CAUGHT")

    def test_a_central_removal_with_two_tests_named_needs_both(self):
        self.assertEqual(self.m.verdict(1, [("FAIL", A)], {A, B}, (A, B)), "MISSED")
        self.assertEqual(self.m.verdict(1, [("ERROR", A), ("FAIL", B)], {A, B}, (A, B)), "CAUGHT")


class Runner(unittest.TestCase):
    """The runner itself, on two made-up tests in a scratch directory (a second or so)."""

    def test_every_test_runs_to_the_end_and_each_result_is_taken_from_its_own_file(self):
        m = harness()
        d = tempfile.mkdtemp(prefix="openphy-harness-")
        self.addCleanup(shutil.rmtree, d, True)
        os.makedirs(os.path.join(d, "tree", "tests"))
        with io.open(os.path.join(d, "tree", "tests", "__init__.py"), "w", encoding="utf-8") as f:
            f.write("")
        with io.open(os.path.join(d, "tree", "tests", "test_x.py"), "w", encoding="utf-8") as f:
            f.write("import unittest\n\n\nclass T(unittest.TestCase):\n"
                    "    def test_a(self):\n        print('ok tests.test_x.T.test_c')\n        self.assertEqual(1, 2)\n\n"
                    "    def test_b(self):\n        print('FAIL tests.test_x.T.test_c')\n\n"
                    "    def test_c(self):\n        for i in (1, 2):\n            with self.subTest(i=i):\n                self.assertEqual(i, 1)\n\n"
                    "    def test_d(self):\n        import sys\n"
                    "        self.assertEqual((sys.flags.isolated, sys.flags.dont_write_bytecode), (1, 1))\n")
        code, out, secs, results = m.run_tests(os.path.join(d, "tree"), ["tests.test_x"], 60)
        self.assertEqual(code, 1, out)
        # test_d passes only in a runner started with -I and -B (TR5: WTR4's K9 took -I out and no test failed)
        self.assertEqual(sorted(set(results)), [("FAIL", A), ("FAIL", C), ("ok", B), ("ok", "tests.test_x.T.test_d")], out)
        self.assertEqual(m.failing(results), [A, C])
        self.assertFalse(os.path.exists(os.path.join(d, "tree.marks.txt")))
        left = [p for p, dirs, files in os.walk(d) if "__pycache__" in dirs or any(f.endswith(".pyc") for f in files)]
        self.assertEqual(left, [], "the runner left compiled files (it runs with -I -B)")


def fake(i, text, central=(), rel="spec/pad.py", name=None):
    return {"id": "Z%d" % i, "name": name or "made-up removal %d" % i, "file": rel, "text": text, "auto": False,
            "central": tuple(central), "old": "the text before " + text, "new": text}


class FakeClock(object):
    """A stand-in for the datetime module: the time in UTC is 2026-01-02 03:04:05, and the machine's own clock, asked
    with no zone, says 2026-01-01 20:04:05 (seven hours behind), so a local time cannot pass for UTC."""
    import datetime as _real
    timezone = _real.timezone

    class datetime(object):
        @staticmethod
        def now(tz=None):
            import datetime as real
            if tz is not None:
                return real.datetime(2026, 1, 2, 3, 4, 5, tzinfo=real.timezone.utc).astimezone(tz)
            return real.datetime(2026, 1, 1, 20, 4, 5)


class Run(unittest.TestCase):
    """A whole run, with stand-ins for the copy of the tree and the runner: a stand-in runner reads which removal
    is in its copy and answers as it is told."""

    def setUp(self):
        self.m = harness()
        self.m.CENTRAL = []
        self.m.LIMITED = {}             # the real list's names are no made-up removal's, and would be refused
        self.m.NOT_REFUSALS = []
        self.base = tempfile.mkdtemp(prefix="openphy-harness-")
        self.addCleanup(shutil.rmtree, self.base, True)
        self.calls = []

        def copy_tree(dst):
            os.makedirs(os.path.join(dst, "spec"))
        self.m.copy_tree = copy_tree

    def stand_in(self, answers, clean=(0, [("ok", A), ("ok", B)])):
        """answers: the text a removal writes -> (exit code, results), or an exception to raise."""
        def run_tests(tree, modules, timeout):
            self.calls.append((os.path.basename(tree), tuple(modules)))
            if os.path.basename(tree) == "clean":
                return clean[0], "", 0.0, list(clean[1])
            with io.open(os.path.join(tree, "spec", "pad.py"), encoding="utf-8") as f:
                said = answers[f.read()]
            if isinstance(said, BaseException):
                raise said
            return said[0], "", 0.0, list(said[1])
        self.m.run_tests = run_tests

    def run_it(self, muts, *argv):
        self.m.all_mutants = lambda: muts
        out = os.path.join(self.base, "out.txt")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = self.m.cmd_run(["--file", "spec/pad.py", "--out", out] + list(argv))
        text = ""
        if os.path.exists(out):
            with io.open(out, encoding="utf-8") as f:
                text = f.read()
        return code, text, buf.getvalue()

    def test_a_worker_that_raises_gives_its_removal_a_word_and_the_rest_are_still_counted(self):
        self.stand_in({"X1": (1, [("FAIL", A)]), "X2": OSError("the disk is full"), "X3": (1, [("FAIL", A)])})
        code, text, printed = self.run_it([fake(1, "X1"), fake(2, "X2"), fake(3, "X3")], "--workers", "1")
        self.assertEqual(code, 1, printed)
        self.assertIn("DIED      Z2  made-up removal 2   worker 0 raised OSError: the disk is full", text)
        self.assertIn("NOT RUN   Z3  made-up removal 3   no worker was left to run it", text)
        self.assertIn("TOTAL {'CAUGHT': 1, 'DIED': 1, 'NOT RUN': 1} of 3 chosen", text)     # each word is counted
        self.assertNotIn("LOST", text)
        self.assertEqual(text.rstrip().splitlines()[-1], "1 of 3 caught: NOT ALL")

    def test_with_two_workers_one_that_raises_leaves_the_other_to_run_the_rest(self):
        self.stand_in({"X1": OSError("gone"), "X2": (1, [("FAIL", A)]), "X3": (1, [("FAIL", A)]), "X4": (1, [("FAIL", A)])})
        code, text, printed = self.run_it([fake(i, "X%d" % i) for i in (1, 2, 3, 4)], "--workers", "2")
        self.assertEqual(code, 1, printed)
        self.assertIn("DIED      Z1", text)
        total = [l for l in text.splitlines() if l.startswith("TOTAL ")]
        self.assertEqual(len(total), 1, text)
        self.assertIn("'DIED': 1", total[0])
        self.assertTrue(total[0].endswith(" of 4 chosen"), total[0])
        self.assertNotIn("LOST", text)
        self.assertEqual(text.rstrip().splitlines()[-1], "3 of 4 caught: NOT ALL")

    def test_a_run_in_which_every_removal_is_caught_exits_zero_and_says_so_last(self):
        self.stand_in({"X1": (1, [("FAIL", A)]), "X2": (1, [("ERROR", B)])})
        code, text, printed = self.run_it([fake(1, "X1"), fake(2, "X2")], "--workers", "1")
        self.assertEqual(code, 0, printed)
        self.assertEqual(text.rstrip().splitlines()[-1], "2 of 2 caught")
        self.assertIn("CAUGHT    Z1  made-up removal 1   failing 1: %s" % A, text)

    def test_the_record_begins_with_the_date_the_machine_the_tree_and_the_unbroken_run(self):
        self.stand_in({"X1": (1, [("FAIL", A)])})
        code, text, printed = self.run_it([fake(1, "X1")], "--workers", "1")
        lines = text.splitlines()
        self.assertRegex(lines[0], r"^date: 20\d\d-\d\d-\d\dT\d\d:\d\d:\d\dZ \(UTC\)$")
        self.assertTrue(lines[1].startswith("machine: "), lines[1])
        self.assertEqual(lines[2].split()[:2], ["tree:", "sha256"])
        self.assertEqual(lines[2].split()[2], self.m.tree_hash())
        self.assertIn("tests/test_refusals_harness.py", lines[2])
        self.assertTrue(lines[3].startswith("chosen: 1 removals: Z1"), lines[3])
        self.assertTrue(lines[4].startswith("CLEAN     spec/pad.py"), lines[4])

    def test_an_unbroken_tree_whose_test_names_change_between_two_runs_stops_the_run(self):
        self.stand_in({"X1": (1, [("FAIL", A)])})
        cleans = []

        def run_tests(tree, modules, timeout):
            self.calls.append((os.path.basename(tree), tuple(modules)))
            if os.path.basename(tree) == "clean":
                cleans.append(1)
                return 0, "", 0.0, [("ok", A), ("ok", "tests.test_x.T.test_b (path='/tmp/tmp%d')" % len(cleans))]
            return 1, "", 0.0, [("FAIL", A)]
        self.m.run_tests = run_tests
        code, text, printed = self.run_it([fake(1, "X1")], "--workers", "1")
        self.assertEqual(code, 4, printed)
        self.assertIn("the two unbroken runs name different tests", text)
        self.assertNotIn("Z1  made-up", text)
        self.assertEqual([t for t, m in self.calls if t != "clean"], [])

    def test_a_removal_in_limited_runs_only_the_tests_named_for_it_and_its_line_says_so(self):
        self.stand_in({"X1": (1, [("FAIL", A)]), "X2": (1, [("FAIL", A)])})
        self.m.LIMITED = {"made-up removal 1": [A]}
        code, text, printed = self.run_it([fake(1, "X1"), fake(2, "X2")], "--workers", "1")
        self.assertEqual(code, 0, printed)
        ran = [mods for tree, mods in self.calls if tree != "clean"]
        self.assertEqual(sorted(ran), sorted([(A,), tuple(self.m.TEST_FILES["spec/pad.py"] + [x for x in self.m.NEW_FILES["spec/pad.py"] if x not in self.m.TEST_FILES["spec/pad.py"]])]), self.calls)
        self.assertIn("CAUGHT    Z1  made-up removal 1   failing 1: %s" % A, text)
        self.assertRegex(text, r"CAUGHT    Z1  .*; LIMITED to 1 tests by name  \(0 s\)")
        self.assertNotRegex(text, r"Z2 .*LIMITED")

    def test_the_record_says_whether_it_was_made_in_a_container_of_the_pinned_image_and_names_the_image(self):
        import json
        with io.open(os.path.join(ROOT, "env", "kits.json"), encoding="utf-8") as f:
            image = json.load(f)["image"]
        for inside, want in (("1", "container %s, in the pinned image %s:%s@%s" % ("%s", image["name"], image["tag"], image["digest"])),
                             (None, "%s (not in the pinned image)")):
            before = os.environ.get("OPENPHY_IN_IMAGE")
            if inside is None:
                os.environ.pop("OPENPHY_IN_IMAGE", None)
            else:
                os.environ["OPENPHY_IN_IMAGE"] = inside
            try:
                self.stand_in({"X1": (1, [("FAIL", A)])})
                code, text, printed = self.run_it([fake(1, "X1")], "--workers", "1")
            finally:
                if before is None:
                    os.environ.pop("OPENPHY_IN_IMAGE", None)
                else:
                    os.environ["OPENPHY_IN_IMAGE"] = before
            host = os.environ.get("COMPUTERNAME") or os.uname().nodename
            self.assertTrue(text.splitlines()[1].startswith("machine: " + want % host + "; python "), text.splitlines()[1])

    def test_the_unbroken_run_includes_the_harness_s_own_tests_and_their_names_are_kept(self):
        self.stand_in({"X1": (1, [("FAIL", C)])})
        code, text, printed = self.run_it([fake(1, "X1")], "--workers", "1", "--tests", "all")
        self.assertIn(("clean", (self.m.HARNESS_TESTS,)), self.calls)
        self.assertIn("UNNAMED   Z1", text)          # C did not pass on the unbroken tree, so its failing is no catch
        self.assertEqual(code, 1)

    def test_an_unbroken_tree_that_does_not_pass_stops_the_run_before_anything_is_removed(self):
        self.stand_in({"X1": (1, [("FAIL", A)])}, clean=(1, [("ok", A), ("FAIL", B)]))
        code, text, printed = self.run_it([fake(1, "X1")], "--workers", "1")
        self.assertEqual(code, 4, printed)
        self.assertIn("NOT CLEAN", text)
        self.assertNotIn("w0", [c[0] for c in self.calls])

    def test_an_unbroken_tree_whose_failure_is_only_in_the_results_still_stops_the_run(self):
        self.stand_in({"X1": (1, [("FAIL", A)])}, clean=(0, [("ok", A), ("ERROR", B)]))
        self.assertEqual(self.run_it([fake(1, "X1")], "--workers", "1")[0], 4)

    def test_a_central_test_that_did_not_pass_on_the_unbroken_tree_stops_the_run(self):
        self.stand_in({"X1": (1, [("FAIL", A)])})
        code, text, printed = self.run_it([fake(1, "X1", central=["tests.test_budget.T.test_gone"])], "--workers", "1")
        self.assertEqual(code, 4, printed)
        self.assertIn("CENTRAL names tests.test_budget.T.test_gone", text)

    def test_a_run_of_named_tests_runs_those_and_says_it_is_a_part_run(self):
        self.stand_in({"X1": (1, [("FAIL", A)])})
        code, text, printed = self.run_it([fake(1, "X1")], "--workers", "1", "--names", "%s,%s" % (A, B))
        self.assertIn(("w0", (A, B)), self.calls)
        self.assertIn(("clean", (A, B)), self.calls)
        self.assertIn("only the tests named (a part run): %s,%s" % (A, B), text.splitlines()[1])
        self.assertEqual(code, 0, printed)

    def test_a_central_removal_caught_by_another_test_is_missed_and_fails_the_run(self):
        self.stand_in({"X1": (1, [("FAIL", A)])}, clean=(0, [("ok", A), ("ok", "tests.test_budget.T.test_b")]))
        code, text, printed = self.run_it([fake(1, "X1", central=["tests.test_budget.T.test_b"])], "--workers", "1")
        self.assertEqual(code, 1, printed)
        self.assertIn("MISSED    Z1", text)

    # ---- TR5: what WTR4 broke and no test saw (its finding 8), and what this round added

    def test_names_that_change_in_the_second_group_only_stop_the_run(self):
        """The first group's names are the same both times; only the harness's own (the second group) change."""
        cleans = []

        def run_tests(tree, modules, timeout):
            self.calls.append((os.path.basename(tree), tuple(modules)))
            if os.path.basename(tree) == "clean":
                if tuple(modules) == (self.m.HARNESS_TESTS,):
                    cleans.append(1)
                    return 0, "", 0.0, [("ok", "tests.test_refusals_harness.T.test_h (path='/tmp/t%d')" % len(cleans))]
                return 0, "", 0.0, [("ok", A), ("ok", B)]
            return 1, "", 0.0, [("FAIL", A)]
        self.m.run_tests = run_tests
        code, text, printed = self.run_it([fake(1, "X1")], "--workers", "1")
        self.assertEqual(code, 4, printed)
        self.assertIn("NOT CLEAN the harness", text)
        self.assertIn("the two unbroken runs name different tests", text)
        self.assertEqual([t for t, m in self.calls if t != "clean"], [])

    def test_the_unbroken_run_is_made_twice_for_every_group(self):
        self.stand_in({"X1": (1, [("FAIL", A)])})
        try:
            self.run_it([fake(1, "X1")], "--workers", "1")
        except Exception:
            pass                        # a run made once may stop by an error; what was run is the assertion
        cleans = {}
        for tree, mods in self.calls:
            if tree == "clean":
                cleans[mods] = cleans.get(mods, 0) + 1
        self.assertEqual(cleans, {tuple(self.m.TEST_FILES["spec/pad.py"]): 2, (self.m.HARNESS_TESTS,): 2}, self.calls)

    def two_files(self, answers):
        """A run of removals in two files, spec/budget.py's group first: its unbroken tests answer B, spec/pad.py's A,
        the harness's C. A worker's answer is looked up by whichever file of its copy holds a removal's text."""
        groups = {tuple(sorted(set(self.m.TEST_FILES["spec/budget.py"] + self.m.NEW_FILES["spec/budget.py"]))): B,
                  tuple(sorted(set(self.m.TEST_FILES["spec/pad.py"] + self.m.NEW_FILES["spec/pad.py"]))): A,
                  (self.m.HARNESS_TESTS,): C}

        def copy_tree(dst):
            os.makedirs(os.path.join(dst, "spec"))
        self.m.copy_tree = copy_tree

        def run_tests(tree, modules, timeout):
            self.calls.append((os.path.basename(tree), tuple(modules)))
            if os.path.basename(tree) == "clean":
                return 0, "", 0.0, [("ok", groups[tuple(sorted(set(modules)))])]
            for name in ("pad.py", "budget.py"):
                path = os.path.join(tree, "spec", name)
                if os.path.exists(path):
                    with io.open(path, encoding="utf-8") as f:
                        said = answers.get(f.read())
                    if said:
                        return said[0], "", 0.0, list(said[1])
            raise AssertionError("no removal in the copy")
        self.m.run_tests = run_tests
        muts = [fake(1, "X1"), fake(2, "X2", rel="spec/budget.py")]
        self.m.all_mutants = lambda: muts
        out = os.path.join(self.base, "out.txt")
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            code = self.m.cmd_run(["--tests", "all", "--workers", "1", "--out", out])
        with io.open(out, encoding="utf-8") as f:
            return code, f.read(), buf.getvalue()

    def test_a_test_that_passed_in_any_group_is_one_a_removal_can_be_caught_by(self):
        code, text, printed = self.two_files({"X1": (1, [("FAIL", A)]), "X2": (1, [("FAIL", B)])})
        self.assertIn("CAUGHT    Z1", text)
        self.assertIn("CAUGHT    Z2", text)
        self.assertEqual((code, text.rstrip().splitlines()[-1]), (0, "2 of 2 caught"), text)

    def test_a_limited_name_of_no_removal_is_refused_by_run_as_by_list(self):
        self.stand_in({"X1": (1, [("FAIL", A)])})
        self.m.LIMITED = {"no such removal": [A]}
        self.assertEqual(self.m.list_refusals([fake(1, "X1")]), ["LIMITED  'no such removal' is the name of no removal"])
        code, text, printed = self.run_it([fake(1, "X1")], "--workers", "1")
        self.assertEqual(code, 2, printed)
        self.assertIn("LIMITED  'no such removal' is the name of no removal", printed)
        self.assertEqual(self.calls, [])

    def test_a_part_run_runs_the_tests_it_names_for_a_limited_removal_and_its_line_does_not_say_limited(self):
        self.stand_in({"X1": (1, [("FAIL", A)])})
        self.m.LIMITED = {"made-up removal 1": [B]}
        code, text, printed = self.run_it([fake(1, "X1")], "--workers", "1", "--names", A)
        self.assertEqual([m for t, m in self.calls if t != "clean"], [(A,)], self.calls)
        self.assertIn("CAUGHT    Z1", text)
        self.assertNotIn("LIMITED", text)

    def test_the_tests_limited_names_are_run_on_the_unbroken_tree_and_must_pass_there(self):
        lim = "tests.test_refusals_run.Refusals.test_q"
        self.m.LIMITED = {"made-up removal 1": [lim]}
        for passes in (True, False):
            with self.subTest(passes=passes):
                self.calls = []
                self.stand_in({"X1": (1, [("FAIL", lim)])},
                              clean=(0, [("ok", A), ("ok", B)] + ([("ok", lim)] if passes else [])))
                code, text, printed = self.run_it([fake(1, "X1")], "--workers", "1", "--tests", "existing")
                ran = [m for t, m in self.calls if t == "clean"]
                self.assertIn(tuple(self.m.TEST_FILES["spec/pad.py"]) + (lim,), ran, self.calls)
                if passes:
                    self.assertEqual(code, 0, text)
                    self.assertEqual([m for t, m in self.calls if t != "clean"], [(lim,)])
                else:
                    self.assertEqual(code, 4, text)
                    self.assertIn("LIMITED names %s, and that test did not pass on the unbroken tree" % lim, text)
                    self.assertEqual([m for t, m in self.calls if t != "clean"], [])

    def test_the_record_s_date_is_the_time_in_utc_and_not_the_machine_s_own(self):
        self.stand_in({"X1": (1, [("FAIL", A)])})
        self.m.datetime = FakeClock
        code, text, printed = self.run_it([fake(1, "X1")], "--workers", "1")
        self.assertEqual(text.splitlines()[0], "date: 2026-01-02T03:04:05Z (UTC)")

    def test_only_openphy_in_image_set_to_1_says_the_run_is_in_the_image(self):
        host = os.environ.get("COMPUTERNAME") or os.uname().nodename
        before = os.environ.get("OPENPHY_IN_IMAGE")
        try:
            for value in ("0", "yes", ""):
                with self.subTest(value=value):
                    os.environ["OPENPHY_IN_IMAGE"] = value
                    self.assertEqual(self.m.machine(), "%s (not in the pinned image)" % host)
        finally:
            if before is None:
                os.environ.pop("OPENPHY_IN_IMAGE", None)
            else:
                os.environ["OPENPHY_IN_IMAGE"] = before

    def test_a_removal_that_is_not_a_refusal_is_left_out_of_what_was_chosen_and_said_so(self):
        self.stand_in({"X1": (1, [("FAIL", A)]), "X2": (0, [("ok", A)])})
        self.m.NOT_REFUSALS = [("made-up removal 2", "it cannot be reached")]
        code, text, printed = self.run_it([fake(1, "X1"), fake(2, "X2")], "--workers", "1")
        self.assertEqual(code, 0, text)
        self.assertIn("NOT A REFUSAL  Z2  made-up removal 2: it cannot be reached; left out of this run", text)
        self.assertTrue(text.splitlines()[3].startswith("chosen: 1 removals: Z1"), text)
        self.assertEqual(text.rstrip().splitlines()[-1], "1 of 1 caught")
        self.assertEqual(len([t for t, m in self.calls if t != "clean"]), 1)

    def names_for(self, raw, muts=None):
        """A --names-for file of the text raw (a str), or of the object raw with each removal's own signature where
        its value says "SIG"."""
        path = os.path.join(self.base, "names.json")
        if not isinstance(raw, str):
            by_name = dict((m["name"], m) for m in (muts or []))     # a value without "SIG" is written as it is
            raw = json.dumps(dict((k, dict(v, sha256=self.m.signature(by_name[k])) if isinstance(v, dict) and v.get("sha256") == "SIG"
                                   else v) for k, v in raw.items()))
        with io.open(path, "w", encoding="utf-8") as f:
            f.write(raw)
        return path

    def test_names_for_runs_each_removal_on_its_own_tests_and_the_unbroken_tree_on_all_of_them(self):
        self.stand_in({"X1": (1, [("FAIL", A)]), "X2": (1, [("FAIL", B)])})
        self.m.defined_tests = lambda: {A, B, C}
        muts = [fake(1, "X1"), fake(2, "X2")]
        path = self.names_for({"made-up removal 1": {"sha256": "SIG", "tests": [A]},
                               "made-up removal 2": {"sha256": "SIG", "tests": [B]}}, muts)
        code, text, printed = self.run_it(muts, "--workers", "1", "--names-for", path)
        self.assertEqual(code, 0, text)
        self.assertEqual([m for t, m in self.calls if t != "clean"], [(A,), (B,)])
        self.assertIn(("clean", (A, B)), self.calls)
        self.assertIn("each removal on the tests named for it in %s (its sha256 " % path, text.splitlines()[1])
        path = self.names_for({"made-up removal 1": {"sha256": "SIG", "tests": [A]}}, muts)
        self.calls = []
        try:
            code, text, printed = self.run_it(muts, "--workers", "1", "--names-for", path)
        except Exception as exc:        # (TR7: WTR6's Ka was caught only by this KeyError) a failure, not an error
            self.fail("a removal with no entry in the map was run: %r" % exc)
        self.assertEqual(code, 2, printed)
        self.assertIn("--names-for: no tests are named for Z2", printed)
        self.assertEqual(self.calls, [])

    def test_names_for_keys_a_removal_by_its_name_so_an_entry_added_at_the_head_moves_nothing(self):
        # (TR7: WTR6's finding 4, probe P4: one entry put at the head of MANUAL moved every id after it, and an old
        # map ran another removal under an old id with no word)
        self.stand_in({"X0": (1, [("FAIL", C)]), "X1": (1, [("FAIL", A)]), "X2": (1, [("FAIL", B)])})
        self.m.defined_tests = lambda: {A, B, C}
        before = [fake(1, "X1", name="alpha"), fake(2, "X2", name="beta")]
        path = self.names_for({"beta": {"sha256": "SIG", "tests": [B]}}, before)
        after = [fake(1, "X0", name="new at the head"), fake(2, "X1", name="alpha"), fake(3, "X2", name="beta")]
        code, text, printed = self.run_it(after, "--workers", "1", "--only", "beta", "--names-for", path)
        self.assertEqual(code, 0, printed + text)
        self.assertEqual([m for t, m in self.calls if t != "clean"], [(B,)])
        self.assertIn("CAUGHT    Z3  beta", text)

    def test_a_names_for_map_with_a_fault_is_refused_by_name_and_starts_nothing(self):
        # (TR7: WTR6's finding 4 and Kb) one case for each check of names_for_map, in its order, and --names with it
        self.m.defined_tests = lambda: {A, B, C}
        muts = [fake(1, "X1"), fake(2, "X2")]
        one = "made-up removal 1"
        other = dict(muts[0], new="another text")
        cases = [
            ("not JSON", "{not json", "cannot be read as a JSON object of its own"),
            ("a duplicate key", '{"%s": {"sha256": "x", "tests": ["%s"]}, "%s": {"sha256": "x", "tests": ["%s"]}}' % (one, A, one, A),
             "the key %r appears twice" % one),
            ("a list", "[]", "is not a JSON object (it is list)"),
            ("no removal's name", {"made-up removal 9": {"sha256": "x", "tests": [A]}}, "names 'made-up removal 9', which is no removal's name"),
            ("a value that is a list", {one: [A]}, "the entry for %r is not an object of exactly" % one),
            ("a key too many", {one: {"sha256": "SIG", "tests": [A], "x": 1}}, "the entry for %r is not an object of exactly" % one),
            ("another text's signature", {one: {"sha256": self.m.signature(other), "tests": [A]}}, "the entry for %r was made for another text of it" % one),
            ("no tests", {one: {"sha256": "SIG", "tests": []}}, "the tests for %r are not a list of one or more test names" % one),
            ("tests as a string", {one: {"sha256": "SIG", "tests": A}}, "the tests for %r are not a list of one or more test names" % one),
            ("a test that is not text", {one: {"sha256": "SIG", "tests": [A, 3]}}, "the tests for %r are not a list of one or more test names" % one),
            ("a test that is no test", {one: {"sha256": "SIG", "tests": ["tests.test_x.T.test_gone"]}},
             "the tests for %r name tests.test_x.T.test_gone, which is no test of tests/" % one),
        ]
        for what, raw, words in cases:
            with self.subTest(what):
                self.calls = []
                self.stand_in({"X1": (1, [("FAIL", A)]), "X2": (1, [("FAIL", B)])})
                path = self.names_for(raw, muts)
                code, text, printed = self.run_it(muts, "--workers", "1", "--names-for", path)
                self.assertEqual(code, 2, printed)
                self.assertIn("mutate.py run: --names-for: ", printed)
                self.assertIn(words, printed)
                self.assertIn("nothing was started", printed)
                self.assertEqual(self.calls, [])
        with self.subTest("--names with --names-for"):
            path = self.names_for({one: {"sha256": "SIG", "tests": [A]}}, muts)
            code, text, printed = self.run_it(muts, "--workers", "1", "--names", A, "--names-for", path)
            self.assertEqual(code, 2, printed)
            self.assertIn("--names and --names-for: give one", printed)
            self.assertEqual(self.calls, [])
        with self.subTest("a file that is not there"):
            code, text, printed = self.run_it(muts, "--workers", "1", "--names-for", os.path.join(self.base, "absent.json"))
            self.assertEqual(code, 2, printed)
            self.assertIn("cannot be read as a JSON object of its own", printed)

    def test_a_central_test_of_a_module_the_run_does_not_run_is_named_and_not_asked_for(self):
        self.stand_in({"X1": (1, [("FAIL", A)])})
        code, text, printed = self.run_it([fake(1, "X1", central=["tests.test_elsewhere.T.test_z"])], "--workers", "1")
        self.assertEqual(code, 0, text)
        self.assertRegex(text, r"CAUGHT    Z1  .*; CENTRAL not in this run: tests\.test_elsewhere\.T\.test_z")


class Tally(unittest.TestCase):
    def setUp(self):
        self.m = harness()

    def test_every_removal_caught_is_the_only_exit_code_of_zero(self):
        self.assertEqual(self.m.tally(["CAUGHT"] * 3, 0, 3), ({"CAUGHT": 3}, 3, 0))

    def test_each_other_word_alone_makes_the_run_fail(self):
        for word in ("SURVIVED", "UNNAMED", "UNLOADED", "MISSED", "TIMEOUT", "DIED", "NOT RUN"):
            with self.subTest(word=word):
                n, total, code = self.m.tally(["CAUGHT", "CAUGHT", word], 0, 3)
                self.assertEqual((total, n[word], code), (3, 1, 1))

    def test_a_removal_that_does_not_apply_stays_in_the_total_and_fails_the_run(self):
        n, total, code = self.m.tally(["CAUGHT"] * 3, 2, 5)
        self.assertEqual((total, n["NOT APPLIED"], code), (5, 2, 1))

    def test_the_total_is_the_number_chosen_and_a_shortfall_is_counted_and_fails_the_run(self):
        n, total, code = self.m.tally(["CAUGHT"] * 2, 0, 3)
        self.assertEqual((total, n["LOST"], code), (3, 1, 1))

    def test_a_run_of_nothing_is_not_a_pass(self):
        self.assertEqual(self.m.tally([], 0, 0)[2], 1)


class TheList(unittest.TestCase):
    def setUp(self):
        self.m = harness()

    def made_up_only(self):
        self.m.CENTRAL, self.m.LIMITED, self.m.NOT_REFUSALS = [], {}, []

    def test_two_removals_of_one_text_are_refused_by_list_and_by_run_both_named(self):
        same = [fake(1, "X"), fake(2, "X")]
        self.m.all_mutants = lambda: same
        self.made_up_only()
        self.assertEqual(self.m.list_refusals(same), ["SAME TEXT  Z1 and Z2 (spec/pad.py): the two removals make the same file; one must go or be mended"])
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            self.assertEqual(self.m.cmd_run(["--file", "spec/pad.py"]), 2)
        self.assertIn("SAME TEXT  Z1 and Z2", buf.getvalue())

    def test_a_removal_that_changes_nothing_is_refused(self):
        unbroken = self.m.read("spec/pad.py")
        self.made_up_only()
        self.assertEqual(self.m.list_refusals([fake(1, unbroken)]),
                         ["SAME TEXT  Z1 and the unbroken file (spec/pad.py): the two removals make the same file; one must go or be mended"])

    def test_a_central_entry_that_names_no_removal_is_refused(self):
        self.made_up_only()
        self.m.CENTRAL = [("no such removal", ["tests.x.T.test_y"])]
        self.assertEqual(self.m.list_refusals([fake(1, "X")]), ["CENTRAL  'no such removal' is found in 0 removals' names, not one"])

    def test_a_limited_name_of_more_than_one_removal_is_refused(self):
        self.made_up_only()
        self.m.LIMITED = {"twice": [A]}
        self.assertEqual(self.m.list_refusals([fake(1, "X", name="twice"), fake(2, "Y", name="twice")]),
                         ["SAME NAME  'twice' is the name of 2 removals; a name is one removal's",
                          "LIMITED  'twice' is the name of more than one removal"])

    def test_the_files_searched_are_the_eight_each_with_its_letter_its_tests_and_a_removal(self):
        # (TR8, brief A.3) env/inside.py is the eighth file: searched, with its own letter, run against tests.test_env
        # and tests.test_refusals_env, its main's codes automatic, and at least one removal of its own in the list
        # (OC10) gates/parts, the start of a whole run in parts, is the ninth: its letter G, run against tests.test_parts
        # (its only tests, as old and as new), its main's codes automatic, its own look at its start by hand; the test
        # keeps its name, which breaks.py gives
        eight = ["spec/profile.py", "spec/extractors.py", "gates/run", "sim/spice.py", "env/run", "spec/budget.py",
                 "spec/pad.py", "env/inside.py", "gates/parts"]
        self.assertEqual(self.m.FILES, eight)
        self.assertEqual(sorted(self.m.PREFIX), sorted(eight))
        self.assertEqual(len(set(self.m.PREFIX.values())), 9)
        self.assertEqual(self.m.PREFIX["gates/parts"], "G")
        self.assertEqual(self.m.TEST_FILES["gates/parts"], ["tests.test_parts"])
        self.assertEqual(self.m.NEW_FILES["gates/parts"], ["tests.test_parts"])
        self.assertIn("gates/parts", self.m.EXIT_CODE_FILES)
        self.assertEqual(sorted(self.m.TEST_FILES), sorted(eight))
        self.assertEqual(sorted(self.m.NEW_FILES), sorted(eight))
        self.assertEqual(self.m.PREFIX["env/inside.py"], "I")
        self.assertEqual(self.m.TEST_FILES["env/inside.py"], ["tests.test_env"])
        self.assertEqual(self.m.NEW_FILES["env/inside.py"], ["tests.test_refusals_env"])
        # (the seam of the one command in parts) a removal from gates/run is run against the parts' tests too
        self.assertEqual(self.m.TEST_FILES["gates/run"], ["tests.test_run", "tests.test_parts"])
        self.assertIn("env/inside.py", self.m.EXIT_CODE_FILES)
        by_file = {}
        for x in self.m.all_mutants():
            by_file.setdefault(x["file"], []).append(x)
        self.assertEqual(sorted(by_file), sorted(eight))
        inside = by_file["env/inside.py"]
        # (TR9) by kind, not by line: the lines move with every round of env/inside.py (AI193, AI221 and AI277 at
        # a0c5959): main's two codes and manifest_of's raise, and since SP1e probe_faults' raise
        autos = [x["name"].split(" ", 1)[1].strip() for x in inside if x["auto"]]
        self.assertEqual(sorted(a.split("  ")[0] for a in autos), ["exit code", "exit code", "raise", "raise"], autos)
        self.assertTrue(any(a.startswith('raise  raise SystemExit("kit %s: the pattern') for a in autos), autos)
        self.assertGreaterEqual(len([x for x in inside if not x["auto"]]), 30)
        # (OC10) gates/parts: by kind, not by line: the_parts's eight raises, main's two codes, start's six raises; and
        # its three by hand, each of its own look at its start
        parts = by_file["gates/parts"]
        autos = [x["name"].split(" ", 1)[1].strip() for x in parts if x["auto"]]
        self.assertEqual(sorted(a.split("  ")[0] for a in autos), ["exit code"] * 2 + ["raise"] * 14, autos)
        self.assertEqual(sorted(x["name"] for x in parts if not x["auto"]),
                         ["gates/parts: a refused start ends there, with exit code 2",
                          "gates/parts: a start with a compiled-file prefix is refused",
                          "gates/parts: a start without -I is refused"])

    def test_two_removals_of_one_name_are_refused(self):
        # (TR7) --names-for keys a removal by its name, so a name is one removal's; two names alike and one apart
        self.made_up_only()
        self.assertEqual(self.m.list_refusals([fake(1, "X", name="one"), fake(2, "Y", name="one"), fake(3, "Z", name="two")]),
                         ["SAME NAME  'one' is the name of 2 removals; a name is one removal's"])
        self.assertEqual(self.m.list_refusals([fake(1, "X", name="one"), fake(2, "Y", name="one ")]), [])

    def test_a_not_a_refusal_entry_that_names_no_removal_or_two_is_refused(self):
        self.made_up_only()
        self.m.NOT_REFUSALS = [("no such removal", "x"), ("made-up", "y")]
        self.assertEqual(self.m.list_refusals([fake(1, "X"), fake(2, "Y")]),
                         ["NOT A REFUSAL  'no such removal' is found in 0 removals' names, not one",
                          "NOT A REFUSAL  'made-up' is found in 2 removals' names, not one"])

    def sites(self, rel, source):
        self.m.read = lambda r: source
        return [(kind, a) for kind, a, b, first in self.m.auto_sites(rel)[1]]

    def test_a_return_of_a_number_is_an_exit_code_only_in_a_function_whose_result_is_the_exit_code(self):
        source = ("def remove_quietly(p):\n    return 1\n\n\ndef main(argv):\n    if argv:\n        return 2\n"
                  "    return 0\n\n\ndef helper():\n    def inner():\n        return 3\n    return inner\n")
        self.assertEqual(self.sites("gates/run", source), [("exit code", 7)])
        self.assertEqual(self.sites("spec/pad.py", source), [])

    def test_a_raise_inside_a_match_case_is_found(self):
        source = "def f(x):\n    match x:\n        case 1:\n            raise ValueError('one')\n        case _:\n            pass\n"
        self.assertEqual(self.sites("spec/pad.py", source), [("raise", 4)])

    def test_the_list_as_it_stands_leaves_out_what_cannot_be_caught_and_says_why(self):
        muts = self.m.all_mutants()
        nots = [m["id"] for m in muts if self.m.not_a_refusal(m)]
        self.assertEqual(len(nots), len(self.m.NOT_REFUSALS))
        import ast
        tree = ast.parse(self.m.read("gates/run"))
        main = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"][0]
        codes = [int(m["name"].split(":")[1].split()[0]) for m in muts
                 if m["auto"] and m["file"] == "gates/run" and " exit code " in m["name"]]
        self.assertTrue(codes)
        self.assertEqual([x for x in codes if not main.lineno <= x <= main.end_lineno], [])
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            self.m.cmd_list()
        printed = buf.getvalue()
        for i in nots:
            self.assertIn("NOT A REFUSAL %-6s" % i, printed)
        self.assertIn("not refusals (left out of every run): %d" % len(nots), printed)

    def test_the_list_as_it_stands_has_no_text_twice_no_entry_that_does_not_apply_and_each_central_entry_once(self):
        muts = self.m.all_mutants()
        self.assertEqual(self.m.list_refusals(muts), [])
        self.assertEqual([m["id"] for m in muts if m["text"] is None], [])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(self.m.cmd_list(), 0)

    def test_every_test_central_and_limited_name_is_a_test_in_the_tree(self):
        # (TR6) the one command's fifth round renamed and removed tests; a CENTRAL or LIMITED test that is gone
        # would be "not among those that passed" only in a run, after its minutes. Read here from the sources.
        import ast
        defined = set()
        for name in os.listdir(os.path.join(ROOT, "tests")):
            if name.startswith("test_") and name.endswith(".py"):
                with io.open(os.path.join(ROOT, "tests", name), encoding="utf-8") as f:
                    body = ast.parse(f.read()).body
                for node in body:
                    if isinstance(node, ast.ClassDef):
                        defined.update("tests.%s.%s.%s" % (name[:-3], node.name, f.name) for f in node.body
                                       if isinstance(f, ast.FunctionDef) and f.name.startswith("test"))
        named = sorted(set(t for sub, tests in self.m.CENTRAL for t in tests)
                       | set(t for tests in self.m.LIMITED.values() for t in tests))
        self.assertGreater(len(named), 40)
        self.assertEqual([t for t in named if t not in defined], [])
        self.assertEqual(self.m.defined_tests(), defined)       # (TR7) the same reading as --names-for's

    def test_every_return_of_an_exit_code_in_the_functions_whose_result_is_the_exit_code_is_listed(self):
        # (TR7: WTR6's Kf, docker dropped from EXIT_CODE_FUNCTIONS, and its finding 5, spec/budget.py's main left
        # out) the functions typed out here, and for each, every `return N` with N > 0 found by a walk of its own
        # is among the list's exit codes, line by line
        import ast
        self.assertEqual(self.m.EXIT_CODE_FUNCTIONS, {"gates/run": ("main",), "env/run": ("main", "on_host", "docker"),
                                                      "spec/budget.py": ("main",), "env/inside.py": ("main",),
                                                      "gates/parts": ("main",)})
        expected = {"gates/run": ["main"], "env/run": ["main", "on_host", "docker"], "spec/budget.py": ["main"],
                    "env/inside.py": ["main"], "gates/parts": ["main"]}
        for rel, funcs in sorted(expected.items()):
            with io.open(os.path.join(ROOT, *rel.split("/")), encoding="utf-8") as f:
                tree = ast.parse(f.read())
            listed = set(a for kind, a, b, first in self.m.auto_sites(rel)[1] if kind == "exit code")
            for func in funcs:
                node = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == func]
                self.assertEqual(len(node), 1, (rel, func))
                inner = set()
                for sub in ast.walk(node[0]):
                    if isinstance(sub, (ast.FunctionDef, ast.Lambda)) and sub is not node[0]:
                        inner.update(id(x) for x in ast.walk(sub))
                returns = sorted(r.lineno for r in ast.walk(node[0]) if isinstance(r, ast.Return) and id(r) not in inner
                                 and isinstance(r.value, ast.Constant) and type(r.value.value) is int and r.value.value > 0)
                with self.subTest(rel=rel, func=func):
                    self.assertTrue(returns, "no return of an exit code found in %s's %s" % (rel, func))
                    self.assertEqual([a for a in returns if a not in listed], [])


class Guards(unittest.TestCase):
    """A run that is not asked for exactly starts nothing (SB, 2026-12-10: a 'run --help' once started gates/run's tests)."""

    def setUp(self):
        self.m = harness()

        def nothing_may_start(*a, **k):
            raise AssertionError("the run began to build a tree")
        self.m.tempfile = type("T", (), {"mkdtemp": staticmethod(nothing_may_start)})
        self.base = tempfile.mkdtemp(prefix="openphy-harness-")
        self.addCleanup(shutil.rmtree, self.base, True)

    def quiet(self, argv):
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            code = self.m.cmd_run(argv)
        return code, buf.getvalue()

    def test_an_argument_it_does_not_know_starts_nothing(self):
        for argv in (["--help"], ["--file", "spec/pad.py", "--fast"], ["spec/pad.py"]):
            with self.subTest(argv=argv):
                self.assertEqual(self.quiet(argv)[0], 2)

    def test_a_run_that_would_start_gates_runs_tests_must_say_so(self):
        self.assertEqual(self.quiet(["--tests", "all"])[0], 2)
        self.assertEqual(self.quiet(["--file", "gates/run"])[0], 2)
        with self.assertRaisesRegex(AssertionError, "began to build a tree"):
            self.quiet(["--file", "gates/run", "--with-gates-run"])
        # (OC10) gates/parts's tests start gates/run as well
        code, said = self.quiet(["--file", "gates/parts"])
        self.assertEqual(code, 2, said)
        self.assertIn("this run would start gates/parts's tests, which start gates/run; give --with-gates-run", said)
        with self.assertRaisesRegex(AssertionError, "began to build a tree"):
            self.quiet(["--file", "gates/parts", "--with-gates-run"])
        with self.assertRaisesRegex(AssertionError, "began to build a tree"):
            self.quiet(["--file", "spec/pad.py", "--workers", "1"])

    def record(self, tree):
        path = os.path.join(self.base, "earlier.txt")
        with io.open(path, "w", encoding="utf-8") as f:
            f.write("date: x\nmachine: x\ntree: sha256 %s of x\nSURVIVED  H00  x\n" % tree)
        return path

    def test_a_record_of_another_tree_is_refused_by_prior_and_by_survivors_of(self):
        path = self.record("0" * 64)
        for flag in ("--prior", "--survivors-of"):
            with self.subTest(flag=flag):
                code, printed = self.quiet(["--file", "spec/pad.py", flag, path])
                self.assertEqual(code, 2)
                self.assertIn("is of another tree", printed)

    def test_a_record_that_says_no_tree_is_refused(self):
        path = os.path.join(self.base, "old.txt")
        with io.open(path, "w", encoding="utf-8") as f:
            f.write("machine: x\nSURVIVED  H00  x\n")
        self.assertEqual(self.quiet(["--file", "spec/pad.py", "--prior", path])[0], 2)

    def test_a_record_of_this_tree_is_taken(self):
        path = self.record(self.m.tree_hash())
        with self.assertRaisesRegex(AssertionError, "began to build a tree"):
            self.quiet(["--file", "spec/pad.py", "--prior", path])

    def test_an_id_that_is_no_removal_s_is_refused(self):
        code, printed = self.quiet(["--ids", "H00,Q99", "--file", "spec/pad.py"])
        self.assertEqual(code, 2)
        self.assertIn("--ids: Q99 is no removal's id", printed)


if __name__ == "__main__":
    unittest.main()
