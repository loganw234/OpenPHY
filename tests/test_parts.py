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
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from tests.test_run import Copy, bounded, last_line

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
    """--part and --join on the made tree: three parts that cover its units, run one after another in one copy, set
    beside a serial whole run of the same copy (--controls, the tests included); then each requirement of the join
    broken in a copy of a part's output, one at a time."""

    @classmethod
    def setUpClass(cls):
        cls.c = made_tree()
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


class TheStart(unittest.TestCase):
    """gates/parts on the made tree, its env/run the stand-in, its host a name the stand-in never looks at."""

    @classmethod
    def setUpClass(cls):
        cls.c = made_tree()
        cls.serial_code, cls.serial = cls.c.run("--controls", with_tests=True)

    @classmethod
    def tearDownClass(cls):
        cls.c.close()

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="openphy-start-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def start(self, parts, out=None, host="standin", act="", raw=None):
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
        run, byte for byte."""
        rel = "docs/stray.log"
        self.c.write_bytes(rel, b"a simulator's leaving\n")
        try:
            code, serial = self.c.run("--controls", with_tests=True)
            got, out, where = self.start(GIVEN)
        finally:
            os.remove(self.c.path(rel))
        self.assertEqual((code, last_line(serial)), (0, "all checks passed (5 notes)"), serial)
        self.assertEqual((got, out), (0, serial))
        self.assertTrue(os.path.isfile(os.path.join(where, "part-02", "tree", "docs", "stray.log")))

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
        for phase in ("build a directory", "build a file"):
            if phase == "build a file":
                shutil.rmtree(c.path("build"))
                c.write("build", "x\n")
                left, kept = [l for l in left if not l.startswith("build/")], kept + ["build"]
            with self.subTest(phase=phase):
                theirs = sorted(name for _, name in env.tree_members(c.root, scratch=False))
                ours = run.sent_files()
                self.assertEqual(ours, theirs)
                for rel in left:
                    self.assertNotIn(rel, ours, rel)
                for rel in kept:
                    self.assertIn(rel, ours, rel)
                self.assertEqual(sorted(run.sent_tree()), ours)


if __name__ == "__main__":
    unittest.main()
