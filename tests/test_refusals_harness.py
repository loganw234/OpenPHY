"""The removal harness's own counting (tests/fixtures/refusals/mutate.py).

The harness says which refusals a test would miss. These tests hold the two things it must not get wrong: what
counts as caught, and that nothing listed can leave the total. They do not run a removal: that is the harness's
own run, in the image (see its docstring).
"""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def harness():
    path = os.path.join(ROOT, "tests", "fixtures", "refusals", "mutate.py")
    spec = importlib.util.spec_from_file_location("refusals_mutate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


FAILED_RUN = ("F\n======\nFAIL: test_x (tests.test_run.T.test_x)\n------\nTraceback ...\n\nRan 1 test in 0.001s\n\n"
              "FAILED (failures=1)\n")
ERRORED_RUN = "E\n======\nERROR: tests.test_run (unittest.loader._FailedTest.tests.test_run)\n------\nImportError\n"


class Verdict(unittest.TestCase):
    def setUp(self):
        self.m = harness()

    def test_tests_that_pass_with_the_refusal_gone_are_survived(self):
        self.assertEqual(self.m.verdict(0, "Ran 3 tests in 0.1s\n\nOK\n"), "SURVIVED")

    def test_a_named_failing_test_is_caught(self):
        self.assertEqual(self.m.verdict(1, FAILED_RUN), "CAUGHT")

    def test_a_named_error_is_caught(self):
        self.assertEqual(self.m.verdict(1, ERRORED_RUN), "CAUGHT")

    def test_a_bad_exit_code_that_names_no_test_is_not_caught(self):
        self.assertEqual(self.m.verdict(1, "Traceback (most recent call last):\n  ...\nMemoryError\n"), "UNNAMED")
        self.assertEqual(self.m.verdict(-9, ""), "UNNAMED")

    def test_the_words_fail_inside_a_line_do_not_name_a_test(self):
        self.assertEqual(self.m.verdict(1, "the gate printed FAIL: something\n  ERROR: indented\n"), "UNNAMED")

    def test_a_run_that_did_not_end_is_a_timeout(self):
        self.assertEqual(self.m.verdict(None, FAILED_RUN), "TIMEOUT")


class Tally(unittest.TestCase):
    def setUp(self):
        self.m = harness()

    def test_every_removal_caught_is_the_only_exit_code_of_zero(self):
        n, total, code = self.m.tally(["CAUGHT"] * 3, 0)
        self.assertEqual((n, total, code), ({"CAUGHT": 3}, 3, 0))

    def test_each_other_word_alone_makes_the_run_fail(self):
        for word in ("SURVIVED", "UNNAMED", "TIMEOUT"):
            with self.subTest(word=word):
                n, total, code = self.m.tally(["CAUGHT", "CAUGHT", word], 0)
                self.assertEqual(total, 3)
                self.assertEqual(n[word], 1)
                self.assertEqual(code, 1)

    def test_a_removal_that_does_not_apply_stays_in_the_total_and_fails_the_run(self):
        n, total, code = self.m.tally(["CAUGHT"] * 3, 2)
        self.assertEqual(total, 5)
        self.assertEqual(n["NOT APPLIED"], 2)
        self.assertEqual(code, 1)

    def test_a_run_of_nothing_is_not_a_pass(self):
        self.assertEqual(self.m.tally([], 0)[2], 1)

    def test_the_run_uses_the_two_functions(self):
        # The run's own lines must come from verdict and tally, or these tests hold nothing about a run.
        with open(os.path.join(ROOT, "tests", "fixtures", "refusals", "mutate.py"), encoding="utf-8") as f:
            text = f.read()
        body = text[text.index("def cmd_run("):]
        self.assertEqual(body.count("word = verdict(code, out)"), 1)
        self.assertEqual(body.count("n, total, code = tally([word for word, m in results], len(not_applied))"), 1)
        self.assertEqual(body.count("    return code\n"), 1)
        self.assertNotIn("    return 0\n", body)


class Guards(unittest.TestCase):
    """A run that is not asked for exactly starts nothing (SB, 2026-12-10: a 'run --help' once started gates/run's tests)."""

    def setUp(self):
        self.m = harness()

        def nothing_may_start(*a, **k):
            raise AssertionError("the run began to build a tree")
        self.m.tempfile = type("T", (), {"mkdtemp": staticmethod(nothing_may_start)})

    def test_an_argument_it_does_not_know_starts_nothing(self):
        for argv in (["--help"], ["--file", "spec/pad.py", "--fast"], ["spec/pad.py"]):
            with self.subTest(argv=argv):
                self.assertEqual(self.m.cmd_run(argv), 2)

    def test_a_run_that_would_start_gates_runs_tests_must_say_so(self):
        self.assertEqual(self.m.cmd_run(["--tests", "all"]), 2)
        self.assertEqual(self.m.cmd_run(["--file", "gates/run"]), 2)
        with self.assertRaisesRegex(AssertionError, "began to build a tree"):
            self.m.cmd_run(["--file", "gates/run", "--with-gates-run"])
        with self.assertRaisesRegex(AssertionError, "began to build a tree"):
            self.m.cmd_run(["--file", "spec/pad.py", "--workers", "1"])


if __name__ == "__main__":
    unittest.main()
