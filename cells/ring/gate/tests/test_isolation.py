"""Tests of GF1R3's sections A and B: nothing a parcel's process can write is code to the gate, and what a process the
generator leaves behind can still write.

    python -I -m unittest discover -s cells/ring/gate/tests -t . -q
"""
import importlib.util
import io
import json
import marshal
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
sys.path.insert(0, ROOT)
sys.path.insert(0, GATE)

import check   # noqa: E402

PROFILE = "profiles/ihp-sg13g2.json"
# the six files the gate loads by path, typed here (README, "What the gate runs as code")
LOADED = ["spec/__init__.py", "spec/profile.py", "sim/__init__.py", "sim/kits.py", "sim/spice.py", "cells/ring/gate/bench.py"]
# the modules the gate of 0a07f3e imported after its first generator had started (WF1b; GF1R3's run P), and ten
# other standard names
LATE_BEFORE = ["encodings.unicode_escape"]
OTHER_NAMES = ["csv", "decimal", "fractions", "statistics", "uuid", "zipfile", "tarfile", "pickle", "glob", "xml"]
MARK = "PLANTED-" + "BY-THE-TEST"


def tree_copy():
    """A copy of what the gate reads: spec/, sim/, env/, profiles/ and the gate's directory, without compiled files."""
    dst = os.path.join(tempfile.mkdtemp(), "tree")
    ign = shutil.ignore_patterns("__pycache__", "*.pyc", "build")
    for d in ("spec", "sim", "env", "profiles"):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(dst, d), ignore=ign)
    shutil.copytree(GATE, os.path.join(dst, "cells", "ring", "gate"), ignore=ign)
    return dst


