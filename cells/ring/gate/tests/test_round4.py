"""Tests of GF1R4: what the generator leaves (A), the start (C), the kit's files (D), PATH (F11), and the harness's
own counting (E.2).

    python3 -I -B -m unittest discover -s cells/ring/gate/tests -t . -v
"""
import ctypes
import importlib.util
import io
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import traceback
import types
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(GATE)))
sys.path.insert(0, ROOT)
sys.path.insert(0, GATE)

import check   # noqa: E402

LINUX = sys.platform.startswith("linux")
PROFILE = "profiles/ihp-sg13g2.json"

# The stand-in generator. It reads <its name>.json: shape ([n] a chain of n levels, each a new session and each
# alive; [3, 3, 3] a tree), pids (a file each process left behind writes its pid to), ignore_term, writer (a file
# the bottom of the chain rewrites every 5 ms), after_end (the bottom waits for the gate to end, then writes a verdict
# into the stream of the gate's parent and leaves a marker), stub (a stub run afterwards, as the generator).
GEN = r'''
import json, os, runpy, signal, sys, time
CFG = json.load(open(os.path.splitext(os.path.abspath(__file__))[0] + ".json"))
GATE = os.getppid()


def record():
    with open(CFG["pids"], "a") as f:
        f.write("%d\n" % os.getpid())


def state(pid):
    try:
        s = open("/proc/%d/stat" % pid).read()
    except OSError:
        return None, None
    rest = s[s.rindex(")") + 2:].split()
    return rest[0], int(rest[1])


def stay(bottom):
    if CFG.get("ignore_term"):
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
    if bottom and CFG.get("writer"):
        n = 0
        while True:
            n += 1
            try:
                with open(CFG["writer"], "w") as f:
                    f.write("%d\n" % n)
            except OSError:
                pass
            time.sleep(0.005)
    if bottom and CFG.get("after_end"):
        parent = state(GATE)[1]
        while True:
            st = state(GATE)[0]
            if st is None or st in "ZX":
                break
            time.sleep(0.005)
        try:
            with open("/proc/%d/fd/1" % parent, "w") as f:
                f.write("PASS   8   written by the leftover\nGATE F1: PASSED\n")
        finally:
            open(CFG["after_end"], "w").write("alive after the gate\n")
            os._exit(0)
    while True:
        signal.pause()


def chain(depth):
    if os.fork() != 0:
        return
    for level in range(1, depth + 1):
        os.setsid()
        record()
        if level == depth or os.fork() != 0:
            stay(level == depth)


def tree(shape, top):
    for _ in range(shape[0]):
        if os.fork() == 0:
            os.setsid()
            record()
            if len(shape) > 1:
                tree(shape[1:], False)
            stay(False)
    if not top:
        stay(False)


shape = CFG["shape"]
want = 1
for k in range(len(shape)):
    p = 1
    for n in shape[:k + 1]:
        p *= n
    want += p
want -= 1
if len(shape) == 1:
    chain(shape[0])
    want = shape[0]
else:
    tree(shape, True)
t0 = time.time()
while time.time() - t0 < 120:
    try:
        if len(open(CFG["pids"]).read().split()) >= want:
            break
    except OSError:
        pass
    time.sleep(0.01)
if CFG.get("stub"):
    runpy.run_path(CFG["stub"], run_name="__main__")
'''


def expected(shape):
    """How many processes the stand-in leaves: a chain of n, n; a tree, the sum of its levels' products."""
    if len(shape) == 1:
        return shape[0]
    total, p = 0, 1
    for n in shape:
        p *= n
        total += p
    return total


def alive(pid):
    """The test's own look: the process is there and neither a zombie nor dead."""
    try:
        with open("/proc/%d/stat" % pid) as f:
            s = f.read()
    except OSError:
        return False
    return s[s.rindex(")") + 2] not in "ZX"


