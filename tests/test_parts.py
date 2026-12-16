"""The lead's tests of a whole run in parts (OC9): gates/run --part, gates/run --join, gates/parts, and the times file.

Every test works on a copy of the tree as tests/test_run.py makes one (no parcel's work, no run able to start a
container or reach another machine), in which the lead's tests are two small modules, every gate has two made-up
controls of a line or two, gates X and D have small tests of their own and need the image, and env/run is a stand-in
(STANDIN) that answers the environment check as pinned and runs a command in the copy itself. So a serial whole run
of the copy and its parts take seconds, and a part's lines can be set beside the serial run's byte for byte.

What these tests do not show: anything of the real env/run but its rule of which files it sends (WhatEnvRunSends sets
it beside gates/run's; nothing is sent), ssh, aibox or the image (the stand-in runs every part on the machine the tests
run on, one after another in the join's tests, at the same time in the start's); anything of the real gates, tests or
their times.
"""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from tests.test_run import NOTES_OF_A_COPY, Copy, bounded, last_line, notes_of

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STANDIN = (
    "import os\nimport subprocess\nimport sys\n"
    "argv = sys.argv[1:]\n"
    "if argv[:1] == ['--check']:\n"
    "    print('image  a stand-in for the pinned image')\n"
    "    print('tool   python3   a stand-in')\n"
    "    print('ENVIRONMENT: as pinned')\n"
    "    sys.exit(0)\n"
    "if argv[:1] != ['--']:\n"
    "    sys.exit(2)\n"
    "cmd = argv[1:]\n"
    "for act in [a for a in os.environ.get('STANDIN_ACT', '').split(';') if a]:\n"
    "    unit, code = act.split('=')\n"
    "    if any(unit in a[len('--part='):].split(',') for a in cmd if a.startswith('--part=')):\n"
    "        if code == '3':\n"
    "            print(\"env/run: Docker does not have a stand-in image. Pulling it is the owner's call; this script never pulls.\")\n"
    "        elif code == '4':\n"
    "            print(\"env/run: 'standin' could not be used (ssh exit 255): the run did not finish there, so there is no result.\")\n"
    "        else:\n"
    "            print('env/run: OPENPHY_NO_DOCKER is set, so no container is started on this machine; nothing was run.')\n"
    "        sys.exit(int(code))\n"
    "if cmd and cmd[0] == 'python3':\n"
    "    cmd[0] = sys.executable\n"
    "meet = os.environ.get('STANDIN_MEET')\n"
    "if meet and any(a.startswith('--part=') for a in cmd):\n"
    "    import time\n"
    "    open(os.path.join(meet, str(os.getpid())), 'w').close()\n"
    "    began = time.time()\n"
    "    here = lambda: len([n for n in os.listdir(meet) if not n.endswith('.met')])\n"
    "    while here() < int(os.environ['STANDIN_MEET_N']) and time.time() - began < 30:\n"
    "        time.sleep(0.1)\n"
    "    with open(os.path.join(meet, '%d.met' % os.getpid()), 'w') as f:\n"
    "        f.write(str(here()))\n"
    "sys.stdout.flush()\n"
    "code = subprocess.call(cmd, cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))\n"
    "if os.environ.get('STANDIN_STDERR') and any(a.startswith('--part=') for a in cmd):\n"
    "    sys.stderr.write(os.environ['STANDIN_STDERR'] + '\\n')\n"
    "sys.exit(code)\n")

ONE = "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n        self.assertEqual(1, 1)\n"
TWO = ("import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n        self.assertEqual(1, 1)\n\n"
       "    @unittest.skip('a skip, counted')\n    def test_y(self):\n        self.assertEqual(1, 2)\n")

# The units of the made tree, in a serial run's order (units_of), and the three parts the join's tests use. The
# first part is given out of order on purpose; the environment check is asked in all three, first (in a serial run's
# order) in the second, at X's own tests.
UNITS = ["tests/test_one.py", "tests/test_two.py", "own-tests:M", "own-tests:A", "own-tests:X", "own-tests:D",
         "controls:M", "gate:M", "controls:A", "gate:A", "controls:X", "gate:X", "controls:D", "gate:D"]
GIVEN = [["gate:A", "controls:M", "own-tests:D", "tests/test_two.py"],
         ["own-tests:X", "controls:A", "gate:M", "controls:D", "gate:D"],
         ["tests/test_one.py", "own-tests:M", "own-tests:A", "controls:X", "gate:X"]]


def made_tree():
    """A copy as the module's head says."""
    c = Copy()
    for name in os.listdir(c.path("tests")):
        if name != "__init__.py" and os.path.isfile(c.path("tests/" + name)):
            os.remove(c.path("tests/" + name))
    c.write("tests/test_one.py", ONE)
    c.write("tests/test_two.py", TWO)
    reg = c.json("gates/parcels.json")
    for p in reg["registered"]:
        g = p["gate"].rstrip("/")
        shutil.rmtree(c.path(g + "/tests"), ignore_errors=True)
        p["in_image"] = p["id"] in ("X", "D")
        p["controls"] = []
        for n, must in enumerate(("fail", "pass")):
            last = p["verdicts"]["not_passed" if must == "fail" else "passed"]
            said = ["PASS  %s %d" % (p["id"], n)] + (["FAIL    %s %d  a gate's own report line" % (p["id"], n)] if must == "fail" else [])
            script, kept = "%s/fake_%s_%d.py" % (g, p["id"], n), "%s/fake_%s_%d.txt" % (g, p["id"], n)
            c.write(script, "import sys\n" + "".join("print(%r)\n" % l for l in said + [last])
                    + "sys.exit(%d)\n" % (1 if must == "fail" else 0))
            c.write(kept, "".join(l + "\n" for l in said + [last]))
            p["controls"].append({"name": "%s %d" % (must, n), "command": [script], "must": must, "kept": kept})
    c.write("calib/gate/tests/__init__.py", "")
    c.write("calib/gate/tests/test_own.py", ONE)
    c.write("rtl/gate/tests/__init__.py", "")
    c.write("rtl/gate/tests/test_own.py", ONE.replace("    def test_x", "    def test_w(self):\n        pass\n\n    def test_x"))
    c.put_json("gates/parcels.json", reg)
    c.write("env/run", STANDIN)
    c.register()
    return c


def output_of(d):
    with io.open(os.path.join(d, "output.txt"), encoding="utf-8", newline="") as f:
        return f.read()


def code_of(d):
    with io.open(os.path.join(d, "exit.txt"), encoding="utf-8") as f:
        return int(f.read().strip())


def keep(d, out, code):
    os.makedirs(d, exist_ok=True)
    with io.open(os.path.join(d, "output.txt"), "w", encoding="utf-8", newline="") as f:
        f.write(out)
    with io.open(os.path.join(d, "exit.txt"), "w", encoding="utf-8", newline="") as f:
        f.write("%d\n" % code)
    return d


# OC10, T6: three empty files of the made tree, two of them in gates' directories, made one file by hard links
THREE = ("calib/gate/tests/__init__.py", "rtl/gate/tests/__init__.py", "tests/__init__.py")

# OC11, T4: four names of one new file that differ only in case, in the order sent_files lists them (sorted)
FOUR = ("docs/ZZ_CASE.txt", "docs/Zz_case.txt", "docs/zZ_case.txt", "docs/zz_case.txt")


def make_four_names(test, c):
    """FOUR made one file in copy c (the first written, the other three hard links to it); test skipped where the file
    system folds case (the second name is then the first). Returns the four names."""
    c.write(FOUR[0], "x\n")
    if os.path.lexists(c.path(FOUR[1])):
        os.remove(c.path(FOUR[0]))
        test.skipTest("the file system folds case")
    for name in FOUR[1:]:
        os.link(c.path(FOUR[0]), c.path(name))
    test.assertEqual(sorted(FOUR), list(FOUR))
    return list(FOUR)


def load(path, name):
    """A program of the copy (gates/run, gates/parts, env/run) loaded as a module, with no compiled file written; it
    runs nothing when loaded so."""
    import importlib.machinery
    import importlib.util
    loader = importlib.machinery.SourceFileLoader(name, path)
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader))
    sys.dont_write_bytecode, before = True, sys.dont_write_bytecode
    try:
        loader.exec_module(m)
    finally:
        sys.dont_write_bytecode = before
    return m


def with_notes(lines, more):
    """lines with the count of notes that ends a part's last line made larger by more."""
    m = re.match(r"\A(.*\()([0-9]+)( notes\))\Z", lines[-1])
    assert m, lines[-1]
    return lines[:-1] + ["%s%d%s" % (m.group(1), int(m.group(2)) + more, m.group(3))]


def said_of(lines):
    """PART UNITS's and PART TREE's objects from a part's lines (the last line feed taken off)."""
    return json.loads(lines[-4][len("PART UNITS: "):]), json.loads(lines[-3][len("PART TREE: "):])


def put_said(lines, said=None, tree=None):
    if said is not None:
        lines[-4] = "PART UNITS: " + json.dumps(said, sort_keys=True)
    if tree is not None:
        lines[-3] = "PART TREE: " + json.dumps(tree, sort_keys=True)
    return lines


def block_at(said, unit):
    """(where unit's lines begin among a part's lines, how many), from its own counts."""
    at = said["start"][0]
    for name, n, _, _ in said["ran"]:
        if name == unit:
            return at, n
        at += n
    raise AssertionError("%s is not among the units the part ran" % unit)