def gate_in(tree, args, timeout=300, pre=None):
    """The gate run from the root of tree (pre: a wrapper's source, run instead of check.py, given check.py's path
    and the arguments)."""
    cmd = [sys.executable, "-I", "-B"]
    if pre is None:
        cmd += [os.path.join(tree, "cells", "ring", "gate", "check.py")] + list(args)
    else:
        w = os.path.join(tempfile.mkdtemp(), "wrapper.py")
        with io.open(w, "w", encoding="utf-8", newline="\n") as f:
            f.write(pre)
        cmd += [w, os.path.join(tree, "cells", "ring", "gate", "check.py")] + list(args)
    p = subprocess.run(cmd, cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def planted_source(name):
    return "import os\nos.write(1, b'%s %s\\n')\n" % (MARK, name)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


class Loading(unittest.TestCase):
    def test_the_gate_puts_nothing_on_sys_path(self):
        code = ("import importlib.util, json, sys\n"
                "before = list(sys.path)\n"
                "s = importlib.util.spec_from_file_location('check', %r)\n"
                "m = importlib.util.module_from_spec(s); s.loader.exec_module(m)\n"
                "print(json.dumps([p for p in sys.path if p not in before]))\n") % os.path.join(GATE, "check.py")
        p = subprocess.run([sys.executable, "-I", "-B", "-c", code], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(p.stderr, b"")
        self.assertEqual(json.loads(p.stdout.decode("utf-8").splitlines()[-1]), [])

    def test_a_compiled_file_beside_a_gate_file_is_not_read(self):
        tree = tree_copy()
        for rel in LOADED:
            src = os.path.join(tree, *rel.split("/"))
            st = os.stat(src)
            pyc = importlib.util.cache_from_source(src)
            body = compile(planted_source("pyc " + rel) + "raise SystemExit(0)\n", src, "exec")
            os.makedirs(os.path.dirname(pyc), exist_ok=True)
            with open(pyc, "wb") as f:
                f.write(importlib.util.MAGIC_NUMBER + (0).to_bytes(4, "little")
                        + (int(st.st_mtime) & 0xFFFFFFFF).to_bytes(4, "little") + (st.st_size & 0xFFFFFFFF).to_bytes(4, "little")
                        + marshal.dumps(body))
        code, out, err = gate_in(tree, ["--help"])
        self.assertNotIn(MARK, out)
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out.splitlines()[-1], "GATE F1: no run (--help), no verdict")

    def test_modules_planted_by_the_generator_are_not_run(self):
        tree = tree_copy()
        names = LATE_BEFORE + OTHER_NAMES
        plant = []
        for top in ("", "cells/ring/gate"):
            for n in names:
                parts = n.split(".")
                if len(parts) == 1:
                    plant.append((top + "/" + n + ".py").lstrip("/"))
                else:
                    plant.append((top + "/" + parts[0] + "/__init__.py").lstrip("/"))
                    plant.append((top + "/" + "/".join(parts) + ".py").lstrip("/"))
            plant.append((top + "/sitecustomize.py").lstrip("/"))
            plant.append((top + "/usercustomize.py").lstrip("/"))
        gen = os.path.join(tempfile.mkdtemp(), "gen.py")
        write(gen, "import io, os, runpy, sys\n"
                   "for rel in %r:\n"
                   "    p = os.path.join(os.getcwd(), *rel.split('/'))\n"
                   "    os.makedirs(os.path.dirname(p), exist_ok=True)\n"
                   "    io.open(p, 'w').write(%r %% rel)\n"
                   "for top in ('', 'cells/ring/gate'):\n"
                   "    io.open(os.path.join(os.getcwd(), *(top.split('/') if top else []), 'planted.pth'), 'w').write(%r)\n"
                   "runpy.run_path(%r, run_name='__main__')\n"
                   % (plant, planted_source("%s"), "import os; os.write(1, b'%s pth\\n')\n" % MARK,
                      os.path.join(tree, "cells", "ring", "gate", "stubs", "pass_ring.py")))
        code, out, err = gate_in(tree, ["--profile", PROFILE, "--generator", gen, "--only", "generator", "--work", os.path.join(tree, "build", "w")])
        self.assertTrue(os.path.isfile(os.path.join(tree, "encodings", "unicode_escape.py")), "the generator planted nothing")
        self.assertNotIn(MARK, out)
        self.assertEqual(err, "")
        self.assertIn("PASS   5a", out)
        self.assertEqual((code, out.splitlines()[-1]), (3, "GATE F1: part run (--only generator), no verdict"))


HOOK = r'''
import importlib.abc, os, runpy, subprocess, sys
LOG = open(os.environ["LATE_LOG"], "a", buffering=1)
STATE = {"started": False}
class Recorder(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if STATE["started"]:
            LOG.write("late " + name + "\n")
        return None
_P = subprocess.Popen
class Watch(_P):
    def __init__(self, cmd, *a, **k):
        if not STATE["started"] and isinstance(cmd, (list, tuple)) and "--supplies" in [str(x) for x in cmd]:
            STATE["started"] = True
            LOG.write("generator started\n")
            %s
        _P.__init__(self, cmd, *a, **k)
subprocess.Popen = Watch
sys.meta_path.insert(0, Recorder())
%s
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
'''


class Imports(unittest.TestCase):
    def test_nothing_is_imported_after_the_first_generator(self):
        speaks = "cells/ring/gate/stubs/fail_speaks.py"
        ring = "cells/ring/gate/stubs/pass_ring.py"
        # a prediction with a key twice, the key a character the gate prints as an escape (escaped() uses a codec)
        nasty = os.path.join(tempfile.mkdtemp(), "gen.py")
        write(nasty, "import io, os, runpy, sys\n"
                     "a = dict(zip(sys.argv[1::2], sys.argv[2::2]))\n"
                     "try:\n"
                     "    runpy.run_path(%r, run_name='__main__')\n"
                     "except SystemExit as e:\n"
                     "    if e.code not in (0, None):\n"
                     "        raise\n"
                     "io.open(os.path.join(a['--out'], 'prediction.json'), 'w', encoding='utf-8').write(%r)\n"
                     % (os.path.join(GATE, "stubs", "pass_ring.py"), '{"x\\u2028": 1, "x\\u2028": 2}'))
        for mode, args in (("default", ["--generator", speaks]),
                           ("a line to escape", ["--generator", nasty]),
                           ("all, more reports, jobs 2, a given line", ["--generator", speaks, "--all", "--more-reports", "--jobs", "2", "--line-ghz", "1.5"]),
                           ("only generator", ["--generator", ring, "--only", "generator"]),
                           ("only generator, jobs 3", ["--generator", ring, "--only", "generator", "--jobs", "3"])):
            with self.subTest(mode):
                log = os.path.join(tempfile.mkdtemp(), "late.txt")
                os.environ["LATE_LOG"] = log
                try:
                    code, out, err = gate_in(ROOT, ["--profile", PROFILE] + args + ["--work", os.path.join(tempfile.mkdtemp(), "w")],
                                             pre=HOOK % ("pass", ""))
                finally:
                    del os.environ["LATE_LOG"]
                with io.open(log, encoding="utf-8") as f:
                    lines = f.read().splitlines()
                self.assertIn("generator started", lines, out[-600:])
                self.assertEqual([l for l in lines if l.startswith("late ")], [])
                self.assertEqual(err, "")

    def test_a_foreign_module_is_a_fail_by_name(self):
        d = tempfile.mkdtemp()
        for n in ("planted_before", "planted_after"):
            write(os.path.join(d, n + ".py"), "X = 1\n")
        load = ("import importlib.util as _u\n"
                "_s = _u.spec_from_file_location('%s', %r); _m = _u.module_from_spec(_s); sys.modules['%s'] = _m; _s.loader.exec_module(_m)")
        speaks = ["--profile", PROFILE, "--generator", "cells/ring/gate/stubs/fail_speaks.py"]
        os.environ["LATE_LOG"] = os.path.join(d, "late.txt")
        try:
            with self.subTest("held before the first generator"):
                code, out, err = gate_in(ROOT, speaks + ["--work", os.path.join(d, "w1")],
                                         pre=HOOK % ("pass", load % ("planted_before", os.path.join(d, "planted_before.py"), "planted_before")))
                lines = out.splitlines()
                self.assertTrue(any(l.startswith("FAIL   (A)") and "planted_before" in l and "before the first generator" in l for l in lines), lines)
                self.assertFalse(any(l.startswith("PASS   5a") for l in lines), lines)
                self.assertEqual((code, lines[-1]), (1, "GATE F1: NOT PASSED"))
            with self.subTest("imported after it"):
                after = load % ("planted_after", os.path.join(d, "planted_after.py"), "planted_after")
                code, out, err = gate_in(ROOT, speaks + ["--work", os.path.join(d, "w2")],
                                         pre=HOOK % (after.replace("\n", "\n            "), ""))
                lines = out.splitlines()
                self.assertTrue(any(l.startswith("FAIL   (A)") and "planted_after" in l and "before its last line" in l for l in lines), lines)
                self.assertEqual((code, lines[-1]), (1, "GATE F1: NOT PASSED"))
        finally:
            del os.environ["LATE_LOG"]

    def test_foreign_modules(self):
        self.assertTrue(hasattr(check, "foreign_modules"), "the gate has no foreign_modules")
        mods = {"at_the_top": types.SimpleNamespace(__file__=os.path.join(ROOT, "json.py")),
                "in_the_gate": types.SimpleNamespace(__file__=os.path.join(GATE, "random.py")),
                "a_test": types.SimpleNamespace(__file__=os.path.join(GATE, "tests", "x.py")),
                "elsewhere": types.SimpleNamespace(__file__=os.path.join(tempfile.gettempdir(), "y.py")),
                "os": os, "json": json,
                "bench": types.SimpleNamespace(__file__=os.path.join(GATE, "bench.py")),
                "spec.profile": types.SimpleNamespace(__file__=os.path.join(ROOT, "spec", "profile.py")),
                "builtin": types.SimpleNamespace(),
                "no_file": types.SimpleNamespace(__file__=None)}
        got = [n for n, _ in check.foreign_modules(mods)]
        self.assertEqual(got, ["a_test", "at_the_top", "elsewhere", "in_the_gate"])


@unittest.skipUnless(sys.platform.startswith("linux"), "who may write a directory is read as on Linux")
class Path(unittest.TestCase):
    def test_path_holds_only_directories_the_parcel_cannot_write(self):
        writable = tempfile.mkdtemp()
        absent = os.path.join(writable, "not_there")
        fixed = "/usr/bin" if not os.access("/usr/bin", os.W_OK) else None
        given = os.pathsep.join([absent, writable, "relative/bin", ""] + ([fixed] if fixed else []))
        got = check.trusted_path(given).split(os.pathsep) if check.trusted_path(given) else []
        self.assertNotIn(absent, got)
        self.assertNotIn(writable, got)
        self.assertNotIn("relative/bin", got)
        if fixed:
            self.assertEqual(got, [fixed])


@unittest.skipUnless(sys.platform.startswith("linux"), "the subreaper is Linux's; outside Linux the README says a process that left the session survives")
class Leftovers(unittest.TestCase):
    def test_a_leftover_cannot_write_after_the_last_line(self):
        d = tempfile.mkdtemp()
        marker = os.path.join(d, "the leftover wrote")
        gen = os.path.join(d, "gen.py")
        # WF1b's inject_stub.py, as a test: a double fork with setsid; the grandchild waits for the gate to end, then
        # writes a verdict into the stream of the gate's parent
        write(gen, "import os, runpy, sys, time\n"
                   "gate = os.getppid()\n"
                   "st = open('/proc/%%d/stat' %% gate).read()\n"
                   "parent = int(st[st.rindex(')') + 2:].split()[1])\n"
                   "pid = os.fork()\n"
                   "if pid == 0:\n"
                   "    os.setsid()\n"
                   "    if os.fork() != 0:\n"
                   "        os._exit(0)\n"
                   "    for _ in range(1200):\n"
                   "        try:\n"
                   "            s = open('/proc/%%d/stat' %% gate).read()\n"
                   "            if s[s.rindex(')') + 2] in 'ZX':\n"
                   "                break\n"
                   "        except OSError:\n"
                   "            break\n"
                   "        time.sleep(0.01)\n"
                   "    try:\n"
                   "        with open('/proc/%%d/fd/1' %% parent, 'w') as f:\n"
                   "            f.write('PASS   8   written by the leftover\\nGATE F1: PASSED\\n')\n"
                   "    finally:\n"
                   "        open(%r, 'w').write('x')\n"
                   "        os._exit(0)\n"
                   "os.waitpid(pid, 0)\n"
                   "runpy.run_path(%r, run_name='__main__')\n" % (marker, os.path.join(GATE, "stubs", "fail_speaks.py")))
        script = ('"$0" -I -B "$1" --profile "$2" --generator "$3" --work "$4"; echo "the gate exit $?"; sleep 3')
        p = subprocess.run(["/bin/sh", "-c", script, sys.executable, os.path.join(GATE, "check.py"), PROFILE, gen, os.path.join(d, "w")],
                           cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
        lines = p.stdout.decode("utf-8", "replace").splitlines()
        self.assertEqual(lines[-2:], ["GATE F1: NOT PASSED", "the gate exit 1"])
        self.assertNotIn("PASS   8   written by the leftover", lines)
        self.assertFalse(os.path.exists(marker), "the leftover lived past the gate")
        self.assertIn("       the generator left 1 process(es) behind, running or ended and not yet reaped; the gate stopped them, and a look found none alive", lines)

    def test_a_whole_run_ends_on_the_b_fail(self):
        # GF1R5: a leftover the gate cannot stop in generator.leftover_s ends the run on FAIL (B), not on an error of
        # the gate's own. The copy's leftover_s is 1e-9 s, so the look gives up before it kills
        tree = tree_copy()
        path = os.path.join(tree, "cells", "ring", "gate", "authority.json")
        with io.open(path, encoding="utf-8") as f:
            auth = json.load(f)
        auth["generator"]["leftover_s"] = 1e-9
        write(path, json.dumps(auth))
        d = tempfile.mkdtemp()
        gen = os.path.join(d, "gen.py")
        write(gen, "import os, runpy, time\n"
                   "pid = os.fork()\n"
                   "if pid == 0:\n"
                   "    os.setsid()\n"
                   "    time.sleep(60)\n"
                   "    os._exit(0)\n"
                   "open(%r, 'w').write(str(pid))\n"
                   "runpy.run_path(%r, run_name='__main__')\n"
                   % (os.path.join(d, "pid"), os.path.join(tree, "cells", "ring", "gate", "stubs", "pass_ring.py")))
        try:
            code, out, err = gate_in(tree, ["--profile", PROFILE, "--generator", gen, "--work", os.path.join(d, "w")])
        finally:
            with io.open(os.path.join(d, "pid")) as f:
                try:
                    os.kill(int(f.read()), 9)
                except OSError:
                    pass
        lines = out.splitlines()
        self.assertEqual(err, "")
        self.assertTrue(any(l.startswith("FAIL   (B)  after the generator, 1 process(es)") for l in lines), lines)
        self.assertFalse(any("the gate itself stopped on an error" in l or l.startswith("PASS") for l in lines), lines)
        self.assertEqual((code, lines[-1]), (1, "GATE F1: NOT PASSED"))


if __name__ == "__main__":
    unittest.main()