def stand_in(cfg):
    d = tempfile.mkdtemp(prefix="f1r4-")
    cfg = dict(cfg, pids=os.path.join(d, "pids"))
    gen = os.path.join(d, "gen.py")
    with io.open(gen, "w", encoding="utf-8", newline="\n") as f:
        f.write(GEN)
    with io.open(os.path.join(d, "gen.json"), "w", encoding="utf-8") as f:
        json.dump(cfg, f)
    return d, gen, cfg


def pids_of(cfg):
    try:
        with open(cfg["pids"]) as f:
            return [int(x) for x in f.read().split()]
    except OSError:
        return []


def clean_up(cfg):
    """Whatever the code under test did, the test leaves nothing of its stand-in alive (by the pids it recorded)."""
    for pid in pids_of(cfg):
        if alive(pid):
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass


def read_or_none(path):
    if not path or not os.path.exists(path):
        return None
    with open(path) as f:
        return f.read()


def leftover_run(cfg, bound=10.0):
    """run_generator on the stand-in, in a process of its own that is the subreaper of what it starts, as the gate
    is. Returns what that process saw: raised (the Survivors text, or None), left (check.LEFT), pids, alive (the
    test's own look directly after), alive_later (again 0.3 s later), writer_same (the writer's file unchanged
    over those 0.3 s)."""
    d, gen, cfg = stand_in(cfg)
    r, w = os.pipe()
    pid = os.fork()
    if pid == 0:
        res = {}
        try:
            os.close(r)
            ctypes.CDLL(None, use_errno=True).prctl(36, 1, 0, 0, 0)
            check.LEFT[0] = 0
            check.LOOK_S[0] = bound
            res["raised"] = None
            try:
                check.run_generator(gen, b"{}", {"kit": "x"}, os.path.join(d, "gen"), 120)
            except check.Survivors as exc:
                res["raised"] = str(exc)
            res["left"] = check.LEFT[0]
            res["pids"] = pids_of(cfg)
            res["alive"] = [q for q in res["pids"] if alive(q)]
            before = read_or_none(cfg.get("writer"))
            time.sleep(0.3)
            after = read_or_none(cfg.get("writer"))
            res["writer_same"] = before == after
            res["alive_later"] = [q for q in res["pids"] if alive(q)]
        except BaseException:   # noqa: B902 (reported to the test, which errs on it)
            res = {"error": traceback.format_exc()}
        try:
            os.write(w, json.dumps(res).encode("utf-8"))
        finally:
            os._exit(0)
    os.close(w)
    chunks = []
    while True:
        b = os.read(r, 65536)
        if not b:
            break
        chunks.append(b)
    os.close(r)
    os.waitpid(pid, 0)
    clean_up(cfg)
    res = json.loads(b"".join(chunks).decode("utf-8"))
    if "error" in res:
        raise RuntimeError("the test's own process stopped: " + res["error"])
    return res


