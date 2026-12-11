"""Tests that hold the refusals of env/run that tests/test_env.py does not hold, with plain Python: no Docker,
no second machine. The stand-in for ssh here prints what a machine that went wrong would print; the image
lookup is a replaced subprocess call. What needs Docker (the command inside the image) is not tested here.
"""
import base64
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
import warnings
from unittest import mock

from tests.test_env import load_run

FAKE = '''import base64, io, os, re, sys, tarfile
mark = re.search(r"==env-run-[0-9a-f]{32}==", sys.argv[-1]).group(0)
mode = os.environ["FAKE_MODE"]
for member in tarfile.open(fileobj=sys.stdin.buffer, mode="r|"):     # the tree, read to the archive's end as the
    pass                                                             # other machine reads it. Not to the end of the
out = sys.stdout.buffer                                              # input: env/run keeps that open while the run lasts
empty = io.BytesIO()
tarfile.open(fileobj=empty, mode="w").close()
packed = base64.b64encode(empty.getvalue())
if mode == "nomark":
    out.write(b"the machine said something\\n")
    sys.exit(255)
if mode == "good":
    out.write(b"OPENPHY-SENT-MARK\\n")
body = {"no code": b"", "not a number": b"abc\\n" + packed + b"\\n", "damaged": b"0\\n***not base64***\\n",
        "stray": b"0\\n" + packed[:8] + b"*" + packed[8:] + b"\\n",
        "good": b"3\\n" + packed + b"\\nafter\\n"}[mode if mode != "one line" else "no code"]
if mode == "one line":
    body = b"0"
out.write(b"\\n" + mark.encode("ascii") + b"\\n" + body)
sys.exit(0)
'''