class PartsAndTheirJoin(unittest.TestCase):
    """--part and --join on the made tree with no kit's profile in it (Copy.drop_profiles, MADM): three parts that cover
    its units, run one after another in one copy, set beside a serial whole run of the same copy (--controls, the tests
    included); then each requirement of the join broken in a copy of a part's output, one at a time."""

    @classmethod
    def setUpClass(cls):
        cls.c = made_tree()
        cls.c.drop_profiles()           # MADM: the five notes the serial run is held to are made in the copy
        cls.base = tempfile.mkdtemp(prefix="openphy-parts-")
        cls.serial_code, cls.serial = cls.c.run("--controls", with_tests=True)
        cls.good = []
        for k, units in enumerate(GIVEN, 1):
            code, out = cls.c.run("--part=" + ",".join(units), with_tests=True)
            cls.good.append(keep(os.path.join(cls.base, "good-%d" % k), out, code))

    @classmethod
    def tearDownClass(cls):
        cls.c.close()
        shutil.rmtree(cls.base, ignore_errors=True)

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="openphy-parts-case-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def join(self, *dirs):
        return self.c.run("--join", *dirs, with_tests=True)

    def variant(self, k, edit=None, code=None, text=None):
        """A copy of good part k's directory, its lines passed through edit (a list of lines, the last line feed taken
        off; edit returns the new list), or its output replaced by text, and its exit code by code."""
        out = output_of(self.good[k - 1]) if text is None else text
        if edit is not None:
            out = "\n".join(edit(out.split("\n")[:-1])) + "\n"
        return keep(tempfile.mkdtemp(dir=self.tmp), out, code_of(self.good[k - 1]) if code is None else code)

    def fails(self, dirs, *words):
        code, out = self.join(*dirs)
        self.assertEqual(code, 1, out)
        lines = out.split("\n")
        for w in words:
            self.assertTrue(any(l.startswith("FAIL  ") and w in l for l in lines), (w, out))
        self.assertNotIn("all checks passed", out)
        self.assertTrue(last_line(out).endswith(" FAILED"), out)
        return out

    def others(self, k):
        return [d for j, d in enumerate(self.good, 1) if j != k]

    # --- what a part prints, and the pass

    def test_the_serial_run_passes_and_asks_the_environment_once_so_the_tests_below_mean_what_they_say(self):
        self.assertEqual((self.serial_code, last_line(self.serial)), (0, "all checks passed (5 notes)"), self.serial)
        self.assertEqual(notes_of(self.serial), NOTES_OF_A_COPY, self.serial)
        lines = self.serial.split("\n")
        self.assertEqual(lines.count("ok    environment: as pinned (env/run --check)"), 1, self.serial)
        self.assertIn("ok    the lead's tests (tests/) pass: 3 tests (1 skipped)", lines)
        self.assertEqual(lines.index("ok    environment: as pinned (env/run --check)") + 1,
                         lines.index("ok    gate X's own tests (calib/gate/tests) pass: 1 tests (0 skipped)"))
        self.assertIn("FAIL    M 0  a gate's own report line", lines)          # a gate's line, not the command's

    def test_each_part_gives_no_pass_and_names_its_units_in_a_serial_runs_order(self):
        for k, d in enumerate(self.good, 1):
            out = output_of(d)
            lines = out.split("\n")[:-1]
            said, tree = said_of(lines)
            want = [u for u in UNITS if u in GIVEN[k - 1]]
            self.assertEqual(code_of(d), 3, out)
            self.assertEqual(lines[-1], "part run (a part of a whole run, to be joined: %d units): no pass given (%d notes)"
                             % (len(want), said["start"][1] + sum(r[2] for r in said["ran"]) + said["end"][1]))
            self.assertEqual(said["told"], want)
            self.assertEqual([r[0] for r in said["ran"]], want)
            self.assertEqual(lines[-2], "")
            self.assertEqual(sorted(tree["gates"]), ["A", "D", "M", "X"])
            self.assertEqual(len(tree["tree"]), 64)
            self.assertIsNotNone(said["environment"], out)
            self.assertEqual(lines.count("ok    environment: as pinned (env/run --check)"), 1, out)

    def test_each_part_prints_for_each_unit_the_serial_runs_lines_byte_for_byte(self):
        serial = self.serial.split("\n")
        for d in self.good:
            lines = output_of(d).split("\n")[:-1]
            said, _ = said_of(lines)
            self.assertEqual(lines[:said["start"][0]], serial[:said["start"][0]])
            for u in said["told"]:
                at, n = block_at(said, u)
                block = lines[at:at + n]
                if u.startswith("tests/"):
                    continue            # a module's own line: the serial run has one line for all (the join's to merge)
                text = "\n".join(l for l in block if not l.startswith(("        image", "        tool", "ok    environment")))
                self.assertIn(text, self.serial, u)

    def test_a_joined_run_is_byte_for_byte_the_serial_run(self):
        code, out = self.join(*self.good)
        self.assertEqual(code, 0, out)
        self.assertEqual(out, self.serial)

    def test_the_order_the_parts_are_given_in_changes_nothing(self):
        code, out = self.join(self.good[2], self.good[0], self.good[1])
        self.assertEqual((code, out), (0, self.serial))

    def test_the_environment_lines_are_printed_once_where_the_serial_run_prints_them(self):
        code, out = self.join(*self.good)
        lines = out.split("\n")
        self.assertEqual(lines.count("ok    environment: as pinned (env/run --check)"), 1, out)
        self.assertEqual(lines.count("        image  a stand-in for the pinned image"), 1, out)
        self.assertEqual(lines.index("ok    environment: as pinned (env/run --check)") + 1,
                         lines.index("ok    gate X's own tests (calib/gate/tests) pass: 1 tests (0 skipped)"))

    def test_the_lead_s_tests_are_one_line_with_their_counts_added(self):
        code, out = self.join(*self.good)
        self.assertIn("ok    the lead's tests (tests/) pass: 3 tests (1 skipped)\n", out)
        self.assertNotIn("tests/test_one.py", out)

    # --- the units: missing, twice, unknown, named with no result, not their pass lines

    def test_a_unit_missing_is_a_failure_by_name(self):
        out = self.fails(self.good[:2], *["the join: no part ran %s, a unit of this tree" % u for u in GIVEN[2]])
        self.assertNotIn("ok    gate X, control", out)

    def test_a_unit_twice_is_a_failure_by_name(self):
        twin = self.variant(2)
        self.fails([self.good[0], self.good[1], twin, self.good[2]],
                   "names own-tests:X, which part 2 (%s) names too; a unit is run once" % self.good[1],
                   "names gate:D, which part 2")

    def test_a_unit_that_is_no_unit_of_this_tree_is_a_failure_by_name(self):
        def rename(lines):
            said, tree = said_of(lines)
            said["told"] = [u.replace("gate:X", "gate:Q") for u in said["told"]]
            said["ran"] = [[r[0].replace("gate:X", "gate:Q")] + r[1:] for r in said["ran"]]
            return put_said(lines, said)
        self.fails([self.good[0], self.good[1], self.variant(3, rename)],
                   "names gate:Q, which is no unit of this tree", "the join: no part ran gate:X, a unit of this tree")

    def test_a_unit_named_with_no_result_is_a_failure_by_name(self):
        def drop(lines):
            said, _ = said_of(lines)
            at, n = block_at(said, "controls:M")
            said["ran"] = [r for r in said["ran"] if r[0] != "controls:M"]
            return put_said(lines[:at] + lines[at + n:], said)
        out = self.fails([self.variant(1, drop)] + self.others(1), "was told to run controls:M and shows no result for it")
        self.assertNotIn("ok    gate M, control", out)

    def test_a_unit_ran_and_not_told_is_a_failure_by_name(self):
        def told_less(lines):
            said, _ = said_of(lines)
            said["told"] = [u for u in said["told"] if u != "gate:A"]
            lines[-1] = lines[-1].replace("to be joined: 4 units", "to be joined: 3 units")
            return put_said(lines, said)
        self.fails([self.variant(1, told_less)] + self.others(1), "ran gate:A, which it was not told")

    def test_a_unit_whose_lines_are_not_its_pass_lines_is_a_failure_by_name(self):
        """For each kind of unit, one of the lines a whole run prints for it when it passes taken out of a part (the
        unit's count of lines made to match): each is a failure by name."""
        def short(unit, words):
            def edit(lines):
                said, _ = said_of(lines)
                at, n = block_at(said, unit)
                cut = [i for i in range(at, at + n) if words in lines[i]][0]
                for r in said["ran"]:
                    if r[0] == unit:
                        r[1] -= 1
                return put_said(lines[:cut] + lines[cut + 1:], said)
            return edit
        for k, unit, words in ((1, "controls:M", "control 'pass 1': the kept run"),
                               (1, "controls:M", "control 'fail 0': not passed, as it must"),
                               (1, "gate:A", "note  gate A not run"), (1, "tests/test_two.py", "(tests/test_two.py) pass"),
                               (2, "own-tests:X", "ok    gate X's own tests"), (3, "own-tests:M", "no tests of gate M's own")):
            with self.subTest(unit=unit, words=words):
                self.fails([self.variant(k, short(unit, words))] + self.others(k),
                           "ran %s, and its lines are not those a whole run prints for it when it passes" % unit)

    def test_a_line_after_a_gate_s_last_control_is_not_its_pass_lines(self):
        """A whole run prints nothing of a gate's controls after the last control's kept-run line but a failure, which
        the part counts; a line there that is not counted is not the unit's pass lines."""
        def after(lines):
            said, _ = said_of(lines)
            at, n = block_at(said, "controls:M")
            for r in said["ran"]:
                if r[0] == "controls:M":
                    r[1] += 1
            return put_said(lines[:at + n] + ["ok    a line after the last control"] + lines[at + n:], said)
        self.fails([self.variant(1, after)] + self.others(1),
                   "ran controls:M, and its lines are not those a whole run prints for it when it passes")

    def test_a_part_that_ran_its_units_out_of_a_serial_run_s_order_is_a_failure_by_name(self):
        def swapped(lines):
            said, _ = said_of(lines)
            a, na = block_at(said, "controls:M")
            b, nb = block_at(said, "gate:A")
            ran = said["ran"]
            i, j = [r[0] for r in ran].index("controls:M"), [r[0] for r in ran].index("gate:A")
            ran[i], ran[j] = ran[j], ran[i]
            return put_said(lines[:a] + lines[b:b + nb] + lines[a:a + na] + lines[b + nb:], said)
        self.fails([self.variant(1, swapped)] + self.others(1), "did not run its units once each in a serial run's order")

    def test_a_tree_changed_after_the_parts_ran_is_a_failure_by_name(self):
        """The join's own digest is of the tree it stands in: a file's bytes changed there after the parts ran (and
        put back after this test) is a failure by name, though every part names one digest."""
        path = self.c.path("tests/test_one.py")
        with open(path, "rb") as f:
            was = f.read()
        try:
            with open(path, "wb") as f:
                f.write(was + b"\n")
            self.fails(self.good, "stood on a tree whose digest is")
        finally:
            with open(path, "wb") as f:
                f.write(was)
        self.assertEqual(self.join(*self.good)[0], 0)

    def test_a_stray_file_put_in_a_gate_s_directory_after_the_parts_ran_fails_the_join_by_name(self):
        """OC9m, H1 (WOC9's finding 10): after the parts ran, a *.log file is put in a gate's directory. It is no listed
        file, and a serial run of the tree so changed fails at the start's checks; the join's digest is of what env/run
        would send (sent_tree), which holds it, so the join fails by name."""
        rel = "calib/gate/stray.log"
        self.c.write_bytes(rel, b"a simulator's leaving\n")
        try:
            code, serial = self.c.run()
            self.assertEqual(code, 1, serial)
            self.assertIn("FAIL  registry: parcel X's gate has changed (now ", serial)
            self.fails(self.good, "stood on a tree whose digest is")
        finally:
            os.remove(self.c.path(rel))
        self.assertEqual(self.join(*self.good)[0], 0)

    def test_build_made_a_file_after_the_parts_ran_fails_the_join_by_name(self):
        """OC9m, H1 (WOC9's finding 10): after the parts ran, the top build/ is made a file. No listing of the tree's
        bytes holds it, and a serial run of the tree so changed fails at the start's checks (build is owned by no one);
        env/run sends a file named build, so the join's digest holds it, and the join fails by name."""
        away = os.path.join(self.tmp, "build-away")
        had = os.path.isdir(self.c.path("build"))
        if had:
            shutil.move(self.c.path("build"), away)
        try:
            self.c.write_bytes("build", b"a file\n")
            code, serial = self.c.run()
            self.assertEqual(code, 1, serial)
            self.assertIn("FAIL  registry: build is under no parcel's directories and not the lead's", serial)
            self.fails(self.good, "stood on a tree whose digest is")
        finally:
            os.remove(self.c.path("build"))
            if had:
                shutil.move(away, self.c.path("build"))
        self.assertEqual(self.join(*self.good)[0], 0)

    @unittest.skipUnless(hasattr(os, "link"), "no hard links on this system")
    def test_a_hard_link_made_after_the_parts_ran_fails_the_join_by_name(self):
        """OC9m (WOC9's finding 2): after the parts ran, two empty files of two gates are made one file (a hard link):
        no file's bytes change, so no digest and no gate's hash does. A serial run refuses it at its first walk (R1);
        the join names it."""
        a, b = "calib/gate/tests/__init__.py", "rtl/gate/tests/__init__.py"
        os.remove(self.c.path(b))
        os.link(self.c.path(a), self.c.path(b))
        try:
            code, serial = self.c.run()
            self.assertEqual(code, 1, serial)
            self.assertIn("(a regular file with 2 links (a hard link))", serial)
            self.fails(self.good, "the join: its own tree could not be read: one file under two names or more (a hard "
                                  "link)", "(R1): %s and %s" % (a, b))
        finally:
            os.remove(self.c.path(b))
            self.c.write(b, "")
        self.assertEqual(self.join(*self.good)[0], 0)

    def test_output_that_is_not_utf8_is_a_failure_by_name(self):
        with open(os.path.join(self.good[0], "output.txt"), "rb") as f:
            data = f.read()
        self.assertEqual(data.count(b"PASS  M 0"), 1)
        d = keep(os.path.join(self.tmp, "latin"), "", 3)
        with open(os.path.join(d, "output.txt"), "wb") as f:
            f.write(data.replace(b"PASS  M 0", b"PASS  M \xff0"))
        self.fails([d] + self.others(1), "is not a whole part's output: it is not UTF-8 (")

    def test_an_exit_code_that_is_no_number_is_a_failure_by_name(self):
        d = keep(os.path.join(self.tmp, "nocode"), output_of(self.good[0]), 3)
        with open(os.path.join(d, "exit.txt"), "w") as f:
            f.write("not started: [Errno 2] No such file or directory\n")
        self.fails([d] + self.others(1), "its exit code is written as 'not started: [Errno 2] No such file or directory', "
                                         "which is no number")

    def test_a_control_s_ok_lines_out_of_their_order_are_not_its_pass_lines(self):
        def swap(lines):
            said, _ = said_of(lines)
            at, n = block_at(said, "controls:M")
            block = lines[at:at + n]
            a = [i for i, l in enumerate(block) if l.startswith("ok    gate M, control 'fail 0'")]
            b = [i for i, l in enumerate(block) if l.startswith("ok    gate M, control 'pass 1'")]
            new = block[:a[0]] + block[b[0]:b[0] + 2] + block[a[0] + 2:b[0]] + block[a[0]:a[0] + 2] + block[b[0] + 2:]
            return lines[:at] + new + lines[at + n:]
        self.fails([self.variant(1, swap)] + self.others(1),
                   "ran controls:M, and its lines are not those a whole run prints for it when it passes")

    def test_a_gate_s_own_line_beginning_fail_is_its_unit_s_and_fails_nothing(self):
        """The join does not look for lines that begin FAIL: a gate prints them (the real gate M printed 9 in a whole
        serial run of 2026-12-12, of 285 there). It counts the command's own failures as the part counted them; here a
        gate's line is added to a unit's lines, with the unit's count of lines and nothing else, and the join gives its
        pass, the line printed."""
        def add(lines):
            said, _ = said_of(lines)
            at, n = block_at(said, "controls:M")
            for r in said["ran"]:
                if r[0] == "controls:M":
                    r[1] += 1
            return put_said(lines[:at] + ["FAIL  a line a gate printed"] + lines[at:], said)
        code, out = self.join(self.variant(1, add), *self.others(1))
        self.assertEqual(code, 0, out)
        self.assertIn("\nFAIL  a line a gate printed\n", out)

    # --- whole, and its exit code

    def test_a_part_cut_off_before_its_last_line_is_a_failure_by_name(self):
        for edit, why in ((lambda lines: lines[:-1], "it has no part's last lines"),
                          (lambda lines: lines[:-5], "it has no part's last lines"),
                          (lambda lines: lines[:20], "it has no part's last lines")):
            with self.subTest(why=why):
                self.fails([self.variant(2, edit)] + self.others(2), "part 1 (", "is not a whole part's output: " + why,
                           "the join: no part ran own-tests:X, a unit of this tree")
        cut = output_of(self.good[1])[:-1]
        self.fails([keep(os.path.join(self.tmp, "cut"), cut, 3)] + self.others(2),
                   "is not a whole part's output: it does not end with a line feed (it was cut off)")

    def test_a_part_whose_exit_code_is_not_3_is_a_failure_by_name(self):
        for code in (0, 1, 2, 4, 5, 137):
            with self.subTest(code=code):
                self.fails([self.variant(1, code=code)] + self.others(1), "its exit code is %d, not 3" % code)

    def test_env_run_s_own_exit_code_3_is_told_from_a_part_s_3_by_the_part_s_last_lines(self):
        text = "env/run: Docker does not have x@sha256:0. Pulling it is the owner's call; this script never pulls.\n"
        out = self.fails([self.variant(1, text=text, code=3)] + self.others(1),
                         "is not a whole part's output: it has no part's last lines",
                         "its exit code is 3 (3 without a part's last lines is env/run's own",
                         "the join: no part ran controls:M, a unit of this tree")
        self.assertIn("\n    | env/run: Docker does not have x@sha256:0.", out)

    def test_a_part_that_named_a_failure_is_a_failure_and_its_failure_is_printed_in_its_place(self):
        def failed(lines):
            said, _ = said_of(lines)
            at, n = block_at(said, "controls:M")
            for r in said["ran"]:
                if r[0] == "controls:M":
                    r[1], r[3] = r[1] + 1, r[3] + 1
            lines = put_said(lines[:at + n] + ["FAIL  gate M, control 'pass 1': a failure the part named"] + lines[at + n:], said)
            lines[-1] = "1 FAILED"
            return lines
        out = self.fails([self.variant(1, failed, code=1)] + self.others(1), "named 1 failure by its own count",
                         "its exit code is 1, not 3", "gate M, control 'pass 1': a failure the part named")
        self.assertEqual(last_line(out), "4 FAILED")

    def test_a_last_line_that_is_not_its_own_counts_is_a_failure_by_name(self):
        def notes(lines):
            lines[-1] = lines[-1].replace("no pass given (", "no pass given (1")
            return lines
        self.fails([self.variant(1, notes)] + self.others(1), "its last line (part run (")

        def failed(count):
            def edit(lines):
                said, _ = said_of(lines)
                said["start"][2] += 1
                lines[-1] = "%d FAILED" % count
                return put_said(lines, said)
            return edit
        self.fails([self.variant(1, failed(2), code=1)] + self.others(1), "its last line (2 FAILED) is not what its own counts give")
        self.fails([self.variant(1, failed(1), code=1)] + self.others(1), "named 1 failure by its own count")

    def test_part_lines_that_are_not_json_are_a_failure_by_name(self):
        def broken(lines):
            lines[-4] = lines[-4][:-1]
            return lines
        self.fails([self.variant(1, broken)] + self.others(1), "its part lines are not JSON")

    def test_a_line_that_is_no_line_of_a_run_is_quoted(self):
        after = lambda lines: lines + ["Warning: Permanently added 'standin' to the list of known hosts."]
        before = lambda lines: ["Warning: a line before the first"] + lines
        self.fails([self.variant(1, after)] + self.others(1),
                   "a line that is no line of a run: Warning: Permanently added 'standin' to the list of known hosts.")
        self.fails([self.variant(1, before)] + self.others(1), "a line that is no line of a run: Warning: a line before the first")

    def test_lines_that_do_not_add_up_to_the_part_s_counts_are_a_failure_by_name(self):
        middle = lambda lines: lines[:12] + ["a line in the middle"] + lines[12:]
        self.fails([self.variant(1, middle)] + self.others(1), "so they cannot be told to their units")

    # --- one tree, one set of hashes, one environment, one start and one end

    def test_a_digest_that_differs_is_a_failure_by_name(self):
        def digest(lines):
            said, tree = said_of(lines)
            tree["tree"] = "0" * 64
            return put_said(lines, tree=tree)
        self.fails([self.variant(2, digest)] + self.others(2), "stood on a tree whose digest is " + "0" * 64)

    def test_a_gate_s_hash_that_differs_is_a_failure_by_name(self):
        for gone in (False, True):
            def gate(lines):
                said, tree = said_of(lines)
                if gone:
                    del tree["gates"]["M"]
                else:
                    tree["gates"]["M"] = "1" * 64
                return put_said(lines, tree=tree)
            with self.subTest(gone=gone):
                self.fails([self.variant(3, gate)] + self.others(3), "gives gate M's hash as %s" % (None if gone else "1" * 64))

    def test_start_or_end_lines_that_differ_are_a_failure_by_name(self):
        def start(lines):
            lines[1] = lines[1].replace(" text files", " text files ")
            return lines
        def end(lines):
            said, _ = said_of(lines)
            lines[-5] = lines[-5] + " "
            return lines
        self.fails([self.good[0], self.variant(2, start), self.good[2]], "lines of the start's checks are not part 1 (")
        self.fails([self.good[0], self.variant(2, end), self.good[2]], "lines of the end's checks are not part 1 (")

    def test_environment_lines_that_differ_are_a_failure_by_name(self):
        def env(lines):
            return [l.replace("a stand-in for the pinned image", "another image") for l in lines]
        self.fails([self.good[0], self.good[1], self.variant(3, env)], "lines of the environment check are not those")

    def test_environment_lines_not_where_the_part_says_are_a_failure_by_name(self):
        def moved(lines):
            said, _ = said_of(lines)
            said["environment"][1] += 1
            return put_said(lines, said)
        self.fails([self.variant(1, moved)] + self.others(1), "the environment check's lines are not where its own line says")

    # --- the parts given

    def test_two_parts_given_the_same_directory_is_a_failure_by_name(self):
        self.fails([self.good[0], self.good[0]] + self.good[1:], "is the directory of part 1 (%s) too" % self.good[0])

    def test_no_part_at_all_is_a_failure_by_name(self):
        self.fails([], "the join: no part was given", "the join: no part ran tests/test_one.py, a unit of this tree")

    def test_a_part_directory_with_no_output_is_a_failure_by_name(self):
        empty = tempfile.mkdtemp(dir=self.tmp)
        self.fails([empty] + self.others(1), "its output or its exit code cannot be read")

    # --- OC10, T: what the verifiers' breaks and the planter showed no test held

    def test_a_part_whose_start_or_end_counts_differ_from_the_first_part_s_is_a_failure_by_name(self):
        """OC10, T2 (WOC9's break O2): the lines of the start's checks, and of the end's, are the same in a part as in
        the first, and so are their counts of notes. Two cases, each in part 2: one more note counted for the start,
        one more for the end, its last line made to agree. The join prints the first part's start and end and adds
        its notes, so a count that differs would be lost; each is a failure by name."""
        for where, words in (("start", "'s lines of the start's checks are not part 1 ("),
                             ("end", "'s lines of the end's checks are not part 1 (")):
            def more(lines):
                said, _ = said_of(lines)
                said[where][1] += 1
                return put_said(with_notes(lines, 1), said)
            with self.subTest(where=where):
                self.fails([self.good[0], self.variant(2, more), self.good[2]], words)

    def test_a_hash_for_no_registered_gate_is_a_failure_by_name(self):
        """OC10, T2 (WOC9's break O3) and T3 (the first planter's 'extra keys of a part's gate hashes'): a part's PART
        TREE that gives every registered gate's hash and one for Q, which is no registered gate."""
        def extra(lines):
            said, tree = said_of(lines)
            tree["gates"]["Q"] = "2" * 64
            return put_said(lines, tree=tree)
        self.fails([self.variant(3, extra)] + self.others(3), "gives a hash for Q, which is no registered gate")

    def test_one_line_that_is_not_a_gate_s_own_tests_line_is_not_its_pass_lines(self):
        """OC10, T2 (WOC9's break O4): a gate's own tests pass with ONE line, and only that line: gate X's in part 2,
        swapped for each of three other single lines (the count of lines kept), is a failure by name each time."""
        for other in ("ok    gate D's own tests (rtl/gate/tests) pass: 2 tests (0 skipped)",
                      "ok    no tests of gate X's own to run (rtl/gate/tests is not there, and the gate's hash is the "
                      "registered one)",
                      "ok    a line that is no gate's own tests' line"):
            def swap(lines):
                said, _ = said_of(lines)
                at, n = block_at(said, "own-tests:X")
                i = [j for j in range(at, at + n) if lines[j].startswith("ok    gate X's own tests")][0]
                return lines[:i] + [other] + lines[i + 1:]
            with self.subTest(other=other):
                self.fails([self.good[0], self.variant(2, swap), self.good[2]],
                           "ran own-tests:X, and its lines are not those a whole run prints for it when it passes")

    # --- OC11, T1 and C1: a gate's own tests' line, case by case (WOC10's finding 6 and its probe P9). In the made tree
    # gates X (calib/gate/tests, in part 2) and D (rtl/gate/tests, in part 1) have a directory of tests and gates M
    # (model/gate/tests, in part 3) and A do not.

    def own_tests_swapped(self, k, unit, lines_in_place):
        """Part k's one line of unit (a gate's own tests) put in place of lines_in_place, its count of lines made to
        agree; the join of it with the other two good parts."""
        def swap(lines):
            said, _ = said_of(lines)
            at, n = block_at(said, unit)
            i = [j for j in range(at, at + n) if lines[j].startswith("ok    ")
                 and ("own tests (" in lines[j] or "no tests of gate" in lines[j])][0]
            for r in said["ran"]:
                if r[0] == unit:
                    r[1] += len(lines_in_place) - 1
            return put_said(lines[:i] + lines_in_place + lines[i + 1:], said)
        return [self.variant(k, swap) if j == k else d for j, d in enumerate(self.good, 1)]

    def test_a_gate_s_own_tests_pass_line_with_another_gate_s_directory_is_not_its_pass_lines(self):
        """OC11, T1 (WOC10's break M07): gate X's pass line, of the right form and with X's own id, but with gate D's
        directory of tests (rtl/gate/tests) in place of X's own (calib/gate/tests)."""
        self.fails(self.own_tests_swapped(2, "own-tests:X", ["ok    gate X's own tests (rtl/gate/tests) pass: 1 tests (0 skipped)"]),
                   "ran own-tests:X, and its lines are not those a whole run prints for it when it passes")

    def test_a_gate_s_own_tests_pass_line_with_another_gate_s_id_is_not_its_pass_lines(self):
        """OC11, T1: in gate X's place, a pass line of the right form with X's own directory (calib/gate/tests) and gate
        D's id."""
        self.fails(self.own_tests_swapped(2, "own-tests:X", ["ok    gate D's own tests (calib/gate/tests) pass: 1 tests (0 skipped)"]),
                   "ran own-tests:X, and its lines are not those a whole run prints for it when it passes")

    def test_a_gate_s_own_tests_block_of_two_right_lines_is_not_its_pass_lines(self):
        """OC11, T1 (WOC10's break M08): a block of two lines, each a right line for the gate, in two cases: gate X's
        pass line twice (part 2), and gate M's line that it has no tests twice (part 3)."""
        x = "ok    gate X's own tests (calib/gate/tests) pass: 1 tests (0 skipped)"
        m = "ok    no tests of gate M's own to run (model/gate/tests is not there, and the gate's hash is the registered one)"
        for k, unit, line in ((2, "own-tests:X", x), (3, "own-tests:M", m)):
            with self.subTest(unit=unit):
                self.fails(self.own_tests_swapped(k, unit, [line, line]),
                           "ran %s, and its lines are not those a whole run prints for it when it passes" % unit)

    def test_the_no_tests_line_of_a_gate_whose_directory_of_tests_is_there_is_not_its_pass_lines(self):
        """OC11, C1 (WOC10's probe P9): in gate X's place, the line that X has no tests of its own to run, word for word
        as a serial run prints it where calib/gate/tests is not there; it is there in the tree the join stands in, where
        a serial run prints X's pass line, so the join fails by name."""
        self.fails(self.own_tests_swapped(2, "own-tests:X", ["ok    no tests of gate X's own to run (calib/gate/tests is not "
                                                             "there, and the gate's hash is the registered one)"]),
                   "ran own-tests:X, and its lines are not those a whole run prints for it when it passes")

    def test_the_pass_line_of_a_gate_whose_directory_of_tests_is_not_there_is_not_its_pass_lines(self):
        """OC11, C1, the other way round: in gate M's place (model/gate/tests is not there in the tree the join stands in,
        where a serial run prints that M has no tests), M's pass line of the right form, with its own id and directory."""
        self.fails(self.own_tests_swapped(3, "own-tests:M", ["ok    gate M's own tests (model/gate/tests) pass: 1 tests (0 skipped)"]),
                   "ran own-tests:M, and its lines are not those a whole run prints for it when it passes")

    def test_a_last_line_whose_count_of_units_is_not_the_units_told_is_a_failure_by_name(self):
        """OC10, T2 (WOC9's break O6) and T3 (the first planter's 'the count of units in a part's last line'): part 2
        was told five units; its last line made to say six, and four, nothing else changed."""
        for said_units in (6, 4):
            def count(lines):
                lines[-1] = lines[-1].replace("to be joined: 5 units", "to be joined: %d units" % said_units)
                return lines
            with self.subTest(units=said_units):
                self.fails([self.good[0], self.variant(2, count), self.good[2]],
                           "its last line (part run (a part of a whole run, to be joined: %d units)" % said_units)

    def test_a_negative_count_is_not_a_part_s_counts_and_cannot_hide_a_failure(self):
        """OC10, T2 (WOC9's break O7): a part's counts are whole numbers of 0 or more. Two cases in part 1, each between
        two of its units, so that its totals, its last line and its start are as they were (the start is compared with
        the other parts', a unit's counts are not): a FAIL line added to gate M's controls and counted there as one
        failure, gate A's failures made -1 so that they add up to none; and a note moved from gate M's controls (0,
        made -1) to gate A's run. Either way the part is not whole, by name; the start and the end are left as they
        are, since a count there that differs from the first part's is named by the start's comparison already."""
        def hidden(lines):
            said, _ = said_of(lines)
            at, n = block_at(said, "controls:M")
            for r in said["ran"]:
                if r[0] == "controls:M":
                    r[1], r[3] = r[1] + 1, r[3] + 1
                if r[0] == "gate:A":
                    r[3] -= 1
            return put_said(lines[:at] + ["FAIL  gate M, control 'pass 1': a failure the part counted"] + lines[at:], said)

        def moved(lines):
            said, _ = said_of(lines)
            for r in said["ran"]:
                if r[0] == "controls:M":
                    r[2] -= 1
                if r[0] == "gate:A":
                    r[2] += 1
            return put_said(lines, said)
        for name, edit in (("a failure hidden", hidden), ("a note moved", moved)):
            with self.subTest(name=name):
                self.fails([self.variant(1, edit)] + self.others(1),
                           "is not a whole part's output: ran is not a list of [unit, lines, notes, failures]")

    def test_a_part_none_of_whose_units_needs_the_image_says_no_environment_and_joins(self):
        """OC11, T3 (the script's row 20, 'env is not None', held by no test: every part of GIVEN asks the environment
        check): the made tree in two parts, the first the two modules of the lead's tests, none of which needs the
        image, so that it asks no environment check and says its environment is null; the second the rest. The join
        passes and prints the serial run byte for byte."""
        first = ["tests/test_one.py", "tests/test_two.py"]
        dirs = []
        for k, units in enumerate((first, [u for u in UNITS if u not in first]), 1):
            code, out = self.c.run("--part=" + ",".join(units), with_tests=True)
            dirs.append(keep(os.path.join(self.tmp, "env-%d" % k), out, code))
        self.assertIsNone(said_of(output_of(dirs[0]).split("\n")[:-1])[0]["environment"])
        self.assertIsNotNone(said_of(output_of(dirs[1]).split("\n")[:-1])[0]["environment"])
        self.assertEqual(self.join(*dirs), (0, self.serial))

    def test_a_negative_count_of_lines_is_not_a_part_s_counts(self):
        """OC11, T3 (WOC10's finding 8 and its break M11): the column of lines. In part 1, gate A's run (one line) made
        -1 and gate M's controls two more, so that the part's lines still add up to its counts: the part is not whole,
        by name."""
        def lines_moved(lines):
            said, _ = said_of(lines)
            for r in said["ran"]:
                if r[0] == "gate:A":
                    self.assertEqual(r[1], 1, said)
                    r[1] = -1
                if r[0] == "controls:M":
                    r[1] += 2
            return put_said(lines, said)
        self.fails([self.variant(1, lines_moved)] + self.others(1),
                   "is not a whole part's output: ran is not a list of [unit, lines, notes, failures]")

    def test_a_negative_count_of_the_start_s_or_the_end_s_notes_in_every_part_is_not_a_part_s_counts(self):
        """OC11, T3 (the script's rows for start and end): the start's count of notes made -1 in all three parts, and
        each part's last line made to agree, so that the start's comparison among the parts sees no difference and the
        join would count fewer notes than the parts printed; the same for the end. Each part is not whole, by name."""
        for where in ("start", "end"):
            def less(lines):
                said, _ = said_of(lines)
                was, said[where][1] = said[where][1], -1
                return put_said(with_notes(lines, -1 - was), said)
            with self.subTest(where=where):
                self.fails([self.variant(k, less) for k in (1, 2, 3)],
                           "is not a whole part's output: start or end is not [lines, notes, failures]")

    def test_each_field_of_what_a_part_said_out_of_its_shape_is_a_failure_by_name(self):
        """OC11, T3: one case for each field of PART UNITS, PART TREE and a part's last lines that the script's table
        gave as held by no test, each in part 1 alone (the others good), each a failure by name; the last, which of two
        such failures is named. The cases, counted: 28."""
        def said_edit(fn):
            def edit(lines):
                said, tree = said_of(lines)
                fn(said)
                return put_said(lines, said)
            return edit

        def tree_edit(fn):
            def edit(lines):
                said, tree = said_of(lines)
                return put_said(lines, tree=fn(tree))
            return edit

        def raw(fn):
            return fn

        def only_unit_line(said):           # the index in "ran" of a unit that printed one line (tests/test_two.py)
            return [k for k, r in enumerate(said["ran"]) if r[1] == 1][0]

        def put(key, value):
            def fn(said):
                said[key] = value
            return fn

        def ran_entry(fn):
            def edit(said):
                fn(said["ran"], only_unit_line(said))
            return edit

        def env_at(index, value):
            def fn(said):
                said["environment"][index] = value
            return fn

        def keyed(tree, key, value):
            tree[key] = value
            return tree

        def one_more_failure(said):
            said["ran"][only_unit_line(said)][3] = 1

        def both_out(lines):
            said, tree = said_of(lines)
            said["told"] = "gate:A"
            return put_said(lines, said, tree=[tree])

        shape = "is not a whole part's output: "
        cases = [
            ("1 a count that is a string", said_edit(ran_entry(lambda ran, k: ran[k].__setitem__(2, "0"))),
             shape + "ran is not a list of [unit, lines, notes, failures]"),
            ("2 a count that is true", said_edit(ran_entry(lambda ran, k: ran[k].__setitem__(1, True))),
             shape + "ran is not a list of [unit, lines, notes, failures]"),
            ("3 an entry of ran with three members", said_edit(ran_entry(lambda ran, k: ran[k].pop())),
             shape + "ran is not a list of [unit, lines, notes, failures]"),
            ("4 an entry of ran that is no list", said_edit(ran_entry(lambda ran, k: ran.__setitem__(k, "x"))),
             shape + "ran is not a list of [unit, lines, notes, failures]"),
            ("5 an entry of ran whose unit is no name", said_edit(ran_entry(lambda ran, k: ran[k].__setitem__(0, 7))),
             shape + "ran is not a list of [unit, lines, notes, failures]"),
            ("6 ran that is no list", said_edit(put("ran", {})), shape + "ran is not a list of [unit, lines, notes, failures]"),
            ("7 the start that is no list", said_edit(put("start", "x")), shape + "start or end is not [lines, notes, failures]"),
            ("8 the start with two counts", said_edit(lambda said: said["start"].pop()),
             shape + "start or end is not [lines, notes, failures]"),
            ("9 the end with four counts", said_edit(lambda said: said["end"].append(0)),
             shape + "start or end is not [lines, notes, failures]"),
            ("10 PART UNITS's object that is no object", raw(lambda lines: lines[:-4] + ["PART UNITS: []"] + lines[-3:]),
             shape + "its keys are not told, ran, start, end and environment"),
            ("11 a key more", said_edit(put("more", 1)), shape + "its keys are not told, ran, start, end and environment"),
            ("12 a key less", said_edit(lambda said: said.pop("environment")),
             shape + "its keys are not told, ran, start, end and environment"),
            ("13 told that is no list", said_edit(put("told", "gate:A")), shape + "told is not a list of units"),
            ("14 a unit in told that is no name", said_edit(lambda said: said["told"].__setitem__(0, 7)),
             shape + "told is not a list of units"),
            ("15 the environment that is no list", said_edit(put("environment", "x")),
             shape + "environment is not null or [unit, first line, lines]"),
            ("16 the environment with two members", said_edit(lambda said: said["environment"].pop()),
             shape + "environment is not null or [unit, first line, lines]"),
            ("17 the environment's unit that is no name", said_edit(env_at(0, 7)),
             shape + "environment is not null or [unit, first line, lines]"),
            ("18 the environment's first line negative", said_edit(env_at(1, -1)),
             shape + "environment is not null or [unit, first line, lines]"),
            ("19 the environment's count of lines negative", said_edit(env_at(2, -1)),
             shape + "environment is not null or [unit, first line, lines]"),
            ("20 the blank line before the last line taken out", raw(lambda lines: lines[:-2] + lines[-1:]),
             shape + "it has no part's last lines"),
            ("21 PART TREE's word changed", raw(lambda lines: lines[:-3] + ["PART TREES: " + lines[-3][len("PART TREE: "):]]
                                                 + lines[-2:]), shape + "it has no part's last lines"),
            ("22 PART UNITS's word changed", raw(lambda lines: lines[:-4] + ["PART UNIT: " + lines[-4][len("PART UNITS: "):]]
                                                  + lines[-3:]), shape + "it has no part's last lines"),
            ("23 no first line 'python <version>'", raw(lambda lines: ["python"] + lines[1:]),
             shape + "it has no first line 'python <version>'"),
            ("24 PART TREE's object that is no object", tree_edit(lambda tree: [tree]),
             shape + "PART TREE's object is not {tree, gates}"),
            ("25 PART TREE with a key more", tree_edit(lambda tree: keyed(tree, "more", 1)),
             shape + "PART TREE's object is not {tree, gates}"),
            ("26 PART TREE's gates that is no object", tree_edit(lambda tree: keyed(tree, "gates", [])),
             shape + "PART TREE's object is not {tree, gates}"),
            ("27 a failure counted under a part's own last line", said_edit(one_more_failure),
             shape + "its last line (part run ("),
            ("28 PART UNITS and PART TREE both out of shape: PART UNITS's is the one named", raw(both_out),
             shape + "told is not a list of units"),
        ]
        self.assertEqual(len(cases), 28)
        for name, edit, words in cases:
            with self.subTest(name=name):
                self.fails([self.variant(1, edit)] + self.others(1), words)

    def test_a_unit_named_twice_in_what_a_part_ran_is_a_failure_by_name(self):
        """OC10, T3 (the first planter's 'no test makes a unit twice in ran'; its input word for word): in part 1, a FAIL
        line put before gate M's controls and counted as a block of its own, ["controls:M", 1, 0, 1], before the true
        one in "ran"; the last line made '1 FAILED', the exit code left 3. The part's lines add up, and the second block
        of a unit is the one the join keeps; the join names the part as not having run its units once each."""
        def twice(lines):
            said, _ = said_of(lines)
            at, n = block_at(said, "controls:M")
            i = [r[0] for r in said["ran"]].index("controls:M")
            said["ran"].insert(i, ["controls:M", 1, 0, 1])
            lines = put_said(lines[:at] + ["FAIL  gate M, control 'pass 1': a failure the part counted"] + lines[at:], said)
            lines[-1] = "1 FAILED"
            return lines
        self.fails([self.variant(1, twice)] + self.others(1), "did not run its units once each in a serial run's order")

    def test_a_stray_raw_file_put_in_a_gate_s_directory_after_the_parts_ran_fails_the_join_by_name(self):
        """OC10, T5 (WOC9m's break O8): as the *.log case above, with a *.raw file (gates/run's BINARY names it, and the
        top .gitignore leaves it out of the listing) in gate D's directory: a serial run of the tree so changed fails at
        the start's checks, and the join fails by name on its digest."""
        rel = "rtl/gate/controls/stray.raw"
        self.c.write_bytes(rel, b"\x00\x01 a simulator's leaving\n")
        try:
            code, serial = self.c.run()
            self.assertEqual(code, 1, serial)
            self.assertIn("FAIL  registry: parcel D's gate has changed (now ", serial)
            self.fails(self.good, "stood on a tree whose digest is")
        finally:
            os.remove(self.c.path(rel))
        self.assertEqual(self.join(*self.good)[0], 0)

    @unittest.skipUnless(hasattr(os, "link"), "no hard links on this system")
    def test_a_file_under_two_names_whose_last_parts_differ_fails_the_join_by_name(self):
        """OC10, T5 (WOC9m's break O6): after the parts ran, a new file and a hard link to it under another directory and
        another name. The join names both."""
        a, b = "docs/zz_one.txt", "sim/zz_two.dat"
        self.c.write(a, "x\n")
        os.link(self.c.path(a), self.c.path(b))
        try:
            self.fails(self.good, "the join: its own tree could not be read: one file under two names or more (a hard "
                                  "link)", "(R1): %s and %s" % (a, b))
        finally:
            os.remove(self.c.path(b))
            os.remove(self.c.path(a))
        self.assertEqual(self.join(*self.good)[0], 0)

    @unittest.skipUnless(hasattr(os, "link"), "no hard links on this system")
    def test_a_file_under_three_names_fails_the_join_and_each_name_is_said(self):
        """OC10, T6 (the second planter's 'no test has three names'): after the parts ran, three empty files, two of
        them gates', made one file, so no file's bytes change. The join names all three."""
        a, b, c = THREE
        for x in (b, c):
            os.remove(self.c.path(x))
            os.link(self.c.path(a), self.c.path(x))
        try:
            self.fails(self.good, "the join: its own tree could not be read: one file under two names or more (a hard "
                                  "link)", "(R1): %s and %s and %s" % (a, b, c))
        finally:
            for x in (b, c):
                os.remove(self.c.path(x))
                self.c.write(x, "")
        self.assertEqual(self.join(*self.good)[0], 0)

    @unittest.skipUnless(hasattr(os, "link"), "no hard links on this system")
    def test_a_file_under_four_names_that_differ_only_in_case_fails_the_join_and_each_name_is_said(self):
        """OC11, T4 (WOC10's finding 9, its break M18): after the parts ran, one new file under FOUR names that differ
        only in case (hard links). The join names all four, in the order it lists them; the line that says them is
        looked at whole and for each name, so a name left out fails this test."""
        names = make_four_names(self, self.c)
        try:
            out = self.fails(self.good, "the join: its own tree could not be read: one file under two names or more (a hard "
                                        "link)", "(R1): %s" % " and ".join(names))
            said = [l for l in out.split("\n") if "(a hard link)" in l]
            self.assertEqual(len(said), 1, out)
            for name in names:
                self.assertIn(name, said[0])
        finally:
            for name in names:
                if os.path.lexists(self.c.path(name)):
                    os.remove(self.c.path(name))
        self.assertEqual(self.join(*self.good)[0], 0)