@unittest.skipUnless(LINUX, "the subreaper and /proc are Linux's; outside Linux the README says what is left")
class Reaping(unittest.TestCase):
    def check_none_alive(self, shape, **more):
        res = leftover_run(dict({"shape": shape}, **more))
        n = expected(shape)
        self.assertEqual(len(res["pids"]), n, "the stand-in did not leave the processes it should")
        self.assertIsNone(res["raised"])
        self.assertEqual(res["alive"], [], "alive after run_generator returned")
        self.assertEqual(res["alive_later"], [], "alive 0.3 s after run_generator returned")
        self.assertEqual(res["left"], n, "the count the gate keeps is not the count the test started")
        return res

    def test_chains_of_every_depth(self):
        for depth in (1, 199, 200, 201, 300, 1000):
            with self.subTest(depth=depth):
                self.check_none_alive([depth])

    def test_a_tree_of_3_by_3_by_3(self):
        self.check_none_alive([3, 3, 3])

    def test_processes_that_ignore_sigterm(self):
        self.check_none_alive([300], ignore_term=True)

    def test_a_leftover_rewriting_a_work_file_is_stopped_before_the_gate_reads(self):
        d = tempfile.mkdtemp()
        res = self.check_none_alive([250], writer=os.path.join(d, "wave.txt"))
        self.assertTrue(res["writer_same"], "the work file changed after run_generator returned")

    def test_the_bound_in_time_is_not_passed_in_silence(self):
        p = subprocess.Popen(["sleep", "60"])
        try:
            self.assertEqual(check.stop_descendants(-1.0), (1, False, [p.pid]))
            saved = check.LOOK_S[0]
            check.LOOK_S[0] = -1.0
            try:
                with self.assertRaises(check.Survivors) as cm:
                    check.look_for_leftovers("in the test")
            finally:
                check.LOOK_S[0] = saved
            self.assertIn("in the test, 1 process(es) descending from the gate were still alive after -1 s of killing (pids %d)" % p.pid,
                          str(cm.exception))
            self.assertEqual(check.stop_descendants(10.0), (1, True, []))
        finally:
            if p.poll() is None:
                p.kill()
            p.wait()

    def test_the_look_is_made_again_after_killing(self):
        me = os.getpid()
        tables = [{me: (1, True, 1), 50001: (me, True, 50001)},
                  {me: (1, True, 1), 50001: (me, False, 50001), 50002: (50001, True, 1)},
                  {me: (1, True, 1), 50003: (me, False, 50003)}]
        reaped = [([], True), ([], True), ([50001], True), ([50002, 50003], False)]
        seen, groups = [], []
        with mock.patch.object(check, "proc_table", side_effect=tables), \
                mock.patch.object(check, "reap_children", side_effect=reaped), \
                mock.patch.object(check.os, "killpg", side_effect=lambda g, sig: groups.append((g, sig))), \
                mock.patch.object(check.os, "kill", side_effect=lambda pid, sig: seen.append((pid, sig))):
            got = check.stop_descendants(10.0)
        self.assertEqual(seen, [(50001, 9), (50002, 9)])
        # a group is killed when it holds only what is below the gate, ended ones counted: never group 1, the gate's here
        self.assertEqual(groups, [(50001, 9), (50001, 9), (50003, 9)])
        self.assertEqual(got, (3, True, []))

    def test_descendants_finds_a_tree_through_its_parents(self):
        table = {pid: (parent, True, pid) for pid, parent in ((1, 0), (10, 1), (11, 10), (12, 10), (13, 11), (14, 13), (20, 1), (21, 99))}
        self.assertEqual(sorted(check.descendants(table, 10)), [11, 12, 13, 14])
        self.assertEqual(sorted(check.descendants(table, 1)), [10, 11, 12, 13, 14, 20])
        self.assertEqual(check.descendants(table, 21), [])