class Env(unittest.TestCase):
    def setUp(self):
        self.mod = load_run()
        self.base = tempfile.mkdtemp(prefix="openphy-env-refusals-")
        self.addCleanup(shutil.rmtree, self.base, True)
        self.tree = os.path.join(self.base, "tree")
        os.makedirs(self.tree)
        with open(os.path.join(self.tree, "a.txt"), "wb") as f:
            f.write(b"a\n")
        self.fake = os.path.join(self.base, "fake_ssh.py")
        with open(self.fake, "w") as f:
            f.write(FAKE)

    def called(self, fn, *args):
        """What fn printed (bytes) and what it returned.

        (TR6) A warning raised while fn runs is printed on stderr, as Python prints one, and never into what fn
        printed. In the whole of tests/ gate M's check.main has by then been run in this process
        (tests/test_gate_m.py, main_with) and has left warnings.showwarning as its own printer, which writes to
        stdout; an object some earlier test left open (a pipe of env/run's on_host, until TR5) was collected at
        whatever moment the collector ran, and its ResourceWarning was then printed into this text. When the
        collector runs depends on what ran before and on the machine, so the test failed in a whole run and not
        alone. The warning is not silenced: it goes where Python sends it."""
        buf = io.BytesIO()
        out = io.TextIOWrapper(buf, encoding="utf-8", newline="\n", write_through=True)

        def to_stderr(message, category, filename, lineno, file=None, line=None):
            sys.stderr.write(warnings.formatwarning(message, category, filename, lineno, line))
        with warnings.catch_warnings(), contextlib.redirect_stdout(out):
            warnings.showwarning = to_stderr
            code = fn(*args)
            out.flush()
        text = buf.getvalue().decode("utf-8")
        out.detach()
        return code, text

    def on_host(self, mode, argv=("--", "echo", "x")):
        """on_host against the stand-in ssh. env/run's on_host leaves the ssh process's stdout open when it returns
        (a ResourceWarning when the process object is collected: TR5, the lead's run traced it here), so the
        processes it starts are kept and their pipes closed after it returns."""
        env = {"FAKE_MODE": mode, "OPENPHY_ENV_SSH": json.dumps([sys.executable, "-I", "-B", self.fake])}
        made = []
        real = subprocess.Popen

        def popen(*a, **k):
            p = real(*a, **k)
            made.append(p)
            return p
        try:
            with mock.patch.object(self.mod, "ROOT", self.tree), mock.patch.dict(os.environ, env), \
                    mock.patch.object(self.mod.subprocess, "Popen", popen):
                return self.called(self.mod.on_host, "other", list(argv))
        finally:
            for p in made:
                for pipe in (p.stdout, p.stdin, p.stderr):
                    if pipe is not None:
                        pipe.close()

    # --- a machine that went wrong is no result, with an exit code of its own

    def test_a_machine_that_never_sends_the_mark_is_no_result(self):
        code, out = self.on_host("nomark")
        self.assertEqual(code, self.mod.UNREACHED)
        self.assertEqual(self.mod.UNREACHED, 4)
        self.assertIn("env/run: 'other' could not be used (ssh exit 255): the run did not finish there, so there is no result.", out)
        self.assertIn("the machine said something", out)

    def test_a_result_with_no_exit_code_is_not_a_result(self):
        code, out = self.on_host("no code")
        self.assertEqual(code, 4)
        self.assertIn("env/run: what came back from 'other' after the run is not a result; nothing was brought back.", out)

    def test_a_result_that_stops_after_one_line_is_not_a_result(self):
        code, out = self.on_host("one line")
        self.assertEqual(code, 4)
        self.assertIn("what came back from 'other' after the run is not a result", out)

    def test_an_exit_code_that_is_not_a_number_is_not_a_result(self):
        code, out = self.on_host("not a number")
        self.assertEqual(code, 4)
        self.assertIn("what came back from 'other' after the run is not a result", out)
        self.assertNotIn("damaged", out)

    def test_files_that_are_not_base64_are_damaged_and_nothing_is_brought_back(self):
        code, out = self.on_host("damaged")
        self.assertEqual(code, 4)
        self.assertIn("env/run: the files sent back from 'other' are damaged; nothing was brought back.", out)
        self.assertEqual(os.listdir(self.tree), ["a.txt"])

    def test_a_stray_character_in_otherwise_good_files_makes_them_damaged(self):
        code, out = self.on_host("stray")
        self.assertEqual(code, 4)
        self.assertIn("the files sent back from 'other' are damaged; nothing was brought back.", out)

    def test_a_good_result_gives_the_remote_exit_code_and_what_it_said(self):
        code, out = self.on_host("good")
        self.assertEqual(code, 3)
        self.assertTrue(out.startswith("OPENPHY-SENT-MARK\n"), out)
        self.assertTrue(out.endswith("after\n"), out)
        self.assertNotIn("env-run-", out)

    def test_a_warning_raised_while_env_run_speaks_goes_to_stderr_and_not_into_what_it_said(self):
        # (TR6) as in a whole run: a printer that writes warnings to stdout (gate M's) is in place
        def gate_m_printer(message, category, filename, lineno, file=None, line=None):
            sys.stdout.write("        warning: %s: %s\n" % (category.__name__, message))

        def speaks():
            print("before")
            warnings.warn("unclosed file <_io.BufferedReader name=6>", ResourceWarning)
            print("after")
            return 3
        err = io.StringIO()
        with warnings.catch_warnings(), contextlib.redirect_stderr(err):
            warnings.simplefilter("always")
            warnings.showwarning = gate_m_printer
            code, out = self.called(speaks)
            self.assertIs(warnings.showwarning, gate_m_printer)     # put back as it was after the call
        self.assertEqual((code, out), (3, "before\nafter\n"))
        self.assertIn("ResourceWarning: unclosed file <_io.BufferedReader name=6>", err.getvalue())

    def test_a_call_that_is_no_command_is_usage_and_exit_code_2_before_anything_is_sent(self):
        code, out = self.on_host("good", argv=("--nonsense",))
        self.assertEqual(code, 2)
        self.assertIn("Run a command inside the pinned tool image", out)
        self.assertNotIn("OPENPHY-SENT-MARK", out)

    # --- the other side of the same call

    def test_the_copy_on_the_other_machine_given_no_command_exits_2_and_says_so_in_its_result(self):
        with open(os.path.join(self.tree, self.mod.ARGV_FILE), "w") as f:
            json.dump(["--bogus"], f)
        with mock.patch.object(self.mod, "ROOT", self.tree):
            code, out = self.called(self.mod.remote_side, "==env-run-x==")
        self.assertEqual(code, 2)
        self.assertEqual(out.split("\n")[:3], ["", "==env-run-x==", "2"])
        self.assertFalse(os.path.exists(os.path.join(self.tree, self.mod.ARGV_FILE)))

    # --- what is run here

    @contextlib.contextmanager
    def nothing_real(self):
        """For the two tests of docker() below. The switch that forbids a container on this machine is taken off,
        since it would answer before the lines under test are reached, and in its place nothing at all can be
        started: Popen and call are replaced by an error. Each test then replaces, beside this, the image lookup
        (subprocess.run) and the one function of env/run that starts a container (run_tied). When env/run once
        changed how it starts a container and these tests still replaced the old way, only the switch stood
        between them and a real container."""
        refuse = AssertionError("env/run tried to start a process in a test that replaces Docker")
        with mock.patch.dict(os.environ, {"OPENPHY_NO_DOCKER": "0"}), \
                mock.patch.object(self.mod.subprocess, "Popen", side_effect=refuse), \
                mock.patch.object(self.mod.subprocess, "call", side_effect=refuse):
            yield

    def test_a_call_that_is_no_command_is_usage_and_exit_code_2_here_too(self):
        with mock.patch.dict(os.environ, {"OPENPHY_ENV_HOST": ""}):
            for argv in ([], ["--nonsense"], ["--host", "local"]):
                code, out = self.called(self.mod.main, argv)
                self.assertEqual(code, 2, argv)
                self.assertIn("Run a command inside the pinned tool image", out)

    def test_an_image_docker_does_not_have_is_exit_code_3_and_is_never_pulled(self):
        calls = []

        def fake_run(cmd, **kw):
            calls.append(cmd)
            return subprocess.CompletedProcess(cmd, 1)
        with self.nothing_real(), mock.patch.object(self.mod.subprocess, "run", side_effect=fake_run), \
                mock.patch.object(self.mod, "run_tied", side_effect=AssertionError("it ran a container")):
            code, out = self.called(self.mod.docker, ["true"])
        self.assertEqual(code, 3)
        self.assertIn("env/run: Docker does not have ", out)
        self.assertIn("this script never pulls.", out)
        self.assertEqual([c[:3] for c in calls], [["docker", "image", "inspect"]])

    def test_an_image_docker_has_is_run_with_no_network_and_its_exit_code_is_the_command_s(self):
        seen = []
        with self.nothing_real(), mock.patch.object(self.mod.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)), \
                mock.patch.object(self.mod, "run_tied", side_effect=lambda cmd, env=None, watch=None: seen.append(cmd) or 9):
            code, out = self.called(self.mod.docker, ["true", "x"])
        self.assertEqual(code, 9)
        self.assertEqual(len(seen), 1)
        cmd = seen[0]
        self.assertEqual(cmd[cmd.index("--network") + 1], "none")
        self.assertIn("OPENPHY_IN_IMAGE=1", cmd)
        self.assertEqual(cmd[-2:], ["true", "x"])

    # --- a file from the other machine

    def unpack(self, make):
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w") as tar:
            make(tar)
        buf.seek(0)
        into = os.path.join(self.base, "into")
        with self.assertRaises(SystemExit) as cm:
            self.mod.unpack(buf, into)
        return str(cm.exception), into

    def test_a_directory_from_the_other_machine_is_refused_by_name(self):
        def make(tar):
            info = tarfile.TarInfo("sub")
            info.type = tarfile.DIRTYPE
            tar.addfile(info)
        text, into = self.unpack(make)
        self.assertEqual(text, "env/run: refused 'sub' from the other machine: not a plain file inside the tree")

    def test_a_link_from_the_other_machine_is_refused_by_name_though_it_lies_inside_the_tree(self):
        def make(tar):
            info = tarfile.TarInfo("sub/link")
            info.type = tarfile.SYMTYPE
            info.linkname = "a.txt"
            tar.addfile(info)
        text, into = self.unpack(make)
        self.assertEqual(text, "env/run: refused 'sub/link' from the other machine: not a plain file inside the tree")

    def test_a_file_that_lands_beside_the_tree_and_not_in_it_is_refused_by_name(self):
        def make(tar):
            info = tarfile.TarInfo("../into-beside/x.txt")
            info.size = 1
            tar.addfile(info, io.BytesIO(b"x"))
        text, into = self.unpack(make)
        self.assertEqual(text, "env/run: refused '../into-beside/x.txt' from the other machine: not a plain file inside the tree")
        self.assertFalse(os.path.exists(os.path.join(self.base, "into-beside")))

    def test_a_file_with_an_absolute_name_is_refused_though_the_name_points_into_the_tree(self):
        name = os.path.join(self.base, "into", "x.txt")

        def make(tar):
            info = tarfile.TarInfo(name)
            info.size = 1
            tar.addfile(info, io.BytesIO(b"x"))
        text, _ = self.unpack(make)
        self.assertEqual(text, "env/run: refused '%s' from the other machine: not a plain file inside the tree" % name)

    def test_a_file_that_is_in_order_is_unpacked(self):
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w") as tar:
            info = tarfile.TarInfo("sub/x.txt")
            info.size = 1
            tar.addfile(info, io.BytesIO(b"x"))
        buf.seek(0)
        into = os.path.join(self.base, "into")
        self.mod.unpack(buf, into)
        with open(os.path.join(into, "sub", "x.txt"), "rb") as f:
            self.assertEqual(f.read(), b"x")


if __name__ == "__main__":
    unittest.main()