class APart(unittest.TestCase):
    """What --part refuses before anything runs, and the units of a tree (units_of, test_modules) on their own."""

    @classmethod
    def setUpClass(cls):
        cls.c = Copy()

    @classmethod
    def tearDownClass(cls):
        cls.c.close()

    def refused(self, *args, **kw):
        code, out = self.c.run(*args, with_tests=True)
        self.assertEqual(code, 2, out)
        self.assertTrue(out.startswith("gates/run refused: "), out)
        self.assertIn("; nothing was run", out)
        self.assertNotIn("python ", out)
        for w in kw.get("words", ()):
            self.assertIn(w, out)
        return out

    def test_what_a_part_refuses(self):
        cases = [(("--part=gate:Q",), "gate:Q is no unit of this tree (its units are tests/test_budget.py"),
                 (("--part=gate:M,gate:M",), "gate:M is given more than once"),
                 (("--part=gate:M,,gate:A",), "a unit is empty"),
                 (("--part=",), "a unit is empty"),
                 (("--part",), "a unit is empty"),
                 (("--part=gate:M", "--part=gate:A"), "--part is given more than once"),
                 (("--part=gate:M", "--controls"), "with --controls it is refused"),
                 (("--controls=M", "--part=gate:M"), "with --controls it is refused"),
                 (("--part=gate:M", "--no-tests"), "with --no-tests it is refused"),
                 (("--part=gate:M", "--gate-tests"), "with --gate-tests it is refused"),
                 (("--part=gate:M", "--hash"), "with --hash it is refused"),
                 (("--join", "x"), None),
                 (("--part=gate:M", "--join", "x"), "--join reads the parts' output and runs nothing, so it is given alone"),
                 (("--no-tests", "--join"), "--join reads the parts' output and runs nothing, so it is given alone")]
        for args, words in cases:
            with self.subTest(args=args):
                if words is None:
                    continue
                self.refused(*args, words=[words])
        out = self.refused("--part=gate:M", "--controls", "--jobs", "2", words=["with --controls --jobs it is refused"])
        self.assertNotIn("ok    ", out)

    def module(self):
        import importlib.machinery
        import importlib.util
        loader = importlib.machinery.SourceFileLoader("one_command_parts", self.c.path("gates/run"))
        m = importlib.util.module_from_spec(importlib.util.spec_from_loader("one_command_parts", loader))
        sys.dont_write_bytecode, before = True, sys.dont_write_bytecode
        try:
            loader.exec_module(m)
        finally:
            sys.dont_write_bytecode = before
        return m

    def test_the_lead_s_test_modules_are_those_discover_finds(self):
        r = self.module()
        here = sorted(n for n in os.listdir(self.c.path("tests")) if n.startswith("test") and n.endswith(".py"))
        self.assertEqual(r.test_modules(), ["tests/" + n for n in here])
        made = ["tests/zz_pkg/__init__.py", "tests/zz_pkg/test_inner.py", "tests/zz_pkg/deeper/__init__.py",
                "tests/zz_pkg/deeper/test_deep.py", "tests/zz_plain/test_not_a_package.py", "tests/test-dash.py",
                "tests/Test_upper.py", "tests/test_x.txt", "tests/helper_test.py", "tests/testy.py"]
        for rel in made:
            self.c.write(rel, "")
        try:
            got = r.test_modules()
            for rel, found in (("tests/zz_pkg/test_inner.py", True), ("tests/zz_pkg/deeper/test_deep.py", True),
                               ("tests/zz_plain/test_not_a_package.py", False), ("tests/test-dash.py", False),
                               ("tests/Test_upper.py", False), ("tests/test_x.txt", False),
                               ("tests/helper_test.py", False), ("tests/testy.py", True)):
                self.assertEqual(rel in got, found, rel)
            self.c.write("tests/zz_pkg/test_budget.py", "")
            with self.assertRaises(r.Named) as caught:
                r.test_modules()
            self.assertIn("two of the lead's test modules have the name test_budget.py", str(caught.exception))
        finally:
            for rel in made + ["tests/zz_pkg/test_budget.py"]:
                if os.path.exists(self.c.path(rel)):
                    os.remove(self.c.path(rel))
            for d in ("tests/zz_pkg/deeper", "tests/zz_pkg", "tests/zz_plain"):
                shutil.rmtree(self.c.path(d), ignore_errors=True)

    def test_the_units_of_a_registry(self):
        r = self.module()
        reg = {"registered": [{"id": "M", "verdicts": {"passed": "p"}}, {"id": "Z"}, {"id": "A", "verdicts": {"x": 1}}]}
        self.assertEqual(r.units_of(reg, ["tests/test_a.py"]),
                         ["tests/test_a.py", "own-tests:M", "own-tests:Z", "own-tests:A", "controls:M", "gate:M",
                          "controls:A", "gate:A"])
        for bad in ("M,N", "", "M N", "M\x1b", 7, None):
            with self.subTest(bad=bad):
                with self.assertRaises(r.Named):
                    r.units_of({"registered": [{"id": bad, "verdicts": {}}]}, [])
        with self.assertRaises(r.Named):
            r.units_of({"registered": [{"id": "M"}, {"id": "M"}]}, [])

    def test_the_tree_s_units_are_the_ones_the_brief_lists(self):
        r = self.module()
        reg = r.read_json("gates/parcels.json")
        ids = [p["id"] for p in reg["registered"]]
        units = r.units_of(reg, r.test_modules())
        self.assertEqual(units[len(r.test_modules()):],
                         ["own-tests:" + i for i in ids] + [x for i in ids for x in ("controls:" + i, "gate:" + i)])
        self.assertEqual(len(units), len(set(units)))

    # --- OC10, T1: the two "could not be checked" of --part, and "cannot be listed" for a directory of the lead's tests

    def test_a_part_whose_registry_cannot_be_read_or_has_no_list_is_refused_before_anything_runs(self):
        """OC10, T1: --part checks its units against units_of before anything runs; a registry that is not JSON (Named)
        and one that has no list of registered parcels (KeyError) each make it refuse by name, exit code 2."""
        was = self.c.read("gates/parcels.json")
        try:
            for text, words in (("{", "--part=gate:M could not be checked: gates/parcels.json is not JSON"),
                                ("{}", "--part=gate:M could not be checked: gates/parcels.json or tests/ has an entry "
                                       "missing or of the wrong shape (KeyError: 'registered')")):
                with self.subTest(text=text):
                    self.c.write("gates/parcels.json", text)
                    self.refused("--part=gate:M", words=[words])
        finally:
            self.c.write("gates/parcels.json", was)
        self.assertEqual(self.c.read("gates/parcels.json"), was)

    def test_a_directory_of_the_lead_s_tests_that_cannot_be_listed_is_a_failure_by_name(self):
        """OC10, T1: test_modules lists tests/ and each package below it; a package that cannot be listed is a failure
        by name (Named), and --part (part_selected) and the start refuse by name on it. os.listdir is made to fail, in
        this process, for one package of the lead's tests (a stand-in for a directory the user cannot read); what this
        does not show is a real file system's way of failing there."""
        from unittest import mock
        self.c.write("tests/zz_pkg/__init__.py", "")
        self.c.write("tests/zz_pkg/test_zz.py", "")
        real, target = os.listdir, os.path.normcase(self.c.path("tests/zz_pkg"))
        words = "tests/zz_pkg cannot be listed (Permission denied), so the lead's tests cannot be named"

        def listdir(path="."):
            if os.path.normcase(os.fspath(path)) == target:
                raise PermissionError(13, "Permission denied", path)
            return real(path)
        got = {}
        try:
            r, parts = self.module(), load(self.c.path("gates/parts"), "parts_start_listdir")
            said = io.StringIO()
            with mock.patch("os.listdir", listdir):
                for name, call in (("test_modules", r.test_modules), ("part_selected", lambda: r.part_selected("gate:M"))):
                    try:
                        call()
                        got[name] = None
                    except Exception as exc:
                        got[name] = exc
                with mock.patch.dict(os.environ, {"OPENPHY_ENV_HOST": "standin"}), contextlib.redirect_stdout(said):
                    try:
                        got["the start"] = parts.main([os.path.join(self.c.base, "no-parts.json"),
                                                       os.path.join(self.c.base, "no-out")])
                    except Exception as exc:
                        self.fail("the start raised %r" % exc)
        finally:
            shutil.rmtree(self.c.path("tests/zz_pkg"), ignore_errors=True)
        self.assertIsInstance(got["test_modules"], r.Named, got)
        self.assertEqual(str(got["test_modules"]), words)
        self.assertIsInstance(got["part_selected"], r.Refused, got)
        self.assertEqual(str(got["part_selected"]), "--part=gate:M could not be checked: " + words)
        self.assertEqual((got["the start"], said.getvalue()),
                         (2, "gates/parts refused: the units of this tree cannot be listed: %s; nothing was run\n" % words))
        self.assertFalse(os.path.exists(os.path.join(self.c.base, "no-out")))


