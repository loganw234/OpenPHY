"""Tests of sim/spice.py's reading of a simulator's log, and of how it finds and starts the simulator. No simulator
is needed: the simulator is a file this test makes. Which directories the user "can write" is, in most of these, a
list the test gives (spice.can_write replaced); the tests of can_write itself use the real file system and need a
POSIX system and a user who is not root (the image's uid 1000), and are skipped elsewhere.

    python -I -m unittest discover -s tests -t . -p "test_sim.py"
"""
import hashlib
import io
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from sim import spice

LOG = ("Doing analysis at TEMP = 125.000000 and TNOM = 27.000000\n"
       "\n"
       "  Measurements for Transient Analysis\n"
       "\n"
       "tpd                 =  9.668000e-11 targ=  1.2e-09 trig=  1.1e-09\n"
       "t2                  =  1.375100e-10\n")


class Measures(unittest.TestCase):
    def test_a_measurement_asked_for_is_read(self):
        m = spice.measures_of(LOG, ["tpd", "T2"], "a run", "build/sim/x")
        self.assertEqual(m["tpd"], 9.668e-11)
        self.assertEqual(m["t2"], 1.3751e-10)

    def test_a_missing_measurement_is_refused_by_name(self):
        with self.assertRaises(spice.SpiceError) as c:
            spice.measures_of(LOG, ["tpd", "t3"], "a run", "build/sim/x")
        self.assertIn("no measurement named t3", str(c.exception))
        self.assertNotIn("tpd,", str(c.exception).splitlines()[0])

    def test_a_measurement_printed_twice_is_refused_by_name_and_the_last_is_not_kept(self):
        """What a `run` inside a .control block does under -b: every .meas line comes twice. The second need not
        equal the first, and until 2026-12-09 it was the one kept."""
        twice = LOG + "tpd                 =  1.000000e-12\n"
        with self.assertRaises(spice.SpiceError) as c:
            spice.measures_of(twice, ["tpd", "t2"], "a run", "build/sim/x")
        first = str(c.exception).splitlines()[0]
        self.assertIn("measured more than once: tpd", first)
        self.assertNotIn("t2", first)

    def test_a_name_nobody_asked_for_may_repeat(self):
        """The log has other lines of this form (the simulator's own); only what the caller needs is held to once."""
        noisy = LOG + "t2                  =  5.0e-10\n"
        self.assertEqual(spice.measures_of(noisy, ["tpd"], "a run", "build/sim/x")["tpd"], 9.668e-11)

    def test_a_line_of_a_measurements_form_that_holds_no_number_is_no_measurement(self):
        """SP1e: 'tpd = 1.2.3' is not a measurement: alone it leaves tpd missing (refused by name,
        not an IndexError); beside a real one it is not counted as a second."""
        for log in ("tpd = 1.2.3\n", "tpd = .\n", "tpd = 1..2\n"):
            try:
                spice.measures_of(log, ["tpd"], "a run", "build/sim/x")
            except Exception as exc:           # anything but SpiceError is a failure of this test, not an error
                self.assertIsInstance(exc, spice.SpiceError, repr(exc))
                self.assertIn("no measurement named tpd", str(exc))
            else:
                self.fail("not refused: %r" % log)
        self.assertEqual(spice.measures_of("tpd = 1.2.3\n" + LOG, ["tpd"], "a run", "build/sim/x")["tpd"], 9.668e-11)


POSIX = os.name == "posix"


class Place(object):
    """A made-up file system under a fresh directory. Not writable (the base too): ro/ with a simulator in it, ro2/
    with a file of the simulator's name that cannot be run, rwe/sub/, and a plain file named file. Writable: rw/
    (with a simulator in it) and rwe/ (empty). linkrw and linke are links to rw/ and rwe/; absent/ is not there.
    Which paths are writable is the set `writable`. In path(), a name starting with @ is taken as written."""

    def __init__(self):
        self.base = os.path.realpath(tempfile.mkdtemp(prefix="openphy-sp1-"))
        for d in ("ro", "ro2", "rw", "rwe", os.path.join("rwe", "sub")):
            os.makedirs(self.p(d))
        for f in (os.path.join("ro", spice.NAME), os.path.join("rw", spice.NAME)):
            with open(self.p(f), "w") as fh:
                fh.write("#!/bin/sh\nexit 0\n")
            os.chmod(self.p(f), 0o755)
        with open(self.p("file"), "w") as fh:
            fh.write("not a directory\n")
        with open(self.p(os.path.join("ro2", spice.NAME)), "w") as fh:
            fh.write("not executable\n")
        os.chmod(self.p(os.path.join("ro2", spice.NAME)), 0o644)
        os.symlink(self.p("rw"), self.p("linkrw"))
        os.symlink(self.p("rwe"), self.p("linke"))
        os.symlink(self.p("ro"), self.p("rwe/linkro"))         # a link in a writable directory to one that is not
        os.makedirs(self.p(os.path.join("dn", spice.NAME)))    # a directory of the simulator's name (SP1d)
        self.writable = {self.p("rw"), self.p("rwe")}

    def p(self, rel):
        return os.path.join(self.base, rel)

    def path(self, *rels):
        return os.pathsep.join(r[1:] if r.startswith("@") else self.p(r) for r in rels)

    def can_write(self, path):
        return path in self.writable

    def close(self):
        shutil.rmtree(self.base, ignore_errors=True)


