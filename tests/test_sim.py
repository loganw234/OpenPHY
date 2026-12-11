"""Tests of sim/spice.py's reading of a simulator's log, and of how it finds and starts the simulator. No simulator
is needed: the simulator is a file this test makes. Which directories the user "can write" is, in most of these, a
list the test gives (spice.can_write replaced); the tests of can_write itself use the real file system and need a
POSIX system and a user who is not root (the image's uid 1000), and are skipped elsewhere.

    python -I -m unittest discover -s tests -t . -p "test_sim.py"
"""
import io
import os
import shutil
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
            seen["argv"], seen["env"], seen["cwd"], seen["input"] = argv, kw["env"], kw["cwd"], kw.get("input")
            with open(os.path.join(kw["env"]["SPICE_USERINIT_DIR"], ".spiceinit")) as f:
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
        # the deck on the input, not by a file name: ngspice looks for a kit's relative names in the deck file's directory
        self.assertEqual(seen["argv"], [self.place.p(os.path.join("ro", spice.NAME)), "-b"])
        self.assertTrue(r.workdir.startswith(os.path.join(work, "build", "sim") + os.sep), r.workdir)
        with open(os.path.join(r.workdir, "deck.spice"), "rb") as f:
            self.assertEqual(seen["input"], f.read())
        self.assertIn(b"\n.lib m tt\n", seen["input"])
        # started in the simulator's own directory, not the work directory under build/ (a parcel's process can write it)
        self.assertEqual(seen["cwd"], self.place.p("ro"))
        self.assertEqual(seen["env"]["PATH"], self.place.path("ro"))
        self.assertEqual(seen["env"]["SPICE_USERINIT_DIR"], r.workdir)
        self.assertEqual(seen["init"], "* as it was at the load\n")

    def test_a_link_left_where_the_deck_and_start_up_file_go_is_replaced_not_written_through(self):
        work = self.place.p("tree")
        target = self.place.p("target")
        with open(target, "w") as f:
            f.write("the parcel's\n")
        corner = {"process_section": "tt", "supply_v": 1.2, "temperature_c": 27}
        with mock.patch.object(spice, "ROOT", work), \
                mock.patch.object(spice.kits, "model_lines", return_value=[".lib m tt"]), \
                mock.patch.object(spice.kits, "path_of", side_effect=lambda kit, what: target if what == "init" else "c.spice"):
            with mock.patch.object(spice, "SIMULATOR", None):       # a first run, refused, makes the deck's directory
                try:
                    spice.run("ihp-sg13g2", corner, "* b", "x")
                except spice.SpiceError:
                    pass
            dirs = os.listdir(os.path.join(work, "build", "sim"))
            self.assertEqual(len(dirs), 1)
            d = os.path.join(work, "build", "sim", dirs[0])
            for name in ("deck.spice", ".spiceinit", "log.txt"):
                os.unlink(os.path.join(d, name)) if os.path.lexists(os.path.join(d, name)) else None
                os.symlink(target, os.path.join(d, name))
            with mock.patch.object(spice, "SIMULATOR", self.found("ro")), \
                    mock.patch.object(spice.subprocess, "run", side_effect=lambda argv, **kw: subprocess.CompletedProcess(argv, 0, stdout=b"log\n")), \
                    mock.patch.dict(os.environ, {"LD_PRELOAD": "", "LD_LIBRARY_PATH": ""}):
                spice.run("ihp-sg13g2", corner, "* b", "x")
        with open(target) as f:
            self.assertEqual(f.read(), "the parcel's\n")
        for name in ("deck.spice", ".spiceinit", "log.txt"):
            self.assertFalse(os.path.islink(os.path.join(d, name)), name)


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