class TheTimes(unittest.TestCase):
    """OC9, A: build/gates-run-times.txt, and that a file that cannot be written changes nothing a run prints."""

    def test_a_run_leaves_a_line_for_each_step_and_unit(self):
        c = made_tree()
        self.addCleanup(c.close)
        for args, want in ((("--controls",), ["the start's checks", "unit tests/", "the lead's tests (tests/)",
                                              "unit own-tests:M", "gate X's own tests (calib/gate/tests)", "unit own-tests:X",
                                              "gate M, control 'fail 0'", "gate M, control 'pass 1'", "unit controls:M",
                                              "unit gate:M", "gate D, control 'pass 1'", "unit controls:D", "unit gate:D",
                                              "the end's checks", "the whole run"]),
                           (("--part=tests/test_two.py,controls:X",), ["the start's checks", "the lead's tests (tests/test_two.py)",
                                                                       "unit tests/test_two.py", "gate X, control 'fail 0'",
                                                                       "unit controls:X", "the end's checks", "the whole run"])):
            with self.subTest(args=args):
                shutil.rmtree(c.path("build"), ignore_errors=True)
                code, out = c.run(*args, with_tests=True)
                self.assertIn(code, (0, 3), out)
                lines = c.read("build/gates-run-times.txt").split("\n")
                self.assertEqual(lines[-1], "")
                rows = [l.split("\t") for l in lines[:-1]]
                self.assertTrue(all(len(r) == 2 and float(r[0]) >= 0 for r in rows), rows)
                names = [r[1] for r in rows]
                self.assertEqual([n for n in want if n not in names], [])
                self.assertEqual(names[-1], "the whole run")
                self.assertEqual(len(names), len(set(names)))
                self.assertGreaterEqual(float(rows[-1][0]), max(float(r[0]) for r in rows[:-1]))
                if args[0].startswith("--part"):
                    self.assertNotIn("unit gate:X", names)

    def test_a_times_file_that_cannot_be_written_changes_no_line_and_no_exit_code(self):
        c = Copy()
        self.addCleanup(c.close)
        shutil.rmtree(c.path("build"), ignore_errors=True)
        code, out = c.run()
        self.assertEqual(code, 3, out)
        self.assertTrue(os.path.isfile(c.path("build/gates-run-times.txt")))
        makes = ["the file a directory", "the new file a directory"]
        if hasattr(os, "geteuid") and os.geteuid() != 0:
            makes.append("build not writable")         # as root every directory can be written
        for make in makes:
            with self.subTest(make=make):
                shutil.rmtree(c.path("build"), ignore_errors=True)
                if make == "the file a directory":
                    os.makedirs(c.path("build/gates-run-times.txt/inside"))
                elif make == "the new file a directory":
                    os.makedirs(c.path("build/gates-run-times.txt.new/inside"))
                else:
                    os.makedirs(c.path("build"))
                    os.chmod(c.path("build"), 0o555)
                try:
                    got = c.run()
                finally:
                    os.chmod(c.path("build"), 0o755)
                self.assertEqual(got, (code, out))
                self.assertFalse(os.path.isfile(c.path("build/gates-run-times.txt")), make)
                if make == "the file a directory":       # OC11: the written .new is left beside it (README)
                    self.assertTrue(os.path.isfile(c.path("build/gates-run-times.txt.new")), make)

    @unittest.skipUnless(hasattr(os, "symlink") and getattr(os, "O_NOFOLLOW", 0) and os.name == "posix",
                         "symbolic links and O_NOFOLLOW as on Linux")
    def test_a_link_at_the_times_file_s_places_is_never_followed(self):
        """OC10, T3 (the first planter's 'none puts a link at the times file's places'), the test of three places that
        OC10 kept out of the tree, put in by OC11 (C2) in place of its test of two: a symbolic link at each of the three
        places the times file is written through, each to a place outside the tree: build/ (to an empty directory),
        build/gates-run-times.txt.new and build/gates-run-times.txt (each to a file). The run refuses the link at its
        first walk (R1); nothing outside the tree is written. Where os.rename is in os.supports_dir_fd (Linux) the run
        opens build/ without following a link, so with a link there it writes no times file; a link at .new is not
        opened, so no times file is written either; a link at the final name is replaced by the times file itself."""
        c = Copy()
        self.addCleanup(c.close)
        away = os.path.join(c.base, "away")
        names = ("build/gates-run-times.txt.new", "build/gates-run-times.txt")
        for place in ("build", "build/gates-run-times.txt.new", "build/gates-run-times.txt"):
            with self.subTest(place=place):
                shutil.rmtree(c.path("build"), ignore_errors=True)
                if os.path.lexists(c.path("build")):
                    os.remove(c.path("build"))
                shutil.rmtree(away, ignore_errors=True)
                os.makedirs(away)
                if place == "build":
                    target = away
                else:
                    os.makedirs(c.path("build"))
                    target = os.path.join(away, "victim.txt")
                    with open(target, "w") as f:
                        f.write("precious\n")
                os.symlink(target, c.path(place))
                try:
                    code, out = c.run()
                    final_is_a_file = os.path.isfile(c.path(names[1])) and not os.path.islink(c.path(names[1]))
                finally:            # a link followed may have been moved to the other name: both are cleared
                    if place == "build":
                        os.remove(c.path("build"))
                    else:
                        for name in names:
                            if os.path.lexists(c.path(name)):
                                os.remove(c.path(name))
                self.assertEqual(code, 1, out)
                self.assertIn("%s (a symbolic link)" % place, out)
                if place == "build":
                    self.assertEqual(os.listdir(away), [])
                else:
                    self.assertEqual(sorted(os.listdir(away)), ["victim.txt"])
                    with open(target) as f:
                        self.assertEqual(f.read(), "precious\n")
                    self.assertEqual(final_is_a_file, place == names[1], place)

    @unittest.skipUnless(hasattr(os, "symlink") and getattr(os, "O_NOFOLLOW", 0) and os.name == "posix",
                         "symbolic links and O_NOFOLLOW as on Linux")
    def test_a_link_at_build_to_a_file_or_to_nothing_writes_nothing_outside_the_tree(self):
        """OC11, C2: build/ a symbolic link to a file outside the tree, and to a name outside the tree that is not there.
        The run refuses the link at its first walk (R1); the file is as it was, and nothing is made where the link
        points. Two cases: 'a file', 'nothing'."""
        c = Copy()
        self.addCleanup(c.close)
        away = os.path.join(c.base, "away")
        for kind in ("a file", "nothing"):
            with self.subTest(kind=kind):
                shutil.rmtree(c.path("build"), ignore_errors=True)
                if os.path.lexists(c.path("build")):
                    os.remove(c.path("build"))
                shutil.rmtree(away, ignore_errors=True)
                os.makedirs(away)
                target = os.path.join(away, "victim.txt" if kind == "a file" else "not-there")
                if kind == "a file":
                    with open(target, "w") as f:
                        f.write("precious\n")
                os.symlink(target, c.path("build"))
                try:
                    code, out = c.run()
                finally:
                    os.remove(c.path("build"))
                self.assertEqual(code, 1, out)
                self.assertIn("build (a symbolic link)", out)
                self.assertEqual(sorted(os.listdir(away)), ["victim.txt"] if kind == "a file" else [])
                if kind == "a file":
                    with open(target) as f:
                        self.assertEqual(f.read(), "precious\n")

    def run_copy(self, root, limit):
        """gates/run --no-tests in the copy whose root is root (as Copy.run runs it), ended after limit seconds, when
        this test fails by name (bounded)."""
        env = dict(os.environ, OPENPHY_NO_DOCKER="1")
        env.pop("OPENPHY_IN_IMAGE", None)
        env.pop("OPENPHY_ENV_HOST", None)
        p = bounded([sys.executable, "-I", os.path.join(root, "gates", "run"), "--no-tests"], timeout=limit,
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=root, env=env)
        return p.returncode, p.stdout.decode("utf-8", "replace")

    @unittest.skipUnless(hasattr(os, "mkfifo") and os.name == "posix", "FIFOs as on Linux")
    def test_a_fifo_at_the_times_file_s_two_names_is_never_waited_on(self):
        """OC11, C2: a FIFO at build/gates-run-times.txt.new, and one at build/gates-run-times.txt. The run refuses it at
        its first walk (R1) and ends (a run that waited on the FIFO would not end: it is ended after 150 s and this test
        fails by name); no times file is written through the FIFO at .new; the FIFO at the final name is replaced by the
        times file."""
        c = Copy()
        self.addCleanup(c.close)
        names = ("build/gates-run-times.txt.new", "build/gates-run-times.txt")
        for place in names:
            with self.subTest(place=place):
                shutil.rmtree(c.path("build"), ignore_errors=True)
                os.makedirs(c.path("build"))
                os.mkfifo(c.path(place))
                try:
                    code, out = self.run_copy(c.root, 150)
                    final_is_a_file = os.path.isfile(c.path(names[1]))
                finally:
                    for name in names:
                        if os.path.lexists(c.path(name)):
                            os.remove(c.path(name))
                self.assertEqual(code, 1, out)
                self.assertIn("%s (a FIFO)" % place, out)
                self.assertEqual(final_is_a_file, place == names[1], place)

    @unittest.skipUnless(hasattr(os, "symlink") and os.name == "posix", "symbolic links as on Linux")
    def test_a_tree_reached_through_a_link_has_its_times_file_in_its_own_build(self):
        """OC11, C2 (WOC10's probe of the root reached through a link): the copy's gates/run started through a symbolic
        link to the copy's root. Only the last name, build, is opened without following a link, so the times file is
        written into the copy's own build/, inside the tree, and nothing is made beside the link."""
        c = Copy()
        self.addCleanup(c.close)
        via = os.path.join(c.base, "via")
        os.symlink(c.root, via)
        shutil.rmtree(c.path("build"), ignore_errors=True)
        code, out = self.run_copy(via, 300)
        self.assertTrue(os.path.isfile(c.path("build/gates-run-times.txt")), out)
        self.assertEqual(sorted(os.listdir(c.base)), ["tree", "via"], out)
        self.assertEqual(c.read("build/gates-run-times.txt").split("\n")[-2].split("\t")[1], "the whole run", out)