@unittest.skipUnless(POSIX, "needs links and execute bits (the image)")
class Simulator(unittest.TestCase):
    """spice.simulator: each refusal, and each bound on both sides. The list of conditions it has, in its order:
    none found; the file or a directory above it writable; an entry ahead not absolute, not there, not a directory,
    writable or under a writable directory (entry_fault); LD_PRELOAD set; an LD_LIBRARY_PATH entry not absolute or
    writable; and the PATH it gives the child."""

    def setUp(self):
        self.place = Place()
        patch = mock.patch.object(spice, "can_write", side_effect=self.place.can_write)
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(self.place.close)

    def found(self, *rels):
        return spice.find(spice.NAME, self.place.path(*rels))

    def refusal(self, words, *rels, **environ):
        """simulator() with SIMULATOR found on the PATH rels: it must raise SpiceError, holding words."""
        with mock.patch.object(spice, "SIMULATOR", self.found(*rels)):
            try:
                spice.simulator(dict(environ))
            except Exception as exc:          # anything but SpiceError is a failure of this test, not an error
                self.assertIsInstance(exc, spice.SpiceError, repr(exc))
                self.assertIn(words, str(exc))
                return str(exc)
            self.fail("not refused: %s" % (rels,))

    def allowed(self, *rels, **environ):
        with mock.patch.object(spice, "SIMULATOR", self.found(*rels)):
            try:
                return spice.simulator(dict(environ))
            except Exception as exc:
                self.fail("refused: %r" % exc)

    def test_found_in_an_entry_that_exists_and_cannot_be_written_it_is_allowed_by_its_absolute_path(self):
        program, env = self.allowed("ro", "ro2")
        self.assertEqual(program, self.place.p(os.path.join("ro", spice.NAME)))
        self.assertEqual(env["PATH"], self.place.path("ro", "ro2"))

    def test_none_found_is_refused_by_name(self):
        with mock.patch.object(spice, "SIMULATOR", None):
            try:
                spice.simulator({})
            except Exception as exc:
                self.assertIsInstance(exc, spice.SpiceError, repr(exc))
                self.assertEqual(str(exc), "no simulator: ngspice was not on the PATH when sim/spice.py was loaded")
                return
            self.fail("not refused")

    def test_a_file_named_so_that_cannot_be_run_is_passed_over(self):
        self.assertEqual(self.found("ro2", "ro")[2], 1)

    def test_a_directory_named_so_is_passed_over(self):
        """SP1d (WSP1's finding 5, G1): find's isfile, member by member beside X_OK above."""
        self.assertEqual(self.found("dn", "ro")[2], 1)
        self.assertIsNone(self.found("dn"))

    def test_what_names_a_file_the_loader_or_the_simulator_reads_is_refused_by_name(self):
        """SP1d (WSP1's finding 6), SP1e: each member of NAMED, SPICE_... and NGSPICE_... (each set, not
        empty) are refused; SPICE_USERINIT_DIR, which run() sets itself, and an empty value are not; nor what passes
        as it is (TMPDIR, TZ, LANG, LC_ALL, HOME), nor a name that only begins like one (SPICEX, NGSPICEX)."""
        self.assertEqual(spice.NAMED, ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES"))
        for k in ("LD_AUDIT", "GCONV_PATH", "LOCPATH", "NLSPATH", "TZDIR", "HOSTALIASES", "OMP_TOOL_LIBRARIES",
                  "SPICE_LIB_DIR", "SPICE_SCRIPTS", "SPICE_", "NGSPICE_INPUT_DIR", "NGSPICE_"):
            self.refusal("%s is set (/x/y): it names what the simulator or its loader would read, so it is refused" % k, "ro", **{k: "/x/y"})
            self.allowed("ro", **{k: ""})
        self.allowed("ro", SPICE_USERINIT_DIR="/x/y", HOME="/x", SPICEX="/x/y", NGSPICEX="/x/y", TMPDIR="/x", TZ="Europe/Vienna",
                     LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")

    def test_a_relative_entry_is_not_searched_though_the_simulator_is_there(self):
        relative = os.path.relpath(self.place.p("ro"))
        self.assertIsNone(spice.find(spice.NAME, relative))
        self.assertIsNone(spice.find(spice.NAME, ""))

    def test_the_simulators_own_file_writable_is_refused(self):
        f = self.place.p(os.path.join("ro", spice.NAME))
        self.place.writable.add(f)
        self.refusal("the simulator %s can be written by this user (%s)" % (f, f), "ro")

    def test_the_simulator_in_a_writable_directory_is_refused(self):
        self.refusal("can be written by this user (%s)" % self.place.p("rw"), "rw")

    def test_the_simulator_found_by_a_link_to_a_writable_directory_is_refused(self):
        self.refusal("can be written by this user (%s)" % self.place.p("rw"), "linkrw")

    def test_the_simulator_found_by_way_of_a_link_in_a_writable_directory_is_refused(self):
        """The file and the directories above it as resolved cannot be written; the link it was found by can be
        replaced, since the directory that holds the link can be written."""
        self.refusal("the simulator %s can be written by this user (%s)" % (self.place.p("ro/" + spice.NAME), self.place.p("rwe")), "rwe/linkro")

    def test_found_in_a_later_entry_while_an_earlier_one_does_not_exist_is_refused(self):
        self.refusal("PATH entry %s does not exist, ahead of it" % self.place.p("absent"), "absent", "ro")

    def test_an_earlier_entry_that_is_writable_is_refused(self):
        self.refusal("PATH entry %s can be written by this user (the entry itself), ahead" % self.place.p("rwe"), "rwe", "ro")

    def test_an_earlier_entry_not_writable_under_a_directory_that_is_is_refused(self):
        self.refusal("PATH entry %s can be written by this user (%s), ahead" % (self.place.p("rwe/sub"), self.place.p("rwe")), "rwe/sub", "ro")

    def test_an_earlier_entry_that_is_a_link_to_a_writable_directory_is_refused(self):
        self.refusal("PATH entry %s can be written by this user (%s), ahead" % (self.place.p("linke"), self.place.p("rwe")), "linke", "ro")

    def test_an_earlier_entry_that_is_empty_or_relative_is_refused(self):
        self.refusal("PATH entry '' is not absolute, ahead", "@", "ro")
        self.refusal("PATH entry 'bin' is not absolute, ahead", "@bin", "ro")

    def test_an_earlier_entry_that_is_not_a_directory_is_refused(self):
        self.refusal("PATH entry %s is not a directory, ahead" % self.place.p("file"), "file", "ro")

    def test_an_earlier_entry_that_exists_and_cannot_be_written_is_allowed(self):
        program, env = self.allowed("ro2", "ro")
        self.assertEqual(program, self.place.p(os.path.join("ro", spice.NAME)))

    def test_ld_preload_set_is_refused_and_empty_is_not(self):
        self.refusal("LD_PRELOAD is set (/x/evil.so): the simulator would load it", "ro", LD_PRELOAD="/x/evil.so")
        self.allowed("ro", LD_PRELOAD="")

    def test_an_ld_library_path_entry_writable_or_relative_is_refused_and_one_that_is_not_is_allowed(self):
        self.refusal("LD_LIBRARY_PATH entry %s can be written or made by this user (%s)" % (self.place.p("rwe/sub"), self.place.p("rwe")),
                     "ro", LD_LIBRARY_PATH=self.place.path("ro2", "rwe/sub"))
        self.refusal("LD_LIBRARY_PATH entry %s can be written or made by this user (%s)" % (self.place.p("rwe/new"), self.place.p("rwe")),
                     "ro", LD_LIBRARY_PATH=self.place.path("rwe/new"))
        self.refusal("LD_LIBRARY_PATH entry 'lib' is not absolute", "ro", LD_LIBRARY_PATH="lib")
        self.refusal("LD_LIBRARY_PATH entry '' is not absolute", "ro", LD_LIBRARY_PATH=self.place.path("ro2") + os.pathsep)   # SP1d, G5
        self.allowed("ro", LD_LIBRARY_PATH=self.place.path("ro2", "absent"))      # absent, and not makeable: base is not writable

    def test_the_childs_path_keeps_only_entries_that_exist_and_cannot_be_written(self):
        program, env = self.allowed("ro", "rw", "absent", "@", "file", "ro2", "linkrw", "rwe/sub")
        self.assertEqual(env["PATH"], self.place.path("ro", "ro2"))

    def test_what_the_simulator_is_started_with_and_where(self):
        """run(): the program by its absolute path, the child's PATH, and a start-up file as it was at load."""
        work = self.place.p("tree")
        init = self.place.p("init")
        with open(init, "w") as f:
            f.write("* changed since the load\n")
        seen = {}

        def fake(argv, **kw):
            seen["argv"], seen["env"], seen["cwd"] = argv, kw["env"], kw["cwd"]
            with open(os.path.join(kw["cwd"], ".spiceinit")) as f:
                seen["init"] = f.read()
            return subprocess.CompletedProcess(argv, 0, stdout=b"t1 = 1e-12\n")
        with mock.patch.object(spice, "ROOT", work), \
                mock.patch.object(spice, "SIMULATOR", self.found("ro")), \
                mock.patch.object(spice, "INITS", {init: "* as it was at the load\n"}), \
                mock.patch.object(spice.kits, "model_lines", return_value=[".lib m tt"]), \
                mock.patch.object(spice.kits, "path_of", side_effect=lambda kit, what: init if what == "init" else "c.spice"), \
                mock.patch.object(spice.subprocess, "run", side_effect=fake), \
                mock.patch.dict(os.environ, {"PATH": "/elsewhere", "LD_PRELOAD": "", "LD_LIBRARY_PATH": ""}):
            r = spice.run("ihp-sg13g2", {"process_section": "tt", "supply_v": 1.2, "temperature_c": 27}, "* b", "x", need=["t1"])
        self.assertEqual(r.measures["t1"], 1e-12)
        self.assertEqual(seen["argv"], [self.place.p(os.path.join("ro", spice.NAME)), "-b", "deck.spice"])
        self.assertEqual(seen["env"]["PATH"], self.place.path("ro"))
        self.assertEqual(seen["env"]["SPICE_USERINIT_DIR"], seen["cwd"])
        self.assertEqual(seen["init"], "* as it was at the load\n")


# SP1b. The names a kit's files give by relative name, as the stand-in simulator below looks for them: in its
# working directory, in the deck's directory and in the start-up file's directory (what ngspice-47 does in the
# image: SP1b run 1), up to eight levels above (the deepest a kit was seen to use is four).
DEPTH = 8
RELATIVE = ["cap_cmomf.lib", "../all.spice", "../../libs.ref/a.spice", "../../../libs.ref/b.spice",
            "../../../../libs.ref/c.spice", "../" * DEPTH + "deep.lib"]
MARK = "PLANTED-BY-A-PARCEL"


def up(path, k):
    for _ in range(k):
        path = os.path.dirname(path)
    return path


class Stand(object):
    """A stand-in simulator, given to run() in place of subprocess.run. It records the directory it was started
    in, the deck's directory, SPICE_USERINIT_DIR, every path it looks for and every path it opens, and the mode of
    each directory from its own up DEPTH levels; it reads what it finds, and its log is 't1 = 1e-12' and the
    text of what it read. `then` (if given) is called with its working directory before it returns."""

    def __init__(self, then=None):
        self.calls, self.looked, self.opened, self.modes = [], [], [], []
        self.then = then

    def __call__(self, argv, **kw):
        cwd, env = kw.get("cwd") or os.getcwd(), kw.get("env") or {}
        deck = os.path.normpath(os.path.join(cwd, argv[-1]))
        init_dir = env.get("SPICE_USERINIT_DIR", "")
        self.calls.append({"argv": argv, "cwd": cwd, "deck_dir": os.path.dirname(deck), "init_dir": init_dir})
        self.modes.append([stat.S_IMODE(os.stat(up(cwd, k)).st_mode) for k in range(DEPTH + 1)])
        text = ""
        for d in (cwd, os.path.dirname(deck), init_dir):
            for name in RELATIVE:
                p = os.path.normpath(os.path.join(d, name))
                self.looked.append(p)
                if os.path.isfile(p):
                    self.opened.append(p)
                    with open(p) as f:
                        text += f.read()
        if self.then:
            self.then(cwd)
        return subprocess.CompletedProcess(argv, 0, stdout=("t1 = 1e-12\n" + text).encode())


@unittest.skipUnless(POSIX and hasattr(os, "geteuid") and os.geteuid() != 0, "needs links, FIFOs and a user who is not root (the image)")
class Apart(unittest.TestCase):
    """run(): the simulator runs in a new directory of its own, DEPTH levels below a fresh tempfile.mkdtemp, with
    nothing in it but what this call wrote; what comes back is copied to build/sim/ (SP1b)."""

    CORNER = {"process_section": "tt", "supply_v": 1.2, "temperature_c": 27}

    def setUp(self):
        self.place = Place()
        self.addCleanup(self.place.close)
        self.root = self.place.p("tree")
        os.makedirs(self.root)
        init = self.place.p("init")
        for p in (mock.patch.object(spice, "can_write", side_effect=self.place.can_write),
                  mock.patch.object(spice, "ROOT", self.root),
                  mock.patch.object(spice, "SIMULATOR", spice.find(spice.NAME, self.place.path("ro"))),
                  mock.patch.object(spice, "INITS", {init: "* the start-up file\n"}),
                  mock.patch.object(spice.kits, "model_lines", return_value=[".lib m tt"]),
                  mock.patch.object(spice.kits, "path_of", side_effect=lambda kit, what: init if what == "init" else "c.spice"),
                  mock.patch.dict(os.environ, {"LD_PRELOAD": "", "LD_LIBRARY_PATH": ""})):
            p.start()
            self.addCleanup(p.stop)

    def ran(self, stand, body="* b"):
        """run() with the stand-in; anything raised is a failure of the test, not an error."""
        with mock.patch.object(spice.subprocess, "run", side_effect=stand):
            try:
                return spice.run("ihp-sg13g2", self.CORNER, body, "x", need=["t1"])
            except Exception as exc:
                self.fail("run() raised %r" % exc)

    def refused(self, stand, words, body="* b"):
        with mock.patch.object(spice.subprocess, "run", side_effect=stand):
            try:
                spice.run("ihp-sg13g2", self.CORNER, body, "x", need=["t1"])
            except Exception as exc:
                self.assertIsInstance(exc, spice.SpiceError, repr(exc))
                for w in words:
                    self.assertIn(w, str(exc))
                return str(exc)
            self.fail("not refused")

    def test_a_file_planted_at_the_old_places_is_not_read(self):
        first = self.ran(Stand())
        old = first.workdir                                   # build/sim/x-<hash>: the name a parcel can work out
        planted = [os.path.normpath(os.path.join(old, n)) for n in RELATIVE[:-1]]   # the last would be at / itself
        for p in planted:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as f:
                f.write(MARK + "\n")
        stand = Stand()
        r = self.ran(stand)
        top = up(stand.calls[0]["cwd"], DEPTH)
        self.assertEqual(stand.opened, [])
        self.assertNotIn(MARK, r.log)
        self.assertEqual([p for p in stand.looked if not p.startswith(top + os.sep)], [])
        for p in planted:
            if p.startswith(old + os.sep):
                continue                                      # emptied by the copy back, after the run
            with open(p) as f:
                self.assertEqual(f.read(), MARK + "\n")       # the others are left as they were: never read

    def test_the_working_directory_the_decks_and_the_start_up_files_are_one_new_directory_of_mode_700(self):
        before = set(os.listdir(tempfile.gettempdir()))
        stand = Stand()
        r = self.ran(stand)
        c = stand.calls[0]
        self.assertEqual(c["argv"][1:], ["-b", "deck.spice"])
        self.assertEqual(c["deck_dir"], c["cwd"])
        self.assertEqual(c["init_dir"], c["cwd"])
        top = up(c["cwd"], DEPTH)
        self.assertEqual(os.path.realpath(os.path.dirname(top)), os.path.realpath(tempfile.gettempdir()))
        self.assertNotIn(os.path.basename(top), before)
        self.assertFalse(c["cwd"].startswith(self.root + os.sep))
        self.assertEqual(stand.modes[0], [0o700] * (DEPTH + 1))
        self.assertFalse(os.path.lexists(top))                # removed once the run is copied back
        self.assertEqual(sorted(os.listdir(r.workdir)), [".spiceinit", "deck.spice", "log.txt"])

    def test_two_calls_with_the_same_deck_get_two_directories(self):
        stand = Stand()
        a, b = self.ran(stand), self.ran(stand)
        self.assertEqual(a.workdir, b.workdir)
        self.assertNotEqual(stand.calls[0]["cwd"], stand.calls[1]["cwd"])

    def planting(self, how):
        """write_new, as run() uses it, with how(directory of the deck) called after the deck is written in the
        new directory."""
        real = spice.write_new

        def write(path, text):
            real(path, text)
            if path.endswith("deck.spice") and not path.startswith(self.root + os.sep):
                how(os.path.dirname(path))
        return mock.patch.object(spice, "write_new", side_effect=write)

    @staticmethod
    def socket_at(path):
        import socket
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            s.bind(path)
        finally:
            s.close()

    def test_anything_found_in_the_new_directory_before_the_start_is_refused_and_nothing_is_started(self):
        target = self.place.p("file")

        def put(path, text="x"):
            with open(path, "w") as f:
                f.write(text)
        cases = [("a file", lambda d: put(os.path.join(d, "cap_cmomf.lib")), "1/2/3/4/5/6/7/8/cap_cmomf.lib (a file this call did not write)"),
                 ("a file at the top", lambda d: put(os.path.join(up(d, DEPTH), "x.lib")), "x.lib (a file this call did not write)"),
                 ("a link", lambda d: os.symlink(target, os.path.join(d, "all.spice")), "8/all.spice (a link)"),
                 ("a directory", lambda d: os.mkdir(os.path.join(up(d, 2), "libs.ref")), "6/libs.ref (a directory this call did not make)"),
                 ("a FIFO", lambda d: os.mkfifo(os.path.join(d, "c.spice")), "8/c.spice (a FIFO)"),
                 ("a second link to the deck", lambda d: os.link(os.path.join(d, "deck.spice"), os.path.join(up(d, 1), "d2")), "8/deck.spice (a file with 2 links)"),
                 ("a directory opened up", lambda d: os.chmod(up(d, 3), 0o755), "1/2/3/4/5 (a directory of mode 755, not 700)"),
                 ("a socket", lambda d: self.socket_at(os.path.join(d, "s")), "8/s (a socket)")]          # SP1d
        for what, how, words in cases:
            with self.subTest(what):
                stand = Stand()
                with self.planting(how):
                    self.refused(stand, ["the simulator was not started", words])
                self.assertEqual(stand.calls, [])
        with self.subTest("a device"):                             # SP1d: a user cannot make one, so a FIFO is seen as one
            stand = Stand()
            real_fifo = stat.S_ISFIFO
            with self.planting(lambda d: os.mkfifo(os.path.join(d, "dev"))), \
                    mock.patch.object(spice.stat, "S_ISFIFO", lambda m: False), mock.patch.object(spice.stat, "S_ISCHR", real_fifo):
                self.refused(stand, ["the simulator was not started", "8/dev (a device)"])
            self.assertEqual(stand.calls, [])
        with self.subTest("owned by another user"):                # seen as another user would see them
            stand = Stand()
            me = os.geteuid()
            with mock.patch.object(os, "geteuid", return_value=me + 1):
                self.refused(stand, ["the simulator was not started", ". (a directory owned by uid %d)" % me,
                                     "8/deck.spice (a file owned by uid %d)" % me])
            self.assertEqual(stand.calls, [])

    def test_a_new_directory_inside_the_tree_is_refused_and_nothing_is_started(self):
        stand = Stand()
        with mock.patch.object(tempfile, "tempdir", os.path.join(self.root, "build")):
            os.makedirs(os.path.join(self.root, "build"))
            self.refused(stand, ["is inside the tree %s" % self.root])
        self.assertEqual(stand.calls, [])

    def test_a_file_the_deck_does_not_account_for_after_the_run_is_refused_and_one_it_names_is_kept(self):
        def put(name):
            return lambda cwd: open(os.path.join(cwd, name), "w").close()
        self.refused(Stand(then=put("extra.lib")), ["neither this call nor the deck accounts for", "8/extra.lib (a file this call did not write)"])
        self.refused(Stand(then=lambda cwd: os.mkdir(os.path.join(cwd, "d"))), ["8/d (a directory this call did not make)"])
        def more(cwd):
            with open(os.path.join(cwd, "deck.spice"), "a") as f:
                f.write("* more\n")
        self.refused(Stand(then=more), ["8/deck.spice (changed since this call wrote it)"])
        def more_init(cwd):                                   # SP1d (WSP1's finding 5, G2)
            with open(os.path.join(cwd, ".spiceinit"), "a") as f:
                f.write("* more\n")
        self.refused(Stand(then=more_init), ["8/.spiceinit (changed since this call wrote it)"])
        for name in ("deck.spice", ".spiceinit"):              # SP1e: a change that keeps the length, and the first byte or the last
            for at in (0, -2):
                def same_length(cwd, name=name, at=at):
                    p = os.path.join(cwd, name)
                    with open(p, "rb") as f:
                        data = bytearray(f.read())
                    data[at] = ord("X") if data[at] != ord("X") else ord("Y")
                    with open(p, "r+b") as f:
                        f.write(bytes(data))
                text = self.refused(Stand(then=same_length), ["8/%s (changed since this call wrote it)" % name])
                self.assertNotIn("8/%s (changed" % ("deck.spice" if name == ".spiceinit" else ".spiceinit"), text)
        for name in ("deck.spice", ".spiceinit"):              # SP1e: one taken away during the run
            self.refused(Stand(then=lambda cwd, name=name: os.unlink(os.path.join(cwd, name))), ["8/%s (missing)" % name])
        r = self.ran(Stand(then=put("out.txt")), body="* b\n.control\nwrdata out.txt v(a)\n.endc")
        self.assertIn("out.txt", os.listdir(r.workdir))
        self.refused(Stand(then=put("out.txt")), ["8/out.txt (a file this call did not write)"], body="* b\n* wrdata out.txt v(a)")
        r = self.ran(Stand(then=put("rawspice.raw")), body="* b\n.control\nwrite\n.endc")             # SP1d: write, wrs2p
        self.assertIn("rawspice.raw", os.listdir(r.workdir))
        r = self.ran(Stand(then=put("s.s2p")), body="* b\n.control\nwrs2p s.s2p\n.endc")
        self.assertIn("s.s2p", os.listdir(r.workdir))
        self.refused(Stand(then=put("rawspice.raw")), ["8/rawspice.raw (a file this call did not write)"], body="* b\n.control\nwriter x\n.endc")

    def test_the_lines_of_a_deck_that_write_a_file_name_it_member_by_member(self):
        """SP1d (WSP1's findings 5 and 7): written_by, each of its words and their bounds."""
        cases = [("wrdata out.txt v(a)", {"out.txt"}), ("  WRDATA Out.TXT v(a)", {"Out.TXT"}), ("wrdata", set()),
                 ("write", {"rawspice.raw"}), ("write r.raw v(a)", {"r.raw"}), ("wrs2p s.s2p", {"s.s2p"}), ("wrs2p", set()),
                 ("writer x", set()), ("wrdatax y", set()), ("wrs2px y", set()), ("* wrdata c", set()),
                 ("wrdata ../up", set()), ("wrdata /abs/x", set()), ("wrdata .", set()), ("write\nfoo bar", {"rawspice.raw"}),
                 # SP1e: a tab before the name and after it; a carriage return after the name and
                 # after the word; quotes. A quoted name is taken with its quote, so the file the simulator writes
                 # (without it) is refused after the run as one this call did not write: the safe side.
                 ("wrdata\tt.txt v(a)", {"t.txt"}), ("wrdata t.txt\tv(a)", {"t.txt"}), ("wrdata x\r", {"x"}), ("wrdata x\r\nv", {"x"}),
                 ("write\r", {"rawspice.raw"}), ("wrdata 'q x'", {"'q"}), ('wrdata "q.txt" v(a)', {'"q.txt"'}), ("wrdata\t", set()),
                 ("wrdata..", set()), ("wrdata ..", set())]
        for deck, want in cases:
            self.assertEqual(spice.written_by(deck), want, deck)

    def test_a_file_is_written_as_a_new_file_never_through_what_was_there(self):
        """SP1d: write_new and copy_new, which run() uses for every file it writes (the new directory is fresh and
        the kept one emptied first, so run() alone cannot show this): a link at the name is replaced, its target is
        left as it was."""
        target = self.place.p("file")
        for how in ("write_new", "copy_new"):
            at = self.place.p("tree/" + how)
            os.symlink(target, at)
            if how == "write_new":
                spice.write_new(at, "new text\n")
            else:
                src = self.place.p("tree/src")
                with open(src, "w") as f:
                    f.write("new text\n")
                spice.copy_new(src, at)
            self.assertFalse(os.path.islink(at), how)
            with open(at) as f:
                self.assertEqual(f.read(), "new text\n", how)
            with open(target) as f:
                self.assertEqual(f.read(), "not a directory\n", how)

    def test_a_file_put_at_the_name_after_its_removal_is_not_written_through(self):
        """TR8 (C, 3): write_new and copy_new open their file as new (O_EXCL): a file that is at the name when the
        open comes (here: the look that removes what is there is made to see nothing) makes it fail, and the file
        is left as it was. Their O_NOFOLLOW beside O_EXCL holds nothing more (O_CREAT with O_EXCL never follows a
        link) and no test holds it."""
        for how in ("write_new", "copy_new"):
            at = self.place.p("tree/put-" + how)
            with open(at, "w") as f:
                f.write("there first\n")
            src = self.place.p("tree/src")
            with open(src, "w") as f:
                f.write("new text\n")
            with mock.patch.object(spice.os.path, "lexists", return_value=False):
                with self.assertRaises(FileExistsError, msg=how):
                    spice.write_new(at, "new text\n") if how == "write_new" else spice.copy_new(src, at)
            with open(at) as f:
                self.assertEqual(f.read(), "there first\n", how)

    def test_copy_new_does_not_copy_through_a_link(self):
        """TR8 (C, 3): copy_new opens what it copies with O_NOFOLLOW: a link given as the source is refused
        (OSError), and nothing is made at the destination."""
        src = self.place.p("tree/link-src")
        os.symlink(self.place.p("file"), src)
        dst = self.place.p("tree/dst")
        with self.assertRaises(OSError):
            spice.copy_new(src, dst)
        self.assertFalse(os.path.lexists(dst))

    def test_the_log_is_written_as_a_new_file_never_through_a_link_put_there(self):
        """TR8 (C, 3): run() writes log.txt into build/sim/<name>-<hash> with write_new; a link put at that name
        after the copies (as a process still alive could) is replaced, its target left as it was."""
        target = self.place.p("file")
        real = spice.copy_new

        def copy_then_plant(src, dst):
            real(src, dst)
            log = os.path.join(os.path.dirname(dst), "log.txt")
            if not os.path.lexists(log):
                os.symlink(target, log)
        with mock.patch.object(spice, "copy_new", side_effect=copy_then_plant):
            r = self.ran(Stand())
        self.assertFalse(os.path.islink(os.path.join(r.workdir, "log.txt")))
        with open(target) as f:
            self.assertEqual(f.read(), "not a directory\n")

    def test_a_kit_whose_start_up_file_was_not_read_at_load_is_refused_and_the_file_is_not_read_now(self):
        """SP1d (WSP1's finding 3): no fallback to the file as it is at the run."""
        with open(self.place.p("init"), "w") as f:
            f.write("* " + MARK + "\n")
        stand = Stand()
        with mock.patch.object(spice, "INITS", {}):
            text = self.refused(stand, ["x: the start-up file %s of kit ihp-sg13g2 was not read when sim/spice.py was loaded, "
                                        "so it is not read now" % self.place.p("init")])
        self.assertEqual(stand.calls, [])
        self.assertNotIn(MARK, text)

    def test_a_start_up_file_that_is_not_the_pinned_one_is_left_out_at_the_load_and_named(self):
        """SP1e: read_inits, kit by kit: the file as pinned is taken; a marker appended, the same length with a byte
        changed, no pin, and a file of CRLF lines pinned by its bytes each as stated; a kit whose file is not there is
        in neither."""
        files = dict((k, self.place.p("init-" + k)) for k in ("good", "longer", "same", "nopin", "crlf", "gone"))
        texts = {"good": b"* a start-up file\nset x\n", "longer": b"* a start-up file\nset x\n", "same": b"* a start-up file\nset x\n",
                 "nopin": b"* a start-up file\n", "crlf": b"* a start-up file\r\nset x\r\n"}
        for k, data in texts.items():
            with open(files[k], "wb") as f:
                f.write(data)
        pins = dict((k, hashlib.sha256(data).hexdigest()) for k, data in texts.items() if k != "nopin")
        pins["gone"] = "0" * 64
        with open(files["longer"], "ab") as f:
            f.write(b"* " + MARK.encode("utf-8") + b"\n")
        with open(files["same"], "r+b") as f:
            f.write(b"X")
        with mock.patch.object(spice.kits, "KITS", dict((k, {}) for k in files)), \
                mock.patch.object(spice.kits, "path_of", side_effect=lambda kit, what: files[kit]):
            got, faults = spice.read_inits(pins)
        self.assertEqual(got, {files["good"]: "* a start-up file\nset x\n", files["crlf"]: "* a start-up file\nset x\n"})
        def h(p):
            with open(p, "rb") as f:
                return hashlib.sha256(f.read()).hexdigest()
        self.assertEqual(faults, {
            files["longer"]: "its sha256 is %s; env/kits.json pins %s for kit longer" % (h(files["longer"]), pins["longer"]),
            files["same"]: "its sha256 is %s; env/kits.json pins %s for kit same" % (h(files["same"]), pins["same"]),
            files["nopin"]: "its sha256 is %s; env/kits.json pins none for kit nopin" % h(files["nopin"])})

    def test_a_kit_whose_start_up_file_is_not_the_pinned_one_is_refused_and_nothing_is_started(self):
        """SP1e: run() refuses by name a kit read_inits found unpinned, before the simulator is started."""
        stand = Stand()
        init = self.place.p("init")
        with mock.patch.object(spice, "INIT_FAULTS", {init: "its sha256 is a; env/kits.json pins b for kit ihp-sg13g2"}):
            self.refused(stand, ["x: the start-up file %s of kit ihp-sg13g2 is not the one env/kits.json pins (its sha256 is a; "
                                 "env/kits.json pins b for kit ihp-sg13g2), so it is not taken" % init])
        self.assertEqual(stand.calls, [])

    def test_every_kit_has_a_pin_for_its_start_up_file(self):
        """SP1e: env/kits.json pins a sha256 for the start-up file of each kit sim/kits.py knows."""
        with mock.patch.object(spice, "ROOT", os.path.dirname(os.path.dirname(os.path.abspath(spice.__file__)))):
            pins = spice.init_pins()                  # the tree's env/kits.json (this class points ROOT elsewhere)
        self.assertEqual(sorted(pins), sorted(spice.kits.KITS))
        for kit, pin in pins.items():
            self.assertRegex(pin or "", r"^[0-9a-f]{64}$", kit)

    def test_a_link_at_build_is_removed_never_followed(self):
        """SP1d (WSP1's finding 5, G3): build/ itself a link to a directory elsewhere."""
        elsewhere = self.place.p("elsewhere-build")
        os.makedirs(elsewhere)
        if os.path.lexists(os.path.join(self.root, "build")):
            shutil.rmtree(os.path.join(self.root, "build"))
        os.symlink(elsewhere, os.path.join(self.root, "build"))
        r = self.ran(Stand())
        self.assertFalse(os.path.islink(os.path.join(self.root, "build")))
        self.assertEqual(os.listdir(elsewhere), [])
        self.assertEqual(sorted(os.listdir(r.workdir)), [".spiceinit", "deck.spice", "log.txt"])

    def test_a_directory_another_run_made_between_the_look_and_the_making_is_taken(self):
        """Gate R's writer met it with four simulations at once: two runs of one process both found build/sim/
        missing, both made it, and the second raised 'File exists'. Here another run makes build/, and then
        build/sim/, just before this one's own making of each."""
        wanted = [os.path.join(self.root, "build"), os.path.join(self.root, "build", "sim")]
        real, first = os.mkdir, []

        def other_run_first(path, *args, **kw):
            if path in wanted and path not in first:
                first.append(path)
                real(path)
            return real(path, *args, **kw)

        with mock.patch.object(spice.os, "mkdir", side_effect=other_run_first):
            r = self.ran(Stand())
        self.assertEqual(first, wanted)
        self.assertEqual(sorted(os.listdir(r.workdir)), [".spiceinit", "deck.spice", "log.txt"])

    def test_a_link_or_a_file_that_appears_between_the_look_and_the_making_is_not_taken(self):
        """What is taken in place of the making is a real directory only: a link or a file put at build/, or at
        build/sim/, just before the making leaves the making's own error, and nothing is written where the link
        points."""
        top = os.path.join(self.root, "build")
        for at in ("build", os.path.join("build", "sim")):
            for what in ("a link", "a file"):
                with self.subTest(at=at, what=what):
                    if os.path.islink(top) or os.path.isfile(top):
                        os.unlink(top)
                    elif os.path.lexists(top):
                        shutil.rmtree(top)
                    target = os.path.join(self.root, at)
                    elsewhere = self.place.p("elsewhere-%s-%s" % (at.replace(os.sep, "-"), what[2:]))
                    os.makedirs(elsewhere)
                    real, put = os.mkdir, []

                    def something_first(path, *args, **kw):
                        if path == target and not put:
                            put.append(path)
                            if what == "a link":
                                os.symlink(elsewhere, path)
                            else:
                                with open(path, "w"):
                                    pass
                        return real(path, *args, **kw)

                    with mock.patch.object(spice.os, "mkdir", side_effect=something_first), \
                            mock.patch.object(spice.subprocess, "run", side_effect=Stand()):
                        with self.assertRaises(FileExistsError):
                            spice.run("ihp-sg13g2", self.CORNER, "* b", "x", need=["t1"])
                    self.assertEqual(put, [target])
                    self.assertEqual(os.listdir(elsewhere), [])

    def test_what_comes_back_under_build_sim_replaces_a_planted_link_and_a_planted_file(self):
        keep = self.ran(Stand()).workdir
        elsewhere = self.place.p("elsewhere")
        os.makedirs(elsewhere)
        shutil.rmtree(keep)
        os.symlink(elsewhere, keep)                           # a link where the run's directory goes
        r = self.ran(Stand())
        self.assertFalse(os.path.islink(keep))
        self.assertEqual(os.listdir(elsewhere), [])
        self.assertEqual(sorted(os.listdir(keep)), [".spiceinit", "deck.spice", "log.txt"])
        shutil.rmtree(keep)
        with open(keep, "w") as f:                            # a file there
            f.write(MARK)
        self.ran(Stand())
        self.assertTrue(os.path.isdir(keep))
        with open(os.path.join(keep, "stale.lib"), "w") as f:   # a file left in it
            f.write(MARK)
        os.unlink(os.path.join(keep, "deck.spice"))
        os.symlink(self.place.p("file"), os.path.join(keep, "deck.spice"))
        self.ran(Stand())
        self.assertEqual(sorted(os.listdir(keep)), [".spiceinit", "deck.spice", "log.txt"])
        self.assertFalse(os.path.islink(os.path.join(keep, "deck.spice")))
        with open(self.place.p("file")) as f:
            self.assertEqual(f.read(), "not a directory\n")
        self.assertEqual(r.workdir, keep)
        shutil.rmtree(os.path.join(self.root, "build", "sim"))
        os.symlink(elsewhere, os.path.join(self.root, "build", "sim"))   # a link where build/sim/ goes
        self.ran(Stand())
        self.assertFalse(os.path.islink(os.path.join(self.root, "build", "sim")))
        self.assertEqual(os.listdir(elsewhere), [])


@unittest.skipUnless(POSIX and spice.SIMULATOR is not None and os.path.isdir(os.environ.get("PDK_ROOT", "")),
                     "needs the image's simulator and kits")
class ApartInTheImage(unittest.TestCase):
    """The real simulator, ihp-sg13g2: files planted at the old place (the run's directory under build/sim/, whose
    name a parcel can work out), under names ihp-sg13g2's model files give by relative name, are not read."""

    def test_files_planted_where_the_simulator_used_to_run_are_not_read(self):
        corner = {"process_section": "tt", "supply_v": 1.2, "temperature_c": 27}
        body = ("V1 in 0 PULSE(0 1 0 10p 10p 1n 2n)\nR1 in out 1k\nC1 out 0 100f\n.tran 1p 1n\n"
                ".meas tran t1 when v(out)=0.5 rise=1\n")
        try:
            clean = spice.run("ihp-sg13g2", corner, body, "sp1b_planted", cells=False, need=("t1",))
        except Exception as exc:
            self.fail("the clean run failed: %r" % exc)
        old = clean.workdir
        names = ["cap_cmomf.lib", "cap_cmomi.lib", "capacitors_mod.lib", "capacitors_mod_mismatch.lib"]
        for n in names:
            with open(os.path.join(old, n), "w") as f:
                f.write("* %s\n%s\n" % (MARK, MARK))
        try:
            again = spice.run("ihp-sg13g2", corner, body, "sp1b_planted", cells=False, need=("t1",))
        except Exception as exc:
            self.fail("with the files planted the run failed: %s" % str(exc)[:300])
        finally:
            shutil.rmtree(old, ignore_errors=True)
        self.assertEqual(again.measures["t1"], clean.measures["t1"])
        self.assertNotIn(MARK, again.log)

    def test_in_the_image_every_kits_start_up_file_is_the_pinned_one(self):
        """SP1e: at this load each kit's start-up file was there and its sha256 the pinned one."""
        self.assertEqual(spice.INIT_FAULTS, {})
        self.assertEqual(sorted(spice.INITS), sorted(spice.kits.path_of(k, "init") for k in spice.kits.KITS))

    def test_a_marker_a_parcels_process_appended_to_the_home_start_up_file_is_refused_at_the_next_load(self):
        """SP1e: process 1 appends a line to /headless/.spiceinit (sky130A's); process 2 loads sim/spice.py afresh and
        asks for a sky130A run: refused by name, the simulator not started. The file is put back."""
        path = spice.kits.path_of("sky130A", "init")
        with open(path, "rb") as f:
            saved = f.read()
        self.addCleanup(lambda: open(path, "wb").write(saved))
        subprocess.run([sys.executable, "-I", "-c", "open(%r, 'a').write('* %s\\n')" % (path, MARK)], check=True)
        prog = ("import sys; sys.path.insert(0, %r)\nfrom sim import spice\ntry:\n"
                "    spice.run('sky130A', {'process_section': 'tt', 'supply_v': 1.8, 'temperature_c': 27}, 'R1 a 0 1k', 'sp1e_marker', cells=False)\n"
                "except spice.SpiceError as exc:\n    print(str(exc).splitlines()[0])\n" % spice.ROOT)
        out = subprocess.run([sys.executable, "-I", "-B", "-c", prog], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        text = out.stdout.decode("utf-8", "replace")
        self.assertIn("sp1e_marker: the start-up file %s of kit sky130A is not the one env/kits.json pins (its sha256 is " % path, text)
        self.assertIn("), so it is not taken", text)


@unittest.skipUnless(POSIX and hasattr(os, "geteuid") and os.geteuid() != 0, "needs POSIX and a user who is not root (the image)")
class CanWrite(unittest.TestCase):
    """can_write and writer_of on the real file system: the access check, ownership, the directories above."""

    def setUp(self):
        self.d = os.path.realpath(tempfile.mkdtemp(prefix="openphy-sp1-"))
        self.addCleanup(shutil.rmtree, self.d, True)

    def test_a_system_directory_cannot_be_written_and_has_no_writer_above(self):
        self.assertFalse(spice.can_write("/usr/bin"))
        self.assertIsNone(spice.writer_of("/usr/bin"))

    def test_a_directory_of_the_users_own_at_mode_555_can_be_written_by_its_owner(self):
        os.chmod(self.d, 0o555)
        self.addCleanup(os.chmod, self.d, 0o755)
        self.assertTrue(spice.can_write(self.d))

    def test_a_directory_of_another_users_that_the_access_check_allows_can_be_written(self):
        self.assertNotEqual(os.stat("/tmp").st_uid, os.geteuid())
        self.assertTrue(spice.can_write("/tmp"))

    def test_a_path_not_there_under_a_writable_directory_can_be_made(self):
        self.assertEqual(spice.writer_of(os.path.join(self.d, "a", "b")), self.d)


if __name__ == "__main__":
    unittest.main()
