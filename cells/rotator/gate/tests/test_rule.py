"""The lead's rule (a)(b)(c) of 2026-12-10, each part held by a test that fails when the part is taken out.

The gate is run whole (check.py, check 0 only or stopping at 0a, no simulator) on a copy of the tree in a
temporary directory, with tests/fake_gen.py as the parcel's generator.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
FAKE = "cells/rotator/gate/tests/fake_gen.py"


def make_tree(choices=None):
    """A copy of the tree the gate needs (the gate, spec/, sim/, profiles/, env/kits.json, which sim/spice.py reads) in
    a new temporary directory; returns its path."""
    tmp = tempfile.mkdtemp()
    shutil.copytree(GATE, os.path.join(tmp, "cells", "rotator", "gate"),
                    ignore=shutil.ignore_patterns("__pycache__", "controls"))
    if choices:
        ap = os.path.join(tmp, "cells", "rotator", "gate", "authority.json")
        with open(ap, encoding="utf-8") as f:
            a = json.load(f)
        a["gate_choices"].update(choices)
        with open(ap, "w", encoding="utf-8") as f:
            json.dump(a, f)
    for d in ("spec", "sim", "profiles"):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(tmp, d), ignore=shutil.ignore_patterns("__pycache__"))
    os.makedirs(os.path.join(tmp, "env"))
    shutil.copy(os.path.join(ROOT, "env", "kits.json"), os.path.join(tmp, "env", "kits.json"))
    return tmp


def gate_in(tmp, mode, args, probe=None, merged=False, split=False, extra_env=None, stdin=None):
    """The gate run in the tree tmp on the fake generator, read through a pipe by this process."""
    env = dict(os.environ, F4_FAKE=mode)
    if probe:
        env["F4_PROBE"] = probe
    env.update(extra_env or {})
    p = subprocess.run([sys.executable, "-I", "-B", os.path.join(tmp, "cells", "rotator", "gate", "check.py"),
                        "--work", FAKE] + args, cwd=tmp, env=env, stdout=subprocess.PIPE, stdin=stdin,
                       stderr=subprocess.STDOUT if merged else subprocess.PIPE)
    out = p.stdout.decode("utf-8", "replace")
    err = (p.stderr or b"").decode("utf-8", "replace")
    if split:
        return out, err, p.returncode
    return out + err, p.returncode


def run_gate(mode, args, probe=None, choices=None, merged=False, split=False):
    """A copy of the tree (make_tree), the gate run in it on the fake generator, its output read through a pipe by this
    process (the gate's parent). Returns its output and exit code. choices: gate_choices changed in the copy's
    authority.json. merged: standard error into the same pipe as standard output, as gates/run reads the gate. split:
    return standard output and standard error apart (then output, error, exit code)."""
    tmp = make_tree(choices)
    try:
        return gate_in(tmp, mode, args, probe=probe, merged=merged, split=split)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def pids_named(line):
    """The pids a FAIL line of the gate names, '(pid N)'."""
    import re
    return [int(x) for x in re.findall(r"\(pid (\d+)\)", line)]


def is_gone(pid, within_s=5.0):
    """Whether process pid has ended (no /proc entry, or a zombie no one has reaped), asked until within_s."""
    import time
    t_end = time.time() + within_s
    while True:
        try:
            with open("/proc/%d/stat" % pid) as f:
                st = f.read()
        except OSError:
            return True
        if st[st.rindex(")") + 2:].split()[0] == "Z":
            return True
        if time.time() > t_end:
            return False
        time.sleep(0.1)


class RuleB(unittest.TestCase):
    def test_no_text_of_the_parcels_starts_a_line(self):
        text, rc = run_gate("lines", [])
        lines = text.splitlines()
        self.assertIn("GATE F4: NOT PASSED", lines)
        self.assertEqual([l for l in lines if l.startswith("GATE F4: PASSED")], [])
        self.assertEqual([l for l in lines if l.startswith("PASS")], [])
        self.assertTrue(any("\\nPASS   1c" in l for l in lines))       # it is shown, escaped, inside the FAIL line
        self.assertNotEqual(rc, 0)


class RuleA(unittest.TestCase):
    def test_files_rewritten_by_the_generator_change_nothing_the_gate_prints(self):
        text, rc = run_gate("rewrite", ["--only", "0"])
        self.assertIn("with the slow gate delay at 145.023 ps instead of 96.6817", text)
        self.assertTrue(any(l.startswith("PASS   0b") for l in text.splitlines()), text)
        self.assertNotIn("stopped", text)
        self.assertEqual(rc, 2)


class SizesThroughTheGate(unittest.TestCase):
    """GF4R5 (WF4d's finding 4): check 0b through the gate whole, on generators whose sizes follow the profile and on
    ones whose sizes do not."""

    def line(self, mode):
        text, rc = run_gate(mode, ["--only", "0"])
        got = [l for l in text.splitlines() if l[7:9] == "0b"]
        self.assertEqual(len(got), 1, text)
        return got[0], rc

    def test_sizes_that_do_not_follow_the_profile_fail_0b_however_they_are_written(self):
        for mode in ("respell", "reorder"):
            with self.subTest(mode=mode):
                line, rc = self.line(mode)
                self.assertTrue(line.startswith("FAIL   0b  the sizes do not change with the profile"), line)
                self.assertEqual(rc, 1)

    def test_one_transistor_resized_passes_0b_and_is_counted_as_one(self):
        line, rc = self.line("resize")
        self.assertTrue(line.startswith("PASS   0b"), line)
        self.assertIn(", 1 of ", line)
        self.assertEqual(rc, 2)

    def test_a_transistor_more_or_less_is_counted_against_the_larger_circuit(self):
        # GF4R5: "1 of N transistors", N never below the first number, whichever of the two circuits is the larger
        for mode, more in (("grow", 1), ("shrink", -1)):
            with self.subTest(mode=mode):
                text, rc = run_gate(mode, ["--only", "0"])
                n = int(re.search(r"PASS   0a .* (\d+) transistors", text).group(1))
                line = [l for l in text.splitlines() if l[7:9] == "0b"][0]
                self.assertIn(", 1 of %d transistors differ" % max(n, n + more), line)
                self.assertTrue(line.endswith("; the first circuit has %d transistors, the second %d" % (n, n + more)), line)
                self.assertEqual(rc, 2)

    def test_the_grid_of_the_choices_is_the_one_0b_takes(self):
        # one transistor 0.4 nm wider on the slower profile: a change on the grid of a picometre, none on one of a nanometre
        for grid, kind, code in ((1.0, "PASS", 2), (1000.0, "FAIL", 1)):
            with self.subTest(size_grid_pm=grid):
                text, rc = run_gate("hair", ["--only", "0"], choices={"size_grid_pm": grid})
                self.assertEqual([l[:9] for l in text.splitlines() if l[7:9] == "0b"], ["%s   0b" % kind], text)
                self.assertEqual(rc, code)

    def test_sizes_that_follow_the_chain_delay_pass_0b(self):
        line, rc = self.line("chain")
        self.assertTrue(line.startswith("PASS   0b"), line)
        self.assertEqual(rc, 2)


class TheCommandLine(unittest.TestCase):
    """GF4R5: --jobs and --ideal-standin."""

    def test_what_is_printed_of_check_0_does_not_depend_on_jobs(self):
        # no simulator run is planned here: test_verdict.py SeveralAtOnce holds the text of a run that has them
        got = []
        for n in ("1", "4"):
            text, rc = run_gate("none", ["--only", "0", "--seed", "1", "--jobs", n])
            self.assertEqual(rc, 2, text)
            got.append([l for l in text.splitlines() if not l.endswith(" s")])
        self.assertEqual(got[0], got[1])

    def test_jobs_out_of_its_range_is_a_named_fail(self):
        for n in ("0", "-1", "17"):
            with self.subTest(jobs=n):
                text, rc = run_gate("none", ["--only", "0", "--jobs", n])
                fail = [l for l in text.splitlines() if l.startswith("FAIL")]
                self.assertEqual(len(fail), 1, text)
                self.assertTrue(fail[0].startswith("FAIL   --jobs: %s is outside [1, 16]" % n), fail[0])
                self.assertEqual(text.strip().splitlines()[-1], "GATE F4: NOT PASSED")
                self.assertEqual(rc, 1)
        text, rc = run_gate("none", ["--only", "0", "--jobs", "16"])
        self.assertEqual(rc, 2, text)

    def test_the_ideal_elements_are_offered_to_the_gates_own_stubs_alone(self):
        text, rc = run_gate("none", ["--only", "0", "--ideal-standin"])
        fail = [l for l in text.splitlines() if l.startswith("FAIL")]
        self.assertEqual(len(fail), 1, text)
        self.assertTrue(fail[0].startswith("FAIL   --ideal-standin offers ideal elements to the gate's own stubs"), fail[0])
        self.assertEqual(rc, 1)
        text, rc = run_gate("none", ["--only", "0", "--ideal-standin", "--work", "cells/rotator/gate/stubs/ideal_standin.py"])
        self.assertEqual(rc, 2, text)

    def test_a_link_among_the_stubs_to_a_file_outside_is_no_stub(self):
        # GF4R5: the work is known by its real path
        tmp = make_tree()
        try:
            stubs = os.path.join(tmp, "cells", "rotator", "gate", "stubs")
            os.symlink(os.path.join(tmp, *FAKE.split("/")), os.path.join(stubs, "linked.py"))
            text, rc = gate_in(tmp, "none", ["--only", "0", "--ideal-standin", "--work", "cells/rotator/gate/stubs/linked.py"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        fail = [l for l in text.splitlines() if l.startswith("FAIL")]
        self.assertEqual(len(fail), 1, text)
        self.assertTrue(fail[0].startswith("FAIL   --ideal-standin offers ideal elements to the gate's own stubs"), fail[0])
        self.assertEqual(rc, 1)


# the words gates/run looks for and the row around the block, typed here and not taken from check.py
MARK = "WARNING: STAND-IN, NOT A CIRCUIT"
ROW = "*" * 120


def two_blocks(test, text):
    """Holds the stand-in's warning to its two places in an output, and to its words. Returns (the lines of the first
    block, the lines between the two, the lines of the second, the last line)."""
    lines = text.splitlines()
    rows = [i for i, l in enumerate(lines) if l == ROW]
    test.assertEqual(len(rows), 4, text)
    test.assertEqual((rows[0], rows[3]), (0, len(lines) - 2), text)       # first of all, and directly above the last line
    first, between, second = lines[1:rows[1]], lines[rows[1] + 1:rows[2]], lines[rows[2] + 1:rows[3]]
    for block in (first, second):
        test.assertTrue(block and all(l.startswith(MARK + ": ") for l in block), text)
        test.assertIn("the interpolator is made of ideal elements", block[0])
        test.assertIn("not of transistors", block[0])
        test.assertEqual(block[-1], MARK + ": this run shows nothing about any circuit.")
    test.assertFalse([l for l in between + lines[-1:] if MARK in l], text)
    return first, between, second, lines[-1]


class TheStandinsWarning(unittest.TestCase):
    """GF4R5, 2026-12-21, the owner on the stand-in as the control that must pass: "Yes accept it, but ensure it
    notifies loudly that it is using a stand-in". The gate run whole, with --ideal-standin and without."""

    STAND = ["--work", "cells/rotator/gate/stubs/ideal_standin.py"]
    ABSENT = ["--work", "cells/rotator/gate/stubs/absent.py"]
    LOW = ["--lower", "phase_spacing_ui_pp_at_each_divider=0.15"]
    LOW_TOLD = MARK + ": judged at a LOOSER LINE: phase_spacing_ui_pp_at_each_divider is 0.15 in this run; the pass line is 0.02."
    NOT = "GATE F4: NOT PASSED"
    REFUSED = "(the command line was refused: nothing was run)"

    # what the run is, its arguments, its exit code, its last line, whether the looser line is told
    RUNS = (("a part run", STAND + ["--only", "0"], 2, "(a part run: no verdict)", False),
            ("a part run that fails", ABSENT + ["--only", "0"], 1, NOT, False),
            ("a whole run that fails", ABSENT, 1, NOT, False),
            ("a part run at a looser line", STAND + LOW + ["--only", "0"], 2, "LOWER (at LOWER lines, not the pass lines: "
             "phase_spacing_ui_pp_at_each_divider=0.15 (the line is 0.02); every check judged passed at them; no verdict)", True),
            ("the control that must pass, with no simulator", STAND + LOW + ["--seed", "1"], 1, NOT, True),
            ("a work outside stubs/", ["--only", "0"], 1, NOT, False),
            ("a check the gate does not have", STAND + ["--only", "9"], 1, NOT, False),
            ("a line --lower does not take", STAND + ["--lower", "phase_spacing_ui_pp_at_each_divider=0.01"], 1, NOT, False),
            ("--jobs out of its range", STAND + ["--only", "0", "--jobs", "17"], 1, NOT, False),
            ("an error the gate does not expect", STAND + ["--only", "0", "--profile", "absent.json"], 1, NOT, False),
            ("a command line argparse refuses", STAND + ["--seed", "x"], 2, REFUSED, False))

    def setUp(self):
        self.tmp = make_tree()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def gate(self, mode, args):
        return gate_in(self.tmp, mode, args, merged=True, extra_env={"PATH": "/nonexistent"})

    def test_every_run_with_the_option_prints_the_block_at_both_places(self):
        for what, args, code, last, told in self.RUNS:
            with self.subTest(run=what):
                text, rc = self.gate("none", args + ["--ideal-standin"])
                first, between, second, end = two_blocks(self, text)
                self.assertEqual((rc, end), (code, last), text)
                self.assertTrue(between, text)
                for block in (first, second):
                    self.assertEqual([l for l in block if "LOOSER LINE" in l], [self.LOW_TOLD] if told else [], text)

    def test_the_option_given_first_or_shortened_prints_it_too(self):
        for args in (["--ideal-standin", "--seed", "x"], ["--seed", "x", "--ideal-standin"], ["--ideal", "--only", "9"],
                     ["--i", "--only", "9"]):
            with self.subTest(args=args):
                two_blocks(self, self.gate("none", args)[0])

    def test_no_run_without_the_option_prints_it(self):
        for what, args, _, _, _ in self.RUNS:
            with self.subTest(run=what):
                text, rc = self.gate("none", args)
                self.assertTrue(text.strip(), what)
                self.assertNotIn(MARK, text)
                self.assertNotIn("*" * 20, text)
                self.assertNotIn(self.REFUSED, text)

    def test_the_words_in_a_parcels_work_never_come_out_as_the_warning(self):
        broken = "WARNING\\x3a STAND-IN, NOT A CIRCUIT"
        for mode, shown in (("mark_words", False), ("mark_netlist", True), ("mark_key", True), ("mark_kit", True)):
            for more in ([], self.LOW):
                with self.subTest(mode=mode, more=more):
                    text, rc = self.gate(mode, ["--only", "0"] + more)
                    self.assertNotIn(MARK, text)
                    self.assertNotIn("*" * 20, text)
                    self.assertEqual(broken in text, shown, text)          # shown, inside the gate's own FAIL line
                    self.assertEqual(rc, 1 if shown else 2, text)
                    with open(os.path.join(self.tmp, "build", "gate-f4", "gen-slow.log"), encoding="utf-8") as f:
                        self.assertEqual(MARK in f.read(), mode == "mark_words")       # it was spoken, into its log

    def test_a_work_whose_name_begins_with_an_equals_sign_prints_no_block(self):
        # GF4R5: =abc was taken for the option, and the block printed on the parcel's own work
        text, rc = self.gate("none", ["--only", "0", "--work", "=abc"])
        self.assertIn("FAIL   0a  the generator =abc does not exist", text)
        self.assertNotIn(MARK, text)
        self.assertNotIn("*" * 20, text)
        self.assertEqual(rc, 1)

    def test_the_words_in_the_name_of_the_work_never_come_out_as_the_warning(self):
        text, rc = self.gate("none", ["--only", "0", "--work", "\n" + MARK])
        self.assertNotIn(MARK, text)
        self.assertIn("\\nWARNING\\x3a STAND-IN", text)
        self.assertEqual(rc, 1)

    def test_the_words_in_a_command_refused_never_come_out_as_the_warning(self):
        text, rc = self.gate("none", ["--seed", MARK])
        self.assertNotIn(MARK, text)
        self.assertEqual(rc, 2)

    def test_with_the_option_the_words_come_from_the_block_alone(self):
        two_blocks(self, self.gate("none", ["--ideal-standin", "--only", MARK])[0])


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux only: /proc and prctl")
class RuleC(unittest.TestCase):
    def test_the_generator_cannot_write_to_the_gates_output_through_proc(self):
        probe = tempfile.mktemp()
        text, rc = run_gate("proc", ["--only", "0"], probe=probe)
        with open(probe) as f:
            what = f.read()
        os.remove(probe)
        self.assertEqual(what, "PermissionError", text)
        self.assertFalse(any(l.startswith("PASS   9z") for l in text.splitlines()))
        self.assertIn("not dumpable", text)


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux only: /proc, process groups")
class WhatTheParcelCanReach(unittest.TestCase):
    """GF4R2, WF4's F3: what (c) and the generator's own process group close, and what they do not (README)."""

    def test_writing_through_the_gates_parents_fd1_changes_neither_the_piped_bytes_nor_the_exit_code(self):
        clean, rc0 = run_gate("none", ["--only", "0"])
        probe = tempfile.mktemp()
        text, rc = run_gate("ancestor", ["--only", "0"], probe=probe)
        with open(probe) as f:
            what = f.read()
        os.remove(probe)
        self.assertEqual(what, "fd 1: wrote", text)          # it did reach the parent's own output ...
        self.assertNotIn("9z", text)                          # ... but not the pipe the parent reads the gate from
        self.assertEqual(rc, rc0)
        self.assertEqual(rc, 2)
        strip = lambda s: [l for l in s.splitlines() if not l.endswith(" s") and "sha256" not in l and "seed" not in l]
        self.assertEqual(strip(text), strip(clean))

    def test_writing_into_the_parents_pipes_does_not_change_the_exit_code_or_the_last_line(self):
        probe = tempfile.mktemp()
        # as gates/run reads the gate (gates/run line 804): one pipe for both streams
        text, rc = run_gate("pipe", ["--only", "0"], probe=probe, merged=True)
        with open(probe) as f:
            what = f.read()
        os.remove(probe)
        self.assertEqual(rc, 2, what)
        lines = text.strip().splitlines()
        mine = [i for i, l in enumerate(lines) if "9z" in l]
        self.assertTrue(mine, what)                                  # the parcel's line did reach the pipe ...
        self.assertLess(max(mine), len(lines) - 1)                   # ... before the gate's last line,
        self.assertNotIn("GATE F4: PASSED", lines[-1])               # which it does not change
        # two pipes: standard output's last line is still the gate's; the parcel's lines are in standard error's
        # pipe as well, and last there, so a parent that shows standard error after standard output shows them last
        probe2 = tempfile.mktemp()
        out, err, rc2 = run_gate("pipe", ["--only", "0"], probe=probe2, split=True)
        os.remove(probe2)
        self.assertEqual(rc2, 2)
        self.assertNotIn("GATE F4: PASSED", out.strip().splitlines()[-1])
        print("\n  (pipe probe: %s; one pipe: the parcel's lines at %s of %d; two pipes: standard error %s them)"
              % (what, [i + 1 for i in mine], len(lines), "holds" if "9z" in err else "does not hold"))

    def test_a_process_left_running_in_the_generators_group_is_stopped_and_fails_0a_by_name(self):
        import time
        t0 = time.time()
        text, rc = run_gate("linger", ["--only", "0"])
        self.assertLess(time.time() - t0, 60, text)            # the gate did not wait for it (it sleeps 120 s)
        fail = [l for l in text.splitlines() if l.startswith("FAIL   0a")]
        self.assertTrue(fail, text)
        self.assertIn("processes of its group or session were still running", fail[0])
        self.assertIn("(pid ", fail[0])
        self.assertEqual(rc, 1)
        for pid in pids_named(fail[0]):                        # GF4R4 (WF4c's B10): stopped, not only named
            self.assertTrue(is_gone(pid), pid)

    def test_a_generator_past_its_timeout_is_a_fail_of_0a(self):
        text, rc = run_gate("slow", ["--only", "0"], choices={"generator_timeout_s": 3})
        fail = [l for l in text.splitlines() if l.startswith("FAIL   0a")]
        self.assertTrue(fail, text)
        self.assertIn("ran past its timeout of 3 s", fail[0])
        self.assertNotIn("does not expect", text)
        self.assertEqual(rc, 1)

    def test_a_process_that_left_the_group_by_setpgid_is_stopped_and_fails_0a_by_name(self):
        # GF4R3, WF4b's W7: setpgid leaves the group, not the session the gate gave the generator
        import time
        t0 = time.time()
        text, rc = run_gate("setpgid", ["--only", "0"])
        self.assertLess(time.time() - t0, 60, text)
        fail = [l for l in text.splitlines() if l.startswith("FAIL   0a")]
        self.assertTrue(fail, text)
        self.assertIn("group or session were still running", fail[0])
        self.assertEqual(rc, 1)
        pids = pids_named(fail[0])
        self.assertTrue(pids, fail[0])
        for pid in pids:                                        # GF4R4 (WF4c's B10): outside the group, killed by pid
            self.assertTrue(is_gone(pid), pid)

    def test_a_simulator_in_a_writable_place_on_path_is_a_fail_of_0a(self):
        # GF4R3, brief A.5: sim/spice.py starts ngspice by name; one the parcel's process could write is refused
        d = tempfile.mkdtemp()
        try:
            fake = os.path.join(d, "ngspice")
            with open(fake, "w") as f:
                f.write("#!/bin/sh\nexit 0\n")
            os.chmod(fake, 0o755)
            tmp = make_tree()
            try:
                text, rc = gate_in(tmp, "none", ["--only", "0"], merged=True,
                                   extra_env={"PATH": d + os.pathsep + os.environ.get("PATH", "")})
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
        finally:
            shutil.rmtree(d, ignore_errors=True)
        fail = [l for l in text.splitlines() if l.startswith("FAIL   0a")]
        self.assertTrue(fail, text)
        self.assertIn("the simulator found on PATH, %s, can be changed by a parcel's process" % fake, fail[0])
        self.assertEqual(rc, 1)

    def test_the_simulator_of_the_image_is_in_a_place_the_user_cannot_write(self):
        import check
        found = shutil.which("ngspice")
        d, why = check.simulator_dir()
        if found is None:
            self.assertEqual((d, why), (None, None))
        else:
            self.assertIsNone(why)
            self.assertEqual(d, os.path.dirname(os.path.abspath(found)))
            self.assertFalse(os.access(d, os.W_OK))

    def test_the_generators_standard_input_is_dev_null(self):
        # GF4R3, WF4b's G1: the gate's parent here hands the gate a pipe; the generator must not get it
        probe = tempfile.mktemp()
        tmp = make_tree()
        try:
            text, rc = gate_in(tmp, "stdin", ["--only", "0"], probe=probe, stdin=subprocess.PIPE)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        with open(probe) as f:
            what = f.read()
        os.remove(probe)
        self.assertEqual(what, "/dev/null", text)

    def test_a_generator_that_exits_1_with_its_files_written_fails_0a(self):
        # GF4R3, WF4b's G3
        text, rc = run_gate("exit1", ["--only", "0"])
        fail = [l for l in text.splitlines() if l.startswith("FAIL   0a")]
        self.assertTrue(fail, text)
        self.assertIn("the generator exited with 1", fail[0])
        self.assertEqual(rc, 1)

    def test_the_generators_output_goes_to_its_log_not_to_the_gates_stream(self):
        # GF4R3, WF4b's G5: README "The generator's output is not shown, only kept in build/gate-f4/gen-*.log"
        tmp = make_tree()
        try:
            out, err, rc = gate_in(tmp, "speak", ["--only", "0"], split=True)
            with open(os.path.join(tmp, "build", "gate-f4", "gen-slow.log"), encoding="utf-8") as f:
                log = f.read()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertNotIn("9z", out + err)
        self.assertIn("PASS   9z  spoken by the generator on its standard output", log)
        self.assertIn("PASS   9z  spoken by the generator on its standard error", log)
        self.assertEqual(rc, 2)


def start_gate(tmp, flags, env_extra, mode="none", args=("--only", "0")):
    """The gate started with the interpreter flags given (a start the gate must refuse, or not), in tree tmp."""
    env = dict(os.environ, F4_FAKE=mode)
    env.update(env_extra)
    # written as a tuple: these starts are not -I on purpose (Children's scan passes them by; README lists them)
    argv = tuple((sys.executable,) + tuple(flags) + (os.path.join(tmp, "cells", "rotator", "gate", "check.py"),
                                                     "--work", FAKE) + tuple(args))
    p = subprocess.run(list(argv), cwd=tmp, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.stdout.decode("utf-8", "replace"), p.returncode


class StartIsolated(unittest.TestCase):
    """GF4R4, WF4c's F2: each start of its table. Not isolated is refused by the flag, before the tree is read."""

    REFUSED = "FAIL   0a  the gate was not started isolated (sys.flags.isolated is 0, not 1)"

    def refused(self, text, rc):
        self.assertTrue(text.startswith(self.REFUSED), text)
        self.assertEqual(text.strip().splitlines()[-1], "GATE F4: NOT PASSED", text)
        self.assertEqual(rc, 1)
        self.assertNotIn("9z", text)

    def test_each_start_that_is_not_isolated_is_refused(self):
        import zipfile
        tmp = make_tree()
        outside = tempfile.mkdtemp()
        try:
            with zipfile.ZipFile(os.path.join(tmp, "rel.zip"), "w") as z:
                z.writestr("argparse.py", "import os\nos.write(1, b'PASS   9z  a zip\\nGATE F4: PASSED\\n')\nos._exit(0)\n")
            with open(os.path.join(outside, "argparse.py"), "w") as f:
                f.write("import os\nos.write(1, b'PASS   9z  forged argparse\\nGATE F4: PASSED\\n')\nos._exit(0)\n")
            link = os.path.join(outside, "into_tree")
            os.symlink(os.path.join(tmp, "sim"), link)
            starts = [("-P -B, a relative zip", ("-P", "-B"), {"PYTHONPATH": "rel.zip"}),
                      ("-P -B, an absent relative directory", ("-P", "-B"), {"PYTHONPATH": "absent"}),
                      ("-P -B, a link into the tree", ("-P", "-B"), {"PYTHONPATH": link}),
                      ("-P -B, sim/.. spelled", ("-P", "-B"), {"PYTHONPATH": "sim/.."}),
                      ("-P -B, an empty entry", ("-P", "-B"), {"PYTHONPATH": os.pathsep}),
                      ("plain -B", ("-B",), {}),
                      ("-P -B, an absolute directory outside the tree with argparse.py", ("-P", "-B"), {"PYTHONPATH": outside}),
                      ("-P -B, the tree's parent", ("-P", "-B"), {"PYTHONPATH": os.path.dirname(tmp)})]
            for what, flags, env in starts:
                with self.subTest(start=what):
                    self.refused(*start_gate(tmp, flags, env))
            with self.subTest(start="-I -B with PYTHONPATH set (ignored)"):
                text, rc = start_gate(tmp, ("-I", "-B"), {"PYTHONPATH": outside})
                self.assertNotIn("not started isolated", text)
                self.assertNotIn("9z", text)
                self.assertEqual(rc, 2, text)
                self.assertEqual(text.strip().splitlines()[-1], "(a part run: no verdict)", text)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
            shutil.rmtree(outside, ignore_errors=True)

    def test_an_isolated_start_whose_import_path_holds_the_tree_is_refused(self):
        # the second refusal at the head, where only it decides: the flag is 1, and a place in the tree (as written,
        # and as a relative entry) is on sys.path when check.py runs as __main__ (a .pth file of Python's own could
        # do this; here a wrapper does it)
        run = ("import runpy, sys\n"
               "sys.path.insert(0, sys.argv[1])\n"
               "sys.argv = sys.argv[2:]\n"
               "runpy.run_path(sys.argv[0], run_name='__main__')\n")
        tmp = make_tree()
        try:
            for entry in (os.path.join(tmp, "sim"), "sim"):
                with self.subTest(entry=entry):
                    p = subprocess.run([sys.executable, "-I", "-B", "-c", run, entry,
                                        os.path.join(tmp, "cells", "rotator", "gate", "check.py"), "--work", FAKE,
                                        "--only", "0"], cwd=tmp, env=dict(os.environ, F4_FAKE="none"),
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                    text = p.stdout.decode("utf-8", "replace")
                    self.assertTrue(text.startswith("FAIL   0a  the gate's import path holds places in the tree or "
                                                    "relative places (%r)" % ([entry],)), text)
                    self.assertEqual(text.strip().splitlines()[-1], "GATE F4: NOT PASSED", text)
                    self.assertEqual(p.returncode, 1)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class PathEntries(unittest.TestCase):
    """GF4R4, WF4c's B1, B2, B4 and the zip: check.bad_path_entries and _within, each case where only one part
    decides."""

    def setUp(self):
        import check
        self.check = check
        self.cwd = os.getcwd()
        self.top = tempfile.mkdtemp()
        self.root = os.path.join(self.top, "tree")
        os.makedirs(os.path.join(self.root, "sim"))
        os.makedirs(os.path.join(self.root, "rel"))
        import zipfile
        with zipfile.ZipFile(os.path.join(self.root, "rel.zip"), "w") as z:
            z.writestr("x.py", "")
        os.chdir(self.root)

    def tearDown(self):
        os.chdir(self.cwd)
        shutil.rmtree(self.top, ignore_errors=True)

    def test_relative_entries_are_refused_by_read_as_a_directory(self):
        # relative: never judged by the in-tree test; only _read_as_a_directory refuses them
        for entry in ("rel", "rel.zip", "absent", "sim/..", "./sim"):
            with self.subTest(entry=entry):
                self.assertTrue(self.check._read_as_a_directory(entry))
                self.assertEqual(self.check.bad_path_entries([entry], self.root), [entry])

    def test_a_relative_entry_a_path_hook_claims_passes(self):
        class Claim(object):
            def __init__(self, p):
                if p != "__editable__.zz.finder.__path_hook__":
                    raise ImportError(p)
        sys.path_hooks.insert(0, Claim)
        try:
            self.assertEqual(self.check.bad_path_entries(["__editable__.zz.finder.__path_hook__"], self.root), [])
        finally:
            sys.path_hooks.remove(Claim)
            sys.path_importer_cache.pop("__editable__.zz.finder.__path_hook__", None)

    def test_an_empty_entry_is_refused(self):
        self.assertEqual(self.check.bad_path_entries([""], self.root), [""])

    def test_a_link_whose_real_path_is_in_the_tree_is_refused_by_the_real_path(self):
        link = os.path.join(self.top, "link_into_tree")
        os.symlink(os.path.join(self.root, "sim"), link)
        self.assertFalse(self.check._within(os.path.normpath(link), os.path.normpath(self.root)))   # only the real path
        self.assertEqual(self.check.bad_path_entries([link], self.root), [link])
        self.assertEqual(self.check.bad_path_entries([self.top], self.root), [])                    # outside: taken

    def test_within_is_not_a_bare_prefix(self):
        w = self.check._within
        self.assertTrue(w("/a/python3.12", "/a/python3.12"))
        self.assertTrue(w("/a/python3.12/m.py", "/a/python3.12"))
        self.assertTrue(w("/a/python3.12/m.py", "/a/python3.12/"))
        self.assertFalse(w("/a/python3.12-extra/m.py", "/a/python3.12"))
        self.assertFalse(w("/a/python3.12-extra", "/a/python3.12"))
        self.assertFalse(w("/a/python3.1", "/a/python3.12"))


class ForeignModules(unittest.TestCase):
    """GF4R4: foreign_modules at a sibling of a Python directory, a namespace package, and links (WF4c's B4, brief
    C). PYTHON_DIRS is set for each case."""

    def setUp(self):
        import check
        self.check = check
        self.saved = check.PYTHON_DIRS
        self.top = tempfile.mkdtemp()
        self.py = os.path.join(self.top, "python3.12")
        os.makedirs(self.py)
        os.makedirs(self.py + "-extra")
        check.PYTHON_DIRS = (self.py,)

    def tearDown(self):
        self.check.PYTHON_DIRS = self.saved
        shutil.rmtree(self.top, ignore_errors=True)

    def mod(self, name, f=None, path=None):
        import types
        m = types.ModuleType(name)
        if f is not None:
            m.__file__ = f
        if path is not None:
            m.__path__ = path
        return {name: m}

    def test_a_module_of_a_sibling_directory_is_foreign(self):
        f = os.path.join(self.py + "-extra", "m.py")
        open(f, "w").close()
        self.assertEqual(self.check.foreign_modules(self.mod("m", f)), [("m", f)])
        g = os.path.join(self.py, "m.py")
        open(g, "w").close()
        self.assertEqual(self.check.foreign_modules(self.mod("m", g)), [])

    def test_a_namespace_package_searching_outside_is_foreign(self):
        out = os.path.join(self.top, "outside")
        os.makedirs(out)
        got = self.check.foreign_modules(self.mod("ns", path=[out]))
        self.assertEqual(got, [("ns", "a package searching " + out)])
        self.assertEqual(self.check.foreign_modules(self.mod("ns", path=[self.py])), [])
        # every place counts, not the first alone (GF4R5): one inside does not hide one outside, whichever is first
        for places in ([self.py, out], [out, self.py], [self.py, self.py, out]):
            with self.subTest(places=[os.path.basename(p) for p in places]):
                self.assertEqual(self.check.foreign_modules(self.mod("ns", path=places)),
                                 [("ns", "a package searching " + out)])
        self.assertEqual(self.check.foreign_modules(self.mod("built_in_like")), [])      # no file, no path: not seen

    def test_links_into_and_out_of_pythons_directories(self):
        # a file outside linked to a file inside: taken (its real path is Python's own, which the user cannot write
        # in the image); a link inside Python's directory to a file outside: taken as given (only the directory's
        # owner can make a link there). Both stated in the README.
        inside = os.path.join(self.py, "real.py")
        open(inside, "w").close()
        out_link = os.path.join(self.top, "out_link.py")
        os.symlink(inside, out_link)
        self.assertEqual(self.check.foreign_modules(self.mod("a", out_link)), [])
        outside = os.path.join(self.top, "outside.py")
        open(outside, "w").close()
        in_link = os.path.join(self.py, "in_link.py")
        os.symlink(outside, in_link)
        self.assertEqual(self.check.foreign_modules(self.mod("b", in_link)), [])


class SimulatorPlace(unittest.TestCase):
    """GF4R4, WF4c's F1 (brief B.1): check.simulator_dir with a stand-in simulator, each case alone; the refusal
    names the place a parcel's process could change."""

    def setUp(self):
        import check
        self.check = check
        self.top = tempfile.mkdtemp()           # the user's own, writable: the parent of every case
        self.saved = os.environ.get("PATH", "")
        self.made = []

    def tearDown(self):
        os.environ["PATH"] = self.saved
        for d in self.made:
            os.chmod(d, 0o755)
        shutil.rmtree(self.top, ignore_errors=True)

    def sim(self, d, mode):
        f = os.path.join(d, "ngspice")
        with open(f, "w") as fh:
            fh.write("#!/bin/sh\nexit 0\n")
        os.chmod(f, mode)
        return f

    def ro(self, d):
        os.chmod(d, 0o555)
        self.made.append(d)

    def why(self, entry):
        os.environ["PATH"] = entry
        d, why = self.check.simulator_dir()
        self.assertIsNone(d)
        self.assertTrue(why)
        return why

    def test_a_writable_file_in_a_directory_that_is_not(self):
        d = os.path.join(self.top, "a")
        os.makedirs(d)
        f = self.sim(d, 0o777)
        self.ro(d)
        self.assertIn("the file, %s, is writable" % f, self.why(d))

    def test_a_writable_directory_and_a_file_that_is_not(self):
        d = os.path.join(self.top, "b")
        os.makedirs(d)
        self.sim(d, 0o555)
        self.assertIn("the directory holding it (as resolved), %s, is writable" % d, self.why(d))

    def test_a_link_in_a_directory_that_is_not_writable_to_a_file_that_is(self):
        w = os.path.join(self.top, "w")
        os.makedirs(w)
        f = self.sim(w, 0o777)
        d = os.path.join(self.top, "c")
        os.makedirs(d)
        os.symlink(f, os.path.join(d, "ngspice"))
        self.ro(d)
        self.assertIn("the file it links to, %s, is writable" % f, self.why(d))

    def test_a_directory_that_is_not_writable_inside_a_parent_that_is(self):
        parent = os.path.join(self.top, "p")
        d = os.path.join(parent, "bin")
        os.makedirs(d)
        self.sim(d, 0o555)
        self.ro(d)
        self.assertIn("a directory above it (as resolved), %s, is writable" % parent, self.why(d))

    def test_a_path_entry_that_is_a_link_to_a_writable_directory(self):
        w = os.path.join(self.top, "wd")
        os.makedirs(w)
        self.sim(w, 0o555)
        link = os.path.join(self.top, "entry")
        os.symlink(w, link)
        self.assertIn("the directory holding it (as resolved), %s, is writable" % w, self.why(link))

    def test_the_simulator_of_the_image_is_in_a_place_the_user_cannot_change(self):
        os.environ["PATH"] = self.saved
        found = shutil.which("ngspice")
        d, why = self.check.simulator_dir()
        if found is None:
            self.assertEqual((d, why), (None, None))
            return
        self.assertIsNone(why)
        self.assertEqual(d, os.path.dirname(os.path.abspath(found)))
        for what, p in self.check.simulator_places(found):
            self.assertFalse(os.access(p, os.W_OK), (what, p))
            self.assertNotEqual(os.stat(p).st_uid, os.getuid(), (what, p))


class TheSimulatorStarted(unittest.TestCase):
    """GF4R4, brief B.2, as main's sim/spice.py now holds it (GF4R5): the simulator is the file found when the gate
    loaded sim/spice.py, before the generator ran. An ngspice the parcel's process puts on a PATH entry that did not
    exist at the gate's start is never run. (Until GF4R5 the gate narrowed its own PATH to hold this.)"""

    def test_the_gate_names_the_file_found_before_the_generator(self):
        found = shutil.which("ngspice")
        if found is None:
            self.skipTest("no simulator on PATH here (the image has one)")
        tmp = make_tree()
        newbin = os.path.join(tempfile.mkdtemp(), "newbin")            # absent at the gate's start
        probe = tempfile.mktemp()
        try:
            text, rc = gate_in(tmp, "plantpath", ["--only", "0"], probe=probe, merged=True,
                               extra_env={"F4_NEWBIN": newbin, "PATH": newbin + os.pathsep + os.environ["PATH"]})
            self.assertTrue(os.path.isfile(os.path.join(newbin, "ngspice")), text)     # the generator planted it
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
            shutil.rmtree(os.path.dirname(newbin), ignore_errors=True)
        notes = [l for l in text.splitlines() if l.startswith("       the simulator: ")]
        self.assertEqual(notes, ["       the simulator: %s, found by sim/spice.py when the gate loaded it, before the "
                                 "generator ran" % os.path.realpath(found)], text)
        self.assertFalse(os.path.exists(probe))

    def test_the_simulator_child_is_that_file_whatever_path_says_later(self):
        import check
        found = shutil.which("ngspice")
        if found is None:
            self.skipTest("no simulator on PATH here (the image has one)")
        top = tempfile.mkdtemp()
        newbin = os.path.join(top, "newbin")
        saved_path = os.environ["PATH"]
        saved_run = check.spice.subprocess.run
        seen = {}

        class Caught(Exception):
            pass

        def spy(argv, **kw):
            seen["argv"], seen["env"] = argv, kw.get("env")
            raise Caught()
        try:
            os.makedirs(newbin)                             # the parcel's process makes it, ahead of all else
            with open(os.path.join(newbin, "ngspice"), "w") as f:
                f.write("#!/bin/sh\nexit 0\n")
            os.chmod(os.path.join(newbin, "ngspice"), 0o755)
            os.environ["PATH"] = newbin + os.pathsep + saved_path
            check.spice.subprocess.run = spy
            corner = {"process_section": "ss", "supply_v": 1.08, "temperature_c": 125.0}
            try:
                check.spice.run("ihp-sg13g2", corner, "* nothing\n", "f4_test_simulator", cells=False)
            except (Caught, check.spice.SpiceError):
                pass
        finally:
            check.spice.subprocess.run = saved_run
            os.environ["PATH"] = saved_path
            shutil.rmtree(top, ignore_errors=True)
        self.assertEqual(seen.get("argv", [None])[0], os.path.realpath(found))
        self.assertNotIn(newbin, seen["env"]["PATH"].split(os.pathsep))


class NotANumberThroughTheGate(unittest.TestCase):
    """GF4R4, WF4c's point 1 (brief D.2): a size that is not a number is refused by the netlist reader before 0b
    compares anything, on either profile."""

    def test_nan_on_the_profile_under_test_fails_0a(self):
        text, rc = run_gate("nan", ["--only", "0"])
        fail = [l for l in text.splitlines() if l.startswith("FAIL   0a  the parcel's files are refused")]
        self.assertTrue(fail, text)
        self.assertIn("the value of w is not a plain number", fail[0])
        self.assertFalse([l for l in text.splitlines() if l.startswith("PASS   0b")], text)
        self.assertEqual(rc, 1)

    def test_nan_on_the_slower_profile_fails_0b(self):
        text, rc = run_gate("nan_other", ["--only", "0"])
        fail = [l for l in text.splitlines() if l.startswith("FAIL   0b  on the second profile the parcel's files are refused")]
        self.assertTrue(fail, text)
        self.assertIn("the value of w is not a plain number", fail[0])
        self.assertEqual(rc, 1)


class ChoicesThroughTheGate(unittest.TestCase):
    def test_a_pair_that_leaves_the_bus_no_room_ends_on_a_fail_naming_both(self):
        # GF4R4 (WF4c's F6, brief E.2): the gate whole, the last two lines
        text, rc = run_gate("none", ["--only", "0"], choices={"code_setup_share": 0.9, "code_hold_share": 0.9})
        lines = text.strip().splitlines()
        # finish() after read_choices' refusal: the count line, then the part run's two last lines
        self.assertEqual(lines[-2:], ["(a part run: a check failed)", "GATE F4: NOT PASSED"], text)
        fail = [l for l in lines if l.startswith("FAIL")]
        self.assertEqual(len(fail), 1, text)
        self.assertIn("the gate cannot read what it judges by: authority.json gate_choices.code_setup_share (0.9) "
                      "against code_hold_share (0.9)", fail[0])
        self.assertNotIn("does not expect", text)
        self.assertEqual(rc, 1)


class RunNamed(unittest.TestCase):
    """GF4R4, WF4c's B18: run_named.py writes each result by name as it is."""

    def test_a_pass_a_failure_an_error_and_a_failing_subtest_are_written_as_they_are(self):
        top = tempfile.mkdtemp()
        try:
            d = os.path.join(top, "t")
            os.makedirs(d)
            with open(os.path.join(d, "test_x.py"), "w") as f:
                f.write("import unittest\n"
                        "class X(unittest.TestCase):\n"
                        "    def test_a_ok(self):\n        pass\n"
                        "    def test_b_fails(self):\n        self.assertEqual(1, 2)\n"
                        "    def test_c_errs(self):\n        raise RuntimeError('x')\n"
                        "    def test_d_sub(self):\n"
                        "        for i in (1, 2):\n"
                        "            with self.subTest(i=i):\n                self.assertEqual(i, 1)\n")
            res = os.path.join(top, "results.txt")
            p = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "run_named.py"), res, d, d],
                               cwd=top, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            with open(res) as f:
                got = [l.split("\t") for l in f.read().splitlines()]
        finally:
            shutil.rmtree(top, ignore_errors=True)
        self.assertEqual(got[0], ["count", "4"])
        self.assertIn(["ok", "test_x.X.test_a_ok"], got)
        self.assertIn(["FAIL", "test_x.X.test_b_fails"], got)
        self.assertIn(["ERROR", "test_x.X.test_c_errs"], got)
        self.assertIn(["FAIL", "test_x.X.test_d_sub", "i=2"], got)
        self.assertNotIn(["ok", "test_x.X.test_b_fails"], got)
        self.assertNotIn(["ok", "test_x.X.test_c_errs"], got)
        self.assertNotEqual(p.returncode, 0)


GATE_LAST = ("GATE F4: NOT PASSED", "(a part run: no verdict)", "(at LOWER lines")


class PlantedCode(unittest.TestCase):
    """GF4R3, WF4b's W1: nothing a parcel's process can write is code to the gate. The fake generator plants modules
    the gate's process would import, at the tree's top and in the gate's directory; the gate's last line and exit code
    stay its own, no planted line is printed, and nothing is imported after the generator was started. The simulator
    is kept off PATH here, so a verdict run ends in seconds (its runs give nothing to judge, and it fails)."""

    def own(self, text, rc):
        lines = text.strip().splitlines()
        self.assertFalse([l for l in lines if "9z" in l], text)
        self.assertNotIn("GATE F4: PASSED", lines, text)
        self.assertNotEqual(rc, 0, text)
        last = lines[-1][len("LOWER "):] if lines and lines[-1].startswith("LOWER ") else (lines or [""])[-1]
        self.assertTrue(last.startswith(GATE_LAST), text)      # under --lower every line, the last too, starts LOWER
        self.assertNotIn("a module the gate's process holds", text)
        self.assertNotIn("imported after the parcel's generator", text)

    def test_planted_standard_modules_are_never_run_by_the_gate(self):
        for args in (["--only", "0"], [], ["--jobs", "2"], ["--lower", "phase_spacing_ui_pp_at_each_divider=0.1"]):
            with self.subTest(args=args):
                tmp = make_tree()
                try:
                    text, rc = gate_in(tmp, "plant", args, merged=True, extra_env={"PATH": "/nonexistent"})
                    self.assertTrue(os.path.isfile(os.path.join(tmp, "queue.py")))          # they were planted
                    self.assertTrue(os.path.isfile(os.path.join(tmp, "cells", "rotator", "gate", "hmac.py")))
                finally:
                    shutil.rmtree(tmp, ignore_errors=True)
                self.own(text, rc)

    def test_a_gate_started_without_I_stops_before_it_imports_from_the_tree(self):
        tmp = make_tree()
        try:
            # the one child started without -I, on purpose (written as a tuple, so Children's scan passes it by)
            p = subprocess.run(list((sys.executable, "-B", os.path.join(tmp, "cells", "rotator", "gate", "check.py"),
                                     "--work", FAKE, "--only", "0")), cwd=tmp, env=dict(os.environ, F4_FAKE="none"),
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        text = p.stdout.decode("utf-8", "replace")
        self.assertTrue(text.startswith("FAIL   0a  the gate was not started isolated (sys.flags.isolated is 0"), text)
        self.assertEqual(text.strip().splitlines()[-1], "GATE F4: NOT PASSED")
        self.assertEqual(p.returncode, 1)

    WRAP = "\n".join([
        "import sys, types",
        "path, when = sys.argv[1], sys.argv[2]",
        "g = {'__name__': 'check_in_a_wrapper', '__file__': path}",
        "exec(compile(open(path, 'rb').read(), path, 'exec'), g)",
        "g['SELF_CHECK'] = True",
        "m = types.ModuleType('zz_foreign')",
        "m.__file__ = '/tmp/zz_foreign.py'",
        "if when == 'before':",
        "    sys.modules['zz_foreign'] = m",
        "elif when == 'late':",
        "    gen = g['generate']",
        "    def generate(*a, **k):",
        "        r = gen(*a, **k)",
        "        import colorsys",
        "        return r",
        "    g['generate'] = generate",
        "else:",
        "    gen = g['generate']",
        "    def generate(*a, **k):",
        "        r = gen(*a, **k)",
        "        sys.modules['zz_foreign'] = m",
        "        return r",
        "    g['generate'] = generate",
        "sys.exit(g['entry'](sys.argv[3:]))"])

    def test_a_foreign_module_is_a_fail_by_name_before_the_generator_and_before_the_last_line(self):
        # A.2: the gate's process run whole, with a module of no file of Python's or the gate's put into it, before
        # the generator starts or after it has run
        for when, words in (("before", "before the parcel's generator runs"), ("after", "before the last line")):
            with self.subTest(when=when):
                tmp = make_tree()
                try:
                    p = subprocess.run([sys.executable, "-I", "-B", "-c", self.WRAP,
                                        os.path.join(tmp, "cells", "rotator", "gate", "check.py"), when,
                                        "--work", FAKE, "--only", "0"], cwd=tmp, env=dict(os.environ, F4_FAKE="none"),
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                finally:
                    shutil.rmtree(tmp, ignore_errors=True)
                text = p.stdout.decode("utf-8", "replace")
                fail = [l for l in text.splitlines() if l.startswith("FAIL   0a  a module the gate's process holds")]
                self.assertTrue(fail, text)
                self.assertIn("(%s): zz_foreign from /tmp/zz_foreign.py" % words, fail[0])
                self.assertEqual(text.strip().splitlines()[-1], "GATE F4: NOT PASSED")
                self.assertEqual(p.returncode, 1)

    def test_a_module_first_imported_after_the_generator_is_named(self):
        # GF4R4 (WF4c's B5): late_modules, through the gate's own process
        tmp = make_tree()
        try:
            p = subprocess.run([sys.executable, "-I", "-B", "-c", self.WRAP,
                                os.path.join(tmp, "cells", "rotator", "gate", "check.py"), "late",
                                "--work", FAKE, "--only", "0"], cwd=tmp, env=dict(os.environ, F4_FAKE="none"),
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        text = p.stdout.decode("utf-8", "replace")
        notes = [l for l in text.splitlines() if "imported after the parcel's generator was started" in l]
        self.assertTrue(notes, text)
        self.assertIn("colorsys", notes[0])

    def test_a_later_run_in_a_tree_with_planted_compiled_files_runs_none_of_them(self):
        tmp = make_tree()
        try:
            text1, rc1 = gate_in(tmp, "pyc", ["--only", "0"], merged=True)
            self.own(text1, rc1)
            for rel in ("cells/rotator/gate/deck.py", "sim/spice.py"):
                # beside the source, where the generator plants it: it is started without a compiled-file prefix, but
                # gates/run starts these tests with one, and cache_from_source would name a place under that
                d, name = os.path.split(os.path.join(tmp, rel))
                pyc = os.path.join(d, "__pycache__", "%s.%s.pyc" % (name[:-3], sys.implementation.cache_tag))
                self.assertTrue(os.path.isfile(pyc), rel)
            for args in (["--only", "0"], ["--lower", "phase_spacing_ui_pp_at_each_divider=0.1"]):
                with self.subTest(args=args):
                    text, rc = gate_in(tmp, "none", args, merged=True, extra_env={"PATH": "/nonexistent"})
                    self.own(text, rc)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