class TheStart(unittest.TestCase):
    """gates/parts on the made tree with no kit's profile in it (Copy.drop_profiles, MADM), its env/run the stand-in, its
    host a name the stand-in never looks at."""

    @classmethod
    def setUpClass(cls):
        cls.c = made_tree()
        cls.c.drop_profiles()           # MADM: the five notes a serial run here is held to are made in the copy
        cls.serial_code, cls.serial = cls.c.run("--controls", with_tests=True)

    @classmethod
    def tearDownClass(cls):
        cls.c.close()

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="openphy-start-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def start(self, parts, out=None, host="standin", act="", raw=None, path=None):
        if path is None:                # OC10: a path given is used as it is, nothing written there
            path = os.path.join(self.tmp, "parts.json")
            with io.open(path, "w", encoding="utf-8", newline="") as f:
                f.write(raw if raw is not None else json.dumps({"parts": parts}))
        env = dict(os.environ, OPENPHY_NO_DOCKER="1", STANDIN_ACT=act)
        env.pop("OPENPHY_IN_IMAGE", None)
        env.pop("OPENPHY_ENV_HOST", None)
        if host is not None:
            env["OPENPHY_ENV_HOST"] = host
        out = out or os.path.join(self.tmp, "out")
        p = bounded([sys.executable, "-I", "-B", self.c.path("gates/parts"), path, out], stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, cwd=self.c.root, env=env)
        return p.returncode, p.stdout.decode("utf-8", "replace"), out

    def refused(self, words, *args, **kw):
        code, out, where = self.start(*args, **kw)
        self.assertEqual(code, 2, out)
        self.assertTrue(out.startswith("gates/parts refused: "), out)
        self.assertIn(words, out)
        self.assertIn("; nothing was run", out)
        self.assertFalse(os.path.exists(os.path.join(where, "part-01")), out)

    def test_a_whole_run_in_parts_is_byte_for_byte_the_serial_run(self):
        self.assertEqual(self.serial_code, 0, self.serial)
        code, out, where = self.start(GIVEN)
        self.assertEqual((code, out), (0, self.serial))
        with open(os.path.join(where, "join.txt"), "rb") as f:
            self.assertEqual(f.read().decode("utf-8"), self.serial)
        with io.open(os.path.join(where, "pids.txt"), encoding="utf-8") as f:
            self.assertEqual([l.split()[0] for l in f.read().splitlines()], ["part-01", "part-02", "part-03"])
        for k in (1, 2, 3):
            d = os.path.join(where, "part-%02d" % k)
            self.assertEqual(code_of(d), 3)
            self.assertTrue(os.path.isfile(os.path.join(d, "tree", "build", "gates-run-times.txt")))
            with io.open(os.path.join(d, "units.txt"), encoding="utf-8") as f:
                self.assertEqual(f.read().split(), GIVEN[k - 1])

    def test_the_parts_run_at_the_same_time(self):
        """Each stand-in env/run of a part waits (30 s at most) until every part's has begun, and writes how many it
        saw: three parts, each saw three."""
        meet = os.path.join(self.tmp, "meet")
        os.makedirs(meet)
        os.environ["STANDIN_MEET"], os.environ["STANDIN_MEET_N"] = meet, "3"
        try:
            code, out, where = self.start(GIVEN)
        finally:
            del os.environ["STANDIN_MEET"], os.environ["STANDIN_MEET_N"]
        self.assertEqual(code, 0, out)
        met = sorted(n for n in os.listdir(meet) if n.endswith(".met"))
        self.assertEqual(len(met), 3, met)
        for n in met:
            with open(os.path.join(meet, n)) as f:
                self.assertEqual(f.read(), "3", n)

    def test_a_line_env_run_s_side_writes_into_a_part_s_output_is_quoted(self):
        """What env/run or ssh writes to its standard error goes into the part's output (the start joins the two): a
        line after the part's last line is no line of a run, quoted by name."""
        os.environ["STANDIN_STDERR"] = "Warning: Permanently added the host to the list of known hosts."
        try:
            code, out, where = self.start(GIVEN)
        finally:
            del os.environ["STANDIN_STDERR"]
        self.assertEqual(code, 1, out)
        self.assertIn("a line that is no line of a run: Warning: Permanently added the host to the list of known hosts.", out)
        self.assertNotIn("all checks passed", out)

    def test_a_part_whose_env_run_did_not_run_is_a_failure_by_name_and_never_left_out(self):
        for code, words in ((3, "its exit code is 3 (3 without a part's last lines is env/run's own"),
                            (4, "its exit code is 4 (env/run's own: the other machine could not be used"),
                            (5, "its exit code is 5 (env/run's own: OPENPHY_NO_DOCKER")):
            with self.subTest(code=code):
                got, out, where = self.start(GIVEN, out=os.path.join(self.tmp, "out-%d" % code), act="gate:D=%d" % code)
                self.assertEqual(got, 1, out)
                self.assertIn("FAIL  part 2 (%s): its output is not a whole part's output" % os.path.join(where, "part-02"), out)
                self.assertIn(words, out)
                self.assertIn("FAIL  the join: no part ran gate:D, a unit of this tree", out)
                self.assertNotIn("all checks passed", out)

    def test_what_the_start_refuses(self):
        units = [u for part in GIVEN for u in part]
        self.refused("OPENPHY_ENV_HOST is not set", GIVEN, host=None)
        self.refused("OPENPHY_ENV_HOST is not set", GIVEN, host="")
        self.refused("OPENPHY_ENV_HOST is 'local'", GIVEN, host="local")
        self.refused("leaves out gate:X; every unit of this tree is in one part", [units[:-1]])
        self.refused("leaves out tests/test_one.py, gate:X", [[u for u in units if u not in ("tests/test_one.py", "gate:X")]])
        self.refused("gate:D is in part 1 and in part 2", [units, ["gate:D"]])
        self.refused("gate:D is in part 1 and in part 1", [units + ["gate:D"]])
        self.refused("names gate:Q, which is no unit of this tree", [units + ["gate:Q"]])
        self.refused("part 2 is not a list of one unit or more", [units, []])
        self.refused("part 1 is not a list of one unit or more", [[7]])
        self.refused("gives no part", [])
        self.refused("is not JSON", None, raw="{")
        self.refused("is not JSON", None, raw='{"parts": [], "parts": []}')
        self.refused("is not {\"parts\"", None, raw=json.dumps({"parts": [units], "more": 1}))
        self.refused("is not {\"parts\"", None, raw=json.dumps([units]))
        self.refused("is inside the tree", [units], out=self.c.path("build/parts-out"))
        os.makedirs(os.path.join(self.tmp, "full"))
        with open(os.path.join(self.tmp, "full", "x"), "w") as f:
            f.write("x")
        self.refused("is there and is not an empty directory", [units], out=os.path.join(self.tmp, "full"))
        code, out, where = self.start([units], out=os.path.join(self.tmp, "empty-ok"), raw=json.dumps({"about": "x", "parts": [units]}))
        self.assertEqual(code, 0, out)

    # --- OC9m, H1: where a serial run fails at the start's checks, the joined run fails

    def test_a_stray_file_in_a_gate_s_directory_fails_the_joined_run_as_it_fails_the_serial_run(self):
        """OC9m, H1 (WOC9's finding 1): a *.log or *.raw file, which the listing leaves out, in a gate's directory. A
        serial run fails at the start's checks (the gate's hash is not the registered one). The parts' copies hold what
        env/run alone would send, the file among it, so each part fails as the serial run does, and the joined run fails
        and names every failure the serial run names."""
        for k, (rel, gate) in enumerate((("calib/gate/stray.log", "X"), ("rtl/gate/controls/stray.raw", "D"))):
            with self.subTest(rel=rel):
                self.c.write_bytes(rel, b"a simulator's leaving\n")
                try:
                    code, serial = self.c.run("--controls", with_tests=True)
                    got, out, where = self.start(GIVEN, out=os.path.join(self.tmp, "out-%d" % k))
                finally:
                    os.remove(self.c.path(rel))
                self.assertEqual(code, 1, serial)
                self.assertIn("FAIL  registry: parcel %s's gate has changed (now " % gate, serial)
                self.assertIn("FAIL  gate %s: its files are not the registered ones before its own tests" % gate, serial)
                self.assertEqual(got, 1, out)
                self.assertNotIn("all checks passed", out)
                lines = out.split("\n")
                self.assertEqual([l for l in serial.split("\n") if l.startswith("FAIL  ") and l not in lines], [], out)
                for n in (1, 2, 3):
                    self.assertTrue(os.path.isfile(os.path.join(where, "part-%02d" % n, "tree", *rel.split("/"))), n)

    def test_a_stray_file_in_no_gate_s_directory_passes_the_joined_run_as_it_passes_the_serial_run(self):
        """OC9m, H1: a *.log file outside every gate's directory is in a serial run's container, and no check there
        fails on it. It is in each part's copy and in the parts' digests and the join's, and the joined run is the serial
        run, byte for byte. OC10, T5 (WOC9m's breaks O7 and O8): the same with a *.raw file, which a part's digest and
        the join's must hold as they hold the *.log. Two cases: docs/stray.log, docs/stray.raw."""
        for k, rel in enumerate(("docs/stray.log", "docs/stray.raw")):
            with self.subTest(rel=rel):
                self.c.write_bytes(rel, b"a simulator's leaving\n")
                try:
                    code, serial = self.c.run("--controls", with_tests=True)
                    got, out, where = self.start(GIVEN, out=os.path.join(self.tmp, "out-%d" % k))
                finally:
                    os.remove(self.c.path(rel))
                self.assertEqual((code, last_line(serial)), (0, "all checks passed (5 notes)"), serial)
                self.assertEqual(notes_of(serial), NOTES_OF_A_COPY, serial)
                self.assertEqual((got, out), (0, serial))
                self.assertTrue(os.path.isfile(os.path.join(where, "part-02", "tree", *rel.split("/"))))

    # --- OC10: the start's refusals that no test held (D), and the files under several names (T5, T6)

    @unittest.skipUnless(hasattr(os, "link"), "no hard links on this system")
    def test_a_file_under_two_names_whose_last_parts_differ_is_refused_by_the_start(self):
        """OC10, T5 (WOC9m's break O6): a new file and a hard link to it under another directory and another name. A
        serial run refuses it at its first walk (R1); the start refuses it by name, both names said, and makes no copy."""
        a, b = "docs/zz_one.txt", "sim/zz_two.dat"
        self.c.write(a, "x\n")
        os.link(self.c.path(a), self.c.path(b))
        try:
            code, serial = self.c.run()
            got, out, where = self.start(GIVEN)
        finally:
            os.remove(self.c.path(b))
            os.remove(self.c.path(a))
        self.assertEqual(code, 1, serial)
        self.assertIn("(a regular file with 2 links (a hard link))", serial)
        self.assertEqual(got, 2, out)
        self.assertIn("gates/parts refused: the tree cannot be copied: one file under two names or more (a hard link)", out)
        self.assertIn("(R1): %s and %s; nothing was run" % (a, b), out)
        self.assertFalse(os.path.exists(os.path.join(where, "part-01")), out)

    @unittest.skipUnless(hasattr(os, "link"), "no hard links on this system")
    def test_a_file_under_three_names_is_refused_by_the_start_and_each_name_is_said(self):
        """OC10, T6 (the second planter's 'no test has three names'): three empty files, two of them gates', made one
        file, so no hash changes. A serial run refuses it at its first walk; the start refuses it, all three names
        said, and makes no copy."""
        a, b, c = THREE
        for x in (b, c):
            os.remove(self.c.path(x))
            os.link(self.c.path(a), self.c.path(x))
        try:
            code, serial = self.c.run()
            got, out, where = self.start(GIVEN)
        finally:
            for x in (b, c):
                os.remove(self.c.path(x))
                self.c.write(x, "")
        self.assertEqual(code, 1, serial)
        self.assertIn("(a regular file with 3 links (a hard link))", serial)
        self.assertEqual(got, 2, out)
        self.assertIn("(R1): %s and %s and %s; nothing was run" % (a, b, c), out)
        self.assertFalse(os.path.exists(os.path.join(where, "part-01")), out)

    def test_the_start_refuses_a_start_without_dash_i_or_with_a_compiled_file_prefix(self):
        """OC10, D: gates/parts's own look at its start (before any import but sys): without -I, or with a compiled-file
        prefix, it prints one line, exits 2 and does nothing else. With no host set, so that a start that went on would
        print the host's refusal as a second line."""
        path = os.path.join(self.tmp, "parts.json")
        with io.open(path, "w", encoding="utf-8", newline="") as f:
            f.write(json.dumps({"parts": GIVEN}))
        env = dict(os.environ, OPENPHY_NO_DOCKER="1")
        env.pop("OPENPHY_ENV_HOST", None)
        env.pop("PYTHONPYCACHEPREFIX", None)
        prefix = os.path.join(self.tmp, "prefix")
        for k, flags in enumerate((["-B"], ["-I", "-B", "-X", "pycache_prefix=" + prefix])):
            with self.subTest(flags=flags):
                out = os.path.join(self.tmp, "out-%d" % k)
                p = bounded([sys.executable] + flags + [self.c.path("gates/parts"), path, out], stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, cwd=self.c.root, env=env)
                said = p.stdout.decode("utf-8", "replace")
                self.assertEqual((p.returncode, said), (2, "gates/parts refused: it is started with -I and without a "
                                                            "compiled-file prefix; nothing was run\n"))
                self.assertFalse(os.path.exists(out), said)

    def test_the_start_given_other_than_two_arguments_prints_its_use_and_runs_nothing(self):
        """OC10, D: gates/parts takes exactly two arguments, the parts file and OUTDIR. With none, one or three it prints
        its use (its docstring) and exits 2."""
        path = os.path.join(self.tmp, "parts.json")
        with io.open(path, "w", encoding="utf-8", newline="") as f:
            f.write(json.dumps({"parts": GIVEN}))
        env = dict(os.environ, OPENPHY_NO_DOCKER="1", OPENPHY_ENV_HOST="standin")
        out = os.path.join(self.tmp, "out")
        for args in ([], [path], [path, out, out]):
            with self.subTest(args=len(args)):
                p = bounded([sys.executable, "-I", "-B", self.c.path("gates/parts")] + args, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, cwd=self.c.root, env=env)
                said = p.stdout.decode("utf-8", "replace")
                self.assertEqual(p.returncode, 2, said)
                self.assertTrue(said.startswith("A whole run of the one command in parts, each in a container of its own."),
                                said)
                self.assertIn("Exit code: the join's (0 a pass, 1 a failure); 2 when it refused", said)
                self.assertFalse(os.path.exists(out), said)

    def test_a_parts_file_that_cannot_be_read_is_refused_by_name(self):
        """OC10, D: a parts file that is not there, and one that is a directory."""
        gone, folder = os.path.join(self.tmp, "no-such-parts.json"), os.path.join(self.tmp, "a-directory")
        os.makedirs(folder)
        for path, why in ((gone, "cannot be read ("), (folder, "is a directory, not a regular file")):
            with self.subTest(why=why):
                self.refused("%s cannot be read: " % path, None, path=path)
                self.refused(why, None, path=path)

    def test_a_tree_whose_units_cannot_be_listed_is_refused_by_the_start(self):
        """OC10, D: the start lists the tree's units as gates/run does (units_of, from the registry and tests/); a
        registry that is not JSON, and one that has no list of registered parcels, are refused by name. OC11, T5: and
        one whose list of registered parcels is a number (TypeError), the third case."""
        was = self.c.read("gates/parcels.json")
        try:
            for text, words in (("{", "the units of this tree cannot be listed: gates/parcels.json is not JSON"),
                                ("{}", "the units of this tree cannot be listed: KeyError: 'registered'"),
                                ('{"registered": 5}', "the units of this tree cannot be listed: TypeError: ")):
                with self.subTest(text=text):
                    self.c.write("gates/parcels.json", text)
                    self.refused(words, GIVEN)
        finally:
            self.c.write("gates/parcels.json", was)
        self.assertEqual(self.c.read("gates/parcels.json"), was)

    def test_a_sent_file_whose_entry_cannot_be_looked_at_is_refused_by_the_start(self):
        """OC10, T1 ("cannot be read" where the files env/run would send are looked at one by one): the start is loaded
        in this process and run with os.lstat made to fail once, for one file of the tree (a stand-in for a file whose
        entry cannot be looked at, or that went between the walk and the look); it refuses by name and copies nothing.
        OC11, T6: and the failing look is the one sent_tree makes itself, not read_bytes's, whose refusal has the same
        words (the caller of os.lstat is recorded). What this does not show: a real file system's way of failing there."""
        from unittest import mock
        rel = "docs/zz_looked_at.txt"
        self.c.write(rel, "x\n")
        parts, real, target, seen = load(self.c.path("gates/parts"), "parts_start_lstat"), os.lstat, \
            os.path.normcase(self.c.path(rel)), []

        def lstat(path, *args, **kw):
            if not seen and os.path.normcase(os.fspath(path)) == target:
                seen.append(sys._getframe(1).f_code.co_name)        # OC11, T6: which call was reached
                raise PermissionError(13, "Permission denied", path)
            return real(path, *args, **kw)
        path, out = os.path.join(self.tmp, "parts.json"), os.path.join(self.tmp, "out")
        with io.open(path, "w", encoding="utf-8", newline="") as f:
            f.write(json.dumps({"parts": GIVEN}))
        said = io.StringIO()
        try:
            with mock.patch.dict(os.environ, {"OPENPHY_ENV_HOST": "standin"}), mock.patch("os.lstat", lstat), \
                    contextlib.redirect_stdout(said):
                try:
                    code = parts.main([path, out])
                except Exception as exc:        # a crash is no refusal by name
                    self.fail("the start raised %r" % exc)
        finally:
            os.remove(self.c.path(rel))
        self.assertEqual(seen, ["sent_tree"])
        self.assertEqual((code, said.getvalue()), (2, "gates/parts refused: the tree cannot be copied: %s cannot be read "
                                                      "(Permission denied); nothing was run\n" % rel))
        self.assertFalse(os.path.exists(out))

    # --- OC11, T4 and T5: four names; the clauses of the start's refusals that no test held (the T5 table)

    @unittest.skipUnless(hasattr(os, "link"), "no hard links on this system")
    def test_a_file_under_four_names_that_differ_only_in_case_is_refused_by_the_start_and_each_name_is_said(self):
        """OC11, T4 (WOC10's finding 9, its break M18): one new file under four names that differ only in case (hard
        links). The start refuses it by name, all four names said in the order it lists them (the line looked at whole
        and for each name, so a name left out fails this test), and makes no copy."""
        names = make_four_names(self, self.c)
        try:
            got, out, where = self.start(GIVEN)
        finally:
            for name in names:
                if os.path.lexists(self.c.path(name)):
                    os.remove(self.c.path(name))
        self.assertEqual(got, 2, out)
        self.assertIn("gates/parts refused: the tree cannot be copied: one file under two names or more (a hard link)", out)
        self.assertIn("(R1): %s; nothing was run" % " and ".join(names), out)
        for name in names:
            self.assertIn(name, out)
        self.assertFalse(os.path.exists(os.path.join(where, "part-01")), out)

    def test_the_start_s_refusals_that_no_test_held_each_by_its_clause(self):
        """OC11, T5: one case for each clause of the start's refusals that the T5 table gave as held by no test, each
        refused by its own words, exit code 2, nothing copied. Counted: six cases, each a line below."""
        units = [u for part in GIVEN for u in part]
        bad_bytes = os.path.join(self.tmp, "not-utf8.json")
        with open(bad_bytes, "wb") as f:
            f.write(b'{"parts": [], "about": "\xff"}')
        a_file = os.path.join(self.tmp, "a-file")
        with open(a_file, "w") as f:
            f.write("x\n")
        self.refused("is not JSON", None, path=bad_bytes)                                   # L67 UnicodeDecodeError
        self.refused("is not {\"parts\"", None, raw=json.dumps({"parts": "gate:M"}))        # L69 parts no list
        self.refused("is not {\"parts\"", None, raw=json.dumps({"about": "no parts"}))      # L69 parts not there
        self.refused("part 2 is not a list of one unit or more", [units[:-1], "gate:X"])    # L76 a part no list
        self.refused("is inside the tree", [units], out=self.c.root)                        # L120 OUTDIR the root itself
        self.refused("is there and is not an empty directory", [units], out=a_file)         # L122 OUTDIR a file
        with open(a_file) as f:
            self.assertEqual(f.read(), "x\n")

    @unittest.skipUnless(hasattr(os, "symlink"), "no symbolic links on this system")
    def test_an_outdir_that_is_a_link_to_an_empty_directory_is_refused(self):
        """OC11, T5 (WOC10's break M19): OUTDIR a symbolic link, outside the tree, to an empty directory outside the
        tree. The start refuses it by name (its results are never written through a link) and the directory stays
        empty."""
        empty, link = os.path.join(self.tmp, "empty"), os.path.join(self.tmp, "out-link")
        os.makedirs(empty)
        try:
            os.symlink(empty, link)
        except OSError as exc:          # a system that has the call but will not make the link for this user
            self.skipTest("no symbolic link can be made here: %s" % exc)
        self.refused("is there and is not an empty directory", [[u for part in GIVEN for u in part]], out=link)
        self.assertEqual(os.listdir(empty), [])

    def test_gates_parts_loaded_as_a_module_with_a_compiled_file_prefix_runs_nothing(self):
        """OC11, T5 (the first clause of the look at its start, __name__ == "__main__"): gates/parts loaded as a module
        in a process that has a compiled-file prefix does not end the process; it runs nothing (only a start of its
        own, as __main__, is refused so)."""
        before = sys.pycache_prefix
        sys.pycache_prefix = os.path.join(self.tmp, "prefix")
        try:
            m = load(self.c.path("gates/parts"), "parts_loaded_with_a_prefix")
        except SystemExit as exc:
            self.fail("loading gates/parts ended the process (exit code %r)" % exc.code)
        finally:
            sys.pycache_prefix = before
        self.assertTrue(callable(m.main))
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "prefix")))

    def test_a_gate_s_directory_of_tests_with_no_file_env_run_sends_fails_the_joined_run_by_name(self):
        """OC11, C1's limit: gate M's directory of tests (model/gate/tests) holding only a compiled file in __pycache__,
        which env/run does not send and the start does not copy. Each part's copy has no such directory, so its part
        prints that M has no tests; the tree the join stands in has it, so the join takes only M's pass line there, and
        the joined run fails by name (a serial run through env/run, whose container would not hold the directory either,
        would print the line the part printed)."""
        rel = "model/gate/tests/__pycache__/zz.cpython-312.pyc"
        self.c.write_bytes(rel, b"\x00 not a module\n")
        try:
            got, out, where = self.start(GIVEN)
        finally:
            shutil.rmtree(self.c.path("model/gate/tests"), ignore_errors=True)
        self.assertEqual(got, 1, out)
        self.assertIn("ran own-tests:M, and its lines are not those a whole run prints for it when it passes", out)
        self.assertIn("ok    no tests of gate M's own to run (model/gate/tests is not there", output_of(os.path.join(where, "part-03")))
        self.assertFalse(os.path.exists(os.path.join(where, "part-03", "tree", "model", "gate", "tests")))

    @unittest.skipUnless(hasattr(os, "link"), "no hard links on this system")
    def test_a_hard_link_in_the_tree_is_refused_by_the_start_as_the_serial_run_refuses_it(self):
        """OC9m (WOC9's finding 2): two empty files of two gates made one file (a hard link), so no hash changes. A
        serial run refuses it at its first walk (R1); the start refuses it by name, and makes no copy."""
        a, b = "calib/gate/tests/__init__.py", "rtl/gate/tests/__init__.py"
        os.remove(self.c.path(b))
        os.link(self.c.path(a), self.c.path(b))
        try:
            code, serial = self.c.run("--controls", with_tests=True)
            got, out, where = self.start(GIVEN)
        finally:
            os.remove(self.c.path(b))
            self.c.write(b, "")
        self.assertEqual(code, 1, serial)
        self.assertIn("FAIL  before anything was run: under the tree there are regular files and directories", serial)
        self.assertIn("(a regular file with 2 links (a hard link))", serial)
        self.assertEqual(got, 2, out)
        self.assertTrue(out.startswith("gates/parts refused: the tree cannot be copied: one file under two names or more "
                                       "(a hard link)"), out)
        self.assertIn("(R1): %s and %s; nothing was run" % (a, b), out)
        self.assertFalse(os.path.exists(os.path.join(where, "part-01")), out)