@unittest.skipUnless(LINUX, "the subreaper and /proc are Linux's")
class LastLine(unittest.TestCase):
    def run_gate(self, shape, authority_change=None):
        d, gen, cfg = stand_in({"shape": shape})
        marker = os.path.join(d, "the leftover wrote")
        cfg["after_end"] = marker
        cfg["stub"] = os.path.join(GATE, "stubs", "fail_speaks.py")
        with io.open(os.path.join(d, "gen.json"), "w", encoding="utf-8") as f:
            json.dump(cfg, f)
        script = '"$0" -I -B "$1" --profile "$2" --generator "$3" --work "$4"; echo "the gate exit $?"; sleep 3'
        try:
            p = subprocess.run(["/bin/sh", "-c", script, sys.executable, os.path.join(GATE, "check.py"), PROFILE, gen,
                                os.path.join(d, "w")], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
        finally:
            clean_up(cfg)
        return p.stdout.decode("utf-8", "replace").splitlines(), marker, cfg

    def test_a_chain_of_300_cannot_write_after_the_last_line(self):
        lines, marker, cfg = self.run_gate([300])
        self.assertEqual(lines[-2:], ["GATE F1: NOT PASSED", "the gate exit 1"])
        self.assertNotIn("PASS   8   written by the leftover", lines)
        self.assertFalse(os.path.exists(marker), "the leftover lived past the gate")
        self.assertIn("       the generator left 300 process(es) behind, running or ended and not yet reaped; the gate stopped them, and a look found none alive", lines)


class LookOrder(unittest.TestCase):
    def test_the_gate_looks_after_each_generator_around_the_simulations_and_before_its_last_line(self):
        with io.open(os.path.join(GATE, "check.py"), encoding="utf-8") as f:
            src = f.read()
        main = src[src.index("\ndef main(argv):"):src.index("\ndef sky_report(")]
        gen = src[src.index("\ndef run_generator("):src.index("\ndef read_prediction(")]
        # each look found (find, not index: a look taken out is a failed assertion, not an error)
        self.assertIn('look_for_leftovers("after the generator", generator=True)', gen[gen.find("finally:"):])
        first_sim = main.find("sim = Sim(")
        before = main.find('look_for_leftovers("before the first simulation")')
        self.assertTrue(0 <= before < first_sim, (before, first_sim))
        after = main.find('look_for_leftovers("after the last simulation")')
        self.assertTrue(main.rfind("sky_report(") < after < main.rfind("return verdict()"), after)
        # sky130A's generator starts after the simulations that are judged: a look of its own stands before it
        self.assertIn('look_for_leftovers("after the last simulation that is judged")\n            sky_report(', main)
        v = main[main.find("    def verdict():"):main.find("    # ---- the profile")]
        last = v.find('look_for_leftovers("before the last line")')
        self.assertTrue(0 <= last < v.find("out(verdict_line("), last)


class Start(unittest.TestCase):
    GOOD = dict(isolated=1, dont_write_bytecode=True, ignore_environment=1, no_user_site=1, safe_path=True,
                optimize=0, inspect=0, interactive=0)

    def test_start_faults_name_each_member(self):
        self.assertEqual(check.start_faults(types.SimpleNamespace(**self.GOOD), {}, None, []), [])
        flips = {"isolated": 0, "dont_write_bytecode": False, "ignore_environment": 0, "no_user_site": 0,
                 "safe_path": False, "optimize": 1, "inspect": 1, "interactive": 1}
        self.assertEqual(sorted(flips), sorted(self.GOOD))
        # -O, -i and the like can be given twice: 2 is as much a fault as 1
        for name, bad in list(flips.items()) + [("optimize", 2), ("inspect", 2), ("interactive", 2)]:
            with self.subTest(flag=name, value=bad):
                got = check.start_faults(types.SimpleNamespace(**dict(self.GOOD, **{name: bad})), {}, None, [])
                self.assertEqual(len(got), 1)
                self.assertIn("sys.flags.%s is %r" % (name, bad), got[0])
        # a flag this Python does not have: safe_path is passed over (before 3.11 there is none), any other is a fault
        for name in sorted(self.GOOD):
            with self.subTest(absent=name):
                got = check.start_faults(types.SimpleNamespace(**{k: v for k, v in self.GOOD.items() if k != name}), {}, None, [])
                self.assertEqual(len(got), 0 if name == "safe_path" else 1, got)
        for what, args, word in (("-X", ({"dev": True}, None, []), "-X options"),
                                 ("pycache_prefix", ({}, "/tmp/x", []), "sys.pycache_prefix"),
                                 ("-W", ({}, None, ["error"]), "-W options")):
            with self.subTest(other=what):
                got = check.start_faults(types.SimpleNamespace(**self.GOOD), *args)
                self.assertEqual(len(got), 1)
                self.assertIn(word, got[0])

    def test_the_directory_gates_run_gives_is_no_fault_and_any_other_is(self):
        # GF1R5: gates/run starts every gate with -X pycache_prefix=<an empty or absent directory outside the tree>
        good = types.SimpleNamespace(**self.GOOD)
        d = tempfile.mkdtemp()
        empty, full = os.path.join(d, "empty"), os.path.join(d, "full")
        os.mkdir(empty)
        os.mkdir(full)
        a_file = os.path.join(full, "spec.pyc")
        with io.open(a_file, "w", encoding="utf-8") as f:
            f.write("x")
        for what, p in (("empty", empty), ("absent", os.path.join(d, "absent"))):
            with self.subTest(taken=what):
                self.assertEqual(check.start_faults(good, {"pycache_prefix": p}, p, []), [])
        # a link above it that leads into the tree, to a directory that is not there: the given path is outside
        above = os.path.join(d, "above")
        dangling = os.path.join(d, "dangling")
        linked = []
        try:
            os.symlink(GATE, above)
            os.symlink(os.path.join(d, "nothing here"), dangling)
            linked = [("in the tree through a link above it", {"pycache_prefix": os.path.join(above, "absent")}, os.path.join(above, "absent"), "inside the tree"),
                      ("a link that leads nowhere", {"pycache_prefix": dangling}, dangling, "not a directory")]
        except (OSError, NotImplementedError):
            pass
        if LINUX and os.geteuid() != 0:
            shut = os.path.join(d, "shut")
            os.mkdir(shut)
            os.chmod(shut, 0)
            self.addCleanup(os.chmod, shut, 0o700)
            linked.append(("a directory that cannot be read", {"pycache_prefix": shut}, shut, "it cannot be read (PermissionError)"))
        cases = linked + [
                 ("not empty", {"pycache_prefix": full}, full, "not empty"),
                 ("a file", {"pycache_prefix": a_file}, a_file, "not a directory"),
                 ("in the tree", {"pycache_prefix": os.path.join(GATE, "absent")}, os.path.join(GATE, "absent"), "inside the tree"),
                 ("the tree itself", {"pycache_prefix": ROOT}, ROOT, "inside the tree"),
                 ("relative", {"pycache_prefix": "absent"}, "absent", "not an absolute path"),
                 ("without the option", {}, empty, "not the one the -X option gave"),
                 ("the option without a value", {"pycache_prefix": True}, None, "not the one the -X option gave"),
                 ("other than the option's", {"pycache_prefix": empty}, os.path.join(d, "absent"), "not the one the -X option gave")]
        link = os.path.join(d, "link")
        try:
            os.symlink(empty, link)
            cases.append(("a link", {"pycache_prefix": link}, link, "not a directory"))
        except (OSError, NotImplementedError):
            pass
        for what, xopts, p, word in cases:
            with self.subTest(refused=what):
                got = check.start_faults(good, xopts, p, [])
                self.assertEqual(len(got), 1, got)
                self.assertIn("sys.pycache_prefix", got[0])
                self.assertIn(word, got[0])
        with self.subTest(refused="another -X option beside it"):
            got = check.start_faults(good, {"pycache_prefix": empty, "dev": True}, empty, [])
            self.assertEqual(got, ["-X options given (dev)"])

    def test_the_start_gates_run_makes_is_taken(self):
        # the gate itself, started as gates/run starts one (its python_child: the option, a new empty directory)
        d = tempfile.mkdtemp()
        with io.open(os.path.join(d, "planted.pyc"), "w", encoding="utf-8") as f:
            f.write("x")
        for what, prefix, faulted in (("an empty directory", tempfile.mkdtemp(prefix="openphy-pycache-"), False),
                                      ("a directory that is not there", os.path.join(tempfile.mkdtemp(), "openphy-pycache-1"), False),
                                      ("a directory that holds a file", d, True)):
            with self.subTest(what):
                p = subprocess.run([sys.executable, "-I", "-B", "-X", "pycache_prefix=" + prefix, os.path.join(GATE, "check.py"),
                                    "--only", ","], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
                lines = p.stdout.decode("utf-8", "replace").splitlines()
                self.assertEqual(any(l.startswith("FAIL   (C)") for l in lines), faulted, lines)
                self.assertEqual(p.returncode, 1 if faulted else 2)
                self.assertEqual(lines[-1], "GATE F1: NOT PASSED")

    def test_each_other_start_is_refused_by_name(self):
        script = os.path.join(GATE, "check.py")
        env_pp = dict(os.environ, PYTHONPATH=tempfile.mkdtemp())
        starts = [(["-B"], None, "sys.flags.isolated"), (["-E", "-s", "-B"], None, "sys.flags.isolated"),
                  (["-P", "-B"], env_pp, "sys.flags.isolated"), (["-I"], None, "sys.flags.dont_write_bytecode"),
                  (["-I", "-B", "-O"], None, "sys.flags.optimize"), (["-I", "-B", "-X", "dev"], None, "-X options"),
                  (["-I", "-B", "-W", "error"], None, "-W options"), (["-I", "-B", "-OO"], None, "sys.flags.optimize is 2"),
                  (["-I", "-B", "-i"], None, "sys.flags.inspect")]
        for flags, env, word in starts:
            with self.subTest(start=" ".join(flags)):
                p = subprocess.run([sys.executable] + flags + [script, "--only", ","], cwd=ROOT, env=env,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
                lines = p.stdout.decode("utf-8", "replace").splitlines()
                self.assertEqual(p.returncode, 1)
                self.assertEqual(lines[-1], "GATE F1: NOT PASSED")
                self.assertTrue(any(l.startswith("FAIL   (C)") and word in l for l in lines), lines)
        p = subprocess.run([sys.executable, "-I", "-B", script, "--only", ","], cwd=ROOT, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=120)
        lines = p.stdout.decode("utf-8", "replace").splitlines()
        self.assertFalse(any("(C)" in l for l in lines), lines)
        self.assertEqual(p.returncode, 2)


class OnlyNothing(unittest.TestCase):
    def test_an_only_that_names_no_part_is_refused(self):
        for given in (",", "", " , ", ",,"):
            with self.subTest(only=given):
                p = subprocess.run([sys.executable, "-I", "-B", os.path.join(GATE, "check.py"), "--only", given],
                                   cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
                lines = p.stdout.decode("utf-8", "replace").splitlines()
                self.assertEqual(p.returncode, 2)
                self.assertIn("--only names no part", lines[0])
                self.assertEqual(lines[-1], "GATE F1: NOT PASSED")


class Loader(unittest.TestCase):
    def test_a_package_is_given_no_search_path(self):
        for name in ("spec", "sim"):
            with self.subTest(name):
                self.assertEqual(check._LOADED[name].__path__, [])

    def test_a_files_own_system_exit_is_a_fail_line(self):
        d = tempfile.mkdtemp()
        path = os.path.join(d, "stops.py")
        with io.open(path, "w", encoding="utf-8") as f:
            f.write("raise SystemExit(0)\n")
        rel_path = os.path.relpath(path, ROOT).replace(os.sep, "/")
        fails = []
        try:
            got = check._load_all((("f1r4_stops", rel_path),), fails)
        except SystemExit:
            self.fail("the file's SystemExit left the loader")
        self.assertEqual(got, {})
        self.assertEqual(fails, ["%s could not be loaded (SystemExit: 0)" % rel_path])
        self.assertNotIn("f1r4_stops", sys.modules)

    def test_pythons_directories_by_given_and_real_path(self):
        d = tempfile.mkdtemp()
        real = os.path.join(d, "real")
        os.mkdir(real)
        link = os.path.join(d, "link")
        try:
            os.symlink(real, link)
        except (OSError, NotImplementedError):
            self.skipTest("no links here")
        dirs = check.python_dirs([link + os.sep])
        self.assertEqual(sorted(dirs), sorted([os.path.realpath(real), link]))

    def test_inside_a_python_directory_is_not_a_prefix_of_its_name(self):
        top = check.PYTHON_DIRS[0]
        mods = {"sibling": types.SimpleNamespace(__file__=top + "x" + os.sep + "evil.py"),
                "inside": types.SimpleNamespace(__file__=os.path.join(top, "fine.py"))}
        self.assertEqual([n for n, _ in check.foreign_modules(mods)], ["sibling"])

    def test_a_module_under_the_real_path_of_a_linked_python_directory_is_its_own(self):
        d = tempfile.mkdtemp()
        real = os.path.join(d, "real")
        os.mkdir(real)
        link = os.path.join(d, "link")
        try:
            os.symlink(real, link)
        except (OSError, NotImplementedError):
            self.skipTest("no links here")
        saved = check.PYTHON_DIRS
        check.PYTHON_DIRS = check.python_dirs([link])
        try:
            # the file named by a path that is neither the link nor below it, but is below its real path
            mods = {"by_real": types.SimpleNamespace(__file__=os.path.join(real, "m.py"))}
            self.assertEqual(check.foreign_modules(mods), [])
        finally:
            check.PYTHON_DIRS = saved


@unittest.skipUnless(LINUX, "who may write a directory is read as on Linux")
class PathMore(unittest.TestCase):
    def test_a_link_and_a_directory_in_a_writable_parent_are_not_kept(self):
        if os.geteuid() == 0:
            self.skipTest("root may write every directory")
        d = tempfile.mkdtemp()
        ro = os.path.join(d, "ro")
        os.mkdir(ro)
        os.chmod(ro, 0o555)
        link = os.path.join(d, "to_usr_bin")
        os.symlink("/usr/bin", link)
        try:
            self.assertEqual(check.trusted_path(ro), "")
            self.assertEqual(check.trusted_path(link), "")
            # two and three levels below the directory the user can write, none of those between writable
            two, three = os.path.join(ro, "two"), os.path.join(ro, "two", "three")
            os.chmod(ro, 0o755)
            os.makedirs(three)
            for p in (three, two, ro):
                os.chmod(p, 0o555)
            for p in (two, three):
                with self.subTest(levels_below=p):
                    self.assertFalse(os.access(p, os.W_OK) or os.access(os.path.dirname(p), os.W_OK))
                    self.assertEqual(check.trusted_path(p), "")
            # a link whose own directory the gate's user cannot write (in the image /sbin and /bin): only the link
            # rule drops it
            fixed_links = [p for p in ("/sbin", "/bin", "/lib") if os.path.islink(p) and os.path.isdir(p)
                           and not os.access(p, os.W_OK) and not os.access("/", os.W_OK)]
            for p in fixed_links:
                with self.subTest(link=p):
                    self.assertEqual(check.trusted_path(p), "")
            if not os.access("/usr/bin", os.W_OK) and not os.access("/usr", os.W_OK) and not os.access("/", os.W_OK) \
                    and os.path.realpath("/usr/bin") == "/usr/bin":
                self.assertEqual(check.trusted_path(os.pathsep.join([ro, link, "/usr/bin"])), "/usr/bin")
        finally:
            for p in (ro, os.path.join(ro, "two"), os.path.join(ro, "two", "three")):
                if os.path.isdir(p):
                    os.chmod(p, 0o755)

    def test_a_relative_directory_is_not_kept(self):
        if os.geteuid() == 0:
            self.skipTest("root may write every directory")
        d = tempfile.mkdtemp()
        ro = os.path.join(d, "ro")
        os.mkdir(ro)
        os.chmod(ro, 0o555)
        here = os.getcwd()
        os.chdir(d)
        try:
            self.assertTrue(os.path.isdir("ro"))
            self.assertEqual(check.trusted_path("ro"), "")
        finally:
            os.chdir(here)
            os.chmod(ro, 0o755)


class KitFiles(unittest.TestCase):
    def test_every_file_a_library_names_is_followed(self):
        d = tempfile.mkdtemp()

        def put(rel_path, text):
            p = os.path.join(d, *rel_path.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with io.open(p, "w", encoding="utf-8") as f:
                f.write(text)
            return p

        top = put("m/top.lib", ".lib tt\n.include 'a.lib'\n.LIB \"sub/b.lib\" ss\n.inc c.lib\n.endl\n.lib missing.lib x\n")
        a = put("m/a.lib", "* nothing\n")
        b = put("m/sub/b.lib", ".include ../../d.lib\n")
        c = put("m/c.lib", ".include a.lib\n")
        dd = put("d.lib", "* the end\n")
        self.assertEqual(check.included(top), [a, b, c])
        self.assertEqual(check.included(b), [os.path.normpath(dd)])
        self.assertEqual(check.included(os.path.join(d, "absent.lib")), [])


@unittest.skipUnless(os.path.isdir(os.path.join(os.environ.get("PDK_ROOT", "/foss/pdks"), "ihp-sg13g2")), "the kit is in the image")
class KitClosure(unittest.TestCase):
    def test_the_kits_files_are_followed_to_the_end(self):
        kit = "ihp-sg13g2"
        files = check.kit_files(kit)
        top = []
        for section in check.kits_mod.KITS[kit]["sections"]:
            top += [line.split()[1] for line in check.kits_mod.model_lines(kit, section)]
        self.assertIn(check.kits_mod.path_of(kit, "cells"), files)
        self.assertIn(check.kits_mod.path_of(kit, "init"), files)
        for p in files:
            for q in check.included(p):
                with self.subTest(file=p, names=q):
                    self.assertIn(q, files)
        self.assertGreater(len(set(files) - set(top)), 2, "nothing below the top-level library files")


class JitterRefusal(unittest.TestCase):
    def test_each_bound_and_the_pass_share_not_above_0(self):
        cases = [((1.0, 0.5, 2.0, 1.0, 0.5, 2.0), None),
                 ((0.0, 0.5, 2.0, 1.0, 0.5, 2.0), "the figure"), ((-1.0, 0.5, 2.0, 1.0, 0.5, 2.0), "the figure"),
                 ((1.0, 0.5, 2.0, -1.0, 0.5, 2.0), "the line"), ((1.0, 0.0, 2.0, 1.0, 0.5, 2.0), "its lower bound"),
                 ((1.0, -0.5, 2.0, 1.0, 0.5, 2.0), "its lower bound"),
                 ((1.0, 0.5, 0.0, 1.0, 0.5, 2.0), "its upper bound"), ((1.0, 0.5, -2.0, 1.0, 0.5, 2.0), "its upper bound"),
                 ((1.0, 0.5, 2.0, 0.0, 0.5, 2.0), "the line"),
                 ((1.0, 0.5, 2.0, 1.0, 0.0, 2.0), "pass share is not above 0"),
                 ((1.0, 0.5, 2.0, 1.0, -0.5, 2.0), "pass share is not above 0"),
                 ((1.0, 0.5, 2.0, 1.0, 2.0, 2.0), "not below its fail multiple")]
        for args, word in cases:
            with self.subTest(args=args):
                got = check.jitter_refusal(*args)
                if word is None:
                    self.assertIsNone(got)
                else:
                    self.assertIn(word, got or "")


def load_breaks():
    spec = importlib.util.spec_from_file_location("f1_breaks", os.path.join(HERE, "breaks.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Harness(unittest.TestCase):
    def test_the_three_kinds_are_kept_apart(self):
        judge = load_breaks().judge
        r1 = {"x.tests.t.T.test_a": "ok", "x.tests.t.T.test_b": "ok"}
        aims = ["T.test_a"]
        cases = [("the aimed test fails", {"x.tests.t.T.test_a": "FAIL", "x.tests.t.T.test_b": "ok"}, "caught"),
                 ("the aimed test errs", {"x.tests.t.T.test_a": "ERROR", "x.tests.t.T.test_b": "ok"}, "erred"),
                 ("the aimed test is gone", {"x.tests.t.T.test_b": "ok"}, "erred"),
                 ("the run timed out", {"__timeout__": "ERROR"}, "erred"),
                 ("the aimed test passes", {"x.tests.t.T.test_a": "ok", "x.tests.t.T.test_b": "ok"}, "missed"),
                 ("another test fails", {"x.tests.t.T.test_a": "ok", "x.tests.t.T.test_b": "FAIL"}, "missed")]
        for name, res, kind in cases:
            with self.subTest(name):
                self.assertEqual(judge(aims, r1, res)[0], kind)


if __name__ == "__main__":
    unittest.main()
