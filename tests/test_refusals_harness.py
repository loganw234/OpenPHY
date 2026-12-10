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
  - that a run not asked for exactly starts nothing.
Only one test starts a process (a run of the runner on two made-up tests, a second or so); the rest replace the
runner, the copy of the tree and the temporary directory with stand-ins. No removal is made in the real tree.
"""
import contextlib
import importlib.util
import io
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
                    "    def test_c(self):\n        for i in (1, 2):\n            with self.subTest(i=i):\n                self.assertEqual(i, 1)\n")
        code, out, secs, results = m.run_tests(os.path.join(d, "tree"), ["tests.test_x"], 60)
        self.assertEqual(code, 1, out)
        self.assertEqual(sorted(set(results)), [("FAIL", A), ("FAIL", C), ("ok", B)], out)
        self.assertEqual(m.failing(results), [A, C])
        self.assertFalse(os.path.exists(os.path.join(d, "tree.marks.txt")))
        left = [p for p, dirs, files in os.walk(d) if "__pycache__" in dirs or any(f.endswith(".pyc") for f in files)]
        self.assertEqual(left, [], "the runner left compiled files (it runs with -I -B)")


def fake(i, text, central=()):
    return {"id": "Z%d" % i, "name": "made-up removal %d" % i, "file": "spec/pad.py", "text": text, "auto": False,
            "central": tuple(central)}


class Run(unittest.TestCase):
    """A whole run, with stand-ins for the copy of the tree and the runner: a stand-in runner reads which removal
    is in its copy and answers as it is told."""

    def setUp(self):
        self.m = harness()
        self.m.CENTRAL = []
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

    def test_two_removals_of_one_text_are_refused_by_list_and_by_run_both_named(self):
        same = [fake(1, "X"), fake(2, "X")]
        self.m.all_mutants = lambda: same
        self.m.CENTRAL = []
        self.assertEqual(self.m.list_refusals(same), ["SAME TEXT  Z1 and Z2 (spec/pad.py): the two removals make the same file; one must go or be mended"])
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            self.assertEqual(self.m.cmd_run(["--file", "spec/pad.py"]), 2)
        self.assertIn("SAME TEXT  Z1 and Z2", buf.getvalue())

    def test_a_removal_that_changes_nothing_is_refused(self):
        unbroken = self.m.read("spec/pad.py")
        self.m.CENTRAL = []
        self.assertEqual(self.m.list_refusals([fake(1, unbroken)]),
                         ["SAME TEXT  Z1 and the unbroken file (spec/pad.py): the two removals make the same file; one must go or be mended"])

    def test_a_central_entry_that_names_no_removal_is_refused(self):
        self.m.CENTRAL = [("no such removal", ["tests.x.T.test_y"])]
        self.assertEqual(self.m.list_refusals([fake(1, "X")]), ["CENTRAL  'no such removal' is found in 0 removals' names, not one"])

    def test_the_list_as_it_stands_has_no_text_twice_no_entry_that_does_not_apply_and_each_central_entry_once(self):
        muts = self.m.all_mutants()
        self.assertEqual(self.m.list_refusals(muts), [])
        self.assertEqual([m["id"] for m in muts if m["text"] is None], [])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(self.m.cmd_list(), 0)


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