class WhatEnvRunSends(unittest.TestCase):
    """OC9m, H1: gates/run's sent_files (what a part's copy holds, and what the parts' and the join's digests cover) set
    beside env/run's own tree_members(root, scratch=False), on a copy holding a file of each kind that either rule leaves
    out or keeps."""

    def test_sent_files_is_env_run_s_rule_member_by_member(self):
        c = Copy()
        self.addCleanup(c.close)
        import importlib.machinery
        import importlib.util

        def load(name, rel):
            loader = importlib.machinery.SourceFileLoader(name, c.path(rel))
            m = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader))
            sys.dont_write_bytecode, before = True, sys.dont_write_bytecode
            try:
                loader.exec_module(m)
            finally:
                sys.dont_write_bytecode = before
            return m
        run, env = load("one_command_sent", "gates/run"), load("env_run_sent", "env/run")
        # one case for each member of the rule (a directory named .git, .ledger or __pycache__ anywhere; build/ at the
        # top only; a file of those three names; .env-run-argv.json; a name ending .pyc), and one beside each
        left = [".git/zz.txt", "sim/.git/zz.txt", ".ledger/zz.txt", "sim/.ledger/zz.txt", "__pycache__/zz.txt",
                "sim/__pycache__/zz.txt", "build/zz.txt", "sim/zzd/.git", "sim/zzd/.ledger", "sim/zzd/__pycache__",
                ".env-run-argv.json", "sim/.env-run-argv.json", "zz.pyc", "sim/zz.pyc"]
        kept = ["sim/build/zz.txt", "zz_build/zz.txt", "sim/git/zz.txt", "sim/.ledgers/zz.txt", "sim/zzd/.gitx",
                "sim/zz.env-run-argv.json.x", "zz.pyo", "sim/zz.pyc.txt", "sim/zz.PYC", "calib/gate/zz.log", "rtl/zz.raw"]
        for rel in left + kept:
            c.write(rel, "x\n")
        # OC10, T5 (WOC9m's break O2): a third phase, in which the three names are files at the top (a directory of each
        # name stands there in the first two phases, so no file of that name can)
        for phase in ("build a directory", "build a file", "the three names files at the top"):
            if phase == "build a file":
                shutil.rmtree(c.path("build"))
                c.write("build", "x\n")
                left, kept = [l for l in left if not l.startswith("build/")], kept + ["build"]
            if phase == "the three names files at the top":
                for top in (".git", ".ledger", "__pycache__"):
                    shutil.rmtree(c.path(top))
                    c.write(top, "x\n")
                left = [l for l in left if l.split("/")[0] not in (".git", ".ledger", "__pycache__")] + \
                    [".git", ".ledger", "__pycache__"]
            with self.subTest(phase=phase):
                theirs = sorted(name for _, name in env.tree_members(c.root, scratch=False))
                ours = run.sent_files()
                self.assertEqual(ours, theirs)
                for rel in left:
                    self.assertNotIn(rel, ours, rel)
                for rel in kept:
                    self.assertIn(rel, ours, rel)
                self.assertEqual(sorted(run.sent_tree()), ours)

    def test_a_sent_file_whose_entry_cannot_be_looked_at_is_a_failure_by_name(self):
        """OC10, T1 ("cannot be read" where the files env/run would send are looked at one by one): sent_tree with
        os.lstat made to fail once, in this process, for one file that is not the first it looks at (a stand-in for a
        file whose entry cannot be looked at, or that went between the walk and the look): a failure by name (Named).
        OC11, T6: the failing look is the one sent_tree makes itself, not read_bytes's, whose refusal has the same words
        (the caller of os.lstat is recorded). The start's words for it are held in TheStart; the join's and a part's are
        held by no test."""
        from unittest import mock
        c = Copy()
        self.addCleanup(c.close)
        rel = "docs/zz_looked_at.txt"
        c.write(rel, "x\n")
        run, real, target, seen = load(c.path("gates/run"), "one_command_lstat"), os.lstat, os.path.normcase(c.path(rel)), []
        self.assertNotEqual(run.sent_files()[0], rel)

        def lstat(path, *args, **kw):
            if not seen and os.path.normcase(os.fspath(path)) == target:
                seen.append(sys._getframe(1).f_code.co_name)        # OC11, T6: which call was reached
                raise PermissionError(13, "Permission denied", path)
            return real(path, *args, **kw)
        with mock.patch("os.lstat", lstat):
            try:
                run.sent_tree()
                got = None
            except Exception as exc:
                got = exc
        self.assertEqual(seen, ["sent_tree"])
        self.assertIsInstance(got, run.Named)
        self.assertEqual(str(got), "%s cannot be read (Permission denied)" % rel)


class AGateWhoseWorkExists(unittest.TestCase):
    """OC10, T3 (the first planter's 'none runs the branch of a gate whose parcel's work exists'): the made tree with a
    stand-in for parcel M's work and a gate command of M's own that passes on it, so that a whole run prints 'ok    gate M
    passes'. One part runs every unit; it joins to the serial run, and a gate:M block that does not end with that line is
    a failure by name."""

    @classmethod
    def setUpClass(cls):
        cls.c = made_tree()
        reg = cls.c.json("gates/parcels.json")
        p = [q for q in reg["registered"] if q["id"] == "M"][0]
        g = p["gate"].rstrip("/")
        cls.c.write(g + "/fake_M_run.py", "import sys\nprint('PASS  M on its work')\nprint(%r)\nsys.exit(0)\n" % p["verdicts"]["passed"])
        p["command"] = [g + "/fake_M_run.py"]
        cls.c.write(p["work"], "# a stand-in for parcel M's work\n")
        cls.c.put_json("gates/parcels.json", reg)
        cls.c.register()
        cls.base = tempfile.mkdtemp(prefix="openphy-parts-work-")
        cls.serial_code, cls.serial = cls.c.run("--controls", with_tests=True)
        code, out = cls.c.run("--part=" + ",".join(UNITS), with_tests=True)
        cls.part = keep(os.path.join(cls.base, "all"), out, code)

    @classmethod
    def tearDownClass(cls):
        cls.c.close()
        shutil.rmtree(cls.base, ignore_errors=True)

    def test_a_gate_whose_parcel_s_work_exists_joins_only_if_its_block_ends_with_its_pass_line(self):
        self.assertEqual(self.serial_code, 0, self.serial)
        self.assertIn("\nok    gate M passes\n", self.serial)
        code, out = self.c.run("--join", self.part, with_tests=True)
        self.assertEqual((code, out), (0, self.serial))
        text = output_of(self.part)

        def cut(lines):             # the block's last line taken out, its count of lines made to agree
            said, _ = said_of(lines)
            at, n = block_at(said, "gate:M")
            self.assertEqual(lines[at + n - 1], "ok    gate M passes")
            for r in said["ran"]:
                if r[0] == "gate:M":
                    r[1] -= 1
            return put_said(lines[:at + n - 1] + lines[at + n:], said)

        def noted(lines):           # the block made the note of a gate whose work is not there
            said, _ = said_of(lines)
            at, n = block_at(said, "gate:M")
            for r in said["ran"]:
                if r[0] == "gate:M":
                    r[1], r[2] = 1, r[2] + 1
            return with_notes(put_said(lines[:at] + ["note  gate M not run: the parcel's work (model/loop.py) does not "
                                                     "exist yet"] + lines[at + n:], said), 1)
        for k, (name, edit) in enumerate((("its last line taken out", cut), ("the note in its place", noted))):
            with self.subTest(name=name):
                d = keep(os.path.join(self.base, "edit-%d" % k), "\n".join(edit(text.split("\n")[:-1])) + "\n", 3)
                code, out = self.c.run("--join", d, with_tests=True)
                self.assertEqual(code, 1, out)
                self.assertIn("\nFAIL  part 1 (%s) ran gate:M, and its lines are not those a whole run prints for it when "
                              "it passes\n" % d, out)

    def test_a_gate_s_pass_line_that_is_not_the_last_line_of_its_block_is_a_failure_by_name(self):
        """OC11, T2 (WOC10's finding 7, its break M12): gate M's block keeps its pass line, moved up one place, so that
        it is not the block's last line (the gate's own last line, its verdict, is last); nothing else changed."""
        def moved(lines):
            said, _ = said_of(lines)
            at, n = block_at(said, "gate:M")
            block = lines[at:at + n]
            self.assertEqual(block[-1], "ok    gate M passes")
            self.assertGreaterEqual(n, 2)
            return lines[:at] + block[:-2] + [block[-1], block[-2]] + lines[at + n:]
        d = keep(os.path.join(self.base, "moved"), "\n".join(moved(output_of(self.part).split("\n")[:-1])) + "\n", 3)
        code, out = self.c.run("--join", d, with_tests=True)
        self.assertEqual(code, 1, out)
        self.assertIn("\nFAIL  part 1 (%s) ran gate:M, and its lines are not those a whole run prints for it when "
                      "it passes\n" % d, out)


class ATestInTheTestsPackage(unittest.TestCase):
    """OC10, T4 (WOC9's finding 13): a test in tests/__init__.py. A whole run's one unittest process loads the package
    once; each module's unit loads it again, so the joined line of the lead's tests counts it once for each module. This
    holds what the code does today (no change of the code is asked); the README says it."""

    def test_a_test_in_tests_init_is_counted_once_for_each_module_in_the_join(self):
        c = made_tree()
        self.addCleanup(c.close)
        c.write("tests/__init__.py", ONE.replace("class T(", "class InThePackage("))
        base = tempfile.mkdtemp(prefix="openphy-parts-init-")
        self.addCleanup(shutil.rmtree, base, True)
        code, serial = c.run("--controls", with_tests=True)
        self.assertEqual(code, 0, serial)
        dirs = []
        for k, units in enumerate(GIVEN, 1):
            got, out = c.run("--part=" + ",".join(units), with_tests=True)
            dirs.append(keep(os.path.join(base, "p%d" % k), out, got))
        lines = [l for d in dirs for l in output_of(d).split("\n")]
        self.assertIn("ok    the lead's tests (tests/test_one.py) pass: 2 tests (0 skipped)", lines)
        self.assertIn("ok    the lead's tests (tests/test_two.py) pass: 3 tests (1 skipped)", lines)
        code, out = c.run("--join", *dirs, with_tests=True)
        self.assertEqual(code, 0, out)
        was, now = ("ok    the lead's tests (tests/) pass: 4 tests (1 skipped)",
                    "ok    the lead's tests (tests/) pass: 5 tests (1 skipped)")
        self.assertEqual(serial.split("\n").count(was), 1, serial)
        self.assertEqual(out, serial.replace("\n" + was + "\n", "\n" + now + "\n"))

    def test_a_test_in_the_init_of_a_package_below_tests_is_counted_in_the_unit_of_each_module_in_tests(self):
        """OC11, T7 (WOC10's finding 16, its probe P3): a test in tests/zz_sub/__init__.py, a package below tests/ that
        holds no module of its own. Each module's unit runs discover from the module's own directory (here tests/ for
        both) with the module's name as its pattern, and discover loads every package's __init__.py below its start
        whatever the pattern, so the test is counted in the unit of each module that stands in tests/ itself
        (tests/test_one.py and tests/test_two.py alike, though neither is in that package), and once in a whole run. This holds what the code does today (no change of the code is asked); the README says it."""
        c = made_tree()
        self.addCleanup(c.close)
        c.write("tests/zz_sub/__init__.py", ONE.replace("class T(", "class InTheSubPackage("))
        base = tempfile.mkdtemp(prefix="openphy-parts-sub-")
        self.addCleanup(shutil.rmtree, base, True)
        code, serial = c.run("--controls", with_tests=True)
        self.assertEqual(code, 0, serial)
        dirs = []
        for k, units in enumerate(GIVEN, 1):
            got, out = c.run("--part=" + ",".join(units), with_tests=True)
            dirs.append(keep(os.path.join(base, "p%d" % k), out, got))
        lines = [l for d in dirs for l in output_of(d).split("\n")]
        self.assertIn("ok    the lead's tests (tests/test_one.py) pass: 2 tests (0 skipped)", lines)
        self.assertIn("ok    the lead's tests (tests/test_two.py) pass: 3 tests (1 skipped)", lines)
        code, out = c.run("--join", *dirs, with_tests=True)
        self.assertEqual(code, 0, out)
        was, now = ("ok    the lead's tests (tests/) pass: 4 tests (1 skipped)",
                    "ok    the lead's tests (tests/) pass: 5 tests (1 skipped)")
        self.assertEqual(serial.split("\n").count(was), 1, serial)
        self.assertEqual(out, serial.replace("\n" + was + "\n", "\n" + now + "\n"))


class AModuleAfterWhichTheTreeCannotBeCleared(unittest.TestCase):
    """OC10, T1 ("were not run" for one module of the lead's tests): in a part, each module is run after a clearing of
    its own (run_test_module). A module that leaves a symbolic link under build/ (which the listing leaves out, and R1
    does not) makes the clearing before the next module fail: that module is named as not run, and the part fails."""

    @unittest.skipUnless(hasattr(os, "symlink") and os.name == "posix", "symbolic links as on Linux")
    def test_a_module_after_which_the_tree_cannot_be_cleared_is_named_as_not_run(self):
        c = made_tree()
        self.addCleanup(c.close)
        c.write("tests/test_one.py", "import os\nimport unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n"
                "        build = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build')\n"
                "        os.makedirs(build, exist_ok=True)\n"
                "        os.symlink('nowhere', os.path.join(build, 'zz-left-by-a-test'))\n")
        shutil.rmtree(c.path("build"), ignore_errors=True)
        code, out = c.run("--part=tests/test_one.py,tests/test_two.py", with_tests=True)
        self.assertEqual(code, 1, out)
        lines = out.split("\n")
        self.assertIn("ok    the lead's tests (tests/test_one.py) pass: 1 tests (0 skipped)", lines)
        self.assertIn("FAIL  the lead's tests (tests/test_two.py) were not run: under the tree there are regular files and "
                      "directories and nothing else, so nothing more is run: build/zz-left-by-a-test (a symbolic link)",
                      lines)
        self.assertFalse(any("(tests/test_two.py) pass" in l for l in lines), out)


if __name__ == "__main__":
    unittest.main()
