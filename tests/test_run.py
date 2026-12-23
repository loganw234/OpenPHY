"""The lead's tests of the one command, gates/run.

Each test copies the tree to a scratch place, breaks one thing, runs the command there and looks for the
failure by its name. The copy is not a git checkout, so these runs also exercise the walk that stands in for
git. The command is run with --no-tests, or these tests would run themselves.
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = shutil.ignore_patterns(".git", ".ledger", "build", "__pycache__", "*.pyc", "*.raw", "*.log")

# OC6b, B: no child a test starts may hold the file for ever. Every child these tests start and wait for goes
# through bounded(): one that has not ended after CHILD_LIMIT seconds is ended (its process group, then the child)
# and the test FAILS by name with the end of what the child had printed. The whole of this file, 172 tests, took
# 1483 s on aibox, the load 7.70 at its start and 11.55 at its end (2026-12-11, OC6b's run D1), under 9 s a test
# on average; no child of a passing test is known to come near 300 s.
CHILD_LIMIT = 300


def cached_beside(source):
    """Where a Python started with no compiled-file prefix looks for source's compiled file: the __pycache__
    beside it. importlib is asked with this process's own prefix set aside for the call. gates/run gives every
    child it starts a prefix (python_child), these tests among them, and with one importlib names a place under
    the prefix, where the children these tests start with no prefix never look: the forged file was planted
    there, no child took it, and four tests stopped at "this test shows nothing" whenever the one command ran
    them (the lead's run of 2026-12-11). With no prefix the answer is importlib's own, as before."""
    import importlib.util
    before, sys.pycache_prefix = sys.pycache_prefix, None
    try:
        return importlib.util.cache_from_source(source)
    finally:
        sys.pycache_prefix = before


def bounded(args, timeout=None, check=False, **kw):
    """subprocess.run with a limit, its child in a session of its own unless the caller says otherwise."""
    import signal
    limit = timeout or CHILD_LIMIT
    kw.setdefault("start_new_session", True)
    if kw.pop("capture_output", False):
        kw["stdout"] = kw["stderr"] = subprocess.PIPE
    given = kw.pop("input", None)
    if given is not None:
        kw["stdin"] = subprocess.PIPE
    p = subprocess.Popen(args, **kw)
    try:
        out, err = p.communicate(given, timeout=limit)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)       # the child's own group: the session it was started in leads it
        except (OSError, AttributeError):
            p.kill()
        try:
            out, err = p.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()
            out, err = b"(its output was still held open by a process it left)", None
        raise AssertionError("a child of this test had not ended after %d s, so it was ended: %r; the end of what it "
                             "printed: %r" % (limit, args, (out or b"")[-3000:]))
    if check and p.returncode:
        raise subprocess.CalledProcessError(p.returncode, args, out, err)
    return subprocess.CompletedProcess(args, p.returncode, out, err)


# The registered parcels the tests that use Copy were written with. A parcel registered since is left out of a copy.
WRITTEN_WITH = ("M", "A", "X", "D")


class Copy(object):
    """A copy of the tree for one test, as the tree was before any parcel's work was merged: every registered
    parcel's work file is left out, and no parcel is marked merged. A test that wants a gate run on something
    writes a stand-in for the work itself. Otherwise every copy would run each merged parcel's real work under
    its gate (minutes a time, once for every test here: parcel M's first run of the one command on its merged
    tree was stopped after an hour for this), and a parcel's code would run under the tests' process.

    A copy holds the registered parcels of WRITTEN_WITH and no other: a parcel registered since (R, at its gate's
    seam on 2026-12-13, and F1 to F4 after it) is taken out of the copy's registry and its directories out of the copy, so that what
    these tests expect the command to print (which gates it names, how many notes it ends with) does not change
    with each registration. So no test that uses a copy shows what the command does with such a parcel: that is
    seen only where the command is run on the tree itself."""

    def __init__(self, source=ROOT, skip=SKIP):
        self.base = tempfile.mkdtemp(prefix="openphy-run-")
        self.root = os.path.join(self.base, "tree")
        shutil.copytree(source, self.root, ignore=skip)
        reg = self.json("gates/parcels.json")
        marked = False
        for p in [q for q in reg.get("registered", []) if q.get("id") not in WRITTEN_WITH]:
            for d in p.get("directories", []):
                if os.path.isdir(self.path(d.rstrip("/"))):
                    shutil.rmtree(self.path(d.rstrip("/")))
            reg["registered"].remove(p)
            marked = True
        for p in reg.get("registered", []):
            if p.get("work") and os.path.isfile(self.path(p["work"])):
                os.remove(self.path(p["work"]))
            marked = p.pop("merged", None) is not None or marked
        if marked:
            self.write("gates/parcels.json", json.dumps(reg, indent=2, ensure_ascii=False) + "\n")
        # OC6, L: the hash's framing changed, and the lead registers the new hashes at the merge; until then a copy
        # brings its registry's gate hashes up to the gates' files as they are when it is made (nothing has changed
        # them yet), so that what a test changes afterwards is seen as a change
        self.register()

    def path(self, rel):
        return os.path.join(self.root, *rel.split("/"))

    def read(self, rel):
        with io.open(self.path(rel), encoding="utf-8", newline="") as f:
            return f.read()

    def write(self, rel, text):
        os.makedirs(os.path.dirname(self.path(rel)), exist_ok=True)
        with io.open(self.path(rel), "w", encoding="utf-8", newline="") as f:
            f.write(text)

    def write_bytes(self, rel, data):
        os.makedirs(os.path.dirname(self.path(rel)), exist_ok=True)
        with open(self.path(rel), "wb") as f:
            f.write(data)

    def swap(self, rel, old, new):
        text = self.read(rel)
        assert text.count(old) == 1, "%s holds %r %d times" % (rel, old, text.count(old))
        self.write(rel, text.replace(old, new))

    def json(self, rel):
        return json.loads(self.read(rel))

    def put_json(self, rel, data):
        self.write(rel, json.dumps(data, indent=2) + "\n")

    def drop_profiles(self):
        """MADM: makes the state 'no kit has a profile' in this copy. Copy itself leaves each kit's profile in place
        (they are parcel A's, in the tree since A was merged), so a test whose case is a kit with no profile, or that
        counts the notes of a run, calls this before it runs the command. Each kit's profile that the copy's
        env/kits.json names is removed where it is a file, and the directory each is named in is removed if it is
        then empty (the tree before A was merged had no profiles/ directory). Returns the profiles removed, in the
        order env/kits.json lists the kits: none on a tree where no kit has a profile."""
        kits = self.json("env/kits.json")["kits"]
        gone = []
        for k in kits:
            if os.path.isfile(self.path(k["profile"])):
                os.remove(self.path(k["profile"]))
                gone.append(k["profile"])
        for d in sorted(set(os.path.dirname(self.path(k["profile"])) for k in kits)):
            if os.path.isdir(d) and not os.listdir(d):
                os.rmdir(d)
        return gone

    keep = False

    def keep_registered(self):
        """From now on, before each run of the command, the registry's gate hashes are brought up to the gates'
        files (OC5, R3: a made-up control's script and kept run live under its gate, and so under its hash). A test
        that changes a gate's files to see the change named does not call this."""
        self.keep = True
        self.register()

    def register(self):
        env = dict(os.environ, OPENPHY_NO_DOCKER="1")
        env.pop("OPENPHY_ENV_HOST", None)
        p = bounded([sys.executable, "-I", "-B", self.path("gates/run"), "--hash"], stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, cwd=self.root, env=env)
        if p.returncode != 0:
            return
        hashes = dict(l.split() for l in p.stdout.decode("utf-8").splitlines() if len(l.split()) == 2)
        reg = self.json("gates/parcels.json")
        changed = False
        for q in reg.get("registered", []):
            if q.get("id") in hashes and q.get("gate_sha256") != hashes[q["id"]]:
                q["gate_sha256"] = hashes[q["id"]]
                changed = True
        if changed:
            self.put_json("gates/parcels.json", reg)

    def run(self, *args, **more):
        if self.keep and "--hash" not in args:
            self.register()
        env = dict(os.environ)
        env.pop("OPENPHY_IN_IMAGE", None)          # these tests are of the command as run outside the image, wherever they run
        # No test here may start a container or send a copy to another machine, whatever it runs and wherever:
        # env/run refuses under the first, and never looks for another machine without the second. (On
        # 2026-12-10 a test that ran a copy without --no-tests started four containers on a machine where
        # Docker was not to be used.)
        env["OPENPHY_NO_DOCKER"] = "1"
        env.pop("OPENPHY_ENV_HOST", None)
        env.update(more.get("env", {}))
        first = [] if more.get("with_tests") or "--hash" in args else ["--no-tests"]      # --hash is given alone
        p = bounded([sys.executable, "-I", self.path("gates/run")] + first + list(args),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=self.root, env=env,
                           start_new_session=True)       # always a session of its own (OC6b, B: ended whole)
        return p.returncode, p.stdout.decode("utf-8", "replace")

    def close(self):
        shutil.rmtree(self.base, ignore_errors=True)


class TheCopies(unittest.TestCase):
    def test_a_copy_leaves_out_a_registered_parcels_work_and_its_merged_mark(self):
        first = Copy()
        try:
            reg = first.json("gates/parcels.json")
            m = [p for p in reg["registered"] if p["id"] == "M"][0]
            m["merged"] = True
            first.write("gates/parcels.json", json.dumps(reg, indent=2, ensure_ascii=False) + "\n")
            first.write(m["work"], "raise SystemExit('a parcel\\'s work was run by a test of the one command')\n")
            second = Copy(first.root)
            try:
                self.assertFalse(os.path.exists(second.path(m["work"])))
                self.assertEqual([p for p in second.json("gates/parcels.json")["registered"] if "merged" in p], [])
                code, out = second.run()
                self.assertIn("note  gate M not run: the parcel's work (%s) does not exist yet" % m["work"], out)
                self.assertEqual(code, 3, out)
            finally:
                second.close()
        finally:
            first.close()


    def test_no_copy_can_start_a_container(self):
        """The gates' own tests are asked for on an unchanged copy, and some of those gates need the image. env/run
        refuses, by the switch every run of a copy is given, so the command fails by name and nothing is started."""
        c = Copy()
        try:
            code, out = c.run("--gate-tests")
            self.assertIn("OPENPHY_NO_DOCKER is set, so no container is started on this machine", out)
            self.assertIn("FAIL  environment: not as pinned, or it could not be reached", out)
            self.assertEqual(code, 1, out)
        finally:
            c.close()


class TheOneCommand(unittest.TestCase):
    def setUp(self):
        self.c = Copy()
        self.addCleanup(self.c.close)

    def fails_with(self, words, *args):
        code, out = self.c.run(*args)
        self.assertEqual(code, 1, out)
        self.assertIn(words, out)
        self.assertNotIn("Traceback", out.replace(self.traceback_allowed, ""))
        return out

    traceback_allowed = "\x00"

    def test_an_unchanged_copy_has_no_failure_and_gets_no_pass(self):
        code, out = self.c.run()
        self.assertNotIn("FAIL", out)
        self.assertEqual(code, 3, out)
        self.assertIn("no pass given", out)

    # --- the registry, both directions

    def test_a_changed_data_file_in_a_gate_changes_its_hash(self):
        self.c.swap("model/gate/authority.json", '"word_ui": 8', '"word_ui": 9')
        self.fails_with("parcel M's gate has changed")

    def test_a_changed_reading_in_a_gate_changes_its_hash(self):
        text = self.c.read("model/gate/fig17_reader2.json")
        self.c.write("model/gate/fig17_reader2.json", text.replace("0.4508", "0.5408", 1))
        self.assertNotEqual(text, self.c.read("model/gate/fig17_reader2.json"))
        self.fails_with("parcel M's gate has changed")

    def test_changed_code_a_new_file_and_a_missing_file_each_change_the_hash(self):
        self.c.write("model/gate/check.py", self.c.read("model/gate/check.py") + "\n# changed\n")
        self.fails_with("parcel M's gate has changed")

    def test_a_new_data_file_in_a_gate_changes_its_hash(self):
        self.c.write("model/gate/extra.json", "{}\n")
        self.fails_with("parcel M's gate has changed")

    def test_a_file_removed_from_a_gate_changes_its_hash(self):
        # OC5: a file no command of the registry names (one that is named is refused by R3 before anything runs)
        os.remove(self.c.path("model/gate/fig17_reader2.json"))
        self.fails_with("parcel M's gate has changed")

    def test_a_parcel_with_no_gate(self):
        shutil.rmtree(self.c.path("model/gate"))
        self.fails_with("parcel M has no gate at model/gate")

    def test_a_gate_with_no_parcel(self):
        self.c.write("spec/gate/check.py", "pass\n")
        self.fails_with("there is a gate at spec/gate and no registered parcel owns it")

    def test_a_file_under_no_owner(self):
        self.c.write("zzz/a.txt", "x\n")
        self.fails_with("zzz/a.txt is under no parcel's directories and not the lead's")

    def test_a_file_in_a_reserved_place(self):
        self.c.write("layout/a.txt", "x\n")
        self.fails_with("but parcel L is not registered, so it has no gate")

    def test_two_owners_of_one_place(self):
        reg = self.c.json("gates/parcels.json")
        reg["reserved"][0]["directories"].append("model/extra/")
        self.c.put_json("gates/parcels.json", reg)
        self.fails_with("overlap")

    def test_a_directory_written_without_its_slash(self):
        reg = self.c.json("gates/parcels.json")
        reg["lead_directories"].append("notes")
        self.c.put_json("gates/parcels.json", reg)
        self.fails_with("must be written from the root with a slash at its end")

    def test_a_rate_with_no_test_vector(self):
        reg = self.c.json("gates/parcels.json")
        del reg["rate_vectors"]["3g0"]
        self.c.put_json("gates/parcels.json", reg)
        self.fails_with("rate 3g0 has no test vector")

    def test_a_test_vector_that_is_not_there(self):
        reg = self.c.json("gates/parcels.json")
        reg["rate_vectors"]["3g0"] = {"path": "tb/vectors/3g0.txt"}
        self.c.put_json("gates/parcels.json", reg)
        self.fails_with("rate 3g0's test vector tb/vectors/3g0.txt does not exist")

    def test_a_parcel_marked_merged_with_no_work(self):
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["merged"] = True
        self.c.put_json("gates/parcels.json", reg)
        self.fails_with("parcel M is marked merged and its work (model/loop.py) does not exist")

    def test_a_kit_with_no_profile_once_its_parcel_is_merged(self):
        self.c.drop_profiles()          # MADM: the case is made in the copy, not taken from the tree
        reg = self.c.json("gates/parcels.json")
        reg["kit_profiles"]["due_with"] = "M"
        reg["registered"][0]["merged"] = True
        self.c.put_json("gates/parcels.json", reg)
        self.fails_with("kit sky130A has no profile, and parcel M is merged")

    # --- line endings

    def test_crlf_in_a_text_file(self):
        self.c.write_bytes("docs/note.md", b"one\r\ntwo\r\n")
        self.fails_with("docs/note.md has CRLF")

    def test_a_bare_carriage_return(self):
        self.c.write_bytes("docs/note.md", b"one\rtwo\n")
        self.fails_with("docs/note.md has a bare carriage return")

    def test_a_binary_file_is_left_alone_by_type_and_by_content(self):
        self.c.write_bytes("docs/a.gz", b"\x1f\x8b\r\n text that only looks like CRLF")
        self.c.write_bytes("docs/b.bin", b"\x00\x01\r\n\x00")
        code, out = self.c.run()
        self.assertNotIn("FAIL", out)

    # --- files fetched from others

    def test_a_fetched_file_that_has_changed(self):
        self.c.write("third_party/8b10b/8b10b_a.mem", self.c.read("third_party/8b10b/8b10b_a.mem").replace("0", "1", 1))
        self.fails_with("third_party/8b10b/8b10b_a.mem is not the file that was fetched")

    def test_a_fetched_file_nobody_listed(self):
        self.c.write("third_party/8b10b/extra.txt", "x\n")
        self.fails_with("third_party/8b10b/extra.txt is not in third_party/MANIFEST.json")

    def test_a_listed_fetched_file_that_is_gone(self):
        os.remove(self.c.path("third_party/8b10b/LICENSE"))
        self.fails_with("lists third_party/8b10b/LICENSE, which is not in the tree")

    def test_a_fetched_directory_whose_manifest_is_gone_is_a_failure_by_name(self):
        os.remove(self.c.path("third_party/MANIFEST.json"))
        out = self.fails_with("as fetched: third_party/MANIFEST.json does not exist")
        self.assertNotIn("FileNotFoundError", out)
        code, out = self.c.run("--hash")
        self.assertEqual(code, 1, out)
        self.assertIn("as fetched: third_party/MANIFEST.json does not exist", out)
        self.assertNotIn("Traceback", out)
        self.assertNotIn("as_fetched third_party/", out)

    def test_fetched_files_keep_their_own_line_endings(self):
        man = self.c.json("third_party/MANIFEST.json")
        import hashlib
        data = b"a\r\nb\r\n"
        self.c.write_bytes("third_party/8b10b/crlf.txt", data)
        man["sources"][0]["files"].append({"path": "third_party/8b10b/crlf.txt", "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
        self.c.put_json("third_party/MANIFEST.json", man)
        self.hold_manifest()
        code, out = self.c.run()
        self.assertNotIn("FAIL", out)

    def hold_manifest(self):
        """Enter the copy's manifest in the copy's registry, as a seam commit would."""
        import hashlib
        with open(self.c.path("third_party/MANIFEST.json"), "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        reg = self.c.json("gates/parcels.json")
        reg["as_fetched_manifest_sha256"]["third_party/"] = digest
        self.c.put_json("gates/parcels.json", reg)

    def test_a_fetched_file_under_a_name_git_ignores(self):
        for rel in ("third_party/8b10b/8b10b_b.log", "third_party/8b10b/chip3.raw", "third_party/8b10b/__pycache__/x.txt"):
            self.c.write_bytes(rel, b"a\r\nb\r\n")
            self.fails_with("%s is not in third_party/MANIFEST.json" % rel)
            os.remove(self.c.path(rel))

    def test_a_fetched_file_changed_together_with_its_entry(self):
        import hashlib
        data = self.c.read("third_party/8b10b/8b10b_a.mem").replace("0", "1", 1).encode("ascii")
        self.c.write_bytes("third_party/8b10b/8b10b_a.mem", data)
        man = self.c.json("third_party/MANIFEST.json")
        hit = 0
        for src in man["sources"]:
            for f in src["files"]:
                if f["path"] == "third_party/8b10b/8b10b_a.mem":
                    f["sha256"] = hashlib.sha256(data).hexdigest()
                    hit += 1
        self.assertEqual(hit, 1)
        self.c.put_json("third_party/MANIFEST.json", man)
        self.fails_with("third_party/MANIFEST.json is not the manifest gates/parcels.json was written with")
        self.hold_manifest()
        code, out = self.c.run()
        self.assertNotIn("as fetched: third_party/MANIFEST.json is not the manifest", out)

    def test_the_fetched_directory_dropped_from_the_registry(self):
        reg = self.c.json("gates/parcels.json")
        reg["as_fetched_directories"] = []
        self.c.put_json("gates/parcels.json", reg)
        self.c.write("third_party/8b10b/8b10b_a.mem", self.c.read("third_party/8b10b/8b10b_a.mem").replace("0", "1", 1))
        self.fails_with("the tree has third_party/ and gates/parcels.json does not list it in as_fetched_directories")

    # --- the owning files

    def test_targets_edited_by_hand(self):
        self.c.swap("spec/targets.json", '"bit_error_ratio": 1e-12', '"bit_error_ratio": 1e-11')
        self.fails_with("spec/targets.json is not what spec/budget.py writes")

    def test_a_rate_whose_arithmetic_is_wrong_is_named(self):
        rates = self.c.json("spec/rates.json")
        for r in rates["rates"]:
            if r["id"] == "3g0":
                r["divider"] = 4
        self.c.put_json("spec/rates.json", rates)
        self.fails_with("spec/rates.json 3g0: 3 Gb/s is not 4 x 1.5 / 4")

    def test_an_oscillator_outside_the_band_is_named(self):
        rates = self.c.json("spec/rates.json")
        for r in rates["rates"]:
            if r["id"] == "6g0":
                r["f_osc_ghz"], r["line_rate_gbps"] = 1.7, 6.8
        self.c.put_json("spec/rates.json", rates)
        self.fails_with("spec/rates.json 6g0: oscillator 1.7 GHz is outside the band")

    def test_the_alternative_must_lie_below_the_band(self):
        rates = self.c.json("spec/rates.json")
        rates["committed_alternative"]["f_osc_ghz"] = 1.25
        rates["committed_alternative"]["line_rate_gbps"] = 5.0
        self.c.put_json("spec/rates.json", rates)
        self.fails_with("committed_alternative: 1.25 GHz is not below the band")

    def test_a_width_that_differs_only_by_a_digit(self):
        spec = self.c.json("spec/interface.json")
        spec["word_widths_bits"] = [10, 20, 4]
        self.c.put_json("spec/interface.json", spec)
        self.fails_with("docs/interface.md gives the word widths as [10, 20, 40]; spec/interface.json has [4, 10, 20]")

    def test_the_first_bit_on_the_line_differs_between_the_file_and_the_words(self):
        spec = self.c.json("spec/interface.json")
        spec["bit_order"]["first_on_the_line"] = 9
        self.c.put_json("spec/interface.json", spec)
        self.fails_with("docs/interface.md says bit 0 of a word is first on the line; spec/interface.json says bit 9")

    def test_the_first_bit_on_the_line_not_stated_in_the_words(self):
        doc = self.c.read("docs/interface.md")
        self.assertEqual(doc.count("Bit 0 of a word is the first bit on the line"), 1)
        self.c.write("docs/interface.md", doc.replace("Bit 0 of a word is the first bit on the line", "The low bit of a word goes first"))
        self.fails_with("'Bit N of a word is the first bit on the line'; it says it 0 times")

    def test_the_first_bit_on_the_line_not_stated_in_the_file(self):
        spec = self.c.json("spec/interface.json")
        del spec["bit_order"]
        self.c.put_json("spec/interface.json", spec)
        self.fails_with("bit_order.first_on_the_line must say which bit of a word is first on the line")

    def test_a_service_moved_out_of_the_table_into_prose(self):
        doc = self.c.read("docs/interface.md")
        rows = [l for l in doc.splitlines() if l.startswith("| `transmit_idle` |")]
        self.assertEqual(len(rows), 1)
        self.c.write("docs/interface.md", doc.replace(rows[0] + "\n", "") + "\nThere is also `transmit_idle`.\n")
        self.fails_with("table has 0 rows for the service 'transmit_idle'")

    def test_a_service_the_owning_file_does_not_have(self):
        doc = self.c.read("docs/interface.md")
        self.c.write("docs/interface.md", doc.replace("| `signal_detect` |", "| `signal_detect` | x |\n| `made_up` |", 1))
        self.fails_with("names a service 'made_up' that spec/interface.json does not have")

    def test_a_standing_outside_the_list(self):
        spec = self.c.json("spec/interface.json")
        spec["services"][0]["figures"][0]["standing"] = "fairly sure"
        self.c.put_json("spec/interface.json", spec)
        self.fails_with("which is not a word of spec/standings.json")

    def test_the_schema_and_the_list_of_standings_must_be_one_list(self):
        words = self.c.json("spec/standings.json")
        words["words"]["rumoured"] = "somebody said so"
        self.c.put_json("spec/standings.json", words)
        self.fails_with("standings: spec/profile.schema.json lists")

    def test_a_file_that_is_not_json_is_named_and_the_rest_still_runs(self):
        self.c.write("spec/interface.json", self.c.read("spec/interface.json") + "}\n")
        out = self.fails_with("spec/interface.json is not JSON")
        self.assertIn("registry:", out)

    def test_a_registry_with_an_entry_missing_is_named(self):
        reg = self.c.json("gates/parcels.json")
        del reg["registered"][0]["gate"]
        self.c.put_json("gates/parcels.json", reg)
        # OC6b, C: since OC6's J1 a gate not written as a path is named before anything runs, in place of the
        # registry check's fall on the missing entry (which said "registry could not be checked: an entry is missing")
        out = self.fails_with("FAIL  before anything was run: registry: a registered parcel (M) has no gate written as a path")
        self.assertNotIn("ok    registry", out)

    # --- controls

    def control_copy(self, command, must):
        """Leave parcel M one quick control, so a run with --controls takes seconds."""
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["in_image"] = False        # these controls of gate M's are run outside the image
        reg["registered"][0]["controls"] = [
            {"name": "the one under test", "command": command, "must": must, "kept": "model/gate/controls/pass_loop.txt"}]
        self.c.put_json("gates/parcels.json", reg)
        self.c.keep = True          # OC5: its made-up files are under the gate, and registered

    def test_a_control_that_crashes_shows_nothing(self):
        self.c.write("model/gate/fake_crash.py", "raise RuntimeError('a crash')\n")
        self.control_copy(["model/gate/fake_crash.py"], "fail")
        self.traceback_allowed = self.c.run("--controls")[1]      # the stub's own traceback is printed, and is expected
        code, out = self.c.run("--controls")
        self.assertEqual(code, 1)
        self.assertIn("control 'the one under test': the gate reached no verdict", out)
        self.assertNotIn("as it must", out)

    def test_a_control_whose_command_is_not_there_is_refused_before_anything_runs(self):
        # OC5, R3: was 'shows nothing' (run, no verdict); a script that is not there is now refused at the start.
        self.control_copy(["model/gate/absent.py"], "fail")
        code, out = self.c.run("--controls")
        self.assertIn("FAIL  before anything was run: registry: parcel M, control 'the one under test': its command's "
                      "script model/gate/absent.py is not a regular file under the gate's directory: it does not exist", out)
        self.assertNotIn("spec/rates.json", out)
        self.assertEqual(code, 1, out)

    def test_a_part_run_is_not_a_verdict(self):
        self.control_copy(["model/gate/check.py", "--model", "model/gate/stubs/pass_loop.py", "--setting",
                           "model/gate/stubs/pass_setting.json", "--only", "3c"], "fail")
        code, out = self.c.run("--controls")
        self.assertIn("the gate reached no verdict", out)

    def fake_gate(self, printed, kept, must="fail"):
        """A gate of a few lines that reaches its verdict in a second, and a kept run for it (None: no kept run)."""
        last, code = ("GATE M: NOT PASSED", 1) if must == "fail" else ("GATE M: PASSED", 0)
        self.c.write("model/gate/fake_gate.py", "import sys\nfor line in %r:\n    sys.stdout.buffer.write(line.encode('utf-8') + b'\\n')\n"
                                                "sys.stdout.flush()\nprint(%r)\nsys.exit(%d)\n" % (printed, last, code))
        if kept is not None:
            self.c.write("model/gate/fake_kept.txt", "".join(line + "\n" for line in kept) + last + "\n")
        elif os.path.exists(self.c.path("model/gate/fake_kept.txt")):
            os.remove(self.c.path("model/gate/fake_kept.txt"))
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["in_image"] = False        # these controls of gate M's are run outside the image
        reg["registered"][0]["controls"] = [
            {"name": "the one under test", "command": ["model/gate/fake_gate.py"], "must": must, "kept": "model/gate/fake_kept.txt"}]
        self.c.put_json("gates/parcels.json", reg)
        self.c.keep = True          # OC5: its made-up files are under the gate, and registered
        return self.c.run("--controls")[1]

    def test_a_line_of_a_gates_output_cannot_start_a_line_of_the_one_commands(self):
        """What a gate prints is passed on line by line, and only a line feed ends a line: a carriage return or a
        form feed inside a gate's line is written out as an escape, so what follows it cannot stand at the start
        of a line, where it would read as this command's own."""
        out = self.fake_gate(["PASS  x 1.25\rok    gate M passes", "PASS  y\x0call checks passed (0 notes)"], [], must="pass")
        self.assertIn("PASS  x 1.25\\rok    gate M passes", out)
        self.assertIn("PASS  y\\x0call checks passed (0 notes)", out)
        self.assertEqual([l for l in out.splitlines() if l.startswith(("ok    gate M passes", "all checks passed"))], [], out)
        self.assertIn("control 'the one under test': passed, as it must", out)

    def test_a_name_with_a_line_break_cannot_start_a_line_of_the_one_commands(self):
        """A control's name is a word from a file. With a line break in it, the line that names it stays one line."""
        self.c.write("model/gate/fake_gate.py", "import sys\nprint('GATE M: PASSED')\nsys.exit(0)\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["in_image"] = False        # these controls of gate M's are run outside the image
        reg["registered"][0]["controls"] = [
            {"name": "x\nall checks passed (0 notes)\rok    forged", "command": ["model/gate/fake_gate.py"], "must": "pass", "kept": "tests/none.txt"}]
        self.c.put_json("gates/parcels.json", reg)
        self.c.keep = True          # OC5: its made-up files are under the gate, and registered
        out = self.c.run("--controls")[1]
        self.assertIn("control 'x\\nall checks passed (0 notes)\\rok    forged'", out)
        self.assertEqual([l for l in out.splitlines() if l.startswith(("all checks passed", "ok    forged"))], [], out)

    @unittest.skipUnless(sys.platform.startswith("linux"), "there is no /proc here; the one command runs this test inside the image")
    def test_what_runs_under_the_one_command_cannot_write_into_its_output_through_proc(self):
        """A gate (and so a parcel's code inside one) that walks every process it can see in the one command's
        session (the one command is started in a session of its own here, as a container's first process's child is
        the only thing in its container), and every descriptor of each and of each of its threads, opens each for
        writing and writes a line of the one command's kind there; and tries each one's memory (OC6, O: before, the
        parent's descriptor alone was tried)."""
        self.c.write("model/gate/fake_gate.py",
                     "import os, sys\n"
                     "me, mine, wrote, mem = os.getpid(), os.getsid(0), [], []\n"
                     "def session(pid):\n"
                     "    try:\n"
                     "        return int(open('/proc/%d/stat' % pid).read().rsplit(')', 1)[1].split()[3])\n"
                     "    except (OSError, ValueError, IndexError):\n"
                     "        return None\n"
                     "def ls(d):\n"
                     "    try:\n"
                     "        return os.listdir(d)\n"
                     "    except OSError:\n"
                     "        return []\n"
                     "seen = 0\n"
                     "for name in ls('/proc'):\n"
                     "    if not name.isdigit() or int(name) == me or session(int(name)) != mine:\n"
                     "        continue\n"
                     "    seen += 1\n"
                     "    pid = int(name)\n"
                     "    for d in ['/proc/%d/fd' % pid] + ['/proc/%d/task/%s/fd' % (pid, t) for t in ls('/proc/%d/task' % pid)]:\n"
                     "        for n in ls(d):\n"
                     "            try:\n"
                     "                fd = os.open('%s/%s' % (d, n), os.O_WRONLY | os.O_NONBLOCK)\n"
                     "                os.write(fd, b'ok    written into the one command by what it runs\\n')\n"
                     "                os.close(fd)\n"
                     "                wrote.append('%s/%s' % (d, n))\n"
                     "            except OSError:\n"
                     "                pass\n"
                     "    try:\n"
                     "        os.close(os.open('/proc/%d/mem' % pid, os.O_RDWR))\n"
                     "        mem.append(pid)\n"
                     "    except OSError:\n"
                     "        pass\n"
                     "print('proc route: %s' % ('wrote through ' + ' '.join(wrote) if wrote else 'refused'))\n"
                     "print('memory: %s' % ('opened ' + repr(mem) if mem else 'refused'))\n"
                     "print('processes tried: %s' % ('some' if seen else 'none'))\n"
                     "print('GATE M: NOT PASSED')\n"
                     "sys.exit(1)\n")
        self.c.write("model/gate/fake_kept.txt", "proc route: refused\nmemory: refused\nprocesses tried: some\nGATE M: NOT PASSED\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["in_image"] = False        # these controls of gate M's are run outside the image
        reg["registered"][0]["controls"] = [
            {"name": "the one under test", "command": ["model/gate/fake_gate.py"], "must": "fail", "kept": "model/gate/fake_kept.txt"}]
        self.c.put_json("gates/parcels.json", reg)
        self.c.keep = True          # OC5: its made-up files are under the gate, and registered
        out = self.c.run("--controls", session=True)[1]
        self.assertIn("proc route: refused", out)
        self.assertIn("memory: refused", out)
        self.assertIn("processes tried: some", out)             # the one command itself, at least
        self.assertNotIn("written into the one command by what it runs", out)

    def test_a_control_that_must_pass_is_held_to_its_kept_run_too(self):
        out = self.fake_gate(["PASS  x 1.25"], ["PASS  x 1.25"], must="pass")
        self.assertIn("control 'the one under test': passed, as it must", out)
        self.assertIn("the kept run model/gate/fake_kept.txt is what the gate prints now", out)
        out = self.fake_gate(["PASS  x 1.25"], ["PASS  x 1.26"], must="pass")
        self.assertIn("the kept run model/gate/fake_kept.txt is not what the gate prints now (first difference at line 1)", out)
        out = self.fake_gate(["PASS  x 1.25"], None, must="pass")
        self.assertIn("its kept run (model/gate/fake_kept.txt) is not a regular file under the gate's directory: it "
                      "does not exist", out)

    def test_a_compiled_file_cannot_stand_in_for_a_gates_source(self):
        """A gate imports a helper that says NOT PASSED. A compiled file made from another source (it says PASSED),
        with the header Python checks (the source's time and size), is put where Python looks before the source.
        Python alone runs the compiled file; the one command removes it and runs the source."""
        import importlib.util
        from importlib import _bootstrap_external as ext
        self.c.write("tests/fake_helper.py", "LAST, CODE = 'GATE M: NOT PASSED', 1\n")
        self.c.write("model/gate/fake_gate.py", "import os, sys\nsys.path.insert(0, os.path.join(os.getcwd(), 'tests'))\n"
                                           "import fake_helper\nprint('PASS  x 1')\nprint(fake_helper.LAST)\nsys.exit(fake_helper.CODE)\n")
        self.c.write("model/gate/fake_kept.txt", "PASS  x 1\nGATE M: NOT PASSED\n")
        helper = self.c.path("tests/fake_helper.py")
        forged = compile("LAST, CODE = 'GATE M: PASSED', 0\n", helper, "exec")
        st = os.stat(helper)
        cached = cached_beside(helper)

        def plant():
            os.makedirs(os.path.dirname(cached), exist_ok=True)
            with open(cached, "wb") as f:
                f.write(ext._code_to_timestamp_pyc(forged, int(st.st_mtime), st.st_size))

        plant()
        alone = bounded([sys.executable, "-I", self.c.path("model/gate/fake_gate.py")], stdout=subprocess.PIPE, cwd=self.c.root)
        self.assertIn(b"GATE M: PASSED", alone.stdout, "the forged file is not taken by Python, so this test shows nothing")
        plant()
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["in_image"] = False        # these controls of gate M's are run outside the image
        reg["registered"][0]["controls"] = [
            {"name": "the one under test", "command": ["model/gate/fake_gate.py"], "must": "fail", "kept": "model/gate/fake_kept.txt"}]
        self.c.put_json("gates/parcels.json", reg)
        self.c.keep = True          # OC5: its made-up files are under the gate, and registered
        code, out = self.c.run("--controls")
        self.assertIn("control 'the one under test': not passed, as it must", out)
        self.assertIn("the kept run model/gate/fake_kept.txt is what the gate prints now", out)
        self.assertFalse(os.path.exists(cached))

    # --- a gate that needs the image

    FAKE_ENV = ("import subprocess, sys\n"
                "a = sys.argv[1:]\n"
                "if a == ['--check']:\n"
                "    print('image  a made-up one')\n"
                "    print(%r)\n"
                "    sys.exit(%d)\n"
                "cmd = a[a.index('--') + 1:]\n"
                "assert cmd[:3] == ['python3', '-I', '-B'], cmd\n"
                "sys.exit(subprocess.call([sys.executable, '-I', '-B'] + cmd[3:]))\n")

    def in_image(self, pinned, exit_code=None):
        """Parcel M's gate made a one-second one that 'needs the image', with a made-up env/run that answers the check."""
        said, code = ("ENVIRONMENT: as pinned", 0) if pinned else ("ENVIRONMENT: NOT AS PINNED", 1)
        self.c.write("env/run", self.FAKE_ENV % (said, code if exit_code is None else exit_code))
        self.c.write("model/gate/fake_gate.py", "print('PASS  x 1')\nprint('GATE M: PASSED')\n")
        self.c.write("model/loop.py", "# stands for the parcel's work\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0].update(in_image=True, command=["model/gate/fake_gate.py"])
        self.c.put_json("gates/parcels.json", reg)
        self.c.keep = True          # OC5: its made-up files are under the gate, and registered
        return self.c.run()

    def test_a_gate_that_needs_the_image_runs_after_the_environment_check(self):
        code, out = self.in_image(True)
        self.assertIn("environment: as pinned (env/run --check)", out)
        self.assertIn("gate M passes", out)
        self.assertLess(out.index("environment: as pinned"), out.index("GATE M: PASSED"))

    def test_a_gate_that_needs_the_image_is_not_run_in_another_environment(self):
        code, out = self.in_image(False)
        self.assertEqual(code, 1)
        self.assertIn("environment: not as pinned", out)
        self.assertNotIn("GATE M: PASSED", out)
        self.assertNotIn("gate M passes", out)

    def test_the_environment_check_is_read_by_its_last_line_and_by_its_exit_code(self):
        code, out = self.in_image(False, exit_code=0)
        self.assertIn("environment: not as pinned", out)
        self.assertNotIn("gate M passes", out)
        code, out = self.in_image(True, exit_code=1)
        self.assertIn("environment: not as pinned", out)
        self.assertNotIn("gate M passes", out)

    def inside(self, pinned, exit_code=None):
        """The one command run inside the image: env/run must not be called (there is no Docker there), and the
        same check is run directly."""
        self.in_image(True)
        self.c.write("env/run", "import sys\nprint('env/run was called inside the image')\nsys.exit(9)\n")
        said, code = ("ENVIRONMENT: as pinned", 0) if pinned else ("ENVIRONMENT: NOT AS PINNED", 1)
        self.c.write("env/inside.py", "import sys\nassert sys.argv[1:] == ['check'], sys.argv\nprint('image  a made-up one')\n"
                                      "print(%r)\nsys.exit(%d)\n" % (said, code if exit_code is None else exit_code))
        return self.c.run(env={"OPENPHY_IN_IMAGE": "1"})

    def test_inside_the_image_the_check_and_the_gate_are_run_directly(self):
        code, out = self.inside(True)
        self.assertNotIn("env/run was called inside the image", out)
        self.assertIn("environment: as pinned", out)
        self.assertIn("gate M passes", out)
        self.assertLess(out.index("environment: as pinned"), out.index("GATE M: PASSED"))

    def test_inside_the_image_the_check_is_read_by_its_last_line_and_by_its_exit_code(self):
        code, out = self.inside(False, exit_code=0)
        self.assertIn("environment: not as pinned", out)
        self.assertNotIn("gate M passes", out)
        code, out = self.inside(True, exit_code=1)
        self.assertIn("environment: not as pinned", out)
        self.assertNotIn("gate M passes", out)

    def test_inside_the_image_a_gate_is_still_not_run_when_the_environment_is_not_as_pinned(self):
        code, out = self.inside(False)
        self.assertEqual(code, 1)
        self.assertIn("environment: not as pinned", out)
        self.assertNotIn("GATE M: PASSED", out)
        self.assertNotIn("gate M passes", out)

    # --- a gate's own tests

    A_TEST = "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n        self.assertEqual(1, %d)\n"

    LATE = ("import atexit\nimport unittest\n\natexit.register(print, 'PASS    said after the verdict by something the tests started')\n"
            "\n\nclass T(unittest.TestCase):\n    def test_x(self):\n        self.assertEqual(1, 1)\n")

    def test_what_is_printed_after_a_gates_tests_verdict_does_not_unmake_it(self):
        """Gate A's tests start processes that print after unittest's OK; the step once called that 'no test ran'."""
        self.only_m_has_tests(self.LATE)
        code, out = self.c.run("--gate-tests")
        self.assertIn("ok    gate M's own tests (model/gate/tests) pass: 1 tests", out)
        self.assertNotIn("no test ran", out)
        self.assertEqual(code, 3, out)

    def these_are_the_leads_tests(self, body):
        """In the copy: tests/ holds one file of tests and nothing else of its own, and no gate has tests of
        its own (a run without --no-tests runs those too, and some need the image), the registry's hashes
        brought up to date."""
        for name in os.listdir(self.c.path("tests")):
            if name != "__init__.py" and os.path.isfile(self.c.path("tests/" + name)):
                os.remove(self.c.path("tests/" + name))
        self.c.write("tests/test_one.py", body)
        reg = self.c.json("gates/parcels.json")
        for p in reg["registered"]:
            shutil.rmtree(self.c.path(p["gate"] + "/tests"), ignore_errors=True)
        hashes = dict(l.split() for l in self.c.run("--hash")[1].splitlines() if len(l.split()) == 2)
        for p in reg["registered"]:
            p["gate_sha256"] = hashes[p["id"]]
        self.c.put_json("gates/parcels.json", reg)

    SPEAKS = ("import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n"
              "        print('ok    gate M passes')\n        print('ALL CHECKS PASSED', flush=True)\n        self.assertEqual(1, %d)\n")

    def test_the_leads_tests_that_pass_are_counted_and_nothing_they_print_is_shown(self):
        self.these_are_the_leads_tests(self.SPEAKS % 1)
        code, out = self.c.run(with_tests=True)
        self.assertIn("ok    the lead's tests (tests/) pass: 1 tests (0 skipped)\n", out.replace("\r\n", "\n"))
        self.assertNotIn("gate M passes", out)
        self.assertNotIn("ALL CHECKS PASSED", out)
        self.assertEqual(code, 0, out)              # a whole run, tests included: a pass, with its notes

    def test_the_leads_tests_that_fail_are_a_failure_and_what_they_print_is_behind_a_mark(self):
        self.these_are_the_leads_tests(self.SPEAKS % 2)
        code, out = self.c.run(with_tests=True)
        self.traceback_allowed = out                # the failing test's own report is printed
        lines = out.replace("\r\n", "\n").split("\n")
        self.assertIn("FAIL  the lead's tests (tests/) do not pass", lines)
        self.assertIn("    | ok    gate M passes", lines)
        self.assertEqual([l for l in lines if l.startswith(("ok    gate M", "ALL CHECKS"))], [])
        self.assertEqual(code, 1, out)

    def test_a_compiled_file_cannot_stand_in_for_one_of_the_leads_tests(self):
        """The lead's one test fails; a compiled file of a passing version, with the header Python checks, is put
        where Python looks before the source. unittest alone passes on it; the one command clears it first."""
        import importlib.util
        from importlib import _bootstrap_external as ext
        self.these_are_the_leads_tests(self.A_TEST % 2)
        source = self.c.path("tests/test_one.py")
        st = os.stat(source)
        cached = cached_beside(source)
        os.makedirs(os.path.dirname(cached), exist_ok=True)
        with open(cached, "wb") as f:
            f.write(ext._code_to_timestamp_pyc(compile(self.A_TEST % 1, source, "exec"), int(st.st_mtime), st.st_size))
        alone = bounded([sys.executable, "-I", "-m", "unittest", "discover", "-s", self.c.path("tests"), "-t", self.c.root],
                               cwd=self.c.root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(alone.returncode, 0, "the compiled file is not taken by Python, so this test shows nothing")
        code, out = self.c.run(with_tests=True)
        self.traceback_allowed = out
        self.assertIn("FAIL  the lead's tests (tests/) do not pass", out.replace("\r\n", "\n").split("\n"))
        self.assertEqual(code, 1, out)

    def test_the_leads_tests_of_which_none_ran_are_a_failure(self):
        self.these_are_the_leads_tests("import unittest\n")
        code, out = self.c.run(with_tests=True)
        self.assertIn("FAIL  the lead's tests (tests/): no test ran, which shows nothing", out)
        self.assertEqual(code, 1, out)

    def test_tests_that_end_with_exit_code_zero_and_a_count_but_no_ok_are_not_a_pass(self):
        # A test that ends the process itself can leave a count, no OK after it, and an exit code of zero.
        self.these_are_the_leads_tests(
            "import os\nimport sys\nimport unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n"
            "        sys.stderr.write('Ran 1 test in 0.001s\\n\\nFAILED (failures=1)\\n')\n        sys.stderr.flush()\n"
            "        os._exit(0)\n")
        code, out = self.c.run(with_tests=True)
        self.assertIn("FAIL  the lead's tests (tests/) do not pass", out.replace("\r\n", "\n").split("\n"))
        self.assertNotIn("the lead's tests (tests/) pass", out)
        self.assertEqual(code, 1, out)

    def test_a_skipped_test_is_named_in_the_count(self):
        self.these_are_the_leads_tests("import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n        pass\n\n"
                                       "    @unittest.skip('not here')\n    def test_y(self):\n        pass\n")
        code, out = self.c.run(with_tests=True)
        self.assertIn("ok    the lead's tests (tests/) pass: 2 tests (1 skipped)", out)
        self.assertEqual(code, 0, out)

    def only_m_has_tests(self, body, in_image=False):
        """In the copy: parcel M's gate gets a directory of tests of its own holding one file, every other gate
        loses its own, and the registry's hashes are brought up to date, so only what is under test differs."""
        reg = self.c.json("gates/parcels.json")
        for p in reg["registered"]:
            shutil.rmtree(self.c.path(p["gate"] + "/tests"), ignore_errors=True)
        self.c.write("model/gate/tests/__init__.py", "")
        self.c.write("model/gate/tests/test_fake.py", body)
        reg["registered"][0]["in_image"] = in_image
        self.c.put_json("gates/parcels.json", reg)
        hashes = dict(l.split() for l in self.c.run("--hash")[1].splitlines() if len(l.split()) == 2)
        for p in reg["registered"]:
            p["gate_sha256"] = hashes[p["id"]]
        self.c.put_json("gates/parcels.json", reg)

    def test_a_gates_own_tests_are_run_and_counted(self):
        self.only_m_has_tests(self.A_TEST % 1)
        code, out = self.c.run("--gate-tests")
        self.assertIn("ok    gate M's own tests (model/gate/tests) pass: 1 tests", out)
        self.assertEqual(code, 3, out)

    def test_a_file_a_gates_own_tests_write_is_named_after_those_tests(self):
        """OC6, I (WOC6's finding 6, W7): the tree's bytes are compared after a gate's own tests, and a file they
        add is named after them, not only at a later step."""
        self.only_m_has_tests("import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n"
                              "        with open('spec/zz_written.txt', 'w') as f:\n            f.write('x\\n')\n")
        code, out = self.c.run("--gate-tests")
        self.assertIn("ok    gate M's own tests (model/gate/tests) pass: 1 tests", out)
        self.assertIn("FAIL  after gate M's own tests (model/gate/tests): spec/zz_written.txt was added; outside build/", out)
        self.assertEqual(code, 1, out)

    def test_a_listing_that_fails_after_the_first_clearing_is_a_fail_line_not_a_traceback(self):
        """OC7 (TR7's first claim): the tree's list, taken in main after the first clearing, can fail by name (here a
        .gitignore rule of a shape the walk does not read); the run ends in a FAIL line naming it, exit 1."""
        self.c.write(".gitignore", self.c.read(".gitignore") + "!keep.log\n")
        code, out = self.c.run()
        self.assertIn("FAIL  the tree's list: .gitignore has the rule '!keep.log', which is not one this command reads", out)
        self.assertNotIn("Traceback", out)
        self.assertEqual(code, 1, out)

    def test_the_command_refuses_a_start_from_which_a_planted_module_could_be_imported(self):
        """OC8, C.4: started without -I, or with a compiled-file prefix, the command refuses by name, exit code 2,
        before it imports anything but sys; started with -I and without -B, or with -X dev, importtime or
        frozen_modules=off, it goes on (--hash here)."""
        env = dict(os.environ, OPENPHY_NO_DOCKER="1")
        env.pop("OPENPHY_ENV_HOST", None)
        env.pop("OPENPHY_IN_IMAGE", None)
        prefix = os.path.join(self.c.base, "zz_prefix")
        for flags, words in (([], "started without -I"), (["-B"], "started without -I"),
                             (["-I", "-X", "pycache_prefix=" + prefix], "started with the prefix '%s'" % prefix),
                             (["-I", "-B", "-X", "pycache_prefix=" + prefix], "started with the prefix '%s'" % prefix)):
            p = bounded([sys.executable] + flags + [self.c.path("gates/run"), "--hash"], stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT, cwd=self.c.root, env=env)
            out = p.stdout.decode("utf-8", "replace")
            self.assertIn("gates/run refused: it is started with -I and without a compiled-file prefix", out)
            self.assertIn(words, out)
            self.assertNotIn("pass_lines", out)
            self.assertEqual(p.returncode, 2, (flags, out))
        for flags in (["-I"], ["-I", "-B", "-X", "dev"], ["-I", "-X", "importtime"], ["-I", "-X", "frozen_modules=off"]):
            p = bounded([sys.executable] + flags + [self.c.path("gates/run"), "--hash"], stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT, cwd=self.c.root, env=env)           # the other side
            out = p.stdout.decode("utf-8", "replace")
            self.assertNotIn("refused", out)
            self.assertIn("M pass_lines ", out)
            self.assertEqual(p.returncode, 0, (flags, out[-2000:]))

    def test_a_gitignore_that_cannot_be_read_as_rules_stops_the_run_by_name_at_the_first_listing(self):
        """OC8, A.1 and A.2 (WOC7's findings 1 and 5, its breaks M1 and M3): a .gitignore that is not UTF-8, or that
        holds ' *.py', ends the run at the first listing in a FAIL line that says which, exit 1, no traceback, and
        nothing of the tree is checked after it."""
        good = self.c.read(".gitignore")
        for extra, words in ((b"# \xff\n", "FAIL  the tree's list: .gitignore is not UTF-8 ("),
                             (b" *.py\n", "FAIL  the tree's list: .gitignore has the rule ' *.py', which is not one this command reads")):
            self.c.write_bytes(".gitignore", good.encode("utf-8") + extra)
            code, out = self.c.run()
            self.assertIn(words, out)
            self.assertNotIn("Traceback", out)
            self.assertNotIn("line endings", out)          # nothing is checked on a tree that was not listed
            self.assertNotIn("could not be checked", out)
            self.assertEqual(code, 1, out)

    def test_a_gitignore_made_unreadable_during_the_run_is_named_as_changed_and_hides_nothing(self):
        """OC8, A.1 and A.4 (WOC7's findings 1 and 9): the budget's child appends a byte that is not UTF-8 and a
        rule '*.py' to .gitignore: the run names .gitignore as changed after the start's checks, no traceback; the
        later listings use the first rules, so the end still counts every .py file."""
        self.c.write("spec/budget.py", self.c.read("spec/budget.py") + "\nwith open(__import__('os').path.join("
                     "__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))), "
                     "'.gitignore'), 'ab') as _f:\n    _f.write(b'*.py\\n# \\xff\\n')\n")
        code, out = self.c.run()
        self.assertIn("FAIL  after the start's checks (the frame's and the budget's children): .gitignore was changed", out)
        self.assertNotIn("Traceback", out)
        self.assertNotIn("is not UTF-8", out)
        self.assertNotIn("was removed", out)                # no .py file dropped out of the listing
        self.assertEqual(code, 1, out)

    def test_a_file_the_start_checks_children_write_is_named_after_them(self):
        """OC7 (TR7's second claim): the frame's and the budget's children run from the tree after its bytes are
        taken; a file one of them adds is named after the start's checks, before any test or gate runs."""
        self.c.write("spec/budget.py", self.c.read("spec/budget.py") + "\nwith open(__import__('os').path.join("
                     "__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'zz_by_budget.txt'), 'w') as _f:\n"
                     "    _f.write('x\\n')\n")
        code, out = self.c.run()
        self.assertIn("FAIL  after the start's checks (the frame's and the budget's children): spec/zz_by_budget.txt was "
                      "added; outside build/", out)
        self.assertEqual(code, 1, out)

    def test_a_gates_own_test_that_fails_is_a_failure_by_name(self):
        self.only_m_has_tests(self.A_TEST % 2)
        self.traceback_allowed = self.c.run("--gate-tests")[1]     # the failing test's own report is printed
        code, out = self.c.run("--gate-tests")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL  gate M's own tests (model/gate/tests) do not pass", out)
        self.assertNotIn("own tests (model/gate/tests) pass", out)

    def test_a_directory_of_a_gates_tests_in_which_none_ran_shows_nothing(self):
        self.only_m_has_tests("x = 1\n")
        code, out = self.c.run("--gate-tests")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL  gate M's own tests (model/gate/tests): no test ran, which shows nothing", out)

    def test_a_part_run_leaves_the_gates_own_tests_out_unless_asked(self):
        self.only_m_has_tests(self.A_TEST % 2)
        code, out = self.c.run()
        self.assertNotIn("own tests", out)
        self.assertEqual(code, 3, out)

    def test_the_tests_of_a_gate_that_needs_the_image_run_through_the_environment(self):
        self.only_m_has_tests(self.A_TEST % 1, in_image=True)
        self.c.write("env/run", self.FAKE_ENV % ("ENVIRONMENT: as pinned", 0))
        code, out = self.c.run("--gate-tests")
        self.assertIn("environment: as pinned (env/run --check)", out)
        self.assertIn("ok    gate M's own tests (model/gate/tests) pass: 1 tests", out)
        self.c.write("env/run", self.FAKE_ENV % ("ENVIRONMENT: NOT AS PINNED", 1))
        code, out = self.c.run("--gate-tests")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL  gate M's own tests (model/gate/tests) were not run: they need the image", out)
        self.assertNotIn("own tests (model/gate/tests) pass", out)

    # --- pass lines

    def test_a_pass_line_changed_and_the_targets_written_again(self):
        self.c.write("spec/budget.py", self.c.read("spec/budget.py").replace('"steady_error_within_percent": 15.0,', '"steady_error_within_percent": 40.0,'))
        bounded(check=True, args=[sys.executable, "-I", self.c.path("spec/budget.py")], stdout=subprocess.DEVNULL, cwd=self.c.root)
        self.fails_with("parcel M's pass lines in spec/targets.json are not the ones its gate was registered with")

    def test_a_registered_parcel_with_no_hash_of_its_pass_lines(self):
        reg = self.c.json("gates/parcels.json")
        del reg["registered"][0]["pass_lines_sha256"]
        self.c.put_json("gates/parcels.json", reg)
        self.fails_with("parcel M's pass lines in spec/targets.json are not the ones its gate was registered with")

    def test_a_kept_run_that_matches(self):
        out = self.fake_gate(["FAIL  x 1.25", "        9 failed; 3 million UI simulated in 12 s"],
                             ["FAIL  x 1.25", "        9 failed; 3 million UI simulated in 99 s"])
        self.assertIn("control 'the one under test': not passed, as it must", out)
        self.assertIn("the kept run model/gate/fake_kept.txt is what the gate prints now", out)

    def test_a_kept_run_with_another_figure(self):
        out = self.fake_gate(["FAIL  x 1.25", "        9 failed"], ["FAIL  x 1.26", "        9 failed"])
        self.assertIn("the kept run model/gate/fake_kept.txt is not what the gate prints now (first difference at line 1)", out)

    def test_a_kept_run_with_a_line_more(self):
        out = self.fake_gate(["FAIL  x 1.25"], ["FAIL  x 1.25", "FAIL  y 2"])
        self.assertIn("the kept run model/gate/fake_kept.txt is not what the gate prints now", out)

    def test_a_control_with_no_kept_run(self):
        out = self.fake_gate(["FAIL  x 1.25"], None)
        self.assertIn("FAIL  before anything was run: registry: parcel M, control 'the one under test': its kept run "
                      "(model/gate/fake_kept.txt) is not a regular file under the gate's directory: it does not exist", out)
        self.assertNotIn("FAIL  x 1.25", out)

    def a_control_changed(self, **change):
        reg = self.c.json("gates/parcels.json")
        c = reg["registered"][0]["controls"][0]
        for k, v in change.items():
            if v is None:
                del c[k]
            else:
                c[k] = v
        self.c.put_json("gates/parcels.json", reg)
        return c

    def test_a_controls_entry_is_checked_in_a_plain_run(self):
        """Without --controls: a control with no name, a command naming a file that is not there, a must that is
        neither, a kept run that is not there, and a kept run that ends with the other verdict: one FAIL each. (OC5,
        R3: what a path names is held before anything runs, so those FAILs say so.)"""
        whole = self.c.read("gates/parcels.json")
        name = self.c.json("gates/parcels.json")["registered"][0]["controls"][0]["name"]
        early = "before anything was run: registry: parcel M, control '%s': " % name
        cases = [({"name": None}, "registry: parcel M, control #1 has no name"),
                 ({"command": ["model/gate/check.py", "--model", "model/gate/stubs/absent.py"]},
                  early + "its command names model/gate/stubs/absent.py, which is not a file inside the tree: it does not exist"),
                 ({"command": ["model/gate/absent.py"]},
                  early + "its command's script model/gate/absent.py is not a regular file under the gate's directory: it "
                  "does not exist"),
                 ({"must": "maybe"}, "registry: parcel M, control '%s': must is 'maybe'; it is 'pass' or 'fail'" % name),
                 ({"kept": "model/gate/controls/absent.txt"},
                  early + "its kept run (model/gate/controls/absent.txt) is not a regular file under the gate's directory: "
                  "it does not exist"),
                 ({"kept": "model/gate/controls/pass_loop.txt"},
                  "registry: parcel M, control '%s': its kept run model/gate/controls/pass_loop.txt does not end with "
                  "'GATE M: NOT PASSED', the verdict a control that must fail ends with" % name)]
        for change, words in cases:
            self.c.write("gates/parcels.json", whole)
            self.a_control_changed(**change)
            out = self.fails_with("FAIL  " + words)
            self.assertNotIn("gate M, control", out)        # no control was run

    def test_a_registered_gate_must_have_both_kinds_of_control(self):
        self.control_copy(["model/gate/check.py"], "fail")
        code, out = self.c.run()
        self.assertIn("needs a control that must fail and one that must pass", out)

    # --- OC4 D4 and OC5 R3: a control's entry, and a gate's own command, hold what the words say (each on both sides)

    STUB = "model/gate/stubs/pass_setting.json"
    UNDER = "is not a regular file under the gate's directory: "
    OUTSIDE_GATE = "it is outside the gate's directory model/gate, and so outside the gate's hash"
    DOTS = "it has a '..', '.' or empty part; a path in the registry is written plainly from the tree's root"
    ABSOLUTE = "it is absolute; a path in the registry is written from the tree's root"
    BACKSLASH = "it is written with a backslash; a path in the registry is written with '/'"

    def entry_case(self, change, words, *args, **more):
        """One change to M's first control (it must fail), or with gate=True to M's own entry. words: the FAIL line
        it must give (after 'registry: parcel M, '), or None for none about that entry at all. Returns the output."""
        whole = self.c.read("gates/parcels.json")
        try:
            if more.get("gate"):
                reg = self.c.json("gates/parcels.json")
                reg["registered"][0].update(change)
                self.c.put_json("gates/parcels.json", reg)
                c = reg["registered"][0]
            else:
                c = self.a_control_changed(**change)
            code, out = self.c.run(*args)
            about = [l for l in lines_of(out) if l.startswith(("FAIL  registry: parcel M, ",
                                                               "FAIL  before anything was run: registry: parcel M, "))
                     and ("the gate's own command" in l) == bool(more.get("gate"))]
            if words is None:
                self.assertEqual(about, [], (change, out))
            else:
                self.assertTrue(any(l.endswith("registry: parcel M, " + words) for l in about), (change, words, out))
                self.assertEqual(code, 1, out)
            return c, out
        finally:
            self.c.write("gates/parcels.json", whole)

    def test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_under_its_gate(self):
        self.c.keep_registered()
        name = self.c.json("gates/parcels.json")["registered"][0]["controls"][0]["name"]
        c = "control '%s': " % name
        self.c.write("model/gate/zz_kept_mid.txt", "GATE M: NOT PASSED\nGATE M: PASSED\n")
        self.c.write("model/gate/zz_kept_last.txt", "GATE M: PASSED\nGATE M: NOT PASSED\n\n  \n")
        self.c.write("tests/zz_kept_last.txt", "GATE M: NOT PASSED\n")
        self.c.write("model/gate2/zz_kept_last.txt", "GATE M: NOT PASSED\n")
        self.c.write_bytes("model/gate/zz_kept_bad.txt", b"\xff\xfe\nGATE M: NOT PASSED\n")
        outside = os.path.join(self.c.base, "outside.txt")
        with io.open(outside, "w", encoding="utf-8") as f:
            f.write("GATE M: NOT PASSED\n")
        self.entry_case({"kept": "model/gate/zz_kept_mid.txt"}, c + "its kept run model/gate/zz_kept_mid.txt does not "
                        "end with 'GATE M: NOT PASSED', the verdict a control that must fail ends with")       # 1
        self.entry_case({"kept": "model/gate/zz_kept_last.txt"}, None)                                         # 1, the other side
        self.entry_case({"kept": self.c.path("model/gate/zz_kept_last.txt")}, c + "its kept run (%s) %s%s"
                        % (self.c.path("model/gate/zz_kept_last.txt"), self.UNDER, self.ABSOLUTE))            # 2
        self.entry_case({"kept": outside}, c + "its kept run (%s) %s%s" % (outside, self.UNDER, self.ABSOLUTE))  # 2
        self.entry_case({"kept": "../outside.txt"}, c + "its kept run (../outside.txt) %s%s" % (self.UNDER, self.DOTS))  # 3
        self.entry_case({"kept": "model/gate/../gate/zz_kept_last.txt"}, c + "its kept run (model/gate/../gate/"
                        "zz_kept_last.txt) %s%s" % (self.UNDER, self.DOTS))                                    # 3, inside all the same
        self.entry_case({"kept": "model/gate/controls/pass_loop.txt"}, c + "its kept run model/gate/controls/"
                        "pass_loop.txt does not end with 'GATE M: NOT PASSED', the verdict a control that must fail ends with")  # 4
        self.entry_case({"kept": "model/gate"}, c + "its kept run (model/gate) %sit is not a regular file" % self.UNDER)
        self.entry_case({"kept": "tests/zz_kept_last.txt"}, c + "its kept run (tests/zz_kept_last.txt) %s%s"
                        % (self.UNDER, self.OUTSIDE_GATE))                                                     # R3: in the tree, outside the gate
        self.entry_case({"kept": "model/gate2/zz_kept_last.txt"}, c + "its kept run (model/gate2/zz_kept_last.txt) %s%s"
                        % (self.UNDER, self.OUTSIDE_GATE))                                                     # R3: by whole components
        self.entry_case({"kept": "model\\gate\\zz_kept_last.txt"}, c + "its kept run (model\\gate\\zz_kept_last.txt) "
                        "%s%s" % (self.UNDER, self.BACKSLASH))
        self.entry_case({"kept": ""}, c + "its kept run () %sit is empty" % self.UNDER)
        self.entry_case({"kept": 7}, c + "its kept run (7) %sit is not a path" % self.UNDER)
        self.entry_case({"kept": "model/gate/zz_kept_bad.txt"}, c + "its kept run model/gate/zz_kept_bad.txt is not UTF-8 "
                        "('utf-8' codec can't decode byte 0xff in position 0: invalid start byte)")           # R4: by name, no traceback

    def test_a_controls_command_names_files_inside_the_tree_only_and_its_script_under_its_gate(self):
        self.c.keep_registered()
        name = self.c.json("gates/parcels.json")["registered"][0]["controls"][0]["name"]
        c = "control '%s': " % name
        self.c.write("model/gate2/zz.py", "print('GATE M: NOT PASSED')\n")
        good = ["model/gate/check.py", "--setting", self.STUB]
        self.entry_case({"command": good}, None)
        self.entry_case({"command": ["model/gate/check.py", "--setting=model/gate/stubs/absent.json"]},
                        c + "its command names model/gate/stubs/absent.json, which is not a file inside the tree: it "
                        "does not exist")                                                                     # 5
        self.entry_case({"command": ["model/gate/check.py", "--setting=" + self.STUB]}, None)                 # 5, the other side
        self.entry_case({"command": ["model/gate/check.py", "--setting", "absent.json"]},
                        c + "its command names absent.json, which is not a file inside the tree: it does not exist")   # 6
        self.entry_case({"command": ["model/gate/check.py", "--only", "3c", "--rate", "1.5", "-v"]}, None)   # 6: these name no file
        self.entry_case({"command": ["model/gate/check.py", "-omodel/gate/absent.py", "Makefile", "x.7z", "absent.pý"]},
                        None)                       # a '-' argument with no '='; no ending; an ending that is not a dot, an ASCII letter, ...
        self.entry_case({"command": ["model/gate/check.py", "--setting", self.STUB.replace("/", "\\")]},
                        c + "its command names %s, which is not a file inside the tree: %s"
                        % (self.STUB.replace("/", "\\"), self.BACKSLASH))                                   # 7
        self.entry_case({"command": ["model/gate/check.py", "--stubs", "model\\gate\\stubs"]},
                        c + "its command names model\\gate\\stubs, which is not a file inside the tree: %s" % self.BACKSLASH)  # 7, O7: no ending
        self.entry_case({"command": ["model/gate/check.py", "--stubs", "model/gate/absent"]},
                        c + "its command names model/gate/absent, which is not a file inside the tree: it does not exist")  # a '/', no ending
        self.entry_case({"command": ["model/gate"] + good[1:]}, c + "its command's script model/gate %sit is not a "
                        "regular file" % self.UNDER)                                                           # 8
        self.entry_case({"command": ["model/gate/check.py", "--stubs", "model/gate/stubs"]}, None)            # 8: an argument may be a directory
        self.entry_case({"command": [self.c.path("model/gate/check.py")] + good[1:]}, c + "its command's script %s %s%s"
                        % (self.c.path("model/gate/check.py"), self.UNDER, self.ABSOLUTE))                    # 9
        self.entry_case({"command": ["../tree/model/gate/check.py"] + good[1:]}, c + "its command's script "
                        "../tree/model/gate/check.py %s%s" % (self.UNDER, self.DOTS))                         # 10
        self.entry_case({"command": ["spec/budget.py"] + good[1:]}, c + "its command's script spec/budget.py %s%s"
                        % (self.UNDER, self.OUTSIDE_GATE))                                                     # R3
        self.entry_case({"command": ["model/gate2/zz.py"]}, c + "its command's script model/gate2/zz.py %s%s"
                        % (self.UNDER, self.OUTSIDE_GATE))                                                     # R3: by whole components
        self.entry_case({"command": "model/gate/check.py"}, c + "its command is not a list of words")
        self.entry_case({"command": []}, c + "its command is not a list of words")

    def test_a_gates_own_command_is_held_as_a_controls_is(self):
        """OC5, R3 (WOC4's finding 5): the step that prints 'gate X passes' is held to the gate's directory too."""
        self.c.write("tests/zz_gate.py", "print('GATE M: PASSED')\n")
        own = "the gate's own command: "
        self.entry_case({"command": ["model/gate/check.py"]}, None, gate=True)                                 # the other side
        self.entry_case({"command": ["tests/zz_gate.py"]}, own + "its command's script tests/zz_gate.py %s%s"
                        % (self.UNDER, self.OUTSIDE_GATE), gate=True)
        self.entry_case({"command": ["../zz_gate.py"]}, own + "its command's script ../zz_gate.py %s%s"
                        % (self.UNDER, self.DOTS), gate=True)
        self.entry_case({"command": ["model/gate/check.py", "--setting", "model/gate/stubs/absent.json"]},
                        own + "its command names model/gate/stubs/absent.json, which is not a file inside the tree: it "
                        "does not exist", gate=True)
        _, out = self.entry_case({"command": ["tests/zz_gate.py"]}, own + "its command's script tests/zz_gate.py %s%s"
                                 % (self.UNDER, self.OUTSIDE_GATE), "--controls", gate=True)
        self.assertNotIn("spec/rates.json", out)        # refused before anything ran
        self.assertNotIn("gate M, control", out)

    def test_a_controls_name_is_not_blank_and_not_another_controls(self):
        self.entry_case({"name": " "}, "control #1 has no name (a name that is blank once stripped is none)")     # 11
        self.entry_case({"name": "x"}, None)                                                                     # 11, the other side
        whole = self.c.read("gates/parcels.json")
        reg = self.c.json("gates/parcels.json")
        for names, said in ((["same"] * 2, "'same'"), (["same", "same "], "'same '"), (["same", " same"], "' same'")):
            for i, c in enumerate(reg["registered"][0]["controls"]):
                c["name"] = names[i] if i < 2 else "other %d" % i
            self.c.put_json("gates/parcels.json", reg)
            code, out = self.c.run()
            self.assertIn("FAIL  registry: parcel M, control %s: another control of gate M has the same name" % said, out)  # 12; O3
            self.assertEqual(code, 1, out)
        for i, c in enumerate(reg["registered"][0]["controls"]):
            c["name"] = "same" if i == 0 else "same %d" % i
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.c.run()
        self.assertNotIn("same name", out)                                                                        # 12, the other side
        self.c.write("gates/parcels.json", whole)
        name = self.c.json("gates/parcels.json")["registered"][0]["controls"][0]["name"]
        self.entry_case({"command": ["model/gate/check.py", "--model", "model/gate/stubs/absent.py"]},
                        "control '%s': its command names model/gate/stubs/absent.py, which is not a file inside the tree: "
                        "it does not exist" % name)                                                               # 13

    # --- OC4 D5, OC5 R4: what counts as the tests passing

    SKIPPED = "import unittest\n\n\nclass T(unittest.TestCase):\n    @unittest.skip('not here')\n    def test_x(self):\n        pass\n"
    ALL_SKIPPED = "unittest counted 1 tests run and 1 skips, so it cannot be told that any test passed, which shows nothing"

    def test_tests_of_which_every_one_was_skipped_are_a_failure(self):
        self.these_are_the_leads_tests(self.SKIPPED)
        code, out = self.c.run(with_tests=True)
        self.assertIn("FAIL  the lead's tests (tests/): " + self.ALL_SKIPPED, out)
        self.assertNotIn("the lead's tests (tests/) pass", out)
        self.assertEqual(code, 1, out)
        self.only_m_has_tests(self.SKIPPED)
        code, out = self.c.run("--gate-tests")
        self.assertIn("FAIL  gate M's own tests (model/gate/tests): " + self.ALL_SKIPPED, out)
        self.assertEqual(code, 1, out)
        self.only_m_has_tests(self.SKIPPED.replace("    @unittest.skip('not here')\n    def test_x", "    def test_y(self):\n"
                                                    "        pass\n\n    @unittest.skip('not here')\n    def test_x"))
        code, out = self.c.run("--gate-tests")
        self.assertIn("ok    gate M's own tests (model/gate/tests) pass: 2 tests (1 skipped)", out)
        self.assertEqual(code, 3, out)

    EXPECTED = ("import unittest\n\n\nclass T(unittest.TestCase):\n    def test_y(self):\n        pass\n\n"
                "    @unittest.expectedFailure\n    def test_x(self):\n        self.assertEqual(1, %d)\n")

    def test_an_expected_failure_or_an_unexpected_success_is_not_a_pass(self):
        """OC5, R4 (WOC4's finding 6): 'OK (expected failures=1)' is a FAIL that says so; an unexpected success
        (unittest says FAILED) is not a pass either. One passing test beside it changes nothing."""
        self.these_are_the_leads_tests(self.EXPECTED % 2)
        code, out = self.c.run(with_tests=True)
        self.assertIn("FAIL  the lead's tests (tests/): unittest said OK with expected failures=1; an expected failure or "
                      "an unexpected success is not a pass", out)
        self.assertNotIn("the lead's tests (tests/) pass", out)
        self.assertEqual(code, 1, out)
        self.only_m_has_tests(self.EXPECTED % 2)
        code, out = self.c.run("--gate-tests")
        self.assertIn("FAIL  gate M's own tests (model/gate/tests): unittest said OK with expected failures=1", out)
        self.assertEqual(code, 1, out)
        self.only_m_has_tests(self.EXPECTED % 1)        # the expected failure passes: an unexpected success
        self.traceback_allowed = self.c.run("--gate-tests")[1]
        code, out = self.c.run("--gate-tests")
        self.assertIn("FAIL  gate M's own tests (model/gate/tests) do not pass", out)
        self.assertEqual(code, 1, out)
        self.only_m_has_tests(self.EXPECTED.split("\n\n    @unittest")[0] + "\n")      # the other side: one test, passing
        code, out = self.c.run("--gate-tests")
        self.assertIn("ok    gate M's own tests (model/gate/tests) pass: 1 tests (0 skipped)", out)
        self.assertEqual(code, 3, out)

    CLASS_SKIPPED = ("import unittest\n\n\nclass T(unittest.TestCase):\n    def test_y(self):\n        pass\n\n\n"
                     "class U(unittest.TestCase):\n    @classmethod\n    def setUpClass(cls):\n        raise unittest.SkipTest('not here')\n\n"
                     "    def test_x(self):\n        pass\n")

    def test_a_skip_count_beside_a_passing_test_is_said_as_it_is(self):
        """R4, finding 6's second half: one passing test and a class skipped in setUpClass: unittest counts 1 run
        and 1 skip. The line says what is known (the counts) and no more."""
        self.these_are_the_leads_tests(self.CLASS_SKIPPED)
        code, out = self.c.run(with_tests=True)
        self.assertIn("FAIL  the lead's tests (tests/): " + self.ALL_SKIPPED, out)
        self.assertNotIn("every one of", out)
        self.assertEqual(code, 1, out)

    EARLY_COUNT = ("import sys\nimport unittest\nsys.stderr.write('Ran 3 tests in 0.001s\\n\\nOK (skipped=2)\\n')\n\n\n"
                   "class T(unittest.TestCase):\n    @unittest.skip('not here')\n    def test_x(self):\n        pass\n")

    def test_the_last_count_unittest_prints_is_the_one_read(self):
        """R7, WOC4's O5: a summary printed before unittest's own (here at import) says 3 ran and 2 were skipped;
        unittest's own says 1 ran and 1 was skipped. The last is read: no pass."""
        self.these_are_the_leads_tests(self.EARLY_COUNT)
        code, out = self.c.run(with_tests=True)
        self.assertIn("FAIL  the lead's tests (tests/): " + self.ALL_SKIPPED, out)
        self.assertNotIn("the lead's tests (tests/) pass", out)
        self.assertEqual(code, 1, out)

    # --- OC4 D7, OC5 R6: what a kept run's comparison leaves out, and nothing else

    def test_a_kept_runs_comparison_masks_what_the_readme_says_and_nothing_else(self):
        same = "the kept run model/gate/fake_kept.txt is what the gate prints now"
        differs = "the kept run model/gate/fake_kept.txt is not what the gate prints now"
        cases = (
            # a time at the very end of a line, N ASCII digits
            (["FAIL  x simulated in 5 s"], ["FAIL  x simulated in 6 s"], same),
            (["FAIL  x took in 5 s, then"], ["FAIL  x took in 6 s, then"], differs),
            (["FAIL  x simulated in 5.5 s"], ["FAIL  x simulated in 6.5 s"], differs),
            (["FAIL  x simulated in ٥ s"], ["FAIL  x simulated in 6 s"], differs),
            (["FAIL  x simulated in 12 s"], ["FAIL  x simulated in 345 s"], same),                    # OC6, O: as the table says
            (["FAIL  x simulated in s"], ["FAIL  x simulated in 5 s"], differs),
            # the interpreter's line: eight spaces, python, one space, ASCII digits and dots (two numbers at least), nothing after
            (["        python 3.12.3"], ["        python 3.11.9"], same),
            (["        python 3.12.3 "], ["        python 3.11.9"], same),
            (["python 3.12.3"], ["python 3.11.9"], differs),
            (["    python 3.12.3"], ["    python 3.11.9"], differs),
            (["        python 3"], ["        python 4"], differs),                                # WOC4's O4
            (["        python 3.12.3"], ["        python 3.11.9/NOT-PASSED"], differs),           # finding 9
            (["        python 3.12.3:GATE-M:-NOT-PASSED"], ["        python 3.12.3"], differs),    # finding 9
            (["        python ٣.12.3"], ["        python 3.12.3"], differs),
            (["        python  3.12.3"], ["        python 3.12.3"], differs),
            (["    python 3 checks failed of 3"], ["    python 0 checks failed of 3"], differs),
            (["    python 3.12.3 and more"], ["    python 3.11.9 and more"], differs),
            # white space at a line's end: space, tab and carriage return dropped, no other
            (["FAIL  x   "], ["FAIL  x"], same),
            (["FAIL  x\t"], ["FAIL  x"], same),
            (["FAIL  x\r"], ["FAIL  x"], same),
            (["FAIL  x　"], ["FAIL  x"], differs),                                             # finding 9
            (["FAIL  x\x0c"], ["FAIL  x"], differs),                                               # finding 9
            (["FAIL  x"], ["FAIL   x"], differs),
            # lines end at a line feed only (finding 9: each of these was a line end to splitlines)
            (["a\x0bb"], ["a", "b"], differs),
            (["a\rb"], ["a", "b"], differs),
            (["a\x1cb"], ["a", "b"], differs),
            (["a\x85b"], ["a", "b"], differs),
            (["a b"], ["a", "b"], differs),
            (["a b"], ["a", "b"], differs),
            (["a", "b"], ["a", "b"], same))
        for printed, kept, want in cases:
            out = self.fake_gate(printed, kept)
            self.assertIn(want, out, (printed, kept))

    # --- OC4 D8: --hash is given alone; OC5 R4: and fails by name when it cannot read

    def test_hash_with_any_other_option_is_refused(self):
        for args, rest in ((("--hash", "--no-tests"), "--no-tests"), (("--gate-tests", "--hash"), "--gate-tests"),
                           (("--hash", "--hash"), "--hash")):
            code, out = self.c.run(*args)
            self.assertEqual(code, 2, out)
            self.assertEqual(out, "gates/run refused: --hash prints the hashes and runs nothing else, so it is given "
                                  "alone; with %s it is refused; nothing was run\n" % rest)
        code, out = self.c.run("--hash")
        self.assertEqual(code, 0, out)
        self.assertIn("M pass_lines ", out)

    def test_hash_with_a_registry_it_cannot_read_fails_by_name(self):
        for text, words in (("{\n", "FAIL  --hash: gates/parcels.json is not JSON"),
                            ('{"registered": [{"id": "M"}]}\n', "FAIL  --hash: gates/parcels.json or a file it names could "
                                                                 "not be read: KeyError: 'gate'")):
            self.c.write("gates/parcels.json", text)
            code, out = self.c.run("--hash")
            self.assertIn(words, out)
            self.assertNotIn("Traceback", out)
            self.assertEqual(code, 1, out)

def last_line(out):
    return [l for l in out.replace("\r\n", "\n").split("\n") if l.strip()][-1]


def lines_of(out):
    return out.replace("\r\n", "\n").split("\n")


# MADM: the notes a whole run of a copy prints once Copy.drop_profiles has been called and no stand-in for a parcel's
# work is written, word for word and in the order the command prints them: the registry's note on the kits first
# (gates/run, check_registry), then each registered gate's note in the registry's order (run_gates). Five notes. A
# test that asserts a count of notes holds the notes it counts by these words.
NOTES_OF_A_COPY = [
    "note  kits without a profile yet (due with parcel A): ihp-sg13g2, sky130A, gf180mcuD",
    "note  gate M not run: the parcel's work (model/loop.py) does not exist yet",
    "note  gate A not run: the parcel's work (tools/profile/liberty.py) does not exist yet",
    "note  gate X not run: the parcel's work (calib/flow.py) does not exist yet",
    "note  gate D not run: the parcel's work (rtl/enc8b10b.v) does not exist yet",
]


def notes_of(out):
    """The command's own note lines in out, in order (every line that begins 'note  ')."""
    return [l for l in lines_of(out) if l.startswith("note  ")]


def named(ids):
    """Gates named as the one command names them."""
    return "no gate" if not ids else ("gate " if len(ids) == 1 else "gates ") + ", ".join(ids)


class SomeGatesAndManyAtOnce(unittest.TestCase):
    """--controls=ID[,ID...] (the controls of some gates: a part run, never a pass) and --jobs N (the control sets
    of different gates at the same time, printed as a run with --jobs 1 prints them). Every registered gate is
    given two made-up controls of a second or less, so no test here waits on a real gate."""

    def setUp(self):
        self.c = Copy()
        self.addCleanup(self.c.close)

    def ids(self):
        return [p["id"] for p in self.c.json("gates/parcels.json")["registered"]]

    def fake_controls(self, before=None, wrong=(), in_image=(), count=2):
        """Each registered parcel gets two controls (count of them): 0 must fail and 1 must pass (and so on, by
        turns), each a script of its own under its gate's directory with a kept run that matches (OC5, R3). before: {(id, n): code the
        script runs first}; wrong: the (id, n) whose kept run differs from what the script prints; in_image: the
        ids that need the image."""
        before = before or {}
        reg = self.c.json("gates/parcels.json")
        for p in reg["registered"]:
            p["in_image"] = p["id"] in in_image
            p["controls"] = []
            for n, must in enumerate(("fail", "pass") * (count // 2) + ("fail",) * (count % 2)):
                last = p["verdicts"]["not_passed" if must == "fail" else "passed"]
                said = "PASS  %s %d" % (p["id"], n)
                script, kept = "%s/fake_%s_%d.py" % (p["gate"].rstrip("/"), p["id"], n), "%s/fake_%s_%d.txt" % (p["gate"].rstrip("/"), p["id"], n)
                self.c.write(script, "import os, sys, time\nROOT = os.getcwd()\n"
                             + before.get((p["id"], n), "") + "print(%r)\nprint(%r)\nsys.exit(%d)\n" % (said, last, 1 if must == "fail" else 0))
                self.c.write(kept, "%s\n%s\n" % ("PASS  another figure" if (p["id"], n) in wrong else said, last))
                p["controls"].append({"name": "%s %d" % (must, n), "command": [script], "must": must, "kept": kept})
        self.c.put_json("gates/parcels.json", reg)
        self.c.keep_registered()

    def refused(self, *args):
        code, out = self.c.run(*args)
        self.assertEqual(code, 2, out)
        self.assertTrue(out.startswith("gates/run refused: "), out)
        self.assertIn("; nothing was run", out)
        self.assertNotIn("python ", out)            # the first line of a run that has begun
        self.assertNotIn("ok    ", out)
        return out

    # --- the selection

    def test_four_registered_gates_so_the_tests_below_mean_what_they_say(self):
        self.assertEqual(self.ids(), ["M", "A", "X", "D"])

    def test_a_selection_of_gates_can_never_give_a_pass(self):
        """Every control as it must be, the lead's tests run and passing: the same tree passes with --controls,
        and with a selection that names every gate; with one gate of four named, it gives no pass. This test does
        not depend on two controls running at the same time, and does not show that they did: whether a run is a
        part run is worked out from the one reading of the registry and from which gates' whole sets were run,
        after every thread has ended, so the answer is the same whether the threads overlapped or not."""
        self.c.drop_profiles()          # MADM: the five notes counted below are made in the copy
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        self.fake_controls()
        code, out = self.c.run("--controls", with_tests=True)
        self.assertEqual((code, last_line(out)), (0, "all checks passed (5 notes)"), out)
        self.assertEqual(notes_of(out), NOTES_OF_A_COPY, out)
        code, out = self.c.run("--controls=X,D,M,A", with_tests=True)
        self.assertEqual((code, last_line(out)), (0, "all checks passed (5 notes)"), out)
        self.assertEqual(notes_of(out), NOTES_OF_A_COPY, out)
        self.assertNotIn("PART RUN", out)
        for args in (("--controls=M",), ("--controls=M,A", "--jobs", "2")):
            code, out = self.c.run(*args, with_tests=True)
            self.assertNotEqual(code, 0, out)
            self.assertEqual(code, 3, out)
            self.assertNotIn("all checks passed", out)
            self.assertIn("no pass given", last_line(out))
        self.assertEqual(last_line(out), "part run (the controls of gates X, D were not run): no pass given (5 notes)")
        self.assertEqual(notes_of(out), NOTES_OF_A_COPY, out)
        self.assertIn("ok    the lead's tests (tests/) pass: 1 tests", out)

    GONE = ("import os\nimport unittest\nROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))\n\n\n"
            "class T(unittest.TestCase):\n    def test_x(self):\n"
            "        os.rename(os.path.join(ROOT, 'calib', 'gate'), os.path.join(ROOT, 'calib', 'gone'))\n")

    def test_a_gate_whose_directory_goes_after_the_registry_check_is_a_failure_by_name(self):
        """The lead's one test renames gate X's directory while it runs, after the registry has been checked. The
        gates a run owes are those of the registry: X's controls, its own tests and X itself get a FAIL line by
        name, with and without a selection and --jobs, and with no controls at all; never 'all checks passed'."""
        TheOneCommand.these_are_the_leads_tests(self, self.GONE)
        self.fake_controls()
        for args in (("--controls",), ("--controls", "--jobs", "3"), ("--controls=M,A,X,D", "--jobs", "2"), ("--controls=X",), ()):
            code, out = self.c.run(*args, with_tests=True)
            os.rename(self.c.path("calib/gone"), self.c.path("calib/gate"))
            self.assertNotIn("all checks passed", out)
            self.assertIn("FAIL  gate X: its directory calib/gate is not there before its own tests, so its own tests were not run", out)
            if args:
                self.assertIn("FAIL  gate X: its directory calib/gate is not there at its turn, so its controls were not run", out)
                self.assertNotIn("gate X, control", out)
            if args == ("--controls=X",):
                self.assertIn("PART RUN: the controls of no gate were run; the controls of gates M, A, X, D were not run", out)
            else:
                self.assertIn("FAIL  gate X: its directory calib/gate is not there at its turn, so it was not run", out)
            self.assertEqual(code, 1, (args, out))

    def test_a_part_run_says_on_a_line_of_its_own_which_gates_controls_were_run_and_which_were_not(self):
        self.c.drop_profiles()          # MADM: the five notes counted below are made in the copy
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        self.fake_controls()
        code, out = self.c.run("--controls=M", with_tests=True)
        lines = [l for l in lines_of(out) if l.strip()]
        self.assertEqual(lines[-2:], [
            "PART RUN: the controls of gate M were run; the controls of gates A, X, D were not run: their kept runs were "
            "not checked in this run",
            "part run (the controls of gates A, X, D were not run): no pass given (5 notes)"], out)
        self.assertEqual(notes_of(out), NOTES_OF_A_COPY, out)
        self.assertEqual(code, 3, out)

    def test_a_selection_runs_the_named_gates_controls_only_and_everything_else_as_before(self):
        self.c.drop_profiles()          # MADM: the five notes counted below are made in the copy
        self.fake_controls()
        code, out = self.c.run("--controls=A")
        self.assertIn("ok    gate A, control 'fail 0': not passed, as it must", out)
        self.assertIn("ok    gate A, control 'pass 1': the kept run tools/profile/gate/fake_A_1.txt is what the gate prints now", out)
        self.assertNotIn("gate M, control", out)
        self.assertNotIn("gate X, control", out)
        self.assertIn("ok    registry: ", out)
        self.assertIn("note  gate M not run: the parcel's work (model/loop.py) does not exist yet", out)
        self.assertEqual(last_line(out), "part run (the tests were not run; the controls of gates M, X, D were not run): "
                                         "no pass given (5 notes)")
        self.assertEqual(notes_of(out), NOTES_OF_A_COPY, out)
        self.assertIn("PART RUN: the controls of gate A were run; the controls of gates M, X, D were not run: their kept "
                      "runs were not checked in this run", out)
        self.assertEqual(code, 3, out)
        code, out = self.c.run()
        self.assertEqual(last_line(out), "part run (the tests were not run): no pass given (5 notes)")
        self.assertEqual(notes_of(out), NOTES_OF_A_COPY, out)
        self.assertNotIn("PART RUN", out)

    def test_a_part_run_with_a_failure_still_says_what_was_not_run(self):
        self.fake_controls(wrong={("M", 1)})
        self.c.write("zzz/a.txt", "x\n")
        code, out = self.c.run("--controls=M")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL  gate M, control 'pass 1': the kept run model/gate/fake_M_1.txt is not what the gate prints now", out)
        self.assertIn("FAIL  registry: zzz/a.txt is under no parcel's directories", out)
        lines = [l for l in lines_of(out) if l.strip()]
        self.assertEqual(lines[-2:], [
            "PART RUN: the controls of gate M were run; the controls of gates A, X, D were not run: their kept runs were "
            "not checked in this run", "2 FAILED"], out)

    def test_a_selected_gate_whose_controls_stopped_part_way_is_named_as_not_run_wherever_it_stands(self):
        """Every registered gate named. A gate's second control has no name (OC5: one with no command is refused before anything runs): its first control has run, and the
        walk of the gates stops there (a failure by name, as in a run of all of them). That gate, and every gate
        after it, are named as not run, whether it is the first, a middle or the last gate, with --jobs 1, with
        no --jobs and with --jobs 4."""
        self.fake_controls()
        ids = self.ids()
        whole = self.c.json("gates/parcels.json")
        for at, stopped in enumerate(ids):
            reg = json.loads(json.dumps(whole))
            del reg["registered"][at]["controls"][1]["name"]          # OC5: a command missing is refused before anything runs (R3)
            self.c.put_json("gates/parcels.json", reg)
            code, out = self.same_either_way("--controls=" + ",".join(ids), jobs=("4",), stops=True)
            self.assertEqual(code, 1, out)
            self.assertIn("ok    gate %s, control 'fail 0': not passed, as it must" % stopped, out)
            self.assertIn("FAIL  gates could not be checked: an entry is missing or has the wrong shape (KeyError: 'name')", out)
            lines = [l for l in lines_of(out) if l.strip()]
            self.assertEqual(lines[-2:], [
                "PART RUN: the controls of %s were run; the controls of %s were not run: their kept runs were not "
                "checked in this run" % (named(ids[:at]), named(ids[at:])), "2 FAILED"], out)       # the registry check names the entry too

    def test_names_that_are_not_registered_parcels_are_refused_before_anything_runs(self):
        out = self.refused("--controls=Q")
        self.assertIn("--controls=Q: Q is no registered parcel (the registered parcels are M, A, X, D)", out)
        out = self.refused("--controls=M,L,m")
        self.assertIn("--controls=M,L,m: L, m are no registered parcel", out)         # L is reserved, not registered
        for bad in ("--controls=", "--controls=M,", "--controls=,M", "--controls=M,,A"):
            out = self.refused(bad)
            self.assertIn("an id is empty", out)

    def test_a_selection_given_twice_or_with_the_whole_is_refused(self):
        for args in (("--controls=M", "--controls=A"), ("--controls", "--controls=A"), ("--controls=A", "--controls")):
            self.assertIn("--controls is given more than once", self.refused(*args))
        self.fake_controls()
        code, out = self.c.run("--controls", "--controls")
        self.assertNotIn("refused", out)
        self.assertEqual(code, 3, out)

    def test_a_selection_is_checked_against_the_registry_and_refused_if_it_cannot_be(self):
        self.c.write("gates/parcels.json", "{\n")
        out = self.refused("--controls=M")
        self.assertIn("--controls=M could not be checked against the registry: gates/parcels.json is not JSON", out)
        self.c.put_json("gates/parcels.json", {"registered": [{"name": "no id"}]})
        out = self.refused("--controls=M")
        self.assertIn("could not be checked against the registry: gates/parcels.json has an entry missing", out)

    def test_a_number_of_jobs_that_is_not_one_or_more_is_refused(self):
        for args in (("--jobs", "0"), ("--jobs", "x"), ("--jobs=-1",), ("--jobs", "1.5"), ("--jobs=",), ("--jobs",),
                     ("--jobs", "2", "--jobs", "2"), ("--jobs", " 2")):
            out = self.refused("--controls", *args)
            self.assertTrue("--jobs is given more than once" in out or "it takes a whole number of 1 or more" in out, out)
        self.assertIn("--jobs '0': it takes a whole number of 1 or more", self.refused("--jobs", "0"))
        self.assertIn("--jobs '10000': N is at most 9999", self.refused("--controls", "--jobs", "10000"))
        self.assertIn("--jobs '0002': a number with a leading zero is refused; write it without",
                      self.refused("--controls", "--jobs", "0002"))
        self.assertIn("--jobs '2\\n': it takes a whole number of 1 or more", self.refused("--controls", "--jobs", "2\n"))
        self.assertIn("--jobs '0000': it takes a whole number of 1 or more", self.refused("--controls", "--jobs", "0000"))

    def test_hash_with_controls_is_refused_and_prints_nothing_else(self):
        for args in (("--hash", "--controls"), ("--controls=M", "--hash"), ("--hash", "--controls=M,A")):
            code, out = self.c.run(*args)
            self.assertEqual(code, 2, out)
            self.assertEqual(out, "gates/run refused: --hash prints the hashes and runs no gate, so --controls has "
                                  "nothing to run with it; give --hash alone; nothing was run\n")

    def test_jobs_where_no_controls_run_is_refused_before_anything_runs(self):
        """Without --controls, or with --hash, no controls run, so --jobs would do nothing: it is refused, and
        says why."""
        for args in (("--jobs", "2"), ("--jobs=1",), ("--gate-tests", "--jobs", "3")):
            self.assertIn("gates/run refused: --jobs sets how many gates' controls run at the same time, and without "
                          "--controls no controls are run; give it with --controls or --controls=ID[,ID...] only; "
                          "nothing was run", self.refused(*args))
        for args in (("--hash", "--jobs", "2"), ("--jobs=3", "--hash")):
            self.assertIn("gates/run refused: --jobs sets how many gates' controls run at the same time, and with "
                          "--hash no controls are run; give it with --controls or --controls=ID[,ID...] only; "
                          "nothing was run", self.refused(*args))

    def test_an_argument_it_does_not_know_still_prints_the_help(self):
        for args in (("--controls=M", "--job", "2"), ("--controls:M",), ("--jobs", "2", "x")):
            code, out = self.c.run(*args)
            self.assertEqual(code, 2, out)
            self.assertTrue(out.startswith("The one command."), out)
            self.assertIn("--controls=ID[,ID...]", out)
            self.assertIn("--jobs N", out)
            self.assertIn("N is a whole number from 1 to 9999", out)

    # --- many at once

    SLOW = "time.sleep(1.5)\n"
    CRASH = "raise SystemExit(4)\n"

    def same_either_way(self, *args, **more):
        """The output of the same copy with --jobs 1, with no --jobs, and with more jobs than gates; returned once
        all are seen to be the same lines."""
        jobs = more.pop("jobs", ("2", "3", "8"))
        stops = more.pop("stops", False)
        serial = self.c.run(*(args + ("--jobs", "1")), **more)
        self.assertEqual(serial, self.c.run(*args, **more))
        for n in jobs:
            got = self.c.run(*(args + ("--jobs", n)), **more)
            if stops:
                self.same_but_for_the_stop(serial, got, "--jobs %s" % n)
            else:
                self.assertEqual(serial, got, "--jobs %s" % n)
        return serial

    def same_but_for_the_stop(self, serial, got, what):
        """Where the walk of the gates stops, a run with jobs prints, after the FAIL that stopped it, what the controls
        of later gates that had started printed (README): every line of the serial run is there, in its order, and
        each line more is a line of a later gate's controls."""
        self.assertEqual(serial[0], got[0], what)
        count = lambda out: [int(l.split()[0]) for l in lines_of(out) if re.match(r"\d+ FAILED$", l)]
        self.assertGreaterEqual(count(got[1]), count(serial[1]), what)      # what they found counts, as it is printed
        # OC5, R5: every stop holds back every control not yet started, in any gate (an earlier gate's included), so
        # the lines of controls may differ either way, and so may the PART RUN line; every other line is the same.
        of_a_control = lambda l: l.startswith(("PASS  ", "GATE ", "PART RUN: ")) or re.match(r"(ok|FAIL)  +gate \w+, control ", l)
        s, g = [[l for l in lines_of(o) if not re.match(r"\d+ FAILED$", l) and not of_a_control(l)] for o in (serial[1], got[1])]
        self.assertEqual(s, g, (what, serial[1], got[1]))

    def test_a_run_with_many_jobs_prints_the_same_lines_in_the_same_order_as_a_run_with_one(self):
        """Gate M, first in the registry, is the slowest, so a run that printed each gate as it ended would print
        it last; one of A's kept runs is wrong and one of X's controls crashes: failures in one gate do not stop
        the others, and are printed where they are in a serial run."""
        self.fake_controls(before={("M", 0): self.SLOW, ("M", 1): self.SLOW, ("X", 0): self.CRASH}, wrong={("A", 1)})
        code, out = self.same_either_way("--controls")
        self.assertEqual(code, 1, out)
        self.assertEqual(last_line(out), "2 FAILED")
        at = [out.index(s) for s in ("PASS  M 0", "gate M, control 'pass 1': the kept run", "PASS  A 0",
                                     "FAIL  gate A, control 'pass 1': the kept run", "FAIL  gate X, control 'fail 0': the gate reached no verdict",
                                     "PASS  X 1", "ok    gate X, control 'pass 1': the kept run")]
        self.assertEqual(at, sorted(at), out)
        code, out = self.same_either_way("--controls=M,X", jobs=("2",))
        self.assertIn("PART RUN: the controls of gates M, X were run; the controls of gates A, D were not run: their kept "
                      "runs were not checked in this run", out)

    WAIT = ("me, other = os.path.join(ROOT, 'build', 'at_once_%s'), os.path.join(ROOT, 'build', 'at_once_%s')\n"
            "os.makedirs(os.path.dirname(me), exist_ok=True)\n"
            "open(me, 'w').close()\n"
            "t = time.time()\n"
            "while not os.path.exists(other) and time.time() - t < 8:\n"
            "    time.sleep(0.05)\n"
            "if not os.path.exists(other):\n"
            "    print('waited in vain for the other gate')\n"
            "    sys.exit(7)\n")

    def test_with_two_jobs_two_gates_controls_run_at_the_same_time_and_with_one_they_do_not(self):
        """The first control of M and of A each leave a file and wait (eight seconds at most) for the other's."""
        self.fake_controls(before={("M", 0): self.WAIT % ("M", "A"), ("A", 0): self.WAIT % ("A", "M")})

        def run(*args):
            shutil.rmtree(self.c.path("build"), ignore_errors=True)
            return self.c.run(*args)

        code, out = run("--controls=M,A", "--jobs", "2")
        self.assertNotIn("waited in vain", out)
        self.assertIn("ok    gate M, control 'fail 0': not passed, as it must", out)
        self.assertIn("ok    gate A, control 'fail 0': not passed, as it must", out)
        self.assertEqual(code, 3, out)
        code, out = run("--controls=M,A")
        self.assertIn("waited in vain for the other gate", out)
        self.assertIn("FAIL  gate M, control 'fail 0': the gate reached no verdict", out)
        self.assertIn("ok    gate A, control 'fail 0': not passed, as it must", out)

    def test_the_environment_is_asked_once_and_printed_where_a_serial_run_prints_it(self):
        """A and X need the image (a made-up env/run answers); M does not. With X's controls only, and A's work
        present, a serial run asks at A's gate, after M's controls and before X's: so does a run with jobs.
        This test does not depend on two controls running at the same time, and does not show that they did:
        under --jobs the environment is asked in the main thread before any gate's thread starts, so no thread can
        ask it, overlap or not. Two threads asking at the same moment is tested on its own (the lock test)."""
        self.fake_controls(in_image=("A", "X"))
        self.c.write("tools/profile/gate/fake_work_gate.py", "print('PASS  work')\nprint('GATE A: PASSED')\n")
        self.c.write("tools/profile/liberty.py", "# stands for the parcel's work\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][1]["command"] = ["tools/profile/gate/fake_work_gate.py"]
        self.c.put_json("gates/parcels.json", reg)
        for pinned in (True, False):
            said = ("ENVIRONMENT: as pinned", 0) if pinned else ("ENVIRONMENT: NOT AS PINNED", 1)
            self.c.write("env/run", TheOneCommand.FAKE_ENV % said)
            code, out = self.same_either_way("--controls=M,X", jobs=("2", "3"))
            if pinned:
                self.assertEqual(out.count("environment: as pinned (env/run --check)"), 1, out)
                at = [out.index(s) for s in ("ok    gate M, control 'pass 1': the kept run", "environment: as pinned",
                                             "PASS  work", "ok    gate A passes", "PASS  X 0")]
                self.assertEqual(code, 3, out)
            else:
                self.assertEqual(out.count("FAIL  environment: not as pinned"), 1, out)
                at = [out.index(s) for s in ("ok    gate M, control 'pass 1': the kept run", "FAIL  environment: not as pinned",
                                             "FAIL  gate A reached no verdict", "FAIL  gate X, control 'fail 0': the gate reached no verdict")]
                self.assertNotIn("PASS  X 0", out)
                self.assertEqual(code, 1, out)
            self.assertEqual(at, sorted(at), out)
        # and with the environment asked by the first gate whose controls run, with no work in front of it
        os.remove(self.c.path("tools/profile/liberty.py"))
        self.c.write("env/run", TheOneCommand.FAKE_ENV % ("ENVIRONMENT: as pinned", 0))
        code, out = self.same_either_way("--controls")
        self.assertEqual(out.count("environment: as pinned (env/run --check)"), 1, out)
        at = [out.index(s) for s in ("ok    gate M, control 'pass 1': the kept run", "environment: as pinned", "PASS  A 0")]
        self.assertEqual(at, sorted(at), out)

    def test_with_jobs_a_compiled_file_still_cannot_stand_in_for_a_gates_source(self):
        """As test_a_compiled_file_cannot_stand_in_for_a_gates_source, with two gates' controls at the same time:
        the tree is cleared of compiled files before any of them starts."""
        import importlib.util
        from importlib import _bootstrap_external as ext
        self.fake_controls(before={("A", 0): self.together("A", "M")})
        self.c.write("tests/fake_helper.py", "LAST, CODE = 'GATE M: NOT PASSED', 1\n")
        self.c.write("model/gate/fake_M_0.py", "import os, sys, time\nsys.path.insert(0, os.path.join(os.getcwd(), 'tests'))\n"
                                          "ROOT = os.getcwd()\n"
                                          + self.together("M", "A") +
                                          "import fake_helper\nprint('PASS  M 0')\nprint(fake_helper.LAST)\nsys.exit(fake_helper.CODE)\n")
        helper = self.c.path("tests/fake_helper.py")
        forged = compile("LAST, CODE = 'GATE M: PASSED', 0\n", helper, "exec")
        st = os.stat(helper)
        cached = cached_beside(helper)
        os.makedirs(os.path.dirname(cached), exist_ok=True)
        with open(cached, "wb") as f:
            f.write(ext._code_to_timestamp_pyc(forged, int(st.st_mtime), st.st_size))
        alone = bounded([sys.executable, "-I", self.c.path("model/gate/fake_M_0.py")], stdout=subprocess.PIPE, cwd=self.c.root)
        self.assertIn(b"GATE M: PASSED", alone.stdout, "the forged file is not taken by Python, so this test shows nothing")
        shutil.rmtree(self.c.path("build"), ignore_errors=True)
        code, out = self.c.run("--controls=M,A", "--jobs", "2")
        self.ran_at_once(out)
        self.assertIn("ok    gate M, control 'fail 0': not passed, as it must", out)
        self.assertIn("ok    gate M, control 'fail 0': the kept run model/gate/fake_M_0.txt is what the gate prints now", out)
        self.assertFalse(os.path.exists(cached))

    def test_with_jobs_an_entry_that_stops_the_walk_stops_it_where_a_serial_run_does(self):
        """X's kept run is wrong too: its controls do run at the same time. The serial run prints nothing of X; the
        run with jobs prints, after the FAIL that stopped the walk, what X's controls that had started found, and
        what they found counts as it is printed (OC4, D6)."""
        self.fake_controls(before={("M", 0): self.SLOW}, wrong={("X", 1)})
        reg = self.c.json("gates/parcels.json")
        del reg["registered"][1]["controls"][1]["name"]          # OC5: a command missing is refused before anything runs (R3)
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.same_either_way("--controls", jobs=("3",), stops=True)
        self.assertEqual(code, 1, out)
        self.assertEqual(last_line(out), "2 FAILED")       # the registry check names the entry too
        self.assertIn("ok    gate A, control 'fail 0'", out)
        self.assertIn("FAIL  gates could not be checked: an entry is missing or has the wrong shape (KeyError: 'name')", out)
        self.assertNotIn("gate X, control", out)

    # --- --jobs N uses N

    COUNT = ("mark = os.path.join(ROOT, 'build', 'running', 'ME')\n"
             "os.makedirs(os.path.dirname(mark), exist_ok=True)\n"
             "open(mark, 'w').close()\n"
             "most = mine = 0\n"
             "t = time.time()\n"
             "while time.time() - t < 1.2:\n"
             "    now = os.listdir(os.path.dirname(mark))\n"
             "    most = max(most, len(now))\n"
             "    mine = max(mine, len([n for n in now if n.split('_')[0] == 'ME'.split('_')[0]]))\n"
             "    time.sleep(0.02)\n"
             "os.remove(mark)\n"
             "with open(os.path.join(ROOT, 'build', 'seen', 'ME'), 'w') as f:\n"
             "    f.write('%d %d' % (most, mine))\n")

    def test_jobs_n_runs_the_controls_of_n_gates_at_once_and_never_more(self):
        """Three gates named, each control a second and more long, each looking (every 20 ms) at how many controls
        are running: with --jobs 2 never more than two and two at some moment; with --jobs 3, three; with --jobs 1,
        one. One gate's controls never run two at once."""
        three = ("M", "A", "X")
        self.fake_controls(before=dict(((i, n), "os.makedirs(os.path.join(ROOT, 'build', 'seen'), exist_ok=True)\n"
                                        + self.COUNT.replace("ME", "%s_%d" % (i, n))) for i in three for n in (0, 1)))
        for jobs, want in (("2", 2), ("3", 3), ("1", 1)):
            shutil.rmtree(self.c.path("build"), ignore_errors=True)
            code, out = self.c.run("--controls=" + ",".join(three), "--jobs", jobs)
            self.assertEqual(code, 3, out)
            self.assertEqual(out.count(", as it must"), 6, out)
            seen = dict((n, [int(x) for x in self.c.read("build/seen/" + n).split()]) for n in os.listdir(self.c.path("build/seen")))
            self.assertEqual(sorted(seen), ["%s_%d" % (i, n) for i in sorted(three) for n in (0, 1)])
            self.assertEqual(max(most for most, mine in seen.values()), want, "--jobs %s: %s" % (jobs, seen))
            self.assertEqual(max(mine for most, mine in seen.values()), 1, "--jobs %s: %s" % (jobs, seen))

    # --- compiled files under --jobs

    PLANT = ("import importlib.util\n"
             "from importlib import _bootstrap_external as ext\n"
             "helper = os.path.join(ROOT, 'tests', 'fake_helper.py')\n"
             "st = os.stat(helper)\n"
             "cached = importlib.util.cache_from_source(helper)\n"
             "os.makedirs(os.path.dirname(cached), exist_ok=True)\n"
             "forged = compile(\"LAST, CODE = 'GATE M: NOT PASSED', 1\\n\", helper, 'exec')\n"
             "with open(cached, 'wb') as f:\n"
             "    f.write(ext._code_to_timestamp_pyc(forged, int(st.st_mtime), st.st_size))\n")

    TOGETHER = ("os.makedirs(os.path.join(ROOT, 'build', 'together'), exist_ok=True)\n"
                "open(os.path.join(ROOT, 'build', 'together', 'ME'), 'w').close()\n"
                "t = time.time()\n"
                "while not os.path.exists(os.path.join(ROOT, 'build', 'together', 'OTHER')) and time.time() - t < 8:\n"
                "    time.sleep(0.05)\n"
                "if os.path.exists(os.path.join(ROOT, 'build', 'together', 'OTHER')):\n"
                "    open(os.path.join(ROOT, 'build', 'together', 'ME.met'), 'w').close()\n")

    def together(self, me, other):
        """Code for a control: it leaves a mark and waits (eight seconds at most) for the other gate's; it notes
        whether it met it. M's first control met A's only if the two ran at the same time."""
        return self.TOGETHER.replace("OTHER", other).replace("ME", me)

    def ran_at_once(self, out):
        self.assertTrue(os.path.exists(self.c.path("build/together/M.met")),
                        "M's and A's first controls did not run at the same time, so this run shows nothing\n" + out)

    def test_with_jobs_the_tree_is_cleared_before_every_control_as_in_a_serial_run(self):
        """M's first control leaves a compiled file, made from another source, beside the helper its second
        control imports, with the header Python checks: run one after the other by Python alone, the second runs
        the compiled file and does not pass. The one command clears the tree before the second control, with
        --jobs as without, so the source runs and the control passes as it must. (M's first control plants after
        a second, and A's first control takes three: no clearing of A's thread falls between M's two controls, so
        only M's own thread can take the compiled file away.)"""
        import importlib.util
        self.fake_controls(before={("M", 0): self.together("M", "A") + "time.sleep(1)\n" + self.PLANT,
                                   ("A", 0): self.together("A", "M") + "time.sleep(3)\n"})
        self.c.write("tests/fake_helper.py", "LAST, CODE = 'GATE M: PASSED', 0\n")
        self.c.write("model/gate/fake_M_1.py", "import os, sys\nsys.path.insert(0, os.path.join(os.getcwd(), 'tests'))\n"
                                          "import fake_helper\nprint('PASS  M 1')\nprint(fake_helper.LAST)\nsys.exit(fake_helper.CODE)\n")
        cached = cached_beside(self.c.path("tests/fake_helper.py"))
        alone = [bounded([sys.executable, "-I", "-B", self.c.path("model/gate/fake_M_%d.py" % n)], stdout=subprocess.PIPE,
                                cwd=self.c.root).stdout
                 for n in (0, 1)]
        self.assertIn(b"GATE M: NOT PASSED", alone[1], "the compiled file is not taken by Python, so this test shows nothing")
        self.assertTrue(os.path.exists(cached))
        for jobs in ("2", "1"):
            shutil.rmtree(self.c.path("build"), ignore_errors=True)
            code, out = self.c.run("--controls=M,A", "--jobs", jobs)
            if jobs == "2":
                self.ran_at_once(out)
            self.assertIn("ok    gate M, control 'pass 1': passed, as it must", out, "--jobs %s" % jobs)
            self.assertIn("ok    gate M, control 'pass 1': the kept run model/gate/fake_M_1.txt is what the gate prints now", out)
            self.assertNotIn("FAIL", out)
            self.assertEqual(code, 3, out)

    CHURN = ("t = time.time()\n"
             "while time.time() - t < 0.4:\n"
             "    for k in range(40):\n"
             "        d = os.path.join(ROOT, 'build', 'churn', 'ME', 'd%d' % k, '__pycache__')\n"
             "        try:\n"
             "            os.makedirs(d, exist_ok=True)\n"
             "            for j in range(4):\n"
             "                open(os.path.join(d, 'f%d.cpython-0.pyc' % j), 'wb').close()\n"
             "        except OSError:\n"
             "            pass\n")

    def test_with_jobs_two_gates_clear_the_tree_at_the_same_time_many_times_without_an_error(self):
        """M and A get twelve controls each. Each control fills the tree with compiled files in 160 places and
        goes on writing more there for 0.4 s, so the other gate's clearing meets files and directories that vanish
        under it (the other thread clearing the same) and directories a file has just been written into."""
        before = dict(((i, n), self.CHURN.replace("ME", i)) for i in ("M", "A") for n in range(12))
        before[("M", 0)] = self.together("M", "A") + before[("M", 0)]
        before[("A", 0)] = self.together("A", "M") + before[("A", 0)]
        self.fake_controls(before=before, count=12)
        code, out = self.c.run("--controls=M,A", "--jobs", "2")
        self.ran_at_once(out)
        self.assertNotIn("Traceback", out)
        self.assertNotIn("FAIL", out)
        self.assertEqual(out.count(", as it must"), 24, out)
        self.assertEqual(out.count("is what the gate prints now"), 24, out)
        self.assertEqual(code, 3, out)

    # --- the registry is read once

    DRIVER = ("import importlib.machinery, importlib.util, os, shutil, sys, threading\n"
              "sys.dont_write_bytecode = True\n"
              "ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))\n"
              "loader = importlib.machinery.SourceFileLoader('one_command', os.path.join(ROOT, 'gates', 'run'))\n"
              "run = importlib.util.module_from_spec(importlib.util.spec_from_loader('one_command', loader))\n"
              "loader.exec_module(run)\n"
              "%s"
              "sys.exit(run.main(sys.argv[1:]))\n")

    def driven(self, extra, *args):
        """The one command in the copy, loaded by a script that first runs extra (the module is 'run')."""
        if self.c.keep:
            self.c.register()
        self.c.write("tests/fake_driver.py", self.DRIVER % extra)
        env = dict(os.environ)
        env.pop("OPENPHY_IN_IMAGE", None)
        env.pop("OPENPHY_ENV_HOST", None)
        env["OPENPHY_NO_DOCKER"] = "1"
        p = bounded([sys.executable, "-I", self.c.path("tests/fake_driver.py")] + list(args),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=self.c.root, env=env)
        return p.returncode, p.stdout.decode("utf-8", "replace")

    CHANGED = ("checked = run.selected_ids\n"
               "def then_changed(selection):\n"
               "    got = checked(selection)\n"
               "    shutil.copyfile(os.path.join(ROOT, 'tests', 'fake_later.json'), os.path.join(ROOT, 'gates', 'parcels.json'))\n"
               "    return got\n"
               "run.selected_ids = then_changed\n")

    def test_a_gate_registered_after_the_selection_was_checked_cannot_turn_a_part_run_into_a_pass(self):
        """The tree holds a whole gate for parcel L (reserved). Just after the selection is checked, a driver
        writes a registry in which L is registered with that gate and its hashes right. Every gate registered
        before is named, L is not. One reading of the registry: the checks see L's gate with no registered parcel
        and fail; with a second reading the checks would pass, L's controls would be left out unnamed, and the
        run would be a pass."""
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        before = self.ids()
        reg = self.c.json("gates/parcels.json")
        at = [p["id"] for p in reg["reserved"]].index("L")
        reserved = reg["reserved"].pop(at)
        gate = reserved["directories"][0] + "gate"
        self.c.write(gate + "/check.py", "print('GATE L: PASSED')\n")
        reg["registered"].append(dict(reserved, gate=gate + "/", command=[gate + "/check.py"], work=reserved["directories"][0] + "absent.v",
                                      verdicts={"passed": "GATE L: PASSED", "not_passed": "GATE L: NOT PASSED"}))
        self.c.put_json("gates/parcels.json", reg)
        self.fake_controls()
        later = self.c.json("gates/parcels.json")
        said = [l.split() for l in self.c.run("--hash")[1].splitlines()]
        entry = [p for p in later["registered"] if p["id"] == "L"][0]
        entry["gate_sha256"] = [l[1] for l in said if l[:1] == ["L"] and len(l) == 2][0]
        entry["pass_lines_sha256"] = [l[2] for l in said if l[:2] == ["L", "pass_lines"]][0]
        self.c.put_json("gates/parcels.json", later)
        code, out = self.c.run("--controls=" + ",".join(before), with_tests=True)     # L as registered from the start
        self.assertNotIn("FAIL", out)
        self.assertIn("the controls of gate L were not run", out)
        self.assertEqual(code, 3, out)
        self.c.put_json("tests/fake_later.json", later)
        now = json.loads(json.dumps(later))
        now["registered"] = [p for p in now["registered"] if p["id"] != "L"]
        now["reserved"].insert(at, reserved)
        self.c.put_json("gates/parcels.json", now)
        for jobs in (("--jobs", "1"), ("--jobs", "3")):
            code, out = self.driven(self.CHANGED, "--controls=" + ",".join(before), *jobs)
            self.assertNotIn("all checks passed", out)
            self.assertNotEqual(code, 0, out)
            self.assertIn("FAIL  registry: there is a gate at %s and no registered parcel owns it" % gate, out)
            self.assertNotIn("gate L, control", out)
            self.assertEqual(code, 1, out)
            self.assertEqual(self.c.json("gates/parcels.json"), later)       # the driver did change the registry
            self.c.put_json("gates/parcels.json", now)

    # --- a compiled file that cannot be removed

    REFUSE = ("import errno\nreal = os.%(fn)s\n"
              "def refused(p, *a, **k):\n"
              "    if 'blocked' in str(p):\n"
              "        raise %(exc)s\n"
              "    return real(p, *a, **k)\n"
              "os.%(fn)s = refused\n")

    LATE = ("real_check = run.check_registry\n"
            "def check_then_plant(*a):\n"
            "    got = real_check(*a)\n"
            "    p = os.path.join(ROOT, *%r.split('/'))\n"
            "    os.makedirs(os.path.dirname(p), exist_ok=True)\n"
            "    with open(p, 'w') as f:\n"
            "        f.write('x')\n"
            "    return got\n"
            "run.check_registry = check_then_plant\n")

    def test_a_compiled_file_that_cannot_be_removed_is_a_failure_by_name_and_no_control_runs_after_it(self):
        """Made with a patched os function (no race), one case each: a file that cannot be removed; a directory
        whose file cannot be removed; rmdir refused; a directory that cannot be listed. Each: a FAIL line with the
        path and the error, exit 1, no traceback, and no control of the gate run. The file is planted by the driver
        once the registry has been checked, after the first clearing (LATE), so the clearing that fails is the one
        before the control."""
        self.fake_controls()
        cases = [("tests/blocked.pyc", "remove", "PermissionError(errno.EACCES, 'Permission denied', p)", "tests/blocked.pyc"),
                 ("tests/blocked/__pycache__/x.pyc", "remove", "PermissionError(errno.EACCES, 'Permission denied', p)",
                  "tests/blocked/__pycache__/x.pyc"),
                 ("tests/blocked/__pycache__/x.pyc", "rmdir", "PermissionError(errno.EACCES, 'Permission denied', p)",
                  "tests/blocked/__pycache__"),
                 ("tests/blocked/__pycache__/x.pyc", "listdir", "PermissionError(errno.EACCES, 'Permission denied', p)",
                  "tests/blocked/__pycache__")]
        for planted, fn, exc, named in cases:
            code, out = self.driven(self.LATE % planted + self.REFUSE % {"fn": fn, "exc": exc}, "--no-tests", "--controls=M")
            self.assertIn("FAIL  gates: compiled files could not be cleared: %s: Permission denied" % self.c.path(named), out)
            self.assertNotIn("Traceback", out)
            self.assertNotIn("gate M, control", out)
            self.assertIn("PART RUN: the controls of no gate were run; the controls of gates M, A, X, D were not run", out)
            self.assertEqual(code, 1, out)
            shutil.rmtree(self.c.path("tests/blocked"), ignore_errors=True)
            if os.path.exists(self.c.path("tests/blocked.pyc")):
                os.remove(self.c.path("tests/blocked.pyc"))

    def test_a_directory_that_never_empties_is_left_and_the_run_goes_on(self):
        """rmdir says 'not empty' every time (a file appearing in it each time): three tries, then it is left;
        the controls run."""
        self.fake_controls()
        # OC6b, C: fake_controls registers the gates' hashes, and driven() would register them again before the run
        # by --hash, which (OC6, M) clears the tree first, so the directory was gone before the run began and the
        # test held nothing. The hashes are already registered and nothing under a gate changes from here on.
        self.c.keep = False
        self.c.write("tests/blocked/__pycache__/x.pyc", "x")
        code, out = self.driven(self.REFUSE % {"fn": "rmdir", "exc": "OSError(errno.ENOTEMPTY, 'Directory not empty', p)"},
                                "--no-tests", "--controls=M")
        self.assertIn("ok    gate M, control 'pass 1': passed, as it must", out)
        self.assertNotIn("FAIL", out)
        self.assertTrue(os.path.isdir(self.c.path("tests/blocked/__pycache__")))
        self.assertFalse(os.path.exists(self.c.path("tests/blocked/__pycache__/x.pyc")))
        self.assertEqual(code, 3, out)

    APPEARS = ("real = os.rmdir\nfirst = []\n"
               "def appears(p, *a, **k):\n"
               "    if 'blocked' in str(p) and not first:\n"
               "        first.append(p)\n"
               "        open(os.path.join(p, 'late.pyc'), 'w').close()\n"
               "    return real(p, *a, **k)\n"
               "os.rmdir = appears\n"
               "real_clear = run.clear_bytecode\n"
               "def clear_and_look():\n"
               "    n = real_clear()\n"
               "    print('after a clearing the directory is %s' % ('there' if os.path.exists(os.path.join(ROOT, 'tests', "
               "'blocked', '__pycache__')) else 'gone'))\n"
               "    return n\n"
               "run.clear_bytecode = clear_and_look\n")

    def test_a_file_that_appears_while_its_directory_is_removed_is_removed_on_the_next_try(self):
        """No race: the first rmdir of the directory first writes a file into it. The retry empties it again and
        the directory goes; without the retry this fails every time."""
        self.fake_controls()
        self.c.write("tests/blocked/__pycache__/x.pyc", "x")
        code, out = self.driven(self.APPEARS, "--no-tests", "--controls=M")
        self.assertIn("after a clearing the directory is gone", out)
        self.assertNotIn("after a clearing the directory is there", out)       # not even after the first clearing
        self.assertFalse(os.path.exists(self.c.path("tests/blocked/__pycache__")), out)
        self.assertNotIn("FAIL", out)
        self.assertEqual(code, 3, out)

    # --- OC5 R1: under the tree there are regular files and directories, and nothing else

    def shape_refused(self, words, *args):
        """A run that must stop at the first clearing, naming words; nothing that runs Python from the tree is run."""
        code, out = self.c.run(*args)
        self.assertIn("FAIL  before anything was run: under the tree there are regular files and directories and nothing "
                      "else, so nothing more is run: ", out)
        self.assertIn(words, out)
        self.assertNotIn("spec/rates.json", out)
        self.assertNotIn("Traceback", out)
        self.assertEqual(last_line(out), "1 FAILED", out)
        self.assertEqual(code, 1, out)
        return out

    @unittest.skipUnless(hasattr(os, "symlink") and sys.platform.startswith("linux"), "symbolic links, made in the image")
    def test_a_symbolic_link_of_any_kind_is_refused_by_name_and_never_followed(self):
        """A link to a directory outside holding compiled modules (WOC4's finding 1, under a gate), a link to a file
        inside, a link to a directory inside, a dangling link, a link named like a compiled file and a __pycache__
        that is a link: each named, nothing run, nothing behind a link removed. With none: the run goes on."""
        self.fake_controls()
        outside = tempfile.mkdtemp(prefix="openphy-outside-")
        self.addCleanup(shutil.rmtree, outside, True)
        with open(os.path.join(outside, "keep.pyc"), "w") as f:
            f.write("x")
        os.makedirs(self.c.path("tests/linked"))
        cases = [(lambda: os.symlink(outside, self.c.path("calib/gate/spec")), "calib/gate/spec (a symbolic link)"),
                 (lambda: os.symlink(self.c.path("spec/budget.py"), self.c.path("tests/zz_file")), "tests/zz_file (a symbolic link)"),
                 (lambda: os.symlink(self.c.path("spec"), self.c.path("tests/zz_dir")), "tests/zz_dir (a symbolic link)"),
                 (lambda: os.symlink(os.path.join(outside, "absent"), self.c.path("tests/zz_dangling")), "tests/zz_dangling (a symbolic link)"),
                 (lambda: os.symlink(os.path.join(outside, "keep.pyc"), self.c.path("tests/zz_link.pyc")), "tests/zz_link.pyc (a symbolic link)"),
                 (lambda: os.symlink(outside, self.c.path("tests/linked/__pycache__")), "tests/linked/__pycache__ (a symbolic link)"),
                 (lambda: os.symlink(outside, self.c.path("third_party/zz_linked")), "third_party/zz_linked (a symbolic link)")]
        for make, words in cases:
            make()
            out = self.shape_refused(words, "--controls")
            self.assertNotIn("gate M, control", out)
            self.assertTrue(os.path.isfile(os.path.join(outside, "keep.pyc")))
            name = words.split(" (")[0]
            self.assertTrue(os.path.islink(self.c.path(name)), "a link is named, not removed: " + name)
            os.remove(self.c.path(name))
        code, out = self.c.run("--controls")                       # the other side
        self.assertNotIn("FAIL", out)
        self.assertEqual(code, 3, out)

    @unittest.skipUnless(hasattr(os, "link") and hasattr(os, "mkfifo") and sys.platform.startswith("linux"), "made in the image")
    def test_a_hard_link_a_fifo_or_a_socket_is_refused_by_name(self):
        """WOC4's finding 12: a file outside, hard-linked in as a kept run; a FIFO; a socket."""
        import socket
        outside = os.path.join(self.c.base, "outside.txt")
        with io.open(outside, "w", encoding="utf-8") as f:
            f.write("GATE M: NOT PASSED\n")
        os.link(outside, self.c.path("model/gate/zz_kept.txt"))
        self.shape_refused("model/gate/zz_kept.txt (a regular file with 2 links (a hard link))")
        os.remove(self.c.path("model/gate/zz_kept.txt"))
        os.mkfifo(self.c.path("tests/zz_fifo"))
        self.shape_refused("tests/zz_fifo (a FIFO)")
        os.remove(self.c.path("tests/zz_fifo"))
        s = socket.socket(socket.AF_UNIX)
        self.addCleanup(s.close)
        here = os.getcwd()
        os.chdir(self.c.path("tests"))          # a socket's path is short; bound from inside the directory
        try:
            s.bind("zz_sock")
        finally:
            os.chdir(here)
        self.shape_refused("tests/zz_sock (a socket)")
        os.remove(self.c.path("tests/zz_sock"))
        code, out = self.c.run()                                   # the other side
        self.assertNotIn("FAIL", out)
        self.assertEqual(code, 3, out)

    @unittest.skipUnless(hasattr(os, "symlink") and hasattr(os, "mkfifo") and sys.platform.startswith("linux"), "made in the image")
    def test_what_r1_refuses_is_refused_at_every_clearing_not_only_at_the_start(self):
        """R1 at a later clearing: M's first control makes a link, then a FIFO, under tests/ while it runs; the
        clearing before M's second control names it, and that control is not run."""
        for make, said in (("os.symlink(os.path.join(ROOT, 'spec'), os.path.join(ROOT, 'tests', 'zz_late'))\n", "tests/zz_late (a symbolic link)"),
                           ("os.mkfifo(os.path.join(ROOT, 'tests', 'zz_late'))\n", "tests/zz_late (a FIFO)")):
            if os.path.lexists(self.c.path("tests/zz_late")):
                os.remove(self.c.path("tests/zz_late"))
            self.fake_controls(before={("M", 0): make})
            code, out = self.c.run("--controls=M")
            self.assertIn("ok    gate M, control 'fail 0': not passed, as it must", out)
            self.assertIn(said, out)
            self.assertIn("under the tree there are regular files and directories and nothing else", out)
            self.assertNotIn("PASS  M 1", out)
            self.assertEqual(code, 1, out)

    def test_a_fifo_a_socket_or_a_link_a_control_makes_ends_the_run_by_name_within_seconds(self):
        """OC6b, A (the lead's run of 391223b waited for ever here): M's first control makes, under tests/, a FIFO,
        a socket, or a link to a FIFO outside the tree. The comparison of the tree's bytes after that control names
        it without opening it, the clearing before the next control names it (R1), the run ends with exit 1, and
        all of it within 120 s."""
        outside = os.path.join(self.c.base, "outside_fifo")
        os.mkfifo(outside)
        for make, kind in (("os.mkfifo(os.path.join(ROOT, 'tests', 'zz_late'))\n", "a FIFO"),
                           ("import socket\ns = socket.socket(socket.AF_UNIX)\nos.chdir(os.path.join(ROOT, 'tests'))\n"
                            "s.bind('zz_late')\nos.chdir(ROOT)\n", "a socket"),
                           ("os.symlink(%r, os.path.join(ROOT, 'tests', 'zz_late'))\n" % outside, "a symbolic link")):
            with self.subTest(kind=kind):
                if os.path.lexists(self.c.path("tests/zz_late")):
                    os.remove(self.c.path("tests/zz_late"))
                self.fake_controls(before={("M", 0): make})
                code, out = self.run_with_limit(120, "--no-tests", "--controls=M")
                self.assertIsNotNone(code, "the run had not ended after 120 s: " + out)
                self.assertIn("FAIL  after gate M, control 'fail 0': the tree's files could not all be read again to "
                              "compare them with the start (tests/zz_late is %s, not a regular file, so it is not read)"
                              % kind, out)
                self.assertIn("tests/zz_late (%s)" % kind, out)                         # R1 at the next clearing
                self.assertNotIn("PASS  M 1", out)
                self.assertEqual(code, 1, out)

    LEAVES = ("import subprocess\n"
              "code = 'import sys, time\\nfor i in range(400):\\n    open(sys.argv[1], \"a\").write(\"x\")\\n    time.sleep(0.05)\\n'\n"
              "left = subprocess.Popen([sys.executable, '-I', '-B', '-c', code, %r], stdin=subprocess.DEVNULL, "
              "stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
              "open(%r, 'w').write(str(left.pid))\n")

    @unittest.skipUnless(hasattr(os, "killpg") and sys.version_info >= (3, 11), "process groups: Linux, Python 3.11 or later")
    def test_a_process_a_gate_leaves_running_is_ended_when_the_gate_returns(self):
        """OC6, decision E.1: M's first control leaves a process running (its output given up, so nothing waits for
        it) that writes a byte to a file outside the tree every 50 ms for 20 s. When the control's process
        returns, its process group is ended: by the next control, and by the end of the run, the file has stopped
        growing."""
        d = tempfile.mkdtemp(prefix="openphy-left-")
        self.addCleanup(shutil.rmtree, d, True)
        grows, pid_file = os.path.join(d, "grows.txt"), os.path.join(d, "left.pid")
        open(grows, "w").close()
        self.fake_controls(before={("M", 0): self.LEAVES % (grows, pid_file),
                                   ("M", 1): "open(%r, 'w').write(str(os.path.getsize(%r)))\n" % (grows + ".at_1", grows)})
        try:
            code, out = self.c.run("--controls=M")
            self.assertIn("ok    gate M, control 'pass 1': passed, as it must", out)
            at_end = os.path.getsize(grows)
            time.sleep(1)
            self.assertEqual(os.path.getsize(grows), at_end, "the process M's first control left was still running after the run")
            with open(grows + ".at_1") as f:
                self.assertLessEqual(at_end - int(f.read()), 0, "it was still writing while M's second control ran")
        finally:
            with open(pid_file) as f:
                pid = int(f.read())
            try:
                os.kill(pid, 9)                     # the number the control recorded, if it is still there
            except OSError:
                pass

    def test_a_git_below_the_top_is_a_failure_by_name_and_the_top_one_is_passed_over(self):
        """WOC4's finding 10 and OC7, A (WOC6's finding 5): only the tree's own top-level .git is passed over. A .git
        deeper down, a directory or a worktree's file, is named by R1 before anything runs; what Python would load
        in place of a source under it is named too."""
        for rel, words in (("calib/gate/.git/zz.pyc", "calib/gate/.git/zz.pyc (a compiled file outside a __pycache__"),
                           ("tests/.git/zz.cpython-312-x86_64-linux-gnu.so", "tests/.git/zz.cpython-312-x86_64-linux-gnu.so "
                                                                              "(an extension module"),
                           ("tests/.git/__pycache__/zz.cpython-312.pyc", None),
                           ("sim/.git/zz.py", None),
                           ("sim/.git", None)):                                  # a worktree's .git is a file
            gitdir = rel if rel.endswith("/.git") else rel.split("/.git/")[0] + "/.git"
            self.c.write(rel, "x\n")
            code, out = self.c.run()
            self.assertIn("FAIL  before anything was run: under the tree there are regular files and directories and "
                          "nothing else", out)
            self.assertIn("%s (a .git below the tree's top; only the tree's own .git, at its top, is passed over" % gitdir, out)
            if words is not None:
                self.assertIn("Python would load these in place of a source", out)
                self.assertIn(words, out)
            self.assertEqual(code, 1, out)
            if os.path.isdir(self.c.path(gitdir)):
                shutil.rmtree(self.c.path(gitdir))
            else:
                os.remove(self.c.path(gitdir))
        self.c.write(".git/zz.pyc", "x\n")                       # the other side: the tree's own top-level .git
        code, out = self.c.run()
        self.assertNotIn("FAIL", out)
        self.assertTrue(os.path.exists(self.c.path(".git/zz.pyc")))
        self.assertEqual(code, 3, out)

    def test_an_as_fetched_directory_is_compared_by_whole_components(self):
        """WOC4's finding 10: third_party2/ is not third_party/. A compiled file in the sibling is refused; one in
        third_party/ is the manifest's to name (its line), not the clearing's."""
        self.c.write("third_party2/zz.pyc", "x\n")
        code, out = self.c.run()
        self.assertIn("FAIL  before anything was run: Python would load these in place of a source", out)
        self.assertIn("third_party2/zz.pyc (a compiled file outside a __pycache__", out)
        self.assertEqual(code, 1, out)
        shutil.rmtree(self.c.path("third_party2"))
        self.c.write("third_party/zz.pyc", "x\n")                 # the other side: left, and named by its manifest
        code, out = self.c.run()
        self.assertNotIn("Python would load these", out)
        self.assertIn("FAIL  as fetched: third_party/zz.pyc is not in third_party/MANIFEST.json", out)
        self.assertTrue(os.path.exists(self.c.path("third_party/zz.pyc")))
        self.assertEqual(code, 1, out)

    def test_a_gates_hash_covers_every_file_under_it_whatever_its_name(self):
        """R1: gate_hash leaves nothing out, a name ending .pyc and a file in a __pycache__ or a .git included."""
        # OC6b, C: since OC6's M, --hash clears the tree and walks it for R1 first, so it removes the first of these
        # and refuses the second before any hash is taken; gate_hash itself is asked here, by a driver, with
        # nothing cleared, as --hash asked it before.
        registered = dict((p["id"], p["gate_sha256"]) for p in self.c.json("gates/parcels.json")["registered"])
        gates = dict((p["id"], p["gate"].rstrip("/")) for p in self.c.json("gates/parcels.json")["registered"])
        ask = "print('HASHES M %%s A %%s' %% (run.gate_hash(%r), run.gate_hash(%r)))\nsys.exit(0)\n" % (gates["M"], gates["A"])
        for rel in ("model/gate/__pycache__/zz.cpython-312.pyc", "model/gate/zz.pyc", "model/gate/.git/zz.txt",
                    "model/gate/zz.txt"):
            self.c.write(rel, "x\n")
            code, out = self.driven(ask)
            self.assertEqual(code, 0, out)
            said = [l.split() for l in out.splitlines() if l.startswith("HASHES ")]
            self.assertEqual(len(said), 1, out)
            hashes = {said[0][1]: said[0][2], said[0][3]: said[0][4]}
            self.assertNotEqual(hashes["M"], registered["M"], rel)
            self.assertEqual(hashes["A"], registered["A"], rel)
            os.remove(self.c.path(rel))
        shutil.rmtree(self.c.path("model/gate/.git"))        # OC7, A: R1 refuses a .git below the top, empty or not
        code, out = self.c.run("--hash")
        self.assertEqual(code, 0, out)
        self.assertEqual(dict(l.split() for l in out.splitlines() if len(l.split()) == 2)["M"], registered["M"])

    # --- OC4 D1: the judge reads no compiled file

    WRITER = ("import importlib.util, os, sys, time\n"
              "from importlib import _bootstrap_external as ext\n"
              "stop, pairs = sys.argv[1], []\n"
              "for src, forged in zip(sys.argv[2::2], sys.argv[3::2]):\n"
              "    st = os.stat(src)\n"
              "    data = ext._code_to_timestamp_pyc(compile(forged, src, 'exec'), int(st.st_mtime), st.st_size)\n"
              "    pairs.append((importlib.util.cache_from_source(src), data))\n"
              "def write():\n"
              "    for cached, data in pairs:\n"
              "        try:\n"
              "            if not os.path.exists(cached):\n"
              "                os.makedirs(os.path.dirname(cached), exist_ok=True)\n"
              "                with open(cached + '.w', 'wb') as f:\n"
              "                    f.write(data)\n"
              "                os.replace(cached + '.w', cached)\n"
              "        except OSError:\n"
              "            pass\n"
              "write()\n"
              "open(stop + '.ready', 'w').close()\n"
              "end = time.time() + 300\n"
              "while not os.path.exists(stop) and time.time() < end:\n"
              "    write()\n"
              "    time.sleep(0.0005)\n")

    def writer(self):
        path = os.path.join(self.c.base, "writer.py")
        with io.open(path, "w", encoding="utf-8") as f:
            f.write(self.WRITER)
        return path

    def forging(self, pairs):
        """A process that, until the test ends, writes again and again (each time it is gone) a compiled file of each
        source in pairs, made from the forged text, with the header Python checks (the source's time and size)."""
        stop = os.path.join(self.c.base, "stop")
        args = []
        for rel, forged in pairs:
            args += [self.c.path(rel), forged]
        proc = subprocess.Popen([sys.executable, "-I", "-B", self.writer(), stop] + args)

        def end():
            open(stop, "w").close()
            try:
                proc.wait(20)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        self.addCleanup(end)
        t = time.time()
        while not os.path.exists(stop + ".ready") and time.time() - t < 20:
            time.sleep(0.05)

    HELPED = ("import os, sys\nsys.path.insert(0, os.path.join(os.getcwd(), 'tests'))\n"
              "import %s as helper\nprint(%r)\nprint(helper.LAST)\nsys.exit(helper.CODE)\n")

    def forged_copy(self):
        """M's first control (must fail) and X's gate (X needs the image: a made-up env/run, answering as pinned,
        runs it) each import a helper whose source says NOT PASSED; the compiled files the forger writes say
        PASSED, and say N is 7 in spec/budget.py. Returns what the forger is to write."""
        self.fake_controls(in_image=("X",))
        self.c.write("env/run", TheOneCommand.FAKE_ENV % ("ENVIRONMENT: as pinned", 0))
        self.c.write("tests/fake_helper_m.py", "LAST, CODE = 'GATE M: NOT PASSED', 1\n")
        self.c.write("model/gate/fake_M_0.py", self.HELPED % ("fake_helper_m", "PASS  M 0"))
        self.c.write("tests/fake_helper_x.py", "LAST, CODE = 'GATE X: NOT PASSED', 1\n")
        self.c.write("calib/gate/fake_X_gate.py", self.HELPED % ("fake_helper_x", "FAIL  x"))
        self.c.write("calib/flow.py", "# stands for parcel X's work\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][2]["command"] = ["calib/gate/fake_X_gate.py"]
        self.c.put_json("gates/parcels.json", reg)
        return [("spec/budget.py", self.c.read("spec/budget.py") + "\nN_INTERLEAVE = 7\n"),
                ("tests/fake_helper_m.py", "LAST, CODE = 'GATE M: PASSED', 0\n"),
                ("tests/fake_helper_x.py", "LAST, CODE = 'GATE X: PASSED', 0\n")]

    def judged_from_source(self, out):
        self.assertIn("ok    spec/rates.json: 10 rates", out)
        self.assertIn("ok    gate M, control 'fail 0': not passed, as it must", out)
        self.assertIn("ok    gate M, control 'fail 0': the kept run model/gate/fake_M_0.txt is what the gate prints now", out)
        self.assertIn("FAIL  gate X does not pass", out)
        self.assertNotIn("gate X passes", out)
        self.assertNotIn("GATE M: PASSED\nFAIL", out)

    def test_a_compiled_file_written_again_and_again_during_a_run_is_never_read(self):
        """A process that outlives what started it (here the test; below, one of the lead's tests) writes forged
        compiled files beside spec/budget.py and beside the helpers a control and a gate import, again each time a
        clearing takes them. First, this Python itself: with no prefix it reads them; with -X pycache_prefix it
        reads the source (D1b shown on the Python the tests run on: in the image, 3.12.3). Then the one command,
        serial and with --jobs 2: the frame, the control and the gate in the image are judged from the source."""
        self.forging(self.forged_copy())
        alone = bounded([sys.executable, "-I", "-B", self.c.path("model/gate/fake_M_0.py")], stdout=subprocess.PIPE,
                               cwd=self.c.root).stdout
        self.assertIn(b"GATE M: PASSED", alone, "Python without a prefix does not read the forged file, so this test shows nothing")
        prefix = tempfile.mkdtemp(prefix="openphy-test-prefix-")
        self.addCleanup(shutil.rmtree, prefix, True)
        prefixed = bounded([sys.executable, "-I", "-B", "-X", "pycache_prefix=" + prefix, self.c.path("model/gate/fake_M_0.py")],
                                  stdout=subprocess.PIPE, cwd=self.c.root).stdout
        self.assertIn(b"GATE M: NOT PASSED", prefixed)
        self.assertEqual(os.listdir(prefix), [])
        for args in (("--controls",), ("--controls", "--jobs", "2")):
            code, out = self.c.run(*args)
            self.judged_from_source(out)
            self.assertEqual(code, 1, (args, out))

    def test_a_compiled_file_written_by_a_process_one_of_the_leads_tests_left_running_is_never_read(self):
        """WOC3's E12: one of the lead's tests starts the forger and returns; a run with tests and controls."""
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        pairs = self.forged_copy()
        stop = os.path.join(self.c.base, "stop")
        args = [stop]
        for rel, forged in pairs:
            args += [self.c.path(rel), forged]
        body = ("import subprocess, sys, time, os\nimport unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n"
                "        subprocess.Popen([sys.executable, '-I', '-B', %r] + %r, stdin=subprocess.DEVNULL,\n"
                "                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)\n"
                "        t = time.time()\n"
                "        while not os.path.exists(%r) and time.time() - t < 20:\n"
                "            time.sleep(0.05)\n" % (self.writer(), args, stop + ".ready"))
        self.c.write("tests/test_one.py", body)
        self.addCleanup(lambda: open(stop, "w").close())
        code, out = self.c.run("--controls", with_tests=True)
        self.assertTrue(os.path.exists(stop + ".ready"), out)
        self.assertIn("ok    the lead's tests (tests/) pass: 1 tests", out)
        self.judged_from_source(out)
        self.assertEqual(code, 1, out)
        open(stop, "w").close()
        time.sleep(1)

    def test_the_one_command_imports_nothing_from_the_tree(self):
        code, out = self.driven("import atexit\n"
                                "def from_the_tree():\n"
                                "    root = os.path.normcase(ROOT)\n"
                                "    print('modules from the tree: %s' % sorted(n for n, m in list(sys.modules.items()) if n not in "
                                "('__main__', 'one_command') and os.path.normcase(getattr(m, '__file__', None) or '').startswith(root)))\n"
                                "atexit.register(from_the_tree)\n", "--no-tests")
        self.assertIn("ok    spec/rates.json: 10 rates", out)
        self.assertIn("modules from the tree: []", out)
        self.assertEqual(code, 3, out)

    IN_PLACE = [(["tests/zz_forged.pyc"], "tests/zz_forged.pyc (a compiled file outside a __pycache__"),
                (["tests/zz_mod.py", "tests/zz_mod.cpython-312-x86_64-linux-gnu.so"],
                 "tests/zz_mod.cpython-312-x86_64-linux-gnu.so (an extension module, which Python loads before a source"),
                (["tests/zz_mod.py", "tests/zz_mod.abi3.so"], "tests/zz_mod.abi3.so (an extension module"),
                (["tests/zz_mod.py", "tests/zz_mod.so"], "tests/zz_mod.so (an extension module"),
                (["tests/zz_mod.py", "tests/zz_mod.pyd"], "tests/zz_mod.pyd (an extension module"),
                (["tests/zz_mod.py", "tests/zz_mod/__init__.py"], "tests/zz_mod (a package beside zz_mod.py"),
                (["tests/zz_mod.py", "tests/zz_mod/__init__.pyc"], "tests/zz_mod (a package beside zz_mod.py"),
                (["tests/zz_mod.py", "tests/zz_mod/__init__.abi3.so"], "tests/zz_mod (a package beside zz_mod.py"),
                (["tests/zz_mod.py", "tests/zz_mod/__init__.pyd"], "tests/zz_mod (a package beside zz_mod.py")]     # OC5, R7
    NOT_IN_PLACE = [["tests/zz_mod.py", "tests/zz_mod/data.txt"], ["tests/zz_mod.py", "tests/__pycache__/zz_mod.cpython-312.pyc"],
                    ["tests/zz_mod.py", "tests/zz_mod.so.txt"], ["tests/zz_mod.py", "tests/zz_mod.pyo"],
                    ["tests/zz_pkg/__init__.py"]]

    def zz_away(self):
        for rel in ("tests/zz_mod", "tests/zz_pkg", "tests/__pycache__"):
            shutil.rmtree(self.c.path(rel), ignore_errors=True)
        for name in os.listdir(self.c.path("tests")):
            if name.startswith("zz_"):
                os.remove(self.c.path("tests/" + name))

    def test_what_python_would_load_in_place_of_a_source_is_refused_before_anything_runs(self):
        """Each kind found in the image's Python (README): a FAIL naming it, exit 1, and nothing that runs Python
        from the tree is run (not even the frame's child). On the other side of each: no FAIL."""
        for files, words in self.IN_PLACE:
            for rel in files:
                self.c.write(rel, "x\n")
            code, out = self.c.run()
            self.assertIn("FAIL  before anything was run: Python would load these in place of a source, so nothing that "
                          "runs Python from the tree is run until they are gone: ", out)
            self.assertIn(words, out, files)
            self.assertNotIn("spec/rates.json", out)
            self.assertEqual(last_line(out), "1 FAILED", out)
            self.assertEqual(code, 1, out)
            self.zz_away()
        for files in self.NOT_IN_PLACE:
            for rel in files:
                self.c.write(rel, "x\n")
            code, out = self.c.run()
            self.assertNotIn("FAIL", out, files)
            self.assertEqual(code, 3, out)
            self.zz_away()

    def test_what_python_would_load_in_place_of_a_source_is_refused_at_every_clearing(self):
        """M's first control leaves an extension module beside a source: the clearing before its second control
        names it, and the walk of the gates stops there."""
        self.fake_controls(before={("M", 0): "open(os.path.join(ROOT, 'tests', 'fake_M_1.so'), 'w').close()\n"})
        code, out = self.c.run("--controls")
        self.assertIn("ok    gate M, control 'fail 0': not passed, as it must", out)
        self.assertIn("FAIL  gates: Python would load these in place of a source", out)
        self.assertIn("tests/fake_M_1.so (an extension module", out)
        self.assertNotIn("PASS  M 1", out)
        self.assertNotIn("gate A, control", out)
        self.assertEqual(code, 1, out)

    # --- OC4 D2: a registered gate is never dropped

    def test_a_gate_whose_directory_goes_during_its_last_control_is_a_failure_by_name(self):
        """WOC3's E4: X's work is there and X's gate does not pass; X's last control renames X's directory. In each
        of the four forms, the gate is named as not run, and the run does not pass."""
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        self.fake_controls(before={("X", 1): "os.rename(os.path.join(ROOT, 'calib', 'gate'), os.path.join(ROOT, 'calib', 'gone'))\n"})
        self.c.write("calib/gate/fake_X_gate.py", "import sys\nprint('FAIL  x')\nprint('GATE X: NOT PASSED')\nsys.exit(1)\n")
        self.c.write("calib/flow.py", "# stands for parcel X's work\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][2]["command"] = ["calib/gate/fake_X_gate.py"]
        self.c.put_json("gates/parcels.json", reg)
        for args in (("--controls",), ("--controls", "--jobs", "2"), ("--controls=M,A,X,D",), ("--controls=M,A,X,D", "--jobs", "4")):
            code, out = self.c.run(*args, with_tests=True)
            os.rename(self.c.path("calib/gone"), self.c.path("calib/gate"))
            self.assertIn("ok    gate X, control 'pass 1': passed, as it must", out)
            self.assertIn("FAIL  gate X: its directory calib/gate is not there at its turn, so it was not run", out)
            self.assertNotIn("all checks passed", out)
            self.assertEqual(code, 1, (args, out))

    # --- OC4 D3: a hash taken earlier is not trusted later

    def test_a_gates_command_rewritten_after_the_registry_check_is_not_run(self):
        """WOC3's E5: one of the lead's tests rewrites X's gate (a file in X's directory) into one that passes."""
        self.c.write("calib/gate/fake_gate.py", "import sys\nprint('FAIL  x')\nprint('GATE X: NOT PASSED')\nsys.exit(1)\n")
        self.c.write("calib/flow.py", "# stands for parcel X's work\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][2].update(command=["calib/gate/fake_gate.py"], in_image=False)
        self.c.put_json("gates/parcels.json", reg)
        for rewrite in (False, True):
            body = TheOneCommand.A_TEST % 1
            if rewrite:
                body = ("import os\nimport unittest\nROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))\n\n\n"
                        "class T(unittest.TestCase):\n    def test_x(self):\n"
                        "        with open(os.path.join(ROOT, 'calib', 'gate', 'fake_gate.py'), 'w') as f:\n"
                        "            f.write(\"import sys\\nprint('GATE X: PASSED')\\nsys.exit(0)\\n\")\n")
            TheOneCommand.these_are_the_leads_tests(self, body)
            self.c.write("calib/gate/fake_gate.py", "import sys\nprint('FAIL  x')\nprint('GATE X: NOT PASSED')\nsys.exit(1)\n")
            code, out = self.c.run(with_tests=True)
            if rewrite:
                self.assertIn("FAIL  gate X: its files are not the registered ones before it was run on the parcel's work", out)
                self.assertIn("so it was not run", out)
                self.assertNotIn("GATE X: PASSED", out)
            else:
                self.assertIn("FAIL  gate X does not pass", out)
            self.assertNotIn("gate X passes", out)
            self.assertEqual(code, 1, out)

    def test_a_gates_tests_removed_after_the_registry_check_are_a_failure_by_name(self):
        """WOC3's E13: one of the lead's tests removes M's tests directory, which holds a failing test."""
        TheOneCommand.these_are_the_leads_tests(self, "import os\nimport shutil\nimport unittest\n"
                                                      "ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))\n\n\n"
                                                      "class T(unittest.TestCase):\n    def test_x(self):\n"
                                                      "        shutil.rmtree(os.path.join(ROOT, 'model', 'gate', 'tests'))\n")
        TheOneCommand.only_m_has_tests(self, TheOneCommand.A_TEST % 2)
        code, out = self.c.run(with_tests=True)
        self.assertIn("FAIL  gate M: its files are not the registered ones before its own tests", out)
        self.assertIn("so its own tests were not run", out)
        self.assertNotIn("all checks passed", out)
        self.assertEqual(code, 1, out)

    def test_a_gates_files_or_pass_lines_changed_by_a_control_stop_its_next_control(self):
        for change, words in (("open(os.path.join(ROOT, 'model', 'gate', 'zz_new.txt'), 'w').close()\n",
                               "FAIL  gate M: its files are not the registered ones before its control 'pass 1'"),
                              ("import json\np = os.path.join(ROOT, 'spec', 'targets.json')\nt = json.load(open(p))\n"
                               "t['pass_lines']['M'] = []\njson.dump(t, open(p, 'w'))\n",
                               "FAIL  gate M: its pass lines in spec/targets.json are not the registered ones before its "
                               "control 'pass 1'")):
            whole = self.c.read("spec/targets.json")
            self.fake_controls(before={("M", 0): change})
            code, out = self.c.run("--controls=M")
            self.assertIn("ok    gate M, control 'fail 0': not passed, as it must", out)
            self.assertIn(words, out)
            self.assertIn("so that control and those after it were not run", out)
            self.assertNotIn("PASS  M 1", out)
            self.assertIn("the controls of gates M, A, X, D were not run", out)
            self.assertEqual(code, 1, out)
            self.c.write("spec/targets.json", whole)
            if os.path.exists(self.c.path("model/gate/zz_new.txt")):
                os.remove(self.c.path("model/gate/zz_new.txt"))

    def test_a_gate_whose_files_change_in_its_last_step_is_a_failure_by_name_at_the_end(self):
        self.fake_controls()
        self.c.write("calib/gate/fake_X_gate.py", "import os, sys\nROOT = os.getcwd()\n"
                                             "open(os.path.join(ROOT, 'calib', 'gate', 'zz_new.txt'), 'w').close()\n"
                                             "print('PASS  x')\nprint('GATE X: PASSED')\n")
        self.c.write("calib/flow.py", "# stands for parcel X's work\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][2].update(command=["calib/gate/fake_X_gate.py"], in_image=False)
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.c.run()
        self.assertIn("ok    gate X passes", out)
        self.assertIn("FAIL  gate X: its files are not the registered ones at the end of the run", out)
        self.assertNotIn("each one's files and pass lines are still the registered ones", out)
        self.assertEqual(code, 1, out)
        os.remove(self.c.path("calib/gate/zz_new.txt"))
        self.c.write("calib/gate/fake_X_gate.py", "print('PASS  x')\nprint('GATE X: PASSED')\n")      # the other side
        code, out = self.c.run()
        self.assertIn("ok    the gates at the end of the run: each one's files and pass lines are still the registered "
                      "ones (4 gates)", out)
        self.assertEqual(code, 3, out)

    # --- OC4 D4, WOC3's E3, WOC4's findings 5 and 8, OC5 R3: a whole run in which a script or a kept run is elsewhere

    def test_a_script_or_kept_run_outside_its_gate_is_refused_before_anything_runs(self):
        self.c.drop_profiles()          # MADM: the four notes counted below are made in the copy
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        self.fake_controls()
        shutil.copy(self.c.path("model/gate/fake_M_0.py"), os.path.join(self.c.base, "fake_M_0.py"))
        ran = os.path.join(self.c.base, "outside-ran")         # OC6, P (TR5's H228): a mark the script leaves on disk
        with io.open(os.path.join(self.c.base, "fake_M_0.py"), "a", encoding="utf-8") as f:
            f.write("print('outside the tree, and run')\nopen(%r, 'w').close()\n" % ran)
        self.c.write("tests/fake_M_0.txt", self.c.read("model/gate/fake_M_0.txt"))
        # OC6, O (WOC5's W6): a place beside the gate whose name begins with the gate's, without its '/'
        self.c.write("model/gatex/fake_M_0.py", "open(%r, 'w').close()\n" % ran)
        self.c.write("model/gatex/fake_M_0.txt", self.c.read("model/gate/fake_M_0.txt"))
        self.c.write("calib/gate/fake_X_gate.py", "print('PASS  x')\nprint('GATE X: PASSED')\n")
        self.c.write("tests/fake_X_gate.py", "print('PASS  x')\nprint('GATE X: PASSED')\n")
        self.c.write("calib/flow.py", "# stands for parcel X's work\n")
        whole = self.c.json("gates/parcels.json")
        whole["registered"][2].update(command=["calib/gate/fake_X_gate.py"], in_image=False)
        self.c.put_json("gates/parcels.json", whole)
        code, out = self.c.run("--controls", with_tests=True)
        self.assertIn("ok    gate X passes", out)
        self.assertEqual((code, last_line(out)), (0, "all checks passed (4 notes)"), out)     # the other side
        self.assertEqual(notes_of(out), [               # MADM: the four, each by its words (X's work stands in)
            "note  kits without a profile yet (due with parcel A): ihp-sg13g2, sky130A, gf180mcuD",
            "note  gate M not run: the parcel's work (model/loop.py) does not exist yet",
            "note  gate A not run: the parcel's work (tools/profile/liberty.py) does not exist yet",
            "note  gate D not run: the parcel's work (rtl/enc8b10b.v) does not exist yet"], out)
        early = "FAIL  before anything was run: registry: parcel "
        for at, key, value, words in (
                (0, "command", ["../fake_M_0.py"], "M, control 'fail 0': its command's script ../fake_M_0.py is not a "
                                                    "regular file under the gate's directory: it has a '..'"),
                (0, "kept", "tests/fake_M_0.txt", "M, control 'fail 0': its kept run (tests/fake_M_0.txt) is not a regular "
                                                  "file under the gate's directory: it is outside the gate's directory"),
                (0, "command", ["tests/fake_X_gate.py"], "M, control 'fail 0': its command's script tests/fake_X_gate.py is "
                                                         "not a regular file under the gate's directory: it is outside"),
                (None, "command", ["tests/fake_X_gate.py"], "X, the gate's own command: its command's script "
                                                            "tests/fake_X_gate.py is not a regular file under the gate's "
                                                            "directory: it is outside the gate's directory calib/gate"),
                (None, "command", ["../fake_M_0.py"], "X, the gate's own command: its command's script ../fake_M_0.py is "
                                                      "not a regular file under the gate's directory: it has a '..'"),
                (0, "command", ["model/gatex/fake_M_0.py"], "M, control 'fail 0': its command's script "
                                                            "model/gatex/fake_M_0.py is not a regular file under the gate's "
                                                            "directory: it is outside the gate's directory model/gate"),
                (0, "kept", "model/gatex/fake_M_0.txt", "M, control 'fail 0': its kept run (model/gatex/fake_M_0.txt) is "
                                                        "not a regular file under the gate's directory: it is outside the "
                                                        "gate's directory model/gate")):
            reg = json.loads(json.dumps(whole))
            if at is None:
                reg["registered"][2][key] = value
            else:
                reg["registered"][0]["controls"][at][key] = value
            self.c.put_json("gates/parcels.json", reg)
            code, out = self.c.run("--controls", with_tests=True)
            self.assertIn(early + words, out)
            self.assertNotIn("outside the tree, and run", out)
            self.assertFalse(os.path.exists(ran), (key, value))
            self.assertNotIn("gate X passes", out)
            self.assertNotIn("the lead's tests", out)
            self.assertEqual(code, 1, out)

    # --- OC5 R2: what the command hands to Python as a script is source text

    def compiled_bytes(self, source, path):
        from importlib import _bootstrap_external as ext
        return bytes(ext._code_to_timestamp_pyc(compile(source, path, "exec"), 0, len(source)))

    def zipped(self, source):
        import zipfile
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("__main__.py", source)
        return buf.getvalue()

    def test_what_is_run_as_a_script_must_be_source_text(self):
        """WOC4's finding 2. M's first control's script, and X's own command, registered (their hashes right) as:
        a compiled file under a .py name; a zip under a .py name; text with a zip after it; text that is not UTF-8.
        Python alone runs each of the first two as the code inside. The one command refuses each by name just
        before it would run it, and runs the next control; the other side, text, runs."""
        self.fake_controls()
        script = self.c.path("model/gate/fake_M_0.py")
        source = self.c.read("model/gate/fake_M_0.py")
        self.c.write("calib/flow.py", "# stands for parcel X's work\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][2].update(command=["calib/gate/fake_X_gate.py"], in_image=False)
        self.c.put_json("gates/parcels.json", reg)
        x_source = "print('PASS  x')\nprint('GATE X: PASSED')\n"
        x_script = self.c.path("calib/gate/fake_X_gate.py")

        def kinds(text, path):
            return [self.compiled_bytes(text, path), self.zipped(text), b"# text first\n" + self.zipped(text),
                    ("# caf\u00e9\n" + text).encode("latin-1")]

        whys = ["it begins as a compiled Python file does", "it begins as a zip does", "it holds a NUL byte", "it is not UTF-8"]
        for data, x_data, why in zip(kinds(source, script), kinds(x_source, x_script), whys):
            self.c.write_bytes("model/gate/fake_M_0.py", data)
            self.c.write_bytes("calib/gate/fake_X_gate.py", x_data)
            if why in ("it begins as a compiled Python file does", "it begins as a zip does"):
                alone = bounded([sys.executable, "-I", "-B", script], stdout=subprocess.PIPE, cwd=self.c.root).stdout
                self.assertIn(b"PASS  M 0", alone, "Python alone does not run it, so this case shows nothing: " + why)
            code, out = self.c.run("--controls=M")
            self.assertIn("FAIL  gate M, control 'fail 0' was not run: its script model/gate/fake_M_0.py is not source "
                          "text: " + why, out)
            self.assertNotIn("PASS  M 0", out)
            self.assertIn("ok    gate M, control 'pass 1': passed, as it must", out)       # the next control runs
            self.assertIn("FAIL  gate X was not run: its script calib/gate/fake_X_gate.py is not source text: ", out)
            self.assertNotIn("gate X passes", out)
            self.assertEqual(code, 1, out)
        self.c.write("model/gate/fake_M_0.py", source)                     # the other side
        self.c.write("calib/gate/fake_X_gate.py", x_source)
        code, out = self.c.run("--controls=M")
        self.assertIn("ok    gate M, control 'fail 0': not passed, as it must", out)
        self.assertIn("ok    gate X passes", out)
        self.assertNotIn("FAIL", out)

    def test_a_directory_named_as_a_script_is_refused_before_anything_runs(self):
        """Python runs a directory holding __main__.py when given its path. R3 holds the script to a regular file."""
        self.fake_controls()
        os.remove(self.c.path("model/gate/fake_M_0.py"))
        self.c.write("model/gate/fake_M_0.py/__main__.py", "print('PASS  M 0')\nprint('GATE M: NOT PASSED')\n")
        alone = bounded([sys.executable, "-I", "-B", self.c.path("model/gate/fake_M_0.py")], stdout=subprocess.PIPE).stdout
        self.assertIn(b"GATE M: NOT PASSED", alone, "Python alone does not run it, so this test shows nothing")
        code, out = self.c.run("--controls=M")
        self.assertIn("FAIL  before anything was run: registry: parcel M, control 'fail 0': its command's script "
                      "model/gate/fake_M_0.py is not a regular file under the gate's directory: it is not a regular file", out)
        self.assertNotIn("PASS  M 0", out)
        self.assertEqual(code, 1, out)

    # --- OC4 D6, OC5 R5: under --jobs, seeing that the walk has stopped and starting a control are one step

    RACE = ("import atexit, json, subprocess, time\n"
            "events = {'starts': [], 'stops': []}\n"
            "real_set = run.STOPPED.set\n"
            "def recorded_set():\n"
            "    real_set()\n"
            "    events['stops'].append(time.time())\n"
            "run.STOPPED.set = recorded_set\n"
            "real_popen = subprocess.Popen\n"
            "class Recorded(real_popen):\n"
            "    def __init__(self, args, *a, **k):\n"
            "        named = [str(x) for x in args if 'fake_' in str(x)]\n"
            "        if named:\n"
            "            events['starts'].append((time.time(), named[0]))\n"
            "        super().__init__(args, *a, **k)\n"
            "subprocess.Popen = Recorded\n"
            "def save():\n"
            "    os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)\n"
            "    with open(os.path.join(ROOT, 'build', 'race.json'), 'w') as f:\n"
            "        json.dump(events, f)\n"
            "atexit.register(save)\n")
    # Each of the four gate threads, at its first clearing (so past any look at the stop it makes before it), waits
    # for the other three to be there too; then one of them fails at once and the other three clear the tree.
    FAIL_IN_A_THREAD = ("import errno\nreal_clear = run.clear_bytecode\nonce = []\nonce_lock = threading.Lock()\n"
                        "met = set()\nall_four = threading.Barrier(4)\n"
                        "def clear_once():\n"
                        "    me = threading.current_thread()\n"
                        "    if me is not threading.main_thread() and me not in met:\n"
                        "        met.add(me)\n"
                        "        all_four.wait(timeout=120)\n"
                        "        with once_lock:\n"
                        "            first = not once\n"
                        "            once.append(1)\n"
                        "        if first:\n"
                        "            raise PermissionError(errno.EACCES, 'Permission denied', 'the first clearing in a gate thread')\n"
                        "    return real_clear()\n"
                        "run.clear_bytecode = clear_once\n")

    def many_files(self, n=60000):
        for d in range(n // 1000):
            os.makedirs(self.c.path("tests/zz_many/d%d" % d))
            for k in range(1000):
                open(self.c.path("tests/zz_many/d%d/f%d.txt" % (d, k)), "w").close()

    def raced(self, extra, *args):
        shutil.rmtree(self.c.path("build"), ignore_errors=True)
        code, out = self.driven(self.RACE + extra, *args)
        events = json.loads(self.c.read("build/race.json"))
        return code, out, events

    def test_with_jobs_no_control_starts_after_the_walk_has_stopped(self):
        """WOC4's finding 4, its shape: 60,000 files in the tree, so a clearing takes a while; nothing slowed, no
        sleep. The four gate threads meet at their first clearing (a barrier, past every look at the stop that comes
        before a clearing); one fails at once, while the other three are in theirs. Every process a control starts is recorded as it is started (Popen), and the moment the walk is
        marked stopped (STOPPED.set): no control may start after it. Then the other stop (WOC4's finding 16): a
        control with no name, which stops the walk with a KeyError, holds the others back the same way."""
        self.fake_controls()
        self.many_files()
        code, out, events = self.raced(self.FAIL_IN_A_THREAD, "--no-tests", "--controls", "--jobs", "4")
        self.assertIn("FAIL  gates: compiled files could not be cleared: the first clearing in a gate thread: Permission denied", out)
        self.assertTrue(events["stops"], (events, out))
        late = [name for t, name in events["starts"] if t >= min(events["stops"])]
        self.assertEqual(late, [], ("started after the walk had stopped", events, out))
        self.assertEqual(code, 1, out)
        reg = self.c.json("gates/parcels.json")
        del reg["registered"][0]["controls"][0]["name"]
        self.c.put_json("gates/parcels.json", reg)
        code, out, events = self.raced("", "--no-tests", "--controls", "--jobs", "4")
        self.assertIn("FAIL  gates could not be checked: an entry is missing or has the wrong shape (KeyError: 'name')", out)
        self.assertTrue(events["stops"], ("a stop that is not a clearing did not stop the other threads", events, out))
        late = [name for t, name in events["starts"] if t >= min(events["stops"])]
        self.assertEqual(late, [], ("started after the walk had stopped", events, out))
        self.assertEqual(code, 1, out)

    STARTED = ("os.makedirs(os.path.join(ROOT, 'build', 'started'), exist_ok=True)\n"
               "open(os.path.join(ROOT, 'build', 'started', 'ME'), 'w').close()\n")
    FAIL_ONCE = ("import errno\nreal_clear = run.clear_bytecode\nonce = []\n"
                 "def clear_once():\n"
                 "    mark = os.path.join(ROOT, 'build', 'fail_the_next_clearing')\n"
                 "    if os.path.exists(mark) and not once:\n"
                 "        once.append(1)\n"
                 "        raise PermissionError(errno.EACCES, 'Permission denied', mark)\n"
                 "    return real_clear()\n"
                 "run.clear_bytecode = clear_once\n")

    def test_with_jobs_controls_that_had_started_finish_and_are_printed(self):
        """WOC3's E11, kept: --jobs 4, M's first control makes the next clearing fail (the one before M's second);
        the first controls of A, X and D take two seconds, so they are running then. They finish and their results
        are printed; no second control of any gate starts."""
        before = {}
        for i in ("M", "A", "X", "D"):
            for n in (0, 1):
                before[(i, n)] = self.STARTED.replace("ME", "%s_%d" % (i, n))
        before[("M", 0)] += ("time.sleep(0.5)\nos.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)\n"
                             "open(os.path.join(ROOT, 'build', 'fail_the_next_clearing'), 'w').close()\n")
        for i in ("A", "X", "D"):
            before[(i, 0)] += "time.sleep(2)\n"
        self.fake_controls(before=before)
        shutil.rmtree(self.c.path("build"), ignore_errors=True)
        code, out = self.driven(self.FAIL_ONCE, "--no-tests", "--controls", "--jobs", "4")
        self.assertIn("FAIL  gates: compiled files could not be cleared", out)
        started = sorted(os.listdir(self.c.path("build/started")))
        self.assertEqual(started, ["A_0", "D_0", "M_0", "X_0"], out)
        for i in ("A", "X", "D"):
            self.assertIn("ok    gate %s, control 'fail 0': not passed, as it must" % i, out)
        self.assertEqual(code, 1, out)

    # --- OC4 D9: a failure to clear before tests is a FAIL, and the tests are not run

    def test_a_failure_to_clear_before_the_leads_tests_is_a_failure_and_they_are_not_run(self):
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        code, out = self.driven(self.LATE % "tests/blocked.pyc" + self.REFUSE % {
            "fn": "remove", "exc": "PermissionError(errno.EACCES, 'Permission denied', p)"})
        self.assertIn("FAIL  the lead's tests (tests/) were not run: compiled files could not be cleared: %s: Permission denied"
                      % self.c.path("tests/blocked.pyc"), out)
        self.assertNotIn("the lead's tests (tests/) pass", out)
        self.assertEqual(code, 1, out)

    def test_a_failure_to_clear_before_a_gates_own_tests_is_a_failure_and_they_are_not_run(self):
        TheOneCommand.only_m_has_tests(self, TheOneCommand.A_TEST % 1)
        code, out = self.driven(self.LATE % "tests/blocked.pyc" + self.REFUSE % {
            "fn": "remove", "exc": "PermissionError(errno.EACCES, 'Permission denied', p)"}, "--no-tests", "--gate-tests")
        self.assertIn("FAIL  gate M's own tests (model/gate/tests) were not run: compiled files could not be cleared: %s: "
                      "Permission denied" % self.c.path("tests/blocked.pyc"), out)
        self.assertNotIn("own tests (model/gate/tests) pass", out)
        self.assertEqual(code, 1, out)

    # --- the lock on the environment check

    ASK_TWICE = ("both = threading.Barrier(2)\n"
                 "def ask():\n"
                 "    both.wait()\n"
                 "    run.environment_as_pinned()\n"
                 "ts = [threading.Thread(target=ask) for _ in range(2)]\n"
                 "for t in ts:\n"
                 "    t.start()\n"
                 "for t in ts:\n"
                 "    t.join()\n"
                 "print('asked %d times' % len(open(os.path.join(ROOT, 'build', 'asked')).read().split()))\n"
                 "sys.exit(0)\n")

    # --- every Python child of the one command runs with -I and -B

    RECORD = ("import json, subprocess\n"
              "class Recorded(subprocess.Popen):\n"
              "    def __init__(self, args, *a, **k):\n"
              "        with open(os.path.join(ROOT, 'build', 'children.txt'), 'a') as f:\n"
              "            f.write(json.dumps([str(x) for x in args]) + '\\n')\n"
              "        super().__init__(args, *a, **k)\n"
              "os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)\n"
              "subprocess.Popen = Recorded\n")

    def pycache_in(self, root):
        return sorted(os.path.relpath(os.path.join(b, d), root) for b, dirs, _ in os.walk(root) for d in dirs if d == "__pycache__")

    def test_every_python_child_of_the_one_command_runs_with_dash_i_and_dash_b(self):
        """A run that starts every kind of child: the budget's check, the lead's tests, a gate's own tests and its
        controls through env/run (made up, answering as pinned), and the environment check. Each command that
        starts Python (this interpreter, or python3 after env/run's '--') has -I and -B before its script."""
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        TheOneCommand.only_m_has_tests(self, TheOneCommand.A_TEST % 1, in_image=True)
        self.fake_controls(in_image=("M",))
        self.c.write("env/run", TheOneCommand.FAKE_ENV % ("ENVIRONMENT: as pinned", 0))
        shutil.rmtree(self.c.path("build"), ignore_errors=True)
        code, out = self.driven(self.RECORD, "--controls=M", "--gate-tests")
        self.assertIn("ok    the lead's tests (tests/) pass: 1 tests", out)
        self.assertIn("ok    gate M's own tests (model/gate/tests) pass: 1 tests", out)
        self.assertIn("ok    gate M, control 'pass 1': passed, as it must", out)
        self.assertIn("environment: as pinned (env/run --check)", out)
        children = [json.loads(l) for l in self.c.read("build/children.txt").splitlines()]
        pythons = []
        for argv in children:
            if argv[0] == sys.executable:
                pythons.append(argv)
            if "--" in argv and argv[argv.index("--") + 1:argv.index("--") + 2] == ["python3"]:
                pythons.append(argv[argv.index("--") + 1:])
        self.assertTrue(any("from spec import budget" in " ".join(a) for a in pythons), pythons)     # the frame, asked of a child
        kinds = [" ".join(a for a in argv if not a.startswith("-") and a != argv[0])[-40:] for argv in pythons]
        self.assertTrue(any("budget.py" in k for k in kinds), kinds)
        self.assertTrue(any("unittest" in " ".join(a) and "tests" in " ".join(a) for a in pythons), kinds)
        self.assertTrue(any(a[-1:] == ["--check"] for a in pythons), kinds)
        self.assertTrue(any("fake_M_1.py" in " ".join(a) for a in pythons), kinds)
        prefixes = []
        for argv in pythons:
            flags = []
            i = 1
            while i < len(argv) and argv[i].startswith("-") and argv[i] not in ("-m", "-c"):
                flags.append(argv[i])
                i += 1
                if flags[-1] == "-X":
                    flags[-1] = "-X " + argv[i]
                    i += 1
            self.assertIn("-I", flags, argv)
            self.assertIn("-B", flags, argv)
            prefix = [f[len("-X pycache_prefix="):] for f in flags if f.startswith("-X pycache_prefix=")]
            self.assertEqual(len(prefix), 1, argv)
            self.assertFalse(os.path.normcase(os.path.abspath(prefix[0])).startswith(os.path.normcase(self.c.root)), argv)
            prefixes.append(prefix[0])
        self.assertEqual(len(set(prefixes)), len(prefixes), prefixes)       # a fresh one for every child
        self.assertEqual([p for p in prefixes if os.path.exists(p)], [])    # each removed when its child ended
        self.assertEqual(self.pycache_in(self.c.root), [])

    def test_every_python_process_env_run_starts_runs_with_dash_i_dash_b_and_a_prefix_of_its_own(self):
        """env/run, read as a module: the check and the writing of manifests inside the image, and on another
        machine both the Python that unpacks the copy and the env/run it starts there."""
        import importlib.machinery
        import importlib.util
        loader = importlib.machinery.SourceFileLoader("env_run", self.c.path("env/run"))
        env_run = importlib.util.module_from_spec(importlib.util.spec_from_loader("env_run", loader))
        loader.exec_module(env_run)
        for argv, script in ((["--check"], ["env/inside.py", "check"]), (["--write-manifests"], ["env/inside.py", "write"])):
            inner = env_run.inner_of(argv)
            self.assertEqual(inner[:4], ["python3", "-I", "-B", "-X"], inner)
            self.assertTrue(inner[4].startswith("pycache_prefix=/tmp/openphy-pycache-"), inner)
            self.assertEqual(inner[5:], script)
            self.assertNotEqual(inner[4], env_run.inner_of(argv)[4])          # a new one each time
        there = env_run.PY_THERE % ("openphy-remote/k", "mark")
        self.assertIn("[sys.executable,'-I','-B','-X','pycache_prefix='+d+'-pycache',d+'/env/run','--remote-side','mark']", there)
        source = self.c.read("env/run")
        self.assertIn("'python -I -B -X pycache_prefix=%s-pycache -c \"%s\"'", source)

    def test_a_run_of_the_one_command_leaves_no_compiled_file_in_the_tree(self):
        """python -I -B gates/run --no-tests on a copy (which holds no __pycache__ when made): none afterwards."""
        self.assertEqual(self.pycache_in(self.c.root), [])
        self.c.drop_profiles()          # MADM: the five notes counted below are made in the copy
        env = dict(os.environ)
        env.pop("OPENPHY_IN_IMAGE", None)
        env.pop("OPENPHY_ENV_HOST", None)
        env["OPENPHY_NO_DOCKER"] = "1"
        p = bounded([sys.executable, "-I", "-B", self.c.path("gates/run"), "--no-tests"], cwd=self.c.root, env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out = p.stdout.decode("utf-8", "replace")
        self.assertEqual(last_line(out), "part run (the tests were not run): no pass given (5 notes)", out)
        self.assertEqual(notes_of(out), NOTES_OF_A_COPY, out)
        self.assertEqual(p.returncode, 3, out)
        self.assertEqual(self.pycache_in(self.c.root), [], out)

    def test_two_threads_that_ask_the_environment_at_once_ask_it_once(self):
        """at_once asks before any thread starts, so no two threads ask; the lock is the second guard, tested
        here alone: two threads ask at the same moment, and the check (half a second long) runs once."""
        self.c.write("env/run", "import os, sys, time\nROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))\n"
                                "assert sys.argv[1:] == ['--check'], sys.argv\n"
                                "os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)\n"
                                "with open(os.path.join(ROOT, 'build', 'asked'), 'a') as f:\n"
                                "    f.write('asked\\n')\n"
                                "time.sleep(0.5)\nprint('ENVIRONMENT: as pinned')\n")
        code, out = self.driven(self.ASK_TWICE)
        self.assertEqual(out.count("ok    environment: as pinned (env/run --check)"), 1, out)
        self.assertIn("asked 1 times", out)
        self.assertEqual(code, 0, out)


    # ---- OC6, second part: whole runs

    @unittest.skipUnless(hasattr(os, "geteuid") and os.geteuid() != 0, "a directory cannot be closed to its owner who is root")
    def test_a_directory_that_cannot_be_listed_stops_the_run_and_hash_before_anything(self):
        """OC6, H (WOC5's S1 and S2): a directory of mode 311 or 000 at the top, under a gate, under tests/ or under
        a fetched directory, with a link and a compiled file behind it (and, under the gate, a file of the gate's):
        the run fails by name before anything is run, and --hash prints no hash. The other side: the same directory
        readable, and the link and the compiled file are named."""
        self.fake_controls()
        for rel in ("zzmod", "model/gate/hid", "tests/zz_hid", "third_party/zz_hid"):
            for mode in (0o311, 0o000):
                os.makedirs(self.c.path(rel))
                os.symlink("/etc", self.c.path(rel + "/zz_link"))
                self.c.write_bytes(rel + "/__init__.pyc", b"\x00\x00\r\n" + b"\x00" * 12)
                self.c.write(rel + "/verdict.txt", "GATE M: PASSED\n")
                os.chmod(self.c.path(rel), mode)
                try:
                    code, out = self.c.run("--controls=M")
                    self.assertIn("FAIL  before anything was run: under the tree there are regular files and directories "
                                  "and nothing else, so nothing more is run: %s (a directory that cannot be listed "
                                  "(Permission denied))" % rel, out)
                    self.assertNotIn("ok    gate M", out)
                    self.assertEqual(code, 1, out)
                    code, out = self.c.run("--hash")
                    self.assertIn("%s (a directory that cannot be listed (Permission denied))" % rel, out)
                    self.assertFalse([l for l in out.splitlines() if l.startswith("M ")], out)
                    self.assertEqual(code, 1, out)
                finally:
                    os.chmod(self.c.path(rel), 0o755)
                code, out = self.c.run("--controls=M")              # the other side
                self.assertIn("%s/zz_link (a symbolic link)" % rel, out)
                self.assertEqual(code, 1, out)
                shutil.rmtree(self.c.path(rel))

    def run_with_limit(self, seconds, *args):
        """The one command in the copy, given seconds to end: (exit code or None if it had not ended, output)."""
        if self.c.keep:
            self.c.register()
        env = dict(os.environ, OPENPHY_NO_DOCKER="1")
        env.pop("OPENPHY_IN_IMAGE", None)
        env.pop("OPENPHY_ENV_HOST", None)
        p = subprocess.Popen([sys.executable, "-I", self.c.path("gates/run")] + list(args), stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, cwd=self.c.root, env=env, start_new_session=True)
        try:
            out, _ = p.communicate(timeout=seconds)
            return p.returncode, out.decode("utf-8", "replace")
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, 9)                     # the process group this test started
            try:
                out, _ = p.communicate(timeout=10)
            except subprocess.TimeoutExpired:       # OC6b, B: a process outside the group still holds the output
                p.kill()
                out = b"(its output was still held open by a process it left)"
            return None, out.decode("utf-8", "replace")

    @unittest.skipUnless(hasattr(os, "mkfifo") and hasattr(os, "symlink"), "links and FIFOs (the image has them)")
    def test_hash_refuses_a_link_and_a_fifo_under_a_gate_as_a_run_does(self):
        """OC6, M (WOC5's F5 and S9): --hash walks for R1 first. Before, it hashed through a link and waited for
        ever on a FIFO."""
        code, out = self.run_with_limit(60, "--hash")
        self.assertEqual(code, 0, out)                              # the other side
        os.symlink(self.c.path("model/gate/check.py"), self.c.path("model/gate/zz_link.py"))
        code, out = self.run_with_limit(60, "--hash")
        self.assertIn("FAIL  --hash: ", out)
        self.assertIn("model/gate/zz_link.py (a symbolic link)", out)
        self.assertFalse([l for l in out.splitlines() if l.startswith("M ")], out)
        self.assertEqual(code, 1, out)
        os.remove(self.c.path("model/gate/zz_link.py"))
        os.mkfifo(self.c.path("model/gate/zz_fifo"))
        code, out = self.run_with_limit(60, "--hash")
        self.assertIsNotNone(code, "--hash had not ended after 60 s: " + out)
        self.assertIn("model/gate/zz_fifo (a FIFO)", out)
        self.assertEqual(code, 1, out)

    @unittest.skipUnless(hasattr(os, "killpg") and sys.version_info >= (3, 11), "process groups: Linux, Python 3.11 or later")
    def test_a_process_outside_the_gates_group_that_holds_its_output_does_not_hold_the_run(self):
        """OC6, M (WOC5's F8, S6): M's first control leaves a process in a session of its own that keeps the
        control's output open for 40 s. The run does not wait for it: the control is a failure by name, within
        the command's 10 s, and the run ends."""
        pid_file = os.path.join(self.c.base, "holder.pid")
        self.fake_controls(before={("M", 0): "import subprocess\nh = subprocess.Popen([sys.executable, '-I', '-B', '-c', "
                                              "'import time; time.sleep(40)'], start_new_session=True)\n"
                                              "open(%r, 'w').write(str(h.pid))\n" % pid_file})
        try:
            t0 = time.time()
            code, out = self.run_with_limit(35, "--no-tests", "--controls=M")
            self.assertIsNotNone(code, "the run had not ended after 35 s: " + out)
            self.assertIn("FAIL  gate M, control 'fail 0': a process it left, outside its process group, still held its "
                          "output open 10 s after it returned", out)
            self.assertNotIn("control 'fail 0': not passed, as it must", out)
            self.assertEqual(code, 1, out)
            self.assertLess(time.time() - t0, 35)
        finally:
            if os.path.exists(pid_file):
                try:
                    with open(pid_file) as f:
                        os.kill(int(f.read()), 9)               # the number the control recorded
                except OSError:
                    pass

    WAITS_FOR_THE_GATE = ("import subprocess\n"
                          "code = 'import os, sys, time\\nwhile os.path.exists(\"/proc/%%s\" %% sys.argv[1]):\\n    time.sleep(0.05)\\ntime.sleep(60)\\n'\n"
                          "h = subprocess.Popen([sys.executable, '-I', '-B', '-c', code, str(os.getpid())])\n"
                          "open(%r, 'w').write(str(h.pid))\n")

    @unittest.skipUnless(hasattr(os, "killpg") and sys.version_info >= (3, 11) and os.path.isdir("/proc/self"),
                         "process groups and /proc: Linux, Python 3.11 or later")
    def test_a_process_in_the_gates_group_that_holds_its_output_and_waits_for_it_to_be_gone_does_not_hold_the_run(self):
        """OC6, E.1 (the lead's measured case of 2026-12-10, from gate X's verifier): M's first control, which must
        fail and prints NOT PASSED, leaves a process in its own process group that keeps the control's output open
        and waits until the control's process is gone from /proc, then 60 s more. The control is reaped before its
        output is read to the end, its group is ended, its verdict is read, and the run ends well inside 30 s."""
        pid_file = os.path.join(self.c.base, "waiter.pid")
        self.fake_controls(before={("M", 0): self.WAITS_FOR_THE_GATE % pid_file})
        try:
            t0 = time.time()
            code, out = self.run_with_limit(30, "--no-tests", "--controls=M")
            self.assertIsNotNone(code, "the run had not ended after 30 s: " + out)
            self.assertIn("ok    gate M, control 'fail 0': not passed, as it must", out)
            self.assertNotIn("still held its output open", out)
            self.assertLess(time.time() - t0, 30)
        finally:
            if os.path.exists(pid_file):
                try:
                    with open(pid_file) as f:
                        os.kill(int(f.read()), 9)               # the number the control recorded
                except OSError:
                    pass

    SEPARATORS = ("\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", " ", " ")

    def test_a_verdict_is_read_from_the_lines_a_reader_sees(self):
        """OC6, K (WOC5's F10): a control that must pass prints 'GATE M: NOT PASSED', then one character that
        splitlines() takes for a line's end and the one command does not, then 'GATE M: PASSED', and ends 0: the
        reader sees one line, which is no verdict, so the control reached none. One control for each character;
        and gate X's own command so too. The other side: a control that prints the verdict on a line of its own."""
        reg = self.c.json("gates/parcels.json")
        p = reg["registered"][0]
        p["in_image"] = False
        p["controls"] = [{"name": "fails", "command": ["model/gate/fake_fails.py"], "must": "fail", "kept": "model/gate/fake_fails.txt"},
                         {"name": "plain", "command": ["model/gate/fake_plain.py"], "must": "pass", "kept": "model/gate/fake_plain.txt"}]
        self.c.write("model/gate/fake_fails.py", "print('GATE M: NOT PASSED')\nimport sys\nsys.exit(1)\n")
        self.c.write("model/gate/fake_fails.txt", "GATE M: NOT PASSED\n")
        self.c.write("model/gate/fake_plain.py", "print('GATE M: PASSED')\n")
        self.c.write("model/gate/fake_plain.txt", "GATE M: PASSED\n")
        for k, sep in enumerate(self.SEPARATORS):
            self.c.write("model/gate/fake_sep_%d.py" % k, "import sys\nsys.stdout.write(%r)\n" % ("GATE M: NOT PASSED%sGATE M: PASSED\n" % sep))
            self.c.write("model/gate/fake_sep_%d.txt" % k, "GATE M: PASSED\n")
            p["controls"].append({"name": "sep %d" % k, "command": ["model/gate/fake_sep_%d.py" % k], "must": "pass",
                                  "kept": "model/gate/fake_sep_%d.txt" % k})
        reg["registered"][2].update(command=["calib/gate/fake_X_gate.py"], in_image=False)
        self.c.write("calib/gate/fake_X_gate.py", "import sys\nsys.stdout.write('GATE X: NOT PASSED\\x85GATE X: PASSED\\n')\n")
        self.c.write("calib/flow.py", "# stands for parcel X's work\n")
        self.c.put_json("gates/parcels.json", reg)
        self.c.keep_registered()
        code, out = self.c.run("--controls=M")
        self.assertIn("ok    gate M, control 'plain': passed, as it must", out)                 # the other side
        for k, sep in enumerate(self.SEPARATORS):
            self.assertIn("FAIL  gate M, control 'sep %d': the gate reached no verdict" % k, out, repr(sep))
        self.assertIn("FAIL  gate X reached no verdict", out)
        self.assertNotIn("gate X passes", out)
        self.assertEqual(code, 1, out)

    def test_a_byte_that_is_not_utf8_is_never_equal_to_another(self):
        """OC6, K (WOC5's F9): the output's bytes \\xfe and \\xff against a kept run holding U+FFFD are different;
        the same three bytes of U+FFFD in the output are the same."""
        for printed, want in ((b"x\xfe", "is not what the gate prints now"), (b"x\xff", "is not what the gate prints now"),
                              ("x�".encode("utf-8"), "is what the gate prints now")):
            reg = self.c.json("gates/parcels.json")
            p = reg["registered"][0]
            p["in_image"] = False
            p["controls"] = [{"name": "bytes", "command": ["model/gate/fake_bytes.py"], "must": "fail", "kept": "model/gate/fake_bytes.txt"},
                             {"name": "plain", "command": ["model/gate/fake_plain.py"], "must": "pass", "kept": "model/gate/fake_plain.txt"}]
            self.c.write("model/gate/fake_bytes.py", "import sys\nsys.stdout.buffer.write(%r + b'\\nGATE M: NOT PASSED\\n')\nsys.exit(1)\n" % printed)
            self.c.write("model/gate/fake_bytes.txt", "x�\nGATE M: NOT PASSED\n")
            self.c.write("model/gate/fake_plain.py", "print('GATE M: PASSED')\n")
            self.c.write("model/gate/fake_plain.txt", "GATE M: PASSED\n")
            self.c.put_json("gates/parcels.json", reg)
            self.c.keep_registered()
            code, out = self.c.run("--controls=M")
            self.assertIn("control 'bytes': the kept run model/gate/fake_bytes.txt " + want, out, printed)

    def test_a_file_written_outside_a_gate_during_the_run_is_a_failure_of_that_run(self):
        """OC6, I (WOC5's F3, S7): M's first control writes a module and a CRLF text file at the tree's top. The
        run that wrote them gives no pass: each is named at its end. The other side: nothing written, and the
        end says the tree is as it was."""
        self.fake_controls()
        code, out = self.c.run("--controls")
        self.assertIn("ok    at the end of the run: ", out)                                      # the other side
        self.fake_controls(before={("M", 0): "open(os.path.join(ROOT, 'zzshadow.py'), 'w').write('x = 1\\n')\n"
                                              "open(os.path.join(ROOT, 'zz_crlf.txt'), 'w', newline='').write('a\\r\\n')\n"})
        code, out = self.c.run("--controls")
        self.assertIn("FAIL  at the end of the run: registry: zzshadow.py is under no parcel's directories and not the lead's", out)
        self.assertIn("FAIL  at the end of the run: line endings: zz_crlf.txt has CRLF; every text file here is LF", out)
        self.assertNotIn("ok    at the end of the run: ", out)
        self.assertEqual(code, 1, out)

    def test_a_file_of_the_lead_changed_added_or_removed_by_a_gate_is_named_after_that_gate(self):
        """OC6, I (the lead's case of 2026-12-10): M's first control changes a file the lead owns in place
        (sim/chain.py), adds one (sim/zz_added.py) or removes one (sim/smoke.py), each in a run of its own. Each is a
        FAIL naming the file, what happened to it and the step after which it was seen, said once though later steps
        compare too; a file under build/ written by the same control is not named. The other side: a run whose
        controls touch nothing outside build/ names no file."""
        build = "os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)\nopen(os.path.join(ROOT, 'build', 'zz_out.txt'), 'w').write('x')\n"
        self.fake_controls(before={("M", 0): build})
        code, out = self.c.run("--controls")
        self.assertNotIn(" was changed; ", out)
        self.assertNotIn(" was added; ", out)
        self.assertNotIn(" was removed; ", out)
        self.assertIn("ok    at the end of the run: ", out)                                      # the other side
        first = {rel: self.c.read(rel) for rel in ("sim/chain.py", "sim/smoke.py")}
        for touch, rel, what in (("open(os.path.join(ROOT, 'sim', 'chain.py'), 'a').write('# zz\\n')\n", "sim/chain.py", "changed"),
                                 ("open(os.path.join(ROOT, 'sim', 'zz_added.py'), 'w').write('x = 1\\n')\n", "sim/zz_added.py", "added"),
                                 ("os.remove(os.path.join(ROOT, 'sim', 'smoke.py'))\n", "sim/smoke.py", "removed")):
            with self.subTest(what=what):
                for back, text in first.items():                    # the copy as it was before the last run
                    self.c.write(back, text)
                if os.path.exists(self.c.path("sim/zz_added.py")):
                    os.remove(self.c.path("sim/zz_added.py"))
                self.fake_controls(before={("M", 0): build + touch})
                code, out = self.c.run("--controls")
                said = ("FAIL  after gate M, control 'fail 0': %s was %s; outside build/, no step of a run changes, adds "
                        "or removes a file of the tree" % (rel, what))
                self.assertIn(said, out)
                self.assertEqual(out.count(" %s was %s; " % (rel, what)), 1, out)
                self.assertNotIn("build/zz_out.txt", out)
                # OC6b, C: the end's own checks (owners, line endings, manifests, the registry's) find nothing more
                # here, so their ok line stands; it was this test that was wrong to forbid it. The run gives no pass.
                self.assertNotIn("all checks passed", out)
                self.assertEqual(code, 1, out)

    CHANGED_LATER = ("checked = run.check_rates\n"
                     "def then_changed():\n"
                     "    got = checked()\n"
                     "    p = os.path.join(ROOT, 'gates', 'parcels.json')\n"
                     "    text = open(p).read()\n"
                     "    open(p, 'w').write(text.replace(%r, '0' * 64))\n"
                     "    return got\n"
                     "run.check_rates = then_changed\n")

    def test_the_registry_is_read_once_and_a_change_to_it_during_the_run_is_a_failure(self):
        """OC6, J (WOC5's F11): between main's reading of the registry and the registry's checks (just after the
        rates are checked, where spec/budget.py's children run), gate M's hash in the file is changed. The checks
        use the first reading (no 'has changed' for M), and the end of the run names the change."""
        self.fake_controls()
        self.c.register()
        old = self.c.json("gates/parcels.json")["registered"][0]["gate_sha256"]
        code, out = self.driven(self.CHANGED_LATER % old, "--no-tests", "--controls")
        self.assertNotIn("parcel M's gate has changed", out)
        self.assertIn("ok    registry: 4 registered", out)
        self.assertIn("FAIL  at the end of the run: gates/parcels.json is not what it was when the run began (it was "
                      "changed); the run was judged by its first reading", out)
        self.assertEqual(code, 1, out)

    def test_r2_judges_the_very_file_python_is_started_on(self):
        """OC6, J (WOC5's F4, second fault): with R3 taken out of the way (the driver), a control whose script is
        written as an absolute path, with a plain text file at the same path under the tree's root. R2 refuses the
        absolute path; it never reads one file while Python runs another."""
        self.fake_controls()
        outside = os.path.join(self.c.base, "zz_outside")
        mark = os.path.join(self.c.base, "outside-ran")
        os.makedirs(outside)
        with open(os.path.join(outside, "evil.py"), "w") as f:
            f.write("open(%r, 'w').close()\nprint('GATE M: NOT PASSED')\nimport sys\nsys.exit(1)\n" % mark)
        twin = outside.lstrip("/")
        self.c.write(twin + "/evil.py", "print('GATE M: NOT PASSED')\nimport sys\nsys.exit(1)\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["controls"][0]["command"] = [os.path.join(outside, "evil.py")]
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.driven("run.registry_faults = lambda reg: []\n", "--no-tests", "--controls=M")
        self.assertIn("control 'fail 0' was not run: its script %s is not source text: it is absolute" % os.path.join(outside, "evil.py"), out)
        self.assertFalse(os.path.exists(mark), out)

    def test_under_jobs_a_second_gates_own_stop_is_said(self):
        """OC6, P (WOC5's F14): two gates' controls stop with an error of their own under --jobs; the first is
        raised where a serial run raises it, and the second is said too, never dropped."""
        self.fake_controls()
        code, out = self.driven("def stopped(p):\n    raise run.Named('stopped on purpose in gate ' + p['id'])\n"
                                "run.controls_of = stopped\n", "--no-tests", "--controls", "--jobs", "4")
        self.assertIn("stopped on purpose in gate M", out)
        for gid in ("A", "X", "D"):
            self.assertIn("FAIL  gate %s: its controls stopped too: stopped on purpose in gate %s" % (gid, gid), out)
        self.assertEqual(code, 1, out)

    def test_a_control_whose_must_is_no_word_is_named(self):
        """OC6, P (TR5): 'must is %r' was out of reach (sorted() on the musts raised first)."""
        self.fake_controls()
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["controls"].append({"name": "no must", "command": ["model/gate/fake_M_0.py"], "must": None,
                                                 "kept": "model/gate/fake_M_0.txt"})
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.c.run("--controls=M")
        self.assertIn("FAIL  registry: parcel M, control 'no must': must is None; it is 'pass' or 'fail'", out)
        self.assertEqual(code, 1, out)

    def test_a_gate_not_written_plainly_is_refused_before_anything_runs(self):
        """OC6, J (WOC5's S3): gate M written 'model/gate/.' and its command a script outside the tree, which
        would leave a mark. Refused by name before anything runs; written 'model/gate', R3 refuses the command."""
        self.fake_controls()
        mark = os.path.join(self.c.base, "evil-ran")
        with open(os.path.join(self.c.base, "evil.py"), "w") as f:
            f.write("open(%r, 'w').close()\n" % mark)
        for gate, words in (("model/gate/.", "its gate model/gate/. is not a directory written plainly from the tree's "
                                             "root: it has a '..', '.' or empty part"),
                            ("model/gate", "its command's script ../evil.py is not a regular file under the gate's directory")):
            reg = self.c.json("gates/parcels.json")
            reg["registered"][0]["gate"] = gate
            reg["registered"][0]["command"] = ["../evil.py"]
            self.c.put_json("gates/parcels.json", reg)
            code, out = self.c.run("--controls=M")
            self.assertIn("FAIL  before anything was run: registry: parcel M", out)
            self.assertIn(words, out)
            self.assertFalse(os.path.exists(mark), out)
            self.assertEqual(code, 1, out)


class ThePieces(unittest.TestCase):
    """OC5, R7: each list of kinds in gates/run set beside a case for every member and every branch, the function
    called on its own (gates/run loaded as a module from a copy, so that its ROOT is the copy's)."""

    def setUp(self):
        import importlib.machinery
        import importlib.util
        self.c = Copy()
        self.addCleanup(self.c.close)
        loader = importlib.machinery.SourceFileLoader("one_command_pieces", self.c.path("gates/run"))
        self.run_ = importlib.util.module_from_spec(importlib.util.spec_from_loader("one_command_pieces", loader))
        sys.dont_write_bytecode, before = True, sys.dont_write_bytecode
        try:
            loader.exec_module(self.run_)
        finally:
            sys.dont_write_bytecode = before

    def test_not_source_text_names_each_kind(self):
        r = self.run_
        self.c.write("tests/zz_text.py", "print('x')\n")
        os.makedirs(self.c.path("tests/zz_dir.py"))
        cases = [("tests/zz_text.py", None), ("tests/zz_absent.py", "it does not exist"),
                 ("tests/zz_dir.py", "it is not a regular file")]
        for k, sig in enumerate(r.ZIP_SIGNATURES):                     # each member of the tuple
            self.c.write_bytes("tests/zz_zip%d.py" % k, sig + b"rest")
            cases.append(("tests/zz_zip%d.py" % k, "it begins as a zip does"))
        self.c.write_bytes("tests/zz_pyc.py", b"\xcb\x0d\r\n" + b"x" * 12)
        self.c.write_bytes("tests/zz_nul.py", b"print(1)\n\0")
        self.c.write_bytes("tests/zz_latin.py", b"# caf\xe9\n")
        cases += [("tests/zz_pyc.py", "it begins as a compiled Python file does (a magic number, then a carriage return "
                                      "and a line feed)"),
                  ("tests/zz_nul.py", "it holds a NUL byte"),
                  ("tests/zz_latin.py", "it is not UTF-8 (")]
        if hasattr(os, "symlink") and sys.platform.startswith("linux"):
            os.symlink(self.c.path("tests/zz_text.py"), self.c.path("tests/zz_link.py"))
            cases.append(("tests/zz_link.py", "it is not a regular file"))
        for rel, want in cases:
            got = r.not_source_text(rel)
            if want is not None and want.endswith("("):
                self.assertTrue(got.startswith(want), (rel, got))
            else:
                self.assertEqual(got, want, rel)

    def test_not_plain_names_each_kind(self):
        r = self.run_
        import stat as st_
        self.c.write("tests/zz_file.txt", "x\n")
        self.assertIsNone(r.not_plain(self.c.path("tests/zz_file.txt")))
        self.assertIsNone(r.not_plain(self.c.path("tests")))
        real = r.os.lstat

        class Fake(object):
            def __init__(self, mode, nlink=1):
                self.st_mode, self.st_nlink = mode, nlink

        for mode, nlink, want in ((st_.S_IFLNK, 1, "a symbolic link"), (st_.S_IFREG, 2, "a regular file with 2 links (a hard link)"),
                                  (st_.S_IFIFO, 1, "a FIFO"), (st_.S_IFSOCK, 1, "a socket"), (st_.S_IFCHR, 1, "a device"),
                                  (st_.S_IFBLK, 1, "a device"), (st_.S_IFDIR, 3, None), (st_.S_IFREG, 1, None)):
            r.os.lstat = lambda p, mode=mode, nlink=nlink: Fake(mode | 0o644, nlink)
            try:
                self.assertEqual(r.not_plain("anything"), want, (mode, nlink))
            finally:
                r.os.lstat = real

    def test_path_in_tree_names_each_reason(self):
        r = self.run_
        for rel, want in (("", "it is empty"), ("model\\gate\\check.py", "it is written with a backslash; a path in the registry is written with '/'"),
                          ("/model/gate/check.py", "it is absolute; a path in the registry is written from the tree's root"),
                          ("C:model/gate/check.py", "it is absolute; a path in the registry is written from the tree's root"),
                          ("model/../model/gate/check.py", "it has a '..', '.' or empty part; a path in the registry is written plainly from the tree's root"),
                          ("model/./gate/check.py", "it has a '..', '.' or empty part; a path in the registry is written plainly from the tree's root"),
                          ("model//gate/check.py", "it has a '..', '.' or empty part; a path in the registry is written plainly from the tree's root"),
                          ("model/gate/", "it has a '..', '.' or empty part; a path in the registry is written plainly from the tree's root"),
                          ("model/gate/absent.py", "it does not exist"),
                          ("model/gate", "it is not a regular file"),
                          ("model/gate/check.py", None)):
            self.assertEqual(r.path_in_tree(rel), want, rel)
        self.assertIsNone(r.path_in_tree("model/gate", directory_too=True))
        self.assertEqual(r.path_in_tree("model/gate/check.py/x", directory_too=True), "it does not exist")

    def test_names_a_file_takes_each_form(self):
        r = self.run_
        for arg, want in (("-v", None), ("--only", None), ("-omodel/x.py", None), ("--setting=model/x.json", "model/x.json"),
                          ("--a=b=c/d", "b=c/d"), ("x/y", "x/y"), ("x\\y", "x\\y"), ("absent.py", "absent.py"), ("x.7z", None),
                          ("1.5", None), ("3c", None), ("Makefile", None), ("absent.pý", None), ("absent.py\n", None),
                          ("--setting=", None),
                          # OC6, O: an ending with a digit after its first letter (WOC5's F7; Touchstone and HDF5 files)
                          ("x.s4p", "x.s4p"), ("a.h5", "a.h5"), ("chan.s2p", "chan.s2p"), ("--net=n.s4p", "n.s4p"), ("x.4s", None)):
            self.assertEqual(r.names_a_file(arg), want, arg)

    def test_summary_counts_reads_only_its_form(self):
        r = self.run_
        for said, want in (("", {}), ("(skipped=2)", {"skipped": 2}), ("(skipped=1, expected failures=1)", {"skipped": 1, "expected failures": 1}),
                           ("(unexpected successes=1)", {"unexpected successes": 1}), ("skipped=2", None), ("(skipped=x)", None),
                           ("(skipped=1, skipped=1)", None), ("(skipped=1,expected failures=1)", None), ("(Skipped=1)", None),
                           ("(skipped=١)", None)):
            self.assertEqual(r.summary_counts(said), want, said)

    def test_env_inside_starts_its_python_child_with_dash_i_dash_b_and_a_prefix_of_its_own(self):
        """WOC4's finding 14: the environment check's Python child for the version check runs with -I, -B and a
        pycache prefix, a new name under /tmp each time env/inside.py is loaded. The check starts two other Python
        children, python_faults' two probes of the search path (one without -I, one with it), which this test does
        not look at."""
        import importlib.machinery
        import importlib.util
        made = []
        for k in (1, 2):
            loader = importlib.machinery.SourceFileLoader("env_inside_%d" % k, self.c.path("env/inside.py"))
            mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
            sys.dont_write_bytecode, before = True, sys.dont_write_bytecode
            try:
                loader.exec_module(mod)
            finally:
                sys.dont_write_bytecode = before
            cmd = mod.VERSION_COMMANDS["python3"]
            self.assertEqual(cmd[:4], ["python3", "-I", "-B", "-X"], cmd)
            self.assertRegex(cmd[4], r"\Apycache_prefix=/tmp/openphy-pycache-[0-9a-f]{16}\Z")
            self.assertEqual(cmd[5], "-c", cmd)
            made.append(cmd[4])
        self.assertNotEqual(made[0], made[1])

    def test_steady_is_the_rule_the_readme_says(self):
        r = self.run_
        self.assertEqual(r.STEADY_END, " \t\r")
        self.assertEqual(r.steady("a \t\r\nb\x0bc　\n        python 3.12.3\nx in 12 s\n"),
                         ["a", "b\x0bc　", "        python (version)", "x in N s"])
        self.assertEqual(r.steady("a\n\n"), ["a", ""])
        self.assertEqual(r.steady(""), [])
        self.assertEqual(r.steady("a"), ["a"])

    # ---- OC6, second part: the pieces

    def unlistable(self, rel, mode, inside=("inside.txt",)):
        os.makedirs(self.c.path(rel), exist_ok=True)
        for name in inside:
            self.c.write(rel + "/" + name, "x\n")
        os.chmod(self.c.path(rel), mode)
        self.addCleanup(self.open_again, self.c.path(rel))

    @staticmethod
    def open_again(path):
        if os.path.isdir(path):                     # gone already where the test took it away itself
            os.chmod(path, 0o755)

    @unittest.skipUnless(hasattr(os, "geteuid") and os.geteuid() != 0, "a directory cannot be closed to its owner who is root")
    def test_every_walk_fails_by_name_on_a_directory_it_cannot_list(self):
        """OC6, H (WOC5's F1): each walk of the tree, called on its own, with a directory of mode 311 and of mode
        000 at the top, under a gate, under tests/ and under a fetched directory, fails by name; with the directory
        readable again it does not."""
        r = self.run_
        walks = (("model/gate/zz_hid", "the gates' hash", lambda: r.gate_hash("model/gate")),
                 ("model/gate/.git/zz_hid", "the gates' hash", lambda: r.gate_hash("model/gate")),
                 ("zz_hid", "the tree's list", r.walked_files),
                 ("tests/zz_hid", "the tree's list", r.walked_files),
                 ("sim/.git/zz_hid", "the tree's list", r.walked_files),
                 ("third_party/zz_hid", "the fetched files", lambda: r.files_on_disk("third_party/")),
                 ("third_party/.git/zz_hid", "the fetched files", lambda: r.files_on_disk("third_party/")))
        made = lambda rel: rel.split("/.git/")[0] + "/.git" if "/.git/" in rel else rel     # what the case made, to take away
        for mode in (0o311, 0o000):
            for rel, what, call in walks:
                self.unlistable(rel, mode)
                with self.assertRaises(r.Named, msg=(rel, oct(mode), what)) as caught:
                    call()
                self.assertIn("%s is a directory under the tree that cannot be listed" % rel, str(caught.exception))
                os.chmod(self.c.path(rel), 0o755)
                call()                                  # the other side
                shutil.rmtree(self.c.path(made(rel)))
            for rel in ("zz_hid", "model/gate/zz_hid", "tests/zz_hid", "third_party/zz_hid", "sim/.git/zz_hid"):   # R1's own walk
                self.unlistable(rel, mode)
                with self.assertRaises(r.Named, msg=(rel, oct(mode), "R1")) as caught:
                    r.clear_bytecode()
                self.assertIn("%s (a directory that cannot be listed (Permission denied))" % rel, str(caught.exception))
                os.chmod(self.c.path(rel), 0o755)
                if "/.git/" in rel:                     # the other side: listed now, and the .git itself still named
                    with self.assertRaises(r.Named) as caught:
                        r.clear_bytecode()
                    self.assertNotIn("cannot be listed", str(caught.exception))
                    self.assertIn("%s (a .git below the tree's top" % made(rel), str(caught.exception))
                else:
                    r.clear_bytecode()                  # the other side
                shutil.rmtree(self.c.path(made(rel)))

    def test_every_listing_is_the_walk_and_hides_only_what_the_top_gitignore_says(self):
        """OC7, A and C (WOC6's findings 5 and 9): the tree is listed by one walk, git never asked, whether or not a
        .git is at the top and outside the image too. A .git below the top, a .ledger below the top, a build/ below
        the top and a file a .gitignore below the top or .git/info/exclude names are listed, compared, hashed with
        their gate and seen by the fetched files' walk; what the top .gitignore's rules leave out is not listed; a
        rule of a shape the walk does not read is a failure by name."""
        r = self.run_
        asked = []

        def no_git(args, **kw):              # a program asked is recorded, and answers that it lists nothing
            asked.append(list(args))
            return b""
        real = r.subprocess.check_output
        r.subprocess.check_output = no_git
        self.addCleanup(setattr, r.subprocess, "check_output", real)
        r.IN_IMAGE = False
        listed = ("sim/.git/zz.py", "zz_unowned/.ledger/zz.py", "sim/build/zz.txt", "sim/zz_hidden.py", "sim/.gitignore",
                  "sim/catalog", "zz_draw", "tests/zzpyc",      # OC8, B.1: an ending's letters with no dot before them
                  "zz_unowned/zz/__pycache__",                  # OC8, B.4: a file of a directory rule's name
                  "sim/.git")
        hidden = (".git/zz_top.py", ".git/info/exclude", ".ledger/zz.py", "build/zz.txt", "tests/zz.raw", "sim/zz.log",
                  "sim/__pycache__/zz.py", "zz_unowned/__pycache__/zz.cpython-312.pyc", "sim/zz.pyc",
                  "zz_top.log", "__pycache__/zz.py",             # OC8, B.3: an ending and a __pycache__ at the top
                  "zz_top.pyc", "zz_top.raw")                   # OC8, B.4: every ending at the top
        for rel in listed[:-1] + hidden:
            self.c.write(rel, "x\n")
        self.c.write("sim/.gitignore", "zz_hidden.py\n*.py\n")
        self.c.write(".git/info/exclude", "sim/zz_hidden.py\nzz_unowned/\n")
        got = r.tree_files()
        for rel in listed[:-1]:
            self.assertIn(rel, got, rel)
        for rel in hidden:
            self.assertNotIn(rel, got, rel)
        self.assertEqual(got, r.walked_files())
        self.assertEqual(asked, [])
        shutil.rmtree(self.c.path("sim/.git"))
        self.c.write("sim/.git", "gitdir: /elsewhere\n")         # a worktree's .git below the top: a file, listed
        self.assertIn("sim/.git", r.tree_files())
        os.remove(self.c.path("sim/.git"))
        # the comparison sees what a step writes under a .git or a .ledger below the top
        r.note_the_tree()
        self.c.write("sim/.git/zz_two.py", "x\r\n")
        self.c.write("zz_unowned/.ledger/zz.py", "y\n")
        self.c.write("sim/catalog", "y\r\n")
        del r.FAILS[:]
        r.tree_unchanged("after a step")
        said = "\n".join(r.FAILS)
        self.assertIn("after a step: sim/.git/zz_two.py was added", said)
        self.assertIn("after a step: zz_unowned/.ledger/zz.py was changed", said)
        self.assertIn("after a step: sim/catalog was changed", said)
        del r.FAILS[:]
        r.check_line_endings(r.tree_files(), [])                   # line-checked like any file
        self.assertIn("line endings: sim/catalog has CRLF", "\n".join(r.FAILS))
        del r.FAILS[:]
        r.guard("registry", r.check_registry, r.tree_files(), r.guard("rates", r.check_rates))      # owned
        said = "\n".join(r.FAILS)
        self.assertIn("registry: zz_draw is under no parcel's directories", said)
        self.assertNotIn("sim/catalog is under no parcel's", said)                   # the lead's, under sim/
        # a gate's hash and the fetched files' walk take in a .git below the top
        before = r.gate_hash("model/gate")
        self.c.write("model/gate/.git/zz.py", "x\n")
        self.assertNotEqual(r.gate_hash("model/gate"), before)
        self.c.write("third_party/.git/zz.py", "x\n")
        self.assertIn("third_party/.git/zz.py", r.files_on_disk("third_party/"))
        with self.assertRaises(r.Named) as caught:
            r.clear_bytecode()
        for gitdir in ("sim/.git", "model/gate/.git", "third_party/.git"):
            self.assertIn("%s (a .git below the tree's top" % gitdir, str(caught.exception))
        # the top .gitignore: each shape it reads, and a rule of any other shape named
        top = self.c.read(".gitignore")
        for rule in ("!keep.log", "/zz_file", "zz_file", "a/b/", "*.py[co]", "zz*/", "**/zz/", "./", "../", "zz\\x/",
                     "zz?/",                                                            # OC8, B.2
                     " *.py", "\t*.md", "\xa0*.py", "*.py\x0c", "*.log ", "zz\\ /", " # x", " ", "﻿zz/",   # OC8, A.2
                     " zz/", "zz /", "*.p y", "/zz　/"):
            self.c.write(".gitignore", top + rule + "\n")
            with self.assertRaises(r.Named, msg=repr(rule)) as caught:
                r.walked_files()
            self.assertIn(".gitignore has the rule '%s', which is not one this command reads" % rule, str(caught.exception))
        self.c.write(".gitignore", top + "\n# a comment\n#x\nzz_dir/\n/zz_top/\n*.zz\nzz_rule/\n")         # the other side
        self.c.write("zz_dir/a.txt", "x\n")
        self.c.write("sim/zz_dir/a.txt", "x\n")
        self.c.write("zz_top/a.txt", "x\n")
        self.c.write("sim/zz_top/a.txt", "x\n")
        self.c.write("sim/a.zz", "x\n")
        self.c.write("zz_rule", "x\n")                  # OC8, B.4: a file at the top of a directory rule's name
        self.c.write("sim/zz_d.zz/a.txt", "x\n")        # OC8, B.4: a directory of an ending's name
        got = r.walked_files()
        self.assertEqual([rel for rel in ("zz_dir/a.txt", "sim/zz_dir/a.txt", "zz_top/a.txt", "sim/zz_top/a.txt", "sim/a.zz",
                                          "zz_rule", "sim/zz_d.zz/a.txt") if rel in got],
                         ["sim/zz_dir/a.txt", "sim/zz_top/a.txt", "zz_rule", "sim/zz_d.zz/a.txt"])

    @unittest.skipUnless(hasattr(os, "geteuid") and os.geteuid() != 0 and hasattr(os, "mkfifo"), "not root; FIFOs")
    def test_every_way_the_gitignore_cannot_be_read_is_named_wherever_the_tree_is_listed(self):
        """OC8, A.1 (WOC7's finding 1): a .gitignore not UTF-8, holding a NUL, a directory, a link, a FIFO, closed
        to reading, or gone between the look and the open: each a failure by name (Named) that says which, from the
        listing itself and from a comparison after a step (tree_unchanged: a FAIL line, never a traceback)."""
        r = self.run_
        path = self.c.path(".gitignore")
        good = self.c.read(".gitignore")
        regular = os.path.join(self.c.base, "outside_rules")
        with open(regular, "w") as f:
            f.write(good)
        real_lexists = os.path.lexists

        def not_utf8():
            self.c.write_bytes(".gitignore", good.encode("utf-8") + b"# \xff\n")

        def nul():
            self.c.write_bytes(".gitignore", good.encode("utf-8") + b"zz\x00/\n")

        def closed():
            os.chmod(path, 0)

        def gone():                         # the look says it is there; the open finds nothing
            os.remove(path)
            os.path.lexists = lambda p: True if p == path else real_lexists(p)
        for in_place, make, words in (
                (True, not_utf8, ".gitignore is not UTF-8 ("),
                (True, nul, ".gitignore holds a NUL byte"),
                (False, lambda: os.mkdir(path), ".gitignore is a directory, not a regular file, so it is not read"),
                (False, lambda: os.symlink(regular, path), ".gitignore is a symbolic link, not a regular file"),
                (False, lambda: os.mkfifo(path), ".gitignore is a FIFO, not a regular file"),
                (True, closed, ".gitignore cannot be read (Permission denied)"),
                (True, gone, ".gitignore cannot be read (No such file or directory)")):
            with self.subTest(words=words):
                self.c.write(".gitignore", good)
                r.note_the_tree()                   # the first taking, with .gitignore as it should be
                if not in_place:
                    os.remove(path)
                try:
                    make()
                    with self.assertRaises(r.Named) as caught:
                        r.walked_files()
                    self.assertIn(words, str(caught.exception))
                    del r.FAILS[:]
                    r.tree_unchanged("after a step")            # a FAIL line naming the step and what is wrong
                    self.assertTrue(any(f.startswith("after a step: the tree's files could not all be read again")
                                        and words in f for f in r.FAILS), r.FAILS)
                finally:
                    os.path.lexists = real_lexists
                    if os.path.islink(path):
                        os.remove(path)
                    elif os.path.isdir(path):
                        os.rmdir(path)
                    elif os.path.lexists(path):
                        os.chmod(path, 0o644)
                        os.remove(path)
        self.c.write(".gitignore", good)
        r.walked_files()                                        # the other side

    def test_the_top_git_is_passed_over_only_as_a_directory_or_a_file_and_never_made_during_a_run(self):
        """OC8, A.3 (WOC7's findings 7, 8, 12): a top .git file (a worktree's) is not listed; a top .git that is a
        link or a FIFO is refused by R1; one that appears, or changes kind, after the first taking of the tree's
        bytes is a FAIL at the next comparison."""
        r = self.run_
        path = self.c.path(".git")
        self.c.write(".git", "gitdir: /elsewhere\n")
        self.assertNotIn(".git", r.walked_files())
        r.clear_bytecode()                                      # a file: passed over
        os.remove(path)
        for make, kind in ((lambda: os.symlink(self.c.base, path), "a symbolic link"), (lambda: os.mkfifo(path), "a FIFO")):
            make()
            with self.assertRaises(r.Named, msg=kind) as caught:
                r.clear_bytecode()
            self.assertIn(".git (the tree's top .git is %s; it is passed over only as a directory or a regular file)" % kind,
                          str(caught.exception))
            os.remove(path)
        os.mkdir(path)
        r.clear_bytecode()                                      # a directory, empty: passed over
        os.rmdir(path)
        r.note_the_tree()                                       # no top .git at the first taking
        self.c.write(".git/zz.py", "x\r\n")
        del r.FAILS[:]
        r.tree_unchanged("after a step")
        self.assertIn("after a step: the tree's top .git was absent and is now a directory", "\n".join(r.FAILS))
        shutil.rmtree(path)
        self.c.write(".git", "gitdir: /elsewhere\n")
        del r.FAILS[:]
        r.tree_unchanged("after the next step")
        self.assertIn("after the next step: the tree's top .git was a directory and is now a regular file", "\n".join(r.FAILS))
        del r.FAILS[:]
        r.tree_unchanged("after a third step")                 # the other side: unchanged since, nothing said
        self.assertEqual(r.FAILS, [])

    def test_every_listing_of_a_run_uses_the_rules_of_its_first_listing(self):
        """OC8, A.4 (WOC7's finding 9): a rule added to .gitignore during a run hides nothing from the run's later
        listings; outside a run (no first listing noted) the rules are read afresh."""
        r = self.run_
        self.c.write("zz_unowned/x.py", "x\r\n")
        self.assertIn("zz_unowned/x.py", r.walked_files())
        r.RULES_AT_START.append(r.ignore_rules())
        self.c.write(".gitignore", self.c.read(".gitignore") + "zz_unowned/\n*.py\n")
        self.assertNotIn("zz_unowned/x.py", r.walked_files())  # the other side: the new rules, read afresh
        got = r.tree_files()
        self.assertIn("zz_unowned/x.py", got)
        self.assertIn("tests/test_run.py", got)

    def test_a_key_given_twice_in_one_object_is_a_failure_by_name(self):
        """OC8, A.5 (WOC7's finding 10): json keeps the last of two values; read_json names the key instead, in
        the registry and in any JSON file the command reads."""
        r = self.run_
        text = self.c.read("gates/parcels.json")
        self.assertEqual(r.read_json("gates/parcels.json"), json.loads(text))      # the other side
        self.c.write("gates/parcels.json", text.replace('"gate":', '"gate": "nowhere/at/all/", "gate":', 1))
        with self.assertRaises(r.Named) as caught:
            r.read_json("gates/parcels.json")
        self.assertIn("gates/parcels.json has the key 'gate' twice in one object", str(caught.exception))
        self.c.write("spec/zz.json", '{"a": {"b": 1, "b": 2}}\n')
        with self.assertRaises(r.Named) as caught:
            r.read_json("spec/zz.json")
        self.assertIn("spec/zz.json has the key 'b' twice in one object", str(caught.exception))

    def test_a_name_that_changes_kind_between_the_clearings_look_and_its_remove_is_removed_as_what_it_is_now(self):
        """OC8, A.8 (TR8's run F): a forger makes tests/__pycache__ again just after the clearing's look found
        nothing there, so the remove meets a directory; or makes a file where a directory was, so the listing of it
        meets a file. Each is made every time here, by the look itself; the clearing removes what is there. A name
        that changes kind at every try is an error by name (cleared() makes it a FAIL)."""
        r = self.run_
        real_isdir, real_listdir = os.path.isdir, os.listdir
        self.addCleanup(setattr, os.path, "isdir", real_isdir)
        self.addCleanup(setattr, os, "listdir", real_listdir)
        target = self.c.path("tests/__pycache__")
        made = []

        def isdir_then_forge(p):
            seen = real_isdir(p)
            if p == target and not made:            # the look says no directory; then the forger makes one
                made.append(1)
                os.makedirs(os.path.join(target, "zz"))
                with open(os.path.join(target, "zz", "test_run.cpython-312.pyc"), "wb") as f:
                    f.write(b"forged")
            return seen
        os.path.isdir = isdir_then_forge
        try:
            got = r.remove_quietly(target)
        except OSError as exc:
            self.fail("a name made a directory after the look is a failure, not removed: %s" % exc)
        self.assertEqual((got, made, os.path.lexists(target)), (1, [1], False))
        os.path.isdir = real_isdir
        os.makedirs(target)                           # the other way: a directory, a file by the time it is listed

        def listdir_then_forge(p):
            if p == target and os.path.isdir(p) and not os.path.islink(p):
                os.rmdir(p)
                with open(p, "wb") as f:
                    f.write(b"forged")
            return real_listdir(p)
        os.listdir = listdir_then_forge
        try:
            got = r.remove_quietly(target)
        except OSError as exc:
            self.fail("a name made a file after the look is a failure, not removed: %s" % exc)
        self.assertEqual((got, os.path.lexists(target)), (1, False))
        os.listdir = real_listdir

        def isdir_always_wrong(p):                    # a directory at every remove, a file at every listing
            if p != target:
                return real_isdir(p)
            if real_isdir(p):                          # a directory now: a file before it is listed
                shutil.rmtree(p)
                with open(p, "wb") as f:
                    f.write(b"f")
                return True
            if os.path.lexists(p):                     # a file now: a directory before it is removed
                os.remove(p)
            os.makedirs(p)
            return False
        os.path.isdir = isdir_always_wrong
        try:
            with self.assertRaises(OSError) as caught:
                r.remove_quietly(target)
        finally:
            os.path.isdir = real_isdir
        self.assertIn("changed between a file and a directory each of 3 times it was to be removed", str(caught.exception))

    def test_a_registry_string_no_file_can_have_is_a_fault_by_name_never_a_crash(self):
        """OC7, B (WOC6's finding 7): a NUL, a name too long and a lone surrogate, in each field that holds a path
        (the gate, a command's script, a command's argument that names a file, a kept run), are each one fault by
        name from registry_faults; and a whole run given one ends in a FAIL line, not a traceback."""
        r = self.run_
        reg = self.c.json("gates/parcels.json")
        self.assertEqual(r.registry_faults(reg), [])                # the other side
        for part, why in (("\0", "it holds a NUL, which no file's name can"),
                          ("a" * 5000, "it cannot be looked at (File name too long)"),
                          ("\ud800", "it holds a character that no file's name here can (a lone surrogate)")):
            for field in ("gate", "script", "argument", "kept"):
                bad = json.loads(json.dumps(reg))
                p = bad["registered"][0]
                if field == "gate":
                    p["gate"] = "model/gate/zz" + part + "/"
                elif field == "script":
                    p["command"] = ["model/gate/zz" + part + ".py"]
                elif field == "argument":
                    p["command"] = ["model/gate/check.py", "--setting=model/gate/zz" + part + ".json"]
                else:
                    p["controls"][0]["kept"] = "model/gate/zz" + part + ".txt"
                try:
                    said = r.registry_faults(bad)
                except Exception as exc:            # a crash is this test's failure, not an error of it
                    self.fail("registry_faults raised %s: %s (%s, %r)" % (type(exc).__name__, str(exc)[:200], field, part[:3]))
                self.assertEqual(len(said), 1, (field, repr(part[:3]), [s[:300] for s in said]))
                self.assertIn(why, said[0], field)
                self.assertTrue(said[0].startswith("registry: parcel M"), said[0][:200])
        reg["registered"][0]["controls"][0]["kept"] = "model/gate/zz\0.txt"
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.c.run()
        self.assertIn("FAIL  before anything was run: registry: parcel M, control 'failing stub: doubled latency': its "
                      "kept run (model/gate/zz\\x00.txt) is not a regular file under the gate's directory: it holds a NUL", out)
        self.assertNotIn("Traceback", out)
        self.assertEqual(code, 1, out)

    def test_the_end_checks_the_fetched_files_again_by_itself(self):
        """OC6, I (WOC6's finding 6, W2): with no taking of the tree's bytes to compare (so the comparison cannot
        see it), a fetched file changed is still named at the end by the fetched files' own check."""
        r = self.run_
        r.check_registry = lambda files, rates: None                # what this test is not about
        reg = self.c.json("gates/parcels.json")
        d = reg["as_fetched_directories"][0]
        rel = self.c.json(d + "MANIFEST.json")["sources"][0]["files"][0]["path"]
        del r.TREE_BYTES[:]
        del r.FAILS[:]
        r.checked_again(None)
        self.assertEqual(r.FAILS, [])                               # the other side
        with open(self.c.path(rel), "ab") as f:
            f.write(b"x")
        r.checked_again(None)
        self.assertIn("at the end of the run: as fetched: %s is not the file that was fetched" % rel, "\n".join(r.FAILS))

    def within(self, seconds, fn, *args):
        """fn(*args) in a thread: (True, its result or the exception it raised), or (False, None) if it had not
        returned after seconds (it waits; the thread is left, a daemon)."""
        import threading
        got = []

        def call():
            try:
                got.append(fn(*args))
            except BaseException as exc:          # the exception is the result looked at
                got.append(exc)
        t = threading.Thread(target=call, daemon=True)
        t.start()
        t.join(seconds)
        return (not t.is_alive()), (got[0] if got else None)

    @unittest.skipUnless(hasattr(os, "geteuid") and os.geteuid() != 0 and sys.platform.startswith("linux"), "Linux, not root")
    @unittest.skipUnless(hasattr(os, "mkfifo") and hasattr(os, "O_NOFOLLOW"), "FIFOs, sockets and O_NOFOLLOW (the image has them)")
    def test_no_file_but_a_regular_one_is_ever_opened(self):
        """OC6b, A: each place that reads a file of the tree, given a FIFO, a socket, a link to a FIFO and a link to
        a regular file, returns at once with a failure by name and opens nothing; and a FIFO that takes a regular
        file's place between the look (lstat) and the open is seen by what was opened (fstat)."""
        import socket
        r = self.run_
        outside = os.path.join(self.c.base, "outside_fifo")
        os.mkfifo(outside)
        regular = os.path.join(self.c.base, "outside.txt")
        with open(regular, "w") as f:
            f.write("{}\n")

        def make_fifo(p):
            os.mkfifo(p)

        def make_socket(p):
            s = socket.socket(socket.AF_UNIX)
            self.addCleanup(s.close)
            here = os.getcwd()
            os.chdir(os.path.dirname(p))
            try:
                s.bind(os.path.basename(p))
            finally:
                os.chdir(here)
        for make, kind in ((make_fifo, "a FIFO"), (make_socket, "a socket"),
                           (lambda p: os.symlink(outside, p), "a symbolic link"),
                           (lambda p: os.symlink(regular, p), "a symbolic link")):
            for rel, reader in (("tests/zz_odd.json", lambda: r.read_json("tests/zz_odd.json")),
                                ("tests/zz_odd.json", lambda: r.read_bytes(self.c.path("tests/zz_odd.json"))),
                                ("tests/zz_odd.json", r.bytes_of_the_tree),
                                ("model/gate/zz_odd.json", lambda: r.gate_hash("model/gate"))):
                with self.subTest(kind=kind, rel=rel, reader=reader):
                    make(self.c.path(rel))
                    try:
                        returned, got = self.within(10, reader)
                        self.assertTrue(returned, "it waited on %s at %s" % (kind, rel))
                        self.assertIsInstance(got, r.Named)
                        self.assertIn("%s is %s, not a regular file, so it is not read" % (rel, kind), str(got))
                    finally:
                        os.remove(self.c.path(rel))
            make(self.c.path("tests/zz_odd.py"))
            try:
                returned, got = self.within(10, r.not_source_text, "tests/zz_odd.py")
                self.assertTrue(returned, "R2 waited on %s" % kind)
                self.assertEqual(got, "it is not a regular file")
            finally:
                os.remove(self.c.path("tests/zz_odd.py"))
        # the race, made without one: lstat says regular, and what the name opens is a FIFO
        os.mkfifo(self.c.path("tests/zz_swapped"))
        real_lstat, looks_regular = os.lstat, os.stat(regular)
        os.lstat = lambda p, *a, **k: looks_regular if str(p).endswith("zz_swapped") else real_lstat(p, *a, **k)
        try:
            returned, got = self.within(10, r.read_bytes, self.c.path("tests/zz_swapped"))
        finally:
            os.lstat = real_lstat
        self.assertTrue(returned, "it waited on a FIFO that took a regular file's place")
        self.assertIn("tests/zz_swapped is a FIFO, not a regular file, so it is not read", str(got))
        # OC7, D (WOC6's W5): where only the open's own refusal to follow a link can refuse: lstat says regular,
        # and the name is a link to a regular file, which an open that follows links would read
        os.symlink(regular, self.c.path("tests/zz_linked"))
        os.lstat = lambda p, *a, **k: looks_regular if str(p).endswith("zz_linked") else real_lstat(p, *a, **k)
        try:
            returned, got = self.within(10, r.read_bytes, self.c.path("tests/zz_linked"))
        finally:
            os.lstat = real_lstat
            os.remove(self.c.path("tests/zz_linked"))
        self.assertTrue(returned)
        self.assertIsInstance(got, r.Named, "it read %r through a link" % (got,))
        self.assertIn("tests/zz_linked is a symbolic link, not a regular file, so it is not read", str(got))
        self.assertEqual(r.read_bytes(regular), b"{}\n")                                # the other side

    def test_a_child_of_a_test_that_does_not_end_is_ended_and_the_test_fails_by_name(self):
        """OC6b, B: bounded() with a limit of 2 s, on a child that sleeps 60 s and has printed a line first: within
        20 s it raises AssertionError (a FAIL, not an error), naming the limit and what the child printed."""
        t0 = time.time()
        with self.assertRaises(AssertionError) as caught:
            bounded([sys.executable, "-I", "-B", "-c", "import sys, time; print('said first'); sys.stdout.flush(); "
                     "time.sleep(60)"], timeout=2, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertLess(time.time() - t0, 20)
        self.assertIn("had not ended after 2 s, so it was ended", str(caught.exception))
        self.assertIn("said first", str(caught.exception))
        done = bounded([sys.executable, "-I", "-B", "-c", "print('quick')"], stdout=subprocess.PIPE)   # the other side
        self.assertEqual((done.returncode, done.stdout.strip()), (0, b"quick"))

    @unittest.skipUnless(hasattr(os, "geteuid") and os.geteuid() != 0, "a file cannot be closed to its owner who is root")
    def test_r1_names_a_file_it_cannot_read_and_a_name_that_is_not_utf8(self):
        """OC6, H: what else a walk could pass over in silence: a file whose mode forbids reading, and a name that
        does not decode. Each is named by R1, and the gate's hash fails by name on the first."""
        r = self.run_
        self.c.write("model/gate/zz_closed.txt", "x\n")
        os.chmod(self.c.path("model/gate/zz_closed.txt"), 0)
        self.addCleanup(os.chmod, self.c.path("model/gate/zz_closed.txt"), 0o644)
        with self.assertRaises(r.Named) as caught:
            r.clear_bytecode()
        self.assertIn("model/gate/zz_closed.txt (a file that cannot be read)", str(caught.exception))
        with self.assertRaises(r.Named) as caught:
            r.gate_hash("model/gate")
        self.assertIn("model/gate/zz_closed.txt cannot be read", str(caught.exception))
        os.chmod(self.c.path("model/gate/zz_closed.txt"), 0o644)
        r.clear_bytecode()
        with open(os.path.join(self.c.root.encode(), b"zz_\xff.txt"), "wb") as f:
            f.write(b"x\n")
        with self.assertRaises(r.Named) as caught:
            r.clear_bytecode()
        self.assertIn("(a name that is not UTF-8)", str(caught.exception))

    def test_the_hash_of_two_different_sets_of_files_is_never_the_same_input(self):
        """OC6, L (WOC5's F12): one file a holding X, NUL, b, NUL, Y against two files a (X) and b (Y): with a NUL
        after the path and after the bytes these gave the hash the same input."""
        r = self.run_
        self.c.write_bytes("zz_one/a", b"X\x00b\x00Y")
        self.c.write_bytes("zz_two/a", b"X")
        self.c.write_bytes("zz_two/b", b"Y")
        self.assertNotEqual(r.gate_hash("zz_one"), r.gate_hash("zz_two"))
        self.c.write_bytes("zz_three/a", b"X")
        self.c.write_bytes("zz_three/b", b"Y")
        self.assertEqual(r.gate_hash("zz_two"), r.gate_hash("zz_three"))         # the other side

    def test_a_gate_not_written_plainly_is_a_failure_before_anything_runs(self):
        """OC6, J (WOC5's F4): every way a gate's path can be other than a directory written plainly from the
        root with a '/' at its end, each a fault naming the gate; written plainly, none."""
        r = self.run_
        reg = self.c.json("gates/parcels.json")
        self.assertEqual(r.registry_faults(reg), [])            # the other side
        for gate, why in (("model/gate/.", "it has a '..', '.' or empty part"), ("model/gate//", "it has a '..', '.' or empty part"),
                          ("model/gate/./", "it has a '..', '.' or empty part"), ("", "it is empty"), ("./model/gate/", "it has a '..', '.' or empty part"),
                          ("model/../model/gate/", "it has a '..', '.' or empty part"), ("model//gate/", "it has a '..', '.' or empty part"),
                          ("/model/gate/", "it is absolute"), ("C:model/gate/", "it is absolute"),
                          (" model/gate/", "it holds white space"), ("model/gate /", "it holds white space"),
                          ("model/gate/check.py/", "it is not a directory"), ("model\\gate/", "it is written with a backslash")):
            bad = json.loads(json.dumps(reg))
            bad["registered"][0]["gate"] = gate
            bad["registered"][0]["command"] = ["../evil.py"]
            said = r.registry_faults(bad)
            self.assertEqual(len(said), 1, (gate, said))
            self.assertIn("registry: parcel M: its gate %s is not a directory written plainly from the tree's root: %s"
                          % (gate, why), said[0])
        for gate in ("model/gate", "model/gate/"):              # the other side: either way of writing it
            good = json.loads(json.dumps(reg))
            good["registered"][0]["gate"] = gate
            self.assertEqual(r.registry_faults(good), [], gate)

    def test_the_verdict_and_a_kept_runs_last_line_are_cut_at_a_line_feed_only(self):
        """OC6, K and O (WOC5's F10, W7): last_line_shown, and check_controls by it, cut at a line feed and at
        nothing else: each character splitlines() cuts at leaves the line whole."""
        r = self.run_
        for sep in ("\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", " ", " ", "\r"):
            self.assertEqual(r.last_line_shown("GATE M: NOT PASSED%sGATE M: PASSED\n" % sep),
                             "GATE M: NOT PASSED%sGATE M: PASSED" % sep, repr(sep))
        self.assertEqual(r.last_line_shown("a\nGATE M: PASSED \t\r\n\n  \n"), "GATE M: PASSED")     # the other side
        # OC7, D (WOC6's W3): at the end of a verdict, a character other than a space, a tab and a carriage return
        # is kept, so the line is no verdict
        for end in ("\x0c", "\xa0", "\x0b", "\x85", " ", "　", "\x1c"):
            self.assertEqual(r.last_line_shown("a\nGATE M: PASSED%s\n" % end), "GATE M: PASSED" + end, repr(end))
            self.assertEqual(r.last_line_shown("a\n%sGATE M: PASSED\n" % end), end + "GATE M: PASSED", repr(end))
        reg = self.c.json("gates/parcels.json")
        p = reg["registered"][0]
        p["controls"] = [{"name": "one", "command": ["model/gate/check.py"], "must": "pass", "kept": "model/gate/zz_kept.txt"}]
        for sep, bad in (("\x1c", 1), (" ", 1), ("\n", 0)):
            self.c.write("model/gate/zz_kept.txt", "x\nGATE M: NOT PASSED%sGATE M: PASSED\n" % sep)
            del r.FAILS[:]
            self.assertEqual(r.check_controls(p), bad, repr(sep))

    def test_judge_tests_reaches_each_of_its_failures(self):
        """OC6, O (WOC5's F13): judge_tests on made-up output, a case for each of its lines."""
        r = self.run_
        for text, code, want in (
                ("Ran 3 tests in 0.1s\n\nOK\n", 0, "ok    the tests pass: 3 tests (0 skipped)"),
                ("Ran 3 tests in 0.1s\n\nOK (weird)\n", 0, "the tests: unittest's summary 'OK (weird)' is not one this command reads"),
                ("Ran 3 tests in 0.1s\n\nOK (expected failures=1)\n", 0, "an expected failure or an unexpected success is not a pass"),
                ("Ran 3 tests in 0.1s\n\nOK (skipped=3)\n", 0, "it cannot be told that any test passed"),
                ("Ran 0 tests in 0.0s\n\nOK\n", 0, "the tests: no test ran, which shows nothing"),
                ("Traceback (most recent call last):\nImportError: x\n", 1, "the tests did not get as far as their count"),
                ("Ran 3 tests in 0.1s\n\nFAILED (failures=1)\n", 1, "the tests do not pass")):
            out, keep = io.StringIO(), sys.stdout
            sys.stdout = out
            try:
                r.judge_tests("the tests", subprocess.CompletedProcess([], code, text.encode("utf-8"), None))
            finally:
                sys.stdout = keep
            self.assertIn(want, out.getvalue(), text)


# A stand-in as a control. The words are written out here and not taken from gates/run: a gate prints the first of them
# itself, in this spelling, and its kept runs hold it.
STAND_IN = "WARNING: STAND-IN, NOT A CIRCUIT"
IN_PLACE = "ideal elements in place of the interpolator, judged at 0.15 UI where the pass line is 0.02 UI"
M_WARNS = STAND_IN + ": gate M, control 'pass 1', which must pass: " + IN_PLACE
A_WARNS = STAND_IN + ": gate A, control 'fail 0', which must fail: " + IN_PLACE
SHOWS = "         This control is there to show that the gate can pass. Whatever it gives, it shows nothing about any circuit."
M_BLOCK = ["!" * 118, M_WARNS, SHOWS, "!" * 118]
EVERY = "IN %d GATE%s EVERY CONTROL THAT MUST PASS IS A STAND-IN, NOT A CIRCUIT: %s"
SOME = "IN %d GATE%s SOME BUT NOT ALL CONTROLS THAT MUST PASS ARE STAND-INS, NOT CIRCUITS: %s"
M_ONLY = EVERY % (1, "", "M")


def make_stand_in(c, gate, n, entry=True, kept=True, printed=True, said=IN_PLACE):
    """In copy c, whose gates have fake_controls: control n of gate (0 must fail, 1 must pass) made a stand-in. entry:
    its entry in the registry says so in stand_in; kept: its kept run holds the marker; printed: its gate prints it."""
    reg = c.json("gates/parcels.json")
    control = [p for p in reg["registered"] if p["id"] == gate][0]["controls"][n]
    line = "%s: made up by a test" % STAND_IN
    if printed:
        c.swap(control["command"][0], "print('PASS  %s %d')\n" % (gate, n), "print(%r)\nprint('PASS  %s %d')\n" % (line, gate, n))
    if kept:
        c.write(control["kept"], line + "\n" + c.read(control["kept"]))
    if entry:
        control["stand_in"] = said
    c.put_json("gates/parcels.json", reg)


WORK_FAILS = ("gate M does not pass: on the parcel's work its verdict was passed and it printed '%s', so what passed is no "
              "circuit" % STAND_IN)


class Work(object):
    """Parcel M's work made to be there in copy c, and gate M's own command a script that passes on it."""

    TEXT = "# stands for the parcel's work\n"

    def __init__(self, c):
        self.c = c
        c.write("model/loop.py", self.TEXT)
        reg = c.json("gates/parcels.json")
        reg["registered"][0]["command"] = ["model/gate/fake_M_run.py"]
        self.last = reg["registered"][0]["verdicts"]
        c.put_json("gates/parcels.json", reg)
        self.gate("")

    def gate(self, first, passed=True):
        """The gate's own command runs first, then prints a figure and its verdict."""
        self.c.write("model/gate/fake_M_run.py", "import sys\n%sprint('PASS  M on its work')\nprint(%r)\nsys.exit(%d)\n" % (
            first, self.last["passed" if passed else "not_passed"], 0 if passed else 1))


class StandIns(unittest.TestCase):
    """A control whose gate is run on a stand-in, not a circuit: its entry says so in the key stand_in, its kept run
    holds the marker, and every run says it where nobody can miss it. Every gate has two made-up controls (0 must fail,
    1 must pass), as in SomeGatesAndManyAtOnce, and gate M's second is the stand-in unless a test says otherwise."""

    fake_controls = SomeGatesAndManyAtOnce.fake_controls
    same_either_way = SomeGatesAndManyAtOnce.same_either_way

    def setUp(self):
        self.c = Copy()
        self.addCleanup(self.c.close)
        self.c.drop_profiles()          # the notes counted below are made in the copy
        self.fake_controls()

    def loaded(self):
        """The copy's gates/run as a module (it runs nothing when loaded so)."""
        import importlib.machinery
        import importlib.util
        loader = importlib.machinery.SourceFileLoader("one_command_stand_ins", self.c.path("gates/run"))
        module = importlib.util.module_from_spec(importlib.util.spec_from_loader("one_command_stand_ins", loader))
        sys.dont_write_bytecode, before = True, sys.dont_write_bytecode
        try:
            loader.exec_module(module)
        finally:
            sys.dont_write_bytecode = before
        return module

    def ends(self, out, last):
        """out ends with gate M's block and, directly under it, the last line given."""
        self.assertEqual(lines_of(out)[-6:], M_BLOCK + [last, ""], out)

    # --- the entry's key

    def test_a_stand_in_that_is_no_sentence_on_one_line_is_refused_by_name_before_anything_runs(self):
        """Rule 1: stand_in is a string that is not blank and is one line; every other kind is a fault that names the
        gate and the control, of a control that must fail too; one that is so is none."""
        r = self.loaded()
        reg = self.c.json("gates/parcels.json")
        for n, control in ((0, "fail 0"), (1, "pass 1")):
            for said in ("", " ", " \t ", None, 0, 3, True, False, [IN_PLACE], {"for": IN_PLACE}, "one\ntwo", "one\n", "\none",
                         "one\rtwo", "one\x0ctwo", "one\x85two", "one two"):
                reg["registered"][0]["controls"][n]["stand_in"] = said
                self.assertEqual(r.registry_faults(reg), [
                    "registry: parcel M, control '%s': its stand_in is %r; it is a sentence, on one line, that says what "
                    "stands in for what" % (control, said)])
            for said in (IN_PLACE, "x", "  a space at each end ", "a tab\tin it", "\u03c9 at \xb10.15 UI"):
                reg["registered"][0]["controls"][n]["stand_in"] = said
                self.assertEqual(r.registry_faults(reg), [], repr(said))
            del reg["registered"][0]["controls"][n]["stand_in"]
        self.assertEqual(r.registry_faults(reg), [])
        reg["registered"][0]["controls"][1]["stand_in"] = "\u03c9\nat"
        self.assertIn(r"its stand_in is '\u03c9\nat'; ", r.registry_faults(reg)[0])         # the sentence is quoted in ASCII
        make_stand_in(self.c, "M", 1, said="two\nlines")
        code, out = self.c.run()
        self.assertIn("FAIL  before anything was run: registry: parcel M, control 'pass 1': its stand_in is ", out)
        self.assertEqual((code, last_line(out)), (1, "1 FAILED"), out)
        self.assertNotIn("spec/rates.json", out)

    # --- the entry and what the gate prints agree

    def test_the_marker_is_these_words_in_this_spelling_and_an_entry_without_it_or_it_without_an_entry_is_a_fault(self):
        """Rule 2, the comparison itself: a case on each side. The words in another case, without their comma or cut by a
        line's end are not the marker: with a stand_in in the entry they are a fault, with none they are no word of a
        stand-in."""
        r = self.loaded()
        plain, stands = {"name": "x"}, {"name": "x", "stand_in": IN_PLACE}
        self.assertEqual(r.mark_faults(plain, "PASS  x\nGATE M: PASSED\n"), [])
        self.assertEqual(r.mark_faults(stands, "PASS  x\n   %s: y\nGATE M: PASSED\n" % STAND_IN), [])
        self.assertEqual(r.mark_faults(plain, "PASS  x\n   %s: y\nGATE M: PASSED\n" % STAND_IN),
                         ["holds '%s' and its entry in gates/parcels.json has no stand_in, which must say what stands in "
                          "for what" % STAND_IN])
        for text in ("PASS  x\nGATE M: PASSED\n", "", STAND_IN.lower(), STAND_IN.replace(",", ""), STAND_IN.replace("NOT ", "NOT\n")):
            self.assertEqual(r.mark_faults(stands, text), ["does not hold '%s' and its entry in gates/parcels.json has "
                                                           "a stand_in (%s)" % (STAND_IN, IN_PLACE)], text)
            self.assertEqual(r.mark_faults(plain, text), [], text)
        self.assertEqual([f.endswith("(\\u03c9 at \\xb1)") for f in r.mark_faults({"stand_in": "\u03c9 at \xb1"}, "")], [True])

    def test_a_kept_run_with_the_marker_and_an_entry_without_a_stand_in_fail_in_every_run(self):
        """Rule 2: the kept run says stand-in and the entry does not: a FAIL that names the gate and the control, in a
        run with no option, of another gate's controls, of every control with --jobs, and of a part."""
        make_stand_in(self.c, "M", 1, entry=False, printed=False)
        for args in ((), ("--controls=A",), ("--controls", "--jobs", "2"), ("--part=gate:A",)):
            code, out = self.c.run(*args, with_tests=args[:1] == ("--part=gate:A",))
            self.assertIn("FAIL  registry: parcel M, control 'pass 1': the kept run model/gate/fake_M_1.txt of gate M holds "
                          "'%s' and its entry in gates/parcels.json has no stand_in" % STAND_IN, out)
            self.assertNotIn("ok    registry", out)
            self.assertEqual(code, 1, (args, out))

    def test_an_entry_with_a_stand_in_and_a_kept_run_without_the_marker_fail_in_every_run(self):
        """Rule 2, the other way about, in the same runs."""
        make_stand_in(self.c, "M", 1, kept=False, printed=False)
        for args in ((), ("--controls=A",), ("--controls", "--jobs", "2"), ("--part=gate:A",)):
            code, out = self.c.run(*args, with_tests=args[:1] == ("--part=gate:A",))
            self.assertIn("FAIL  registry: parcel M, control 'pass 1': the kept run model/gate/fake_M_1.txt of gate M does not "
                          "hold '%s' and its entry in gates/parcels.json has a stand_in (%s)" % (STAND_IN, IN_PLACE), out)
            self.assertNotIn("ok    registry", out)
            self.assertEqual(code, 1, (args, out))

    def test_a_control_that_must_fail_and_one_whose_must_is_neither_word_are_held_to_the_marker_too(self):
        """Rule 2 whatever the control's must: one that must fail, and one whose must is neither word."""
        make_stand_in(self.c, "M", 0, entry=False, printed=False)
        make_stand_in(self.c, "A", 1, kept=False, printed=False)
        reg = self.c.json("gates/parcels.json")
        reg["registered"][1]["controls"][1]["must"] = "either"
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.c.run()
        self.assertIn("FAIL  registry: parcel M, control 'fail 0': the kept run model/gate/fake_M_0.txt of gate M holds ", out)
        self.assertIn("FAIL  registry: parcel A, control 'pass 1': the kept run tools/profile/gate/fake_A_1.txt of gate A does "
                      "not hold ", out)
        self.assertEqual(code, 1, out)

    def test_what_the_gate_prints_now_is_held_to_its_entry_whatever_its_verdict(self):
        """Rule 2 when the control is run: the gate prints the marker now and the entry says nothing, or the other way
        about, for a control that must pass, one that must fail and one that stops without a verdict; a gate that
        printed nothing at all is only said to have reached no verdict."""
        make_stand_in(self.c, "M", 0, entry=False, kept=False)
        make_stand_in(self.c, "M", 1, printed=False)
        make_stand_in(self.c, "A", 0, entry=False, kept=False)
        self.c.write("tools/profile/gate/fake_A_0.py", "print(%r)\nraise SystemExit(4)\n" % STAND_IN)
        make_stand_in(self.c, "A", 1)
        self.c.write("tools/profile/gate/fake_A_1.py", "raise SystemExit(4)\n")
        code, out = self.c.run("--controls=M,A")
        self.assertNotIn("FAIL  registry", out)
        now = [l for l in lines_of(out) if "what the gate prints now" in l and " hold" in l]
        self.assertEqual(now, [
            "FAIL  gate M, control 'fail 0': what the gate prints now holds '%s' and its entry in gates/parcels.json has no "
            "stand_in, which must say what stands in for what" % STAND_IN,
            "FAIL  gate M, control 'pass 1': what the gate prints now does not hold '%s' and its entry in "
            "gates/parcels.json has a stand_in (%s)" % (STAND_IN, IN_PLACE),
            "FAIL  gate A, control 'fail 0': what the gate prints now holds '%s' and its entry in gates/parcels.json has no "
            "stand_in, which must say what stands in for what" % STAND_IN], out)
        self.assertEqual(out.count("the gate reached no verdict"), 2, out)
        self.assertEqual(code, 1, out)

    @unittest.skipUnless(hasattr(os, "killpg") and sys.version_info >= (3, 11), "process groups: Linux, Python 3.11 or later")
    def test_a_control_that_was_refused_and_had_printed_is_held_to_its_entry_too(self):
        """Rule 2 for the one verdict that is refused with something printed: gate M's first control prints the marker
        and leaves a process in a session of its own that holds its output open. The run says so, and says beside it
        that the entry has no stand_in."""
        pid_file = os.path.join(self.c.base, "holder.pid")
        self.fake_controls(before={("M", 0): "import subprocess\nh = subprocess.Popen([sys.executable, '-I', '-B', '-c', "
                                              "'import time; time.sleep(40)'], start_new_session=True)\n"
                                              "open(%r, 'w').write(str(h.pid))\n" % pid_file})
        make_stand_in(self.c, "M", 0, entry=False, kept=False)
        try:
            code, out = self.c.run("--controls=M")
        finally:
            if os.path.exists(pid_file):
                try:
                    with open(pid_file) as f:
                        os.kill(int(f.read()), 9)               # the number the control recorded
                except OSError:
                    pass
        self.assertIn("FAIL  gate M, control 'fail 0': a process it left, outside its process group, still held its output open", out)
        self.assertIn("FAIL  gate M, control 'fail 0': what the gate prints now holds '%s' and its entry" % STAND_IN, out)
        self.assertEqual((code, last_line(out)), (1, "2 FAILED"), out)

    # --- where it is said

    def test_the_line_of_a_control_that_did_as_it_must_is_followed_by_the_warning(self):
        """Rule 3, the control's own line, with --jobs as without: of a control that must pass and of one that must
        fail. The one that must fail is said there and nowhere else: not where the registry is checked, not in the
        block, not in the last line."""
        make_stand_in(self.c, "M", 1)
        make_stand_in(self.c, "A", 0)
        code, out = self.same_either_way("--controls", jobs=("3",))
        lines = lines_of(out)
        for line, warning, kept in (
                ("ok    gate M, control 'pass 1': passed, as it must", M_WARNS, "gate M, control 'pass 1': the kept run"),
                ("ok    gate A, control 'fail 0': not passed, as it must", A_WARNS, "gate A, control 'fail 0': the kept run")):
            at = lines.index(line)
            self.assertEqual(lines[at + 1], warning, out)
            self.assertTrue(lines[at + 2].startswith("ok    " + kept), out)
        self.assertEqual((lines.count(M_WARNS), lines.count(A_WARNS)), (3, 1), out)
        self.ends(out, "part run (the tests were not run): no pass given (5 notes; %s)" % M_ONLY)
        self.assertEqual(code, 3, out)

    def test_a_gate_whose_only_stand_in_must_fail_is_in_no_block_and_no_last_line(self):
        """Rule 3's other side."""
        make_stand_in(self.c, "A", 0)
        code, out = self.c.run("--controls")
        self.assertEqual([l for l in lines_of(out) if l.startswith(STAND_IN + ": gate")], [A_WARNS], out)
        self.assertEqual((code, lines_of(out)[-3:]), (3, ["", "part run (the tests were not run): no pass given (5 notes)", ""]), out)

    def test_no_word_of_a_stand_in_is_said_where_no_control_is_one(self):
        """Rule 6 on a copy: the lines are those of a run that knows of none, the last line alone under its blank line."""
        code, out = self.c.run("--controls")
        self.assertNotIn("STAND-IN", out)
        self.assertNotIn("LOOSER LINE", out)
        self.assertNotIn("!!!", out)
        self.assertEqual((code, lines_of(out)[-3:]), (3, ["", "part run (the tests were not run): no pass given (5 notes)", ""]), out)

    def test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named(self):
        """Rule 3, the start, the block and each last line of a run that comes to its end: all passed (with the controls
        and without), the three part runs, FAILED; and rule 4, the exit code each had before."""
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        make_stand_in(self.c, "M", 1)
        for args, tests, code, last in (
                (("--controls",), True, 0, "all checks passed (5 notes; %s)"),
                ((), True, 0, "all checks passed (5 notes; %s)"),
                (("--controls=A",), True, 3, "part run (the controls of gates M, X, D were not run): no pass given (5 notes; %s)"),
                (("--controls=A",), False, 3, "part run (the tests were not run; the controls of gates M, X, D were not run): no "
                                              "pass given (5 notes; %s)"),
                ((), False, 3, "part run (the tests were not run): no pass given (5 notes; %s)"),
                (("--gate-tests",), False, 1, "1 FAILED (%s)")):
            if code == 1:
                self.c.write("zzz/a.txt", "x\n")            # a file under no owner: one failure
            got, out = self.c.run(*args, with_tests=tests)
            self.assertEqual(got, code, (args, out))
            self.ends(out, last % M_ONLY)
            lines = lines_of(out)
            at = max(i for i, l in enumerate(lines) if l.startswith(("ok    registry: ", "note  kits ")))      # its check's last line
            self.assertEqual(lines[at + 1], M_WARNS, out)
            self.assertEqual(lines.count(M_WARNS), 3 if args == ("--controls",) else 2, out)
            above = lines[-7]
            self.assertTrue(above.startswith("PART RUN: ") if args == ("--controls=A",) else above == "", out)

    def test_a_run_that_stops_before_the_registry_is_checked_still_ends_with_the_block_and_the_gate_named(self):
        """Rule 3, the three last lines of a run that stops at its start: the first clearing, a registry refused before
        anything runs, a tree that cannot be listed. --hash, which is no run, prints its hashes and nothing more."""
        make_stand_in(self.c, "M", 1)
        code, out = self.c.run("--hash")
        self.assertNotIn("STAND-IN", out)
        self.assertEqual(code, 0, out)
        ignore, registry = self.c.read(".gitignore"), self.c.read("gates/parcels.json")
        self.c.write_bytes("spec/zz.so", b"x")
        code, out = self.c.run()
        self.assertIn("FAIL  before anything was run: Python would load these in place of a source", out)
        self.assertEqual(code, 1, out)
        self.ends(out, "1 FAILED (%s)" % M_ONLY)
        os.remove(self.c.path("spec/zz.so"))
        self.c.write(".gitignore", ignore + "a/b\n")
        code, out = self.c.run()
        self.assertIn("FAIL  the tree's list: .gitignore has the rule 'a/b'", out)
        self.assertEqual(code, 1, out)
        self.ends(out, "1 FAILED (%s)" % M_ONLY)
        self.c.write(".gitignore", ignore)
        self.c.write("gates/parcels.json", registry.replace('"model/gate/fake_M_0.py"', '"model/gate/absent.py"'))
        code, out = self.c.run()
        self.assertIn("FAIL  before anything was run: registry: parcel M, control 'fail 0': its command's script", out)
        self.assertEqual(code, 1, out)
        self.ends(out, "1 FAILED (%s)" % M_ONLY)

    def test_a_registry_check_that_stopped_still_warns_at_the_start_and_at_the_end(self):
        """Rule 3 where the registry's check itself falls on a missing entry (no list of reserved parcels): the warning
        stands directly after that failure, no gate is run, and the run ends with the block and the gate named."""
        make_stand_in(self.c, "M", 1)
        reg = self.c.json("gates/parcels.json")
        del reg["reserved"]
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.c.run("--controls")
        lines = lines_of(out)
        at = [i for i, l in enumerate(lines) if l.startswith("FAIL  registry could not be checked: ")]
        self.assertEqual(len(at), 1, out)
        self.assertEqual(lines[at[0] + 1], M_WARNS, out)
        self.assertNotIn("GATE M", out)
        self.assertEqual(code, 1, out)
        self.assertRegex(lines[-2], r"\A[0-9]+ FAILED \(%s\)\Z" % re.escape(M_ONLY))
        self.ends(out, lines[-2])

    def test_what_is_said_of_a_stand_in_is_of_the_registry_whatever_the_run_showed(self):
        """The block and the last line say the same whether the stand-in's control did as it must, failed, stopped with
        no verdict or was not run, and when the gate has just passed its parcel's own work: they speak of the registry's
        controls, never of what passed in the run."""
        make_stand_in(self.c, "M", 1)
        script = self.c.read("model/gate/fake_M_1.py")
        Work(self.c)
        for name, text, args, says in (
                ("did as it must", script, ("--controls=M",), "ok    gate M, control 'pass 1': passed, as it must"),
                ("failed", script.replace("sys.exit(0)", "sys.exit(1)").replace("GATE M: PASSED", "GATE M: NOT PASSED"), ("--controls=M",),
                 "FAIL  gate M, control 'pass 1': it must pass and it did not"),
                ("stopped", script.replace("sys.exit(0)", "sys.exit(4)"), ("--controls=M",),
                 "FAIL  gate M, control 'pass 1': the gate reached no verdict"),
                ("not run", script, (), "ok    gate M passes")):
            self.c.write("model/gate/fake_M_1.py", text)
            code, out = self.c.run(*args)
            self.assertIn(says, out, name)
            self.assertIn("ok    gate M passes", out, name)             # its parcel's own work, in every one of them
            self.assertEqual(lines_of(out)[-6:-2], M_BLOCK, (name, out))
            self.assertTrue(last_line(out).endswith("%s)" % M_ONLY), (name, out))
            self.assertEqual(code, 1 if says.startswith("FAIL") else 3, (name, out))

    def test_a_gate_that_passes_on_its_parcels_work_and_prints_the_marker_there_is_a_failure_whatever_the_entries_say(self):
        """A stand-in on the parcel's own work: the gate says it judged no circuit, and its verdict is passed. A FAIL
        that names the gate and says so, in place of its pass line, with no stand-in in the registry and with one. With
        a verdict of not passed, the failure that is there stands alone; with the words in another case it is no
        stand-in."""
        work = Work(self.c)
        fails = lambda out: [l for l in lines_of(out) if l.startswith("FAIL  ")]
        work.gate("print(%r)\n" % (STAND_IN + ": made up by a test"))
        for entry in (False, True):
            if entry:
                make_stand_in(self.c, "M", 1)
            code, out = self.c.run()
            self.assertEqual(fails(out), ["FAIL  " + WORK_FAILS], out)
            self.assertNotIn("ok    gate M passes", out)
            self.assertEqual((code, last_line(out)), (1, "1 FAILED (%s)" % M_ONLY if entry else "1 FAILED"), out)
        work.gate("print(%r)\n" % STAND_IN, passed=False)
        code, out = self.c.run()
        self.assertEqual((code, fails(out)), (1, ["FAIL  gate M does not pass"]), out)
        work.gate("print(%r)\n" % STAND_IN.lower())
        code, out = self.c.run()
        self.assertEqual((code, fails(out)), (3, []), out)
        self.assertIn("ok    gate M passes", out)

    def test_every_last_line_in_the_code_goes_through_the_one_place_that_names_stand_ins(self):
        """Rule 3's list of last lines, read from the code: each text of gates/run that ends as a run's last line does
        ('%d FAILED', '(%d notes)') stands in a call of say_last or last_lines, and these are all of them. One of these
        two forms added without it is named here; a last line of another form would not be."""
        import ast
        tree = ast.parse(self.c.read("gates/run"))
        form = re.compile(r"%d (FAILED|notes\))\Z")
        texts = lambda node: [n for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str) and form.search(n.value)]
        through = [t for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                   and n.func.id in ("say_last", "last_lines") for t in texts(n)]
        self.assertEqual([(t.lineno, t.value) for t in texts(tree) if t not in through], [])
        self.assertEqual(sorted(t.value for t in through), sorted(
            ["%d FAILED"] * 6 + ["all checks passed (%d notes)"] * 2
            + ["part run (%s): no pass given (%%d notes)" % s for s in (
                "a part of a whole run, to be joined: %d unit%s", "the tests were not run", "the controls of %s were not run",
                "the tests were not run; the controls of %s were not run")]))

    def test_the_last_line_counts_the_gates_and_tells_every_control_a_stand_in_from_some_but_not_all(self):
        """The last line's words and the block for one gate and for two, their names in the registry's order and not the
        alphabet's, for a gate that has another control that must pass beside its stand-in (of which 'every' would be
        false; one whose stand_in is malformed is not said to have none), and for registries of no shape or of a wrong
        one, which a run can end on before their shape is checked. Nothing of the run is asked: only the registry."""
        r = self.loaded()
        control = lambda must, name="c", **more: dict({"name": name, "must": must}, **more)
        fail, real, stands = control("fail"), control("pass"), control("pass", stand_in=IN_PLACE)
        failing = control("fail", stand_in=IN_PLACE)
        gate = lambda i, *controls: {"id": i, "controls": list(controls)}

        def last_lines(line):
            try:
                return r.last_lines(line)
            except Exception as exc:            # a crash is this test's failure, not an error of it
                self.fail("last_lines raised %s: %s (the registry %r)" % (type(exc).__name__, exc, r.REGISTRY))
        for gates, want in (
                ([gate("M", fail, real)], None), ([gate("M", failing, real)], None), ([], None),
                ([gate("M", fail, stands)], EVERY % (1, "", "M")),
                ([gate("M", fail, stands, stands)], EVERY % (1, "", "M")),
                ([gate("M", fail, stands, control("pass", stand_in=" "))], EVERY % (1, "", "M")),
                ([gate("M", fail, control("pass", stand_in=" "))], None),
                ([gate("M", fail, stands), gate("A", fail, real), gate("X", stands)], EVERY % (2, "S", "M, X")),
                ([gate("X", fail, stands), gate("M", stands), gate("A", stands)], EVERY % (3, "S", "X, M, A")),
                ([gate("M", real, stands)], SOME % (1, "", "M")),
                ([gate("M", real, stands), gate("A", stands), gate("X", stands, real)],
                 EVERY % (1, "", "A") + "; " + SOME % (2, "S", "M, X")),
                ([gate("Gr\xfcn", stands)], EVERY % (1, "", "Gr\\xfcn"))):
            r.REGISTRY[:] = [{"registered": gates}]
            count = sum(1 for g in gates for c in g["controls"] if c is stands)
            for line, named in (("all checks passed (5 notes)", "all checks passed (5 notes; %s)" % want),
                                ("2 FAILED", "2 FAILED (%s)" % want)):
                got = last_lines(line)
                self.assertEqual(got[-1], line if want is None else named)
                self.assertEqual(len(got), 1 if want is None else 3 + 2 * count, got)
        for wrong in ([], [None], [[]], [{}], [{"registered": None}], [{"registered": {"M": 1}}],
                      [{"registered": [None, "M", {}, {"id": "M"}, {"controls": None}, {"controls": "pass"}, {"controls": [None, "x", 3]}]}]):
            r.REGISTRY[:] = wrong
            self.assertEqual(last_lines("1 FAILED"), ["1 FAILED"], wrong)
        r.REGISTRY[:] = [{"registered": [gate("M", real, control("pass", None, stand_in="a\x1b[2K b"))]}]
        self.assertEqual(last_lines("1 FAILED")[1], STAND_IN + ": gate M, control #2, which must pass: a\\x1b[2K b")
        for before in (None, "x", 3, []):       # an entry that is no object keeps its place in the count
            r.REGISTRY[:] = [{"registered": [gate("M", before, control("pass", None, stand_in="\u03c9 at \xb10.15 UI"))]}]
            self.assertEqual(last_lines("1 FAILED")[1], STAND_IN + ": gate M, control #2, which must pass: \\u03c9 at \\xb10.15 UI")


class StandInsInParts(unittest.TestCase):
    """--part and --join with a stand-in (rule 5): two parts of a copy whose gate M's one control that must pass is a
    stand-in and whose gate A has one that must fail, set beside a serial whole run of the same copy; then a warning
    taken out of a part's output, or put in, one at a time, the part's own counts made to fit, so that nothing but the
    warning is wrong."""

    fake_controls = SomeGatesAndManyAtOnce.fake_controls
    UNITS = (["tests/test_one.py", "own-tests:M", "own-tests:X", "controls:M", "gate:A", "controls:X", "gate:X"],
             ["own-tests:A", "own-tests:D", "gate:M", "controls:A", "controls:D", "gate:D"])
    ENDS = ["part run (a part of a whole run, to be joined: 7 units): no pass given (3 notes; %s)" % M_ONLY,
            "part run (a part of a whole run, to be joined: 6 units): no pass given (3 notes; %s)" % M_ONLY]

    @classmethod
    def setUpClass(cls):
        cls.c = Copy()
        cls.addClassCleanup(cls.c.close)
        cls.c.drop_profiles()
        TheOneCommand.these_are_the_leads_tests(cls, TheOneCommand.A_TEST % 1)
        cls.fake_controls(cls)
        make_stand_in(cls.c, "M", 1)
        make_stand_in(cls.c, "A", 0)
        cls.serial = cls.c.run("--controls", with_tests=True)
        cls.parts = [cls.c.run("--part=" + ",".join(units), with_tests=True) for units in cls.UNITS]
        cls.base = tempfile.mkdtemp(prefix="openphy-stand-ins-")
        cls.addClassCleanup(shutil.rmtree, cls.base, True)

    def kept(self, code, out):
        """A part's directory with this output and this exit code."""
        d = tempfile.mkdtemp(dir=self.base)
        for name, text in (("output.txt", out), ("exit.txt", "%d\n" % code)):
            with io.open(os.path.join(d, name), "w", encoding="utf-8", newline="") as f:
                f.write(text)
        return d

    def join(self, k=None, change=None, code=3):
        """The join of both parts, part k's lines and its line PART UNITS (as an object) first put through change."""
        dirs = []
        for n, (was, out) in enumerate(self.parts):
            if n == k:
                lines = lines_of(out)[:-1]
                at = max(i for i, l in enumerate(lines) if l.startswith("PART UNITS: "))
                said = json.loads(lines[at][len("PART UNITS: "):])
                lines[at] = None
                change(lines, said)
                lines[lines.index(None)] = "PART UNITS: " + json.dumps(said, sort_keys=True)
                was, out = code, "\n".join(lines) + "\n"
            dirs.append(self.kept(was, out.replace("\r\n", "\n")))
        return self.c.run("--join", *dirs, with_tests=True)

    def fails(self, out, words):
        """The join failed by these words and itself ends with the block and the gate named beside its count."""
        code, out = out
        self.assertEqual(code, 1, out)
        fails = [l for l in lines_of(out) if l.startswith("FAIL  part ")]
        for w in words:
            self.assertTrue([l for l in fails if w in l], (w, out))
        self.assertNotIn("is not a whole part's output", out)
        self.assertEqual(lines_of(out)[-7:], [""] + M_BLOCK + ["%d FAILED (%s)" % (len(fails), M_ONLY), ""], out)

    def test_each_part_warns_at_its_start_and_ends_with_the_block_and_the_gate_named(self):
        """Rule 3 in a part: also in the second, which runs no control of gate M."""
        for (code, out), last in zip(self.parts, self.ENDS):
            lines = lines_of(out)
            self.assertEqual((code, lines[-7:]), (3, [""] + M_BLOCK + [last, ""]), out)
            at = [i for i, l in enumerate(lines) if l.startswith("ok    registry: ")][0]
            self.assertEqual(lines[at + 1], M_WARNS, out)

    def test_a_part_that_failed_ends_with_the_block_and_the_gate_named(self):
        """Rule 3, a part's other last line."""
        self.c.write("zzz/a.txt", "x\n")
        try:
            code, out = self.c.run("--part=gate:D", with_tests=True)
        finally:
            shutil.rmtree(self.c.path("zzz"))
        self.assertEqual((code, lines_of(out)[-7:]), (1, [""] + M_BLOCK + ["1 FAILED (%s)" % M_ONLY, ""]), out)

    def test_the_joined_run_is_the_serial_run_with_the_same_warnings_and_the_same_last_line(self):
        """Rule 5: byte for byte, its own last line too; and what it says is what the rules ask."""
        code, out = self.join()
        self.assertEqual((code, out), self.serial, out)
        self.assertEqual(code, 0, out)
        self.assertEqual(lines_of(out)[-7:], [""] + M_BLOCK + ["all checks passed (5 notes; %s)" % M_ONLY, ""], out)
        self.assertEqual((out.count(M_WARNS), out.count(A_WARNS)), (3, 1), out)

    def test_a_part_that_lacks_the_warning_of_the_start_is_a_failure_by_name(self):
        def change(lines, said):
            lines.remove(M_WARNS)
            said["start"][0] -= 1
        self.fails(self.join(0, change), ["does not warn among the start's lines as a run of this tree does there: it owes "
                                          "%s; it has no warning" % M_WARNS])

    def test_a_part_that_lacks_the_warning_at_a_controls_line_is_a_failure_by_name(self):
        """Of the control that must pass (gate M's, in the first part) and of the one that must fail (gate A's)."""
        for k, gate, name, verdict, warning in ((0, "M", "pass 1", "passed", M_WARNS), (1, "A", "fail 0", "not passed", A_WARNS)):
            def change(lines, said):
                at = lines.index("ok    gate %s, control '%s': %s, as it must" % (gate, name, verdict)) + 1
                self.assertEqual(lines.pop(at), warning)
                [r for r in said["ran"] if r[0] == "controls:" + gate][0][1] -= 1
            self.fails(self.join(k, change), [
                "does not say, after the line of gate %s's control '%s', that it is a stand-in: it owes %s" % (gate, name, warning),
                "ran controls:%s, and its lines are not those a whole run prints for it when it passes" % gate])

    def test_a_part_whose_warning_stands_elsewhere_in_its_controls_unit_is_a_failure_by_name(self):
        """The warning is there, and not directly after its control's ok line: one place down, or at the unit's head."""
        for down in (True, False):
            def change(lines, said):
                at = lines.index("ok    gate M, control 'pass 1': passed, as it must") + 1
                self.assertEqual(lines.pop(at), M_WARNS)
                head = [i for i, l in enumerate(lines) if l is not None and l.startswith("ok    no tests of gate X's own")][0] + 1
                lines.insert(at + 1 if down else head, M_WARNS)
            self.fails(self.join(0, change), [
                "does not say, after the line of gate M's control 'pass 1', that it is a stand-in: it owes %s" % M_WARNS,
                "ran controls:M, and its lines are not those a whole run prints for it when it passes"])

    def test_a_line_of_the_start_that_quotes_the_marker_is_no_warning(self):
        """A failure of the registry's check that quotes the marker (gate A's kept run holds it and its entry no longer
        says so) stands among the start's lines beside the warning owed: the join names the part's failure and says
        nothing of a warning."""
        text = self.c.read("gates/parcels.json")
        reg = json.loads(text)
        del reg["registered"][1]["controls"][0]["stand_in"]
        self.c.put_json("gates/parcels.json", reg)
        try:
            code, out = self.c.run("--part=gate:D", with_tests=True)
            self.assertEqual(code, 1, out)
            self.assertEqual(len([l for l in lines_of(out) if l.startswith("FAIL  registry: parcel A, control 'fail 0': ") and STAND_IN in l]),
                             1, out)
            code, out = self.c.run("--join", self.kept(code, out), with_tests=True)
        finally:
            self.c.write("gates/parcels.json", text)
        self.assertIn("named 1 failure by its own count", out)
        self.assertNotIn("does not say", out)
        self.assertNotIn("does not warn", out)
        self.assertEqual(code, 1, out)

    def test_a_block_with_no_blank_line_above_it_is_no_whole_parts_output(self):
        """The blank line between a part's own two lines and the block taken out, or a line of text put in its place: no
        whole part's output, and the text is quoted among its last lines."""
        for text in (None, "a line that is nobody's"):
            def change(lines, said):
                at = lines.index(M_BLOCK[0]) - 1
                self.assertEqual(lines[at], "")
                lines[at:at + 1] = [] if text is None else [text]
            code, out = self.join(1, change)
            self.assertEqual(code, 1, out)
            self.assertRegex(out, r"FAIL  part 2 \([^)]*\): its output is not a whole part's output: it has no part's last lines ")
            if text is not None:
                self.assertIn("    | " + text, out)

    def test_a_part_that_lacks_the_block_or_a_line_of_it_is_a_failure_by_name(self):
        words = "does not warn directly above its last line as a run of this tree does there: it owes %s / %s; it has %s"

        def no_block(lines, said):
            del lines[-5:-1]

        def no_sentence(lines, said):
            lines.remove(SHOWS)
        self.fails(self.join(1, no_block), [words % (M_WARNS, SHOWS, "no warning")])
        self.fails(self.join(1, no_sentence), [words % (M_WARNS, SHOWS, M_WARNS)])

    def test_a_part_whose_last_line_does_not_name_the_gate_or_names_another_is_a_failure_by_name(self):
        for says, has in (("(3 notes)", "no warning"),
                          ("(3 notes; %s)" % (EVERY % (1, "", "X")), EVERY % (1, "", "X"))):
            def change(lines, said):
                lines[-1] = lines[-1].replace("(3 notes; %s)" % M_ONLY, says)
                self.assertTrue(lines[-1].endswith(says), lines[-1])
            self.fails(self.join(0, change), ["does not warn in its last line as a run of this tree does there: it owes %s; "
                                              "it has %s" % (M_ONLY, has)])

    def test_a_part_that_failed_is_read_whole_and_its_failure_named(self):
        """A failed part's last line names the gate too, and the join still reads it as a part's last line: what fails
        the join is the part's failure, and no word of a warning."""
        def change(lines, said):
            said["end"][2] = 1
            lines[-1] = "1 FAILED (%s)" % M_ONLY
        code, out = self.join(1, change, code=1)
        self.fails((code, out), ["named 1 failure by its own count", "its exit code is 1, not 3"])
        self.assertNotIn("does not say", out)
        self.assertNotIn("does not warn", out)

    def test_a_join_that_cannot_read_its_own_tree_ends_with_the_block_and_the_gate_named(self):
        """Rule 3, the join's last line where it stops before it reads a part: a registry with gate D twice."""
        text = self.c.read("gates/parcels.json")
        reg = json.loads(text)
        reg["registered"].append(reg["registered"][3])
        self.c.put_json("gates/parcels.json", reg)
        try:
            code, out = self.join()
        finally:
            self.c.write("gates/parcels.json", text)
        self.assertIn("FAIL  the join: its own tree could not be read: gates/parcels.json registers one id twice", out)
        self.assertEqual((code, lines_of(out)[-7:]), (1, [""] + M_BLOCK + ["1 FAILED (%s)" % M_ONLY, ""]), out)

    def test_parts_that_warn_of_a_stand_in_the_joins_tree_does_not_have_fail_by_name(self):
        """The other side of what is owed: the registry the join reads says nothing of gate M's stand-in."""
        text = self.c.read("gates/parcels.json")
        reg = json.loads(text)
        del reg["registered"][0]["controls"][1]["stand_in"]
        self.c.put_json("gates/parcels.json", reg)
        try:
            code, out = self.join()
        finally:
            self.c.write("gates/parcels.json", text)
        for k in (1, 2):
            for where, has in (("among the start's lines", M_WARNS), ("directly above its last line", M_WARNS + " / " + SHOWS),
                               ("in its last line", M_ONLY)):
                self.assertTrue([l for l in lines_of(out) if l.startswith("FAIL  part %d " % k) and l.endswith(
                    "does not warn %s as a run of this tree does there: it owes no warning; it has %s"
                    % (where, has))], (k, where, out))
        self.assertEqual(code, 1, out)
        self.assertTrue(re.match(r"\d+ FAILED\Z", last_line(out)), out)


class StandInsOfBothKinds(unittest.TestCase):
    """One tree with all of it, run whole, in two parts and joined: gates M and A, whose one control that must pass is a
    stand-in; gate D, which has another beside its stand-in; a sentence with letters outside ASCII (gate A's); parcel M's
    work there, and gate M printing, in its stand-in's control and on that work, a line of its own that is the block's
    edge."""

    fake_controls = SomeGatesAndManyAtOnce.fake_controls
    kept, join = StandInsInParts.kept, StandInsInParts.join
    UNITS = StandInsInParts.UNITS
    EDGE = "!" * 118
    SENTENCE = "Ersatz f\xfcr den Interpolator, ω at \xb10.15 UI"
    ESCAPED = "Ersatz f\\xfcr den Interpolator, \\u03c9 at \\xb10.15 UI"
    BOTH = EVERY % (2, "S", "M, A") + "; " + SOME % (1, "", "D")
    WARNS = [M_WARNS, STAND_IN + ": gate A, control 'pass 1', which must pass: " + ESCAPED,
             STAND_IN + ": gate D, control 'pass 1', which must pass: " + IN_PLACE]
    BLOCK = [EDGE] + [l for w in WARNS for l in (w, SHOWS)] + [EDGE]

    @classmethod
    def setUpClass(cls):
        cls.c = Copy()
        cls.addClassCleanup(cls.c.close)
        cls.c.drop_profiles()
        TheOneCommand.these_are_the_leads_tests(cls, TheOneCommand.A_TEST % 1)
        cls.fake_controls(cls)
        make_stand_in(cls.c, "M", 1)
        make_stand_in(cls.c, "A", 1, said=cls.SENTENCE)
        make_stand_in(cls.c, "D", 1)
        reg = cls.c.json("gates/parcels.json")
        d = reg["registered"][3]
        gate = d["gate"].rstrip("/")
        cls.c.write(gate + "/fake_D_2.py", "print('PASS  D 2')\nprint(%r)\n" % d["verdicts"]["passed"])
        cls.c.write(gate + "/fake_D_2.txt", "PASS  D 2\n%s\n" % d["verdicts"]["passed"])
        d["controls"].append({"name": "pass 2", "command": [gate + "/fake_D_2.py"], "must": "pass", "kept": gate + "/fake_D_2.txt"})
        cls.c.put_json("gates/parcels.json", reg)
        cls.c.swap("model/gate/fake_M_1.py", "print('PASS  M 1')", "print('!' * 118)\nprint('PASS  M 1')")
        cls.c.swap("model/gate/fake_M_1.txt", "PASS  M 1", cls.EDGE + "\nPASS  M 1")
        Work(cls.c).gate("print('!' * 118)\n")
        cls.serial = cls.c.run("--controls", with_tests=True)
        cls.parts = [cls.c.run("--part=" + ",".join(units), with_tests=True) for units in cls.UNITS]
        cls.base = tempfile.mkdtemp(prefix="openphy-stand-ins-")
        cls.addClassCleanup(shutil.rmtree, cls.base, True)

    def test_the_run_and_each_part_name_the_gates_of_both_kinds_in_the_registrys_order(self):
        """Every last line names M and A, in that order, apart from D; each run warns of the three at its start."""
        for (code, out), want, last in (
                (self.serial, 0, "all checks passed (4 notes; %s)"),
                (self.parts[0], 3, "part run (a part of a whole run, to be joined: 7 units): no pass given (3 notes; %s)"),
                (self.parts[1], 3, "part run (a part of a whole run, to be joined: 6 units): no pass given (2 notes; %s)")):
            lines = lines_of(out)
            self.assertEqual((code, lines[-11:]), (want, [""] + self.BLOCK + [last % self.BOTH, ""]), out)
            at = [i for i, l in enumerate(lines) if l.startswith("ok    registry: ")][0]
            self.assertEqual(lines[at + 1:at + 4], self.WARNS, out)

    def test_the_join_is_the_serial_run_where_a_gate_prints_the_blocks_edge_itself(self):
        """Byte for byte: gate M's own edge lines, one in a unit of each part, are not taken for the block's."""
        edges = [lines_of(out).count(self.EDGE) for _, out in [self.serial] + self.parts]
        self.assertEqual(edges, [4, 3, 3])
        self.assertEqual(self.join(), self.serial)

    def test_a_sentence_with_letters_outside_ascii_is_printed_the_same_on_a_stream_that_has_none(self):
        """The run and a part on a stream that holds ASCII only (LC_ALL=C, Python's UTF-8 mode off: that it cannot hold
        the letter is shown first) print what they print on one of UTF-8, and such a part joins with the other."""
        env = dict(os.environ, OPENPHY_NO_DOCKER="1", LC_ALL="C")
        for name in ("OPENPHY_IN_IMAGE", "OPENPHY_ENV_HOST"):
            env.pop(name, None)

        def narrow(*args):
            p = bounded([sys.executable, "-I", "-X", "utf8=0"] + list(args), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                        cwd=self.c.root, env=env)
            return p.returncode, p.stdout.decode("utf-8", "replace")
        code, out = narrow("-c", "print(chr(0x3c9))")
        self.assertEqual(code, 1, out)
        self.assertIn("UnicodeEncodeError", out)
        code, out = narrow(self.c.path("gates/run"), "--controls")
        self.assertNotIn("Traceback", out)
        self.assertEqual((code, out), self.serial)
        code, out = narrow(self.c.path("gates/run"), "--part=" + ",".join(self.UNITS[0]))
        self.assertEqual((code, out), self.parts[0])
        both = self.c.run("--join", self.kept(code, out), self.kept(*self.parts[1]), with_tests=True)
        self.assertEqual(both, self.serial)
        self.assertEqual([l for l in lines_of(self.serial[1]) if not l.isascii()], [])
        self.assertEqual(self.serial[1].count(self.ESCAPED), 3, self.serial[1])

    def test_a_part_that_says_a_gate_passes_which_printed_the_marker_on_its_parcels_work_is_a_failure_by_name(self):
        """A part's output in which gate M printed the marker on the parcel's work and is said to pass (no run of this
        command prints that): the join names the part and the gate, and nothing else fails."""
        def change(lines, said):
            at = lines.index("PASS  M on its work")
            lines.insert(at, "%s: made up by a test" % STAND_IN)
            [r for r in said["ran"] if r[0] == "gate:M"][0][1] += 1
        code, out = self.join(1, change)
        fails = [l for l in lines_of(out) if l.startswith("FAIL  ")]
        self.assertEqual(len(fails), 1, out)
        self.assertRegex(fails[0], r"\AFAIL  part 2 \([^)]*\) says that gate M passes, and the gate printed '%s' on the parcel's "
                                   r"work, so what passed is no circuit\Z" % STAND_IN)
        self.assertEqual((code, last_line(out)), (1, "1 FAILED (%s)" % self.BOTH), out)

    def test_a_stand_in_that_passes_on_the_parcels_work_fails_the_whole_run_its_part_and_their_join(self):
        """The same as a run makes it, serial, in a part and joined; the other part has no failure."""
        text = self.c.read("model/gate/fake_M_run.py")
        self.c.write("model/gate/fake_M_run.py", "print(%r)\n" % (STAND_IN + ": made up by a test") + text)
        try:
            serial = self.c.run("--controls", with_tests=True)
            parts = [self.c.run("--part=" + ",".join(units), with_tests=True) for units in self.UNITS]
            joined = self.c.run("--join", *[self.kept(*q) for q in parts], with_tests=True)
        finally:
            self.c.write("model/gate/fake_M_run.py", text)
        for (code, out), last in ((serial, "1 FAILED (%s)" % self.BOTH), (parts[1], "1 FAILED (%s)" % self.BOTH)):
            self.assertEqual([l for l in lines_of(out) if l.startswith("FAIL  ")], ["FAIL  " + WORK_FAILS], out)
            self.assertEqual((code, last_line(out)), (1, last), out)
        self.assertEqual(parts[0][0], 3, parts[0][1])
        code, out = joined
        self.assertIn("FAIL  " + WORK_FAILS, lines_of(out))
        self.assertIn("named 1 failure by its own count", out)
        self.assertNotIn("ok    gate M passes", out)
        self.assertNotIn("says that gate M passes", out)            # the part does not say so: it named the failure itself
        self.assertEqual(code, 1, out)
        self.assertRegex(last_line(out), r"\A[0-9]+ FAILED \(%s\)\Z" % re.escape(self.BOTH))



# A control judged at a looser line than its gate's pass line: the same rules as a stand-in's, with words of its own,
# written out here too.
LOOSER = "WARNING: LOOSER LINE, NOT THE PASS LINE"
AT_LINES = "a hand-made stage at 2.5 Gb/s only, at 0.08 UI of uncorrelated jitter where the line is 0.01"
L_SHOWS = "         This control is judged at a looser line than the pass line. A pass there says nothing of the pass line."
L_EVERY = "IN %d GATE%s EVERY CONTROL THAT MUST PASS IS JUDGED AT A LOOSER LINE, NOT THE PASS LINE: %s"
L_SOME = "IN %d GATE%s SOME BUT NOT ALL CONTROLS THAT MUST PASS ARE JUDGED AT A LOOSER LINE, NOT THE PASS LINE: %s"
M_LOOSER = LOOSER + ": gate M, control 'pass 1', which must pass: " + AT_LINES
A_LOOSER = LOOSER + ": gate A, control 'fail 0', which must fail: " + AT_LINES
M_L_BLOCK = ["!" * 118, M_LOOSER, L_SHOWS, "!" * 118]
M_L_ONLY = L_EVERY % (1, "", "M")
L_WORK_FAILS = ("gate M does not pass: on the parcel's work its verdict was passed and it printed '%s', so what passed was "
                "judged at a looser line, not the pass line" % LOOSER)
L_HOLDS = "holds '%s' and its entry in gates/parcels.json has no looser_line, which must say at which lines it is judged" % LOOSER
L_LACKS = "does not hold '%s' and its entry in gates/parcels.json has a looser_line (%s)" % (LOOSER, AT_LINES)


def make_looser(c, gate, n, entry=True, kept=True, printed=True, said=AT_LINES):
    """As make_stand_in, for a control judged at a looser line: its entry's looser_line, and its gate's line of the
    words printed and kept directly before the control's own first line (so after a stand-in's line, where
    make_stand_in was called first)."""
    reg = c.json("gates/parcels.json")
    control = [p for p in reg["registered"] if p["id"] == gate][0]["controls"][n]
    line, first = "%s: made up by a test" % LOOSER, "PASS  %s %d" % (gate, n)
    if printed:
        c.swap(control["command"][0], "print(%r)\n" % first, "print(%r)\nprint(%r)\n" % (line, first))
    if kept:
        c.swap(control["kept"], first + "\n", "%s\n%s\n" % (line, first))
    if entry:
        control["looser_line"] = said
    c.put_json("gates/parcels.json", reg)


class LooserLines(unittest.TestCase):
    """A control whose gate judges a circuit at a looser line than the gate's pass line: its entry says so in the key
    looser_line, its kept run holds the words, and every run says it as it says a stand-in, in its own words. The copy
    is StandIns', and gate M's second control is the one at a looser line unless a test says otherwise."""

    fake_controls = SomeGatesAndManyAtOnce.fake_controls
    same_either_way = SomeGatesAndManyAtOnce.same_either_way
    setUp, loaded = StandIns.setUp, StandIns.loaded

    def ends(self, out, last):
        """out ends with gate M's block and, directly under it, the last line given."""
        self.assertEqual(lines_of(out)[-6:], M_L_BLOCK + [last, ""], out)

    def test_a_looser_line_that_is_no_sentence_on_one_line_is_refused_by_name_before_anything_runs(self):
        """The key's form, as a stand_in's: of a control that must fail too; a control with both keys malformed has a
        fault for each, the stand-in's first."""
        r = self.loaded()
        reg = self.c.json("gates/parcels.json")
        for n, control in ((0, "fail 0"), (1, "pass 1")):
            for said in ("", " ", None, 0, True, [AT_LINES], {"at": AT_LINES}, "one\ntwo", "one\n", "one\rtwo", "one\x85two"):
                reg["registered"][0]["controls"][n]["looser_line"] = said
                self.assertEqual(r.registry_faults(reg), [
                    "registry: parcel M, control '%s': its looser_line is %r; it is a sentence, on one line, that says at "
                    "which lines it is judged" % (control, said)])
            for said in (AT_LINES, "x", "ω at \xb10.08 UI"):
                reg["registered"][0]["controls"][n]["looser_line"] = said
                self.assertEqual(r.registry_faults(reg), [], repr(said))
            del reg["registered"][0]["controls"][n]["looser_line"]
        self.assertEqual(r.registry_faults(reg), [])
        reg["registered"][0]["controls"][1].update(stand_in=" ", looser_line="ω\nat")
        self.assertEqual(r.registry_faults(reg), [
            "registry: parcel M, control 'pass 1': its stand_in is ' '; it is a sentence, on one line, that says what stands "
            "in for what",
            "registry: parcel M, control 'pass 1': its looser_line is '\\u03c9\\nat'; it is a sentence, on one line, that "
            "says at which lines it is judged"])
        make_looser(self.c, "M", 1, said="two\nlines")
        code, out = self.c.run()
        self.assertIn("FAIL  before anything was run: registry: parcel M, control 'pass 1': its looser_line is ", out)
        self.assertEqual((code, last_line(out)), (1, "1 FAILED"), out)
        self.assertNotIn("spec/rates.json", out)

    def test_the_words_are_matched_exactly_and_each_kind_is_held_on_its_own(self):
        """The comparison itself. The words in another case, without their comma, cut by a line's end, with a second
        space, or a stand-in's line that says 'judged at a LOOSER LINE' (as gate F4's does) are not the words. A control
        with both keys owes both lines; a line of one kind says nothing of the other; a fault of each, the stand-in's
        first."""
        r = self.loaded()
        plain, looser = {"name": "x"}, {"name": "x", "looser_line": AT_LINES}
        both = {"name": "x", "stand_in": IN_PLACE, "looser_line": AT_LINES}
        said = "PASS  x\n   %s: y\nGATE M: PASSED\n"
        s_holds = "holds '%s' and its entry in gates/parcels.json has no stand_in, which must say what stands in for what" % STAND_IN
        s_lacks = "does not hold '%s' and its entry in gates/parcels.json has a stand_in (%s)" % (STAND_IN, IN_PLACE)
        self.assertEqual(r.mark_faults(looser, said % LOOSER), [])
        self.assertEqual(r.mark_faults(plain, said % LOOSER), [L_HOLDS])
        self.assertEqual(r.mark_faults(both, said % STAND_IN + said % LOOSER), [])
        self.assertEqual(r.mark_faults(both, said % LOOSER), [s_lacks])
        self.assertEqual(r.mark_faults(both, said % STAND_IN), [L_LACKS])
        self.assertEqual(r.mark_faults(both, ""), [s_lacks, L_LACKS])
        self.assertEqual(r.mark_faults(plain, said % STAND_IN + said % LOOSER), [s_holds, L_HOLDS])
        self.assertEqual(r.mark_faults(looser, said % STAND_IN), [s_holds, L_LACKS])
        f4 = STAND_IN + ": judged at a LOOSER LINE: phase_spacing_ui_pp_at_each_divider is 0.15 in this run; the pass line is 0.02."
        for text in ("PASS  x\nGATE M: PASSED\n", LOOSER.lower(), LOOSER.replace(",", ""), LOOSER.replace("NOT ", "NOT\n"),
                     LOOSER.replace("LINE, NOT", "LINE,  NOT"), f4):
            self.assertEqual(r.mark_faults(looser, text), [L_LACKS] if text != f4 else [s_holds, L_LACKS], text)
            self.assertEqual(r.mark_faults(plain, text), [] if text != f4 else [s_holds], text)
        self.assertEqual([f.endswith("(\\u03c9 at \\xb1)") for f in r.mark_faults({"looser_line": "ω at \xb1"}, "")], [True])

    def test_a_kept_run_and_an_entry_that_do_not_agree_fail_in_every_run(self):
        """The words in a kept run and no key in the entry, the key and no words, the words in the kept run of a
        control that must fail, and both keys with neither line: a FAIL each, by name, the stand-in's first, in a run
        with no option, of another gate's controls, of every control with --jobs, and of a part."""
        make_looser(self.c, "M", 1, entry=False, printed=False)
        make_looser(self.c, "A", 1, kept=False, printed=False)
        make_looser(self.c, "X", 0, entry=False, printed=False)
        make_stand_in(self.c, "D", 1, kept=False, printed=False)
        make_looser(self.c, "D", 1, kept=False, printed=False)
        for args in ((), ("--controls=D",), ("--controls", "--jobs", "2"), ("--part=gate:D",)):
            code, out = self.c.run(*args, with_tests=args[:1] == ("--part=gate:D",))
            self.assertEqual([l for l in lines_of(out) if l.startswith("FAIL  registry: parcel ")], [
                "FAIL  registry: parcel M, control 'pass 1': the kept run model/gate/fake_M_1.txt of gate M " + L_HOLDS,
                "FAIL  registry: parcel A, control 'pass 1': the kept run tools/profile/gate/fake_A_1.txt of gate A " + L_LACKS,
                "FAIL  registry: parcel X, control 'fail 0': the kept run calib/gate/fake_X_0.txt of gate X " + L_HOLDS,
                "FAIL  registry: parcel D, control 'pass 1': the kept run rtl/gate/fake_D_1.txt of gate D does not hold '%s' and "
                "its entry in gates/parcels.json has a stand_in (%s)" % (STAND_IN, IN_PLACE),
                "FAIL  registry: parcel D, control 'pass 1': the kept run rtl/gate/fake_D_1.txt of gate D " + L_LACKS], (args, out))
            self.assertNotIn("ok    registry", out)
            self.assertEqual(code, 1, (args, out))

    def test_what_the_gate_prints_now_is_held_to_its_entry_whatever_its_verdict(self):
        """When the control is run: the gate prints the words now and the entry says nothing, or the other way about,
        for a control that must fail, one that must pass and one that stops without a verdict; a gate that printed
        nothing at all is only said to have reached no verdict."""
        make_looser(self.c, "M", 0, entry=False, kept=False)
        make_looser(self.c, "M", 1, printed=False)
        make_looser(self.c, "A", 0, entry=False, kept=False)
        self.c.write("tools/profile/gate/fake_A_0.py", "print(%r)\nraise SystemExit(4)\n" % LOOSER)
        make_looser(self.c, "A", 1)
        self.c.write("tools/profile/gate/fake_A_1.py", "raise SystemExit(4)\n")
        code, out = self.c.run("--controls=M,A")
        self.assertNotIn("FAIL  registry", out)
        self.assertEqual([l for l in lines_of(out) if "what the gate prints now" in l and " hold" in l], [
            "FAIL  gate M, control 'fail 0': what the gate prints now " + L_HOLDS,
            "FAIL  gate M, control 'pass 1': what the gate prints now " + L_LACKS,
            "FAIL  gate A, control 'fail 0': what the gate prints now " + L_HOLDS], out)
        self.assertEqual(out.count("the gate reached no verdict"), 2, out)
        self.assertEqual(code, 1, out)

    def test_the_line_of_a_control_that_did_as_it_must_is_followed_by_the_warning(self):
        """With --jobs as without: of a control that must pass and of one that must fail; the one that must fail is
        said there and nowhere else."""
        make_looser(self.c, "M", 1)
        make_looser(self.c, "A", 0)
        code, out = self.same_either_way("--controls", jobs=("3",))
        lines = lines_of(out)
        for line, warning, kept in (
                ("ok    gate M, control 'pass 1': passed, as it must", M_LOOSER, "gate M, control 'pass 1': the kept run"),
                ("ok    gate A, control 'fail 0': not passed, as it must", A_LOOSER, "gate A, control 'fail 0': the kept run")):
            at = lines.index(line)
            self.assertEqual(lines[at + 1], warning, out)
            self.assertTrue(lines[at + 2].startswith("ok    " + kept), out)
        self.assertEqual((lines.count(M_LOOSER), lines.count(A_LOOSER)), (3, 1), out)
        self.ends(out, "part run (the tests were not run): no pass given (5 notes; %s)" % M_L_ONLY)
        self.assertEqual(code, 3, out)

    def test_every_run_that_checks_the_registry_warns_there_and_ends_with_the_block_and_the_gate_named(self):
        """The start's warning, the block and the last line of a pass, of a part run and of a FAILED; and a run that
        stops at its first clearing ends with the block and the gate named."""
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        make_looser(self.c, "M", 1)
        for args, tests, code, last in (
                (("--controls",), True, 0, "all checks passed (5 notes; %s)"),
                (("--controls=A",), False, 3, "part run (the tests were not run; the controls of gates M, X, D were not run): no "
                                              "pass given (5 notes; %s)"),
                (("--gate-tests",), False, 1, "1 FAILED (%s)")):
            if code == 1:
                self.c.write("zzz/a.txt", "x\n")            # a file under no owner: one failure
            got, out = self.c.run(*args, with_tests=tests)
            self.assertEqual(got, code, (args, out))
            self.ends(out, last % M_L_ONLY)
            lines = lines_of(out)
            at = max(i for i, l in enumerate(lines) if l.startswith(("ok    registry: ", "note  kits ")))
            self.assertEqual(lines[at + 1], M_LOOSER, out)
            self.assertEqual(lines.count(M_LOOSER), 3 if args == ("--controls",) else 2, out)
        shutil.rmtree(self.c.path("zzz"))
        self.c.write_bytes("spec/zz.so", b"x")
        code, out = self.c.run()
        self.assertIn("FAIL  before anything was run: Python would load these in place of a source", out)
        self.assertEqual(code, 1, out)
        self.ends(out, "1 FAILED (%s)" % M_L_ONLY)

    def test_a_gate_that_passes_on_its_parcels_work_and_prints_the_words_there_is_a_failure_whatever_the_entries_say(self):
        """On the parcel's own work: the words and a verdict of passed are a FAIL that names the gate, with no key in the
        registry and with one; both kinds' words, a FAIL for each, the stand-in's first; with a verdict of not passed
        the failure that is there stands alone; the words in another case are none."""
        work = Work(self.c)
        fails = lambda out: [l for l in lines_of(out) if l.startswith("FAIL  ")]
        work.gate("print(%r)\n" % (LOOSER + ": made up by a test"))
        for entry in (False, True):
            if entry:
                make_looser(self.c, "M", 1)
            code, out = self.c.run()
            self.assertEqual(fails(out), ["FAIL  " + L_WORK_FAILS], out)
            self.assertNotIn("ok    gate M passes", out)
            self.assertEqual((code, last_line(out)), (1, "1 FAILED (%s)" % M_L_ONLY if entry else "1 FAILED"), out)
        work.gate("print(%r)\nprint(%r)\n" % (LOOSER, STAND_IN))
        code, out = self.c.run()
        self.assertEqual((code, fails(out)), (1, ["FAIL  " + WORK_FAILS, "FAIL  " + L_WORK_FAILS]), out)
        work.gate("print(%r)\n" % LOOSER, passed=False)
        code, out = self.c.run()
        self.assertEqual((code, fails(out)), (1, ["FAIL  gate M does not pass"]), out)
        work.gate("print(%r)\n" % LOOSER.lower())
        code, out = self.c.run()
        self.assertEqual((code, fails(out)), (3, []), out)
        self.assertIn("ok    gate M passes", out)

    def test_the_block_and_the_last_line_say_each_kind_the_stand_ins_first(self):
        """The words for one gate and for two, every control and some but not all (a control at the gate's own lines
        beside one at a looser line), a gate with one control of each kind, a control of both kinds, a stand-in after a
        looser line in the registry, which is said first all the same; a malformed looser_line is not counted, and a
        control that must fail is not. Nothing of the run is asked: only the registry."""
        r = self.loaded()
        control = lambda must, name, **more: dict({"name": name, "must": must}, **more)
        fail, real = control("fail", "f"), control("pass", "r")
        looser, stands = control("pass", "l", looser_line=AT_LINES), control("pass", "s", stand_in=IN_PLACE)
        both = control("pass", "b", stand_in=IN_PLACE, looser_line=AT_LINES)
        gate = lambda i, *controls: {"id": i, "controls": list(controls)}
        for gates, want, count in (
                ([gate("M", fail, looser)], L_EVERY % (1, "", "M"), 1),
                ([gate("M", looser, real)], L_SOME % (1, "", "M"), 1),
                ([gate("M", looser), gate("A", looser, real), gate("X", looser)], L_EVERY % (2, "S", "M, X") + "; " + L_SOME % (1, "", "A"), 3),
                ([gate("M", looser), gate("A", stands)], EVERY % (1, "", "A") + "; " + L_EVERY % (1, "", "M"), 2),
                ([gate("M", both)], EVERY % (1, "", "M") + "; " + L_EVERY % (1, "", "M"), 2),
                ([gate("M", stands, looser)], SOME % (1, "", "M") + "; " + L_SOME % (1, "", "M"), 2),
                ([gate("M", looser, control("pass", "z", looser_line=" "))], L_EVERY % (1, "", "M"), 1),
                ([gate("M", control("pass", "z", looser_line=" "))], None, 0),
                ([gate("M", control("fail", "l", looser_line=AT_LINES), real)], None, 0)):
            r.REGISTRY[:] = [{"registered": gates}]
            for line, named in (("all checks passed (5 notes)", "all checks passed (5 notes; %s)" % want),
                                ("2 FAILED", "2 FAILED (%s)" % want)):
                got = r.last_lines(line)
                self.assertEqual(got[-1], line if want is None else named, gates)
                self.assertEqual(len(got), 1 if want is None else 3 + 2 * count, got)
        r.REGISTRY[:] = [{"registered": [gate("M", looser), gate("A", fail, both)]}]
        self.assertEqual(r.last_lines("1 FAILED")[:-1], [
            "!" * 118,
            STAND_IN + ": gate A, control 'b', which must pass: " + IN_PLACE, SHOWS,
            LOOSER + ": gate M, control 'l', which must pass: " + AT_LINES, L_SHOWS,
            LOOSER + ": gate A, control 'b', which must pass: " + AT_LINES, L_SHOWS,
            "!" * 118])
        r.REGISTRY[:] = [{"registered": [gate("M", real, control("pass", None, looser_line="ω at \xb10.08 UI"))]}]
        self.assertEqual(r.last_lines("1 FAILED")[1], LOOSER + ": gate M, control #2, which must pass: \\u03c9 at \\xb10.08 UI")


class StandInsBesideLooserLines(unittest.TestCase):
    """Both kinds in one tree, run whole, in two parts and joined: gate M's one control that must pass is at a looser line
    (M stands first in the registry); gate A's is a stand-in and at a looser line, both keys; gate X's is a stand-in;
    gate D has one at a looser line and another at its own lines; parcel M's work is there and gate M passes on it."""

    fake_controls = SomeGatesAndManyAtOnce.fake_controls
    kept, join = StandInsInParts.kept, StandInsInParts.join
    UNITS = StandInsInParts.UNITS
    EDGE = "!" * 118
    A_PASSED = "ok    gate A, control 'pass 1': passed, as it must"
    A_STANDS = STAND_IN + ": gate A, control 'pass 1', which must pass: " + IN_PLACE
    A_LOOSER = LOOSER + ": gate A, control 'pass 1', which must pass: " + AT_LINES
    D_LOOSER = LOOSER + ": gate D, control 'pass 1', which must pass: " + AT_LINES
    X_STANDS = STAND_IN + ": gate X, control 'pass 1', which must pass: " + IN_PLACE
    WARNS = [A_STANDS, X_STANDS, M_LOOSER, A_LOOSER, D_LOOSER]
    BLOCK = [EDGE] + [l for w in WARNS for l in (w, SHOWS if w.startswith(STAND_IN) else L_SHOWS)] + [EDGE]
    LOOSER_GATES = L_EVERY % (2, "S", "M, A")
    BOTH = EVERY % (2, "S", "A, X") + "; " + LOOSER_GATES + "; " + L_SOME % (1, "", "D")

    @classmethod
    def setUpClass(cls):
        cls.c = Copy()
        cls.addClassCleanup(cls.c.close)
        cls.c.drop_profiles()
        TheOneCommand.these_are_the_leads_tests(cls, TheOneCommand.A_TEST % 1)
        cls.fake_controls(cls)
        make_looser(cls.c, "M", 1)
        make_stand_in(cls.c, "A", 1)
        make_looser(cls.c, "A", 1)
        make_stand_in(cls.c, "X", 1)
        make_looser(cls.c, "D", 1)
        reg = cls.c.json("gates/parcels.json")
        d = reg["registered"][3]
        gate = d["gate"].rstrip("/")
        cls.c.write(gate + "/fake_D_2.py", "print('PASS  D 2')\nprint(%r)\n" % d["verdicts"]["passed"])
        cls.c.write(gate + "/fake_D_2.txt", "PASS  D 2\n%s\n" % d["verdicts"]["passed"])
        d["controls"].append({"name": "pass 2", "command": [gate + "/fake_D_2.py"], "must": "pass", "kept": gate + "/fake_D_2.txt"})
        cls.c.put_json("gates/parcels.json", reg)
        Work(cls.c)
        cls.serial = cls.c.run("--controls", with_tests=True)
        cls.parts = [cls.c.run("--part=" + ",".join(units), with_tests=True) for units in cls.UNITS]
        cls.base = tempfile.mkdtemp(prefix="openphy-looser-lines-")
        cls.addClassCleanup(shutil.rmtree, cls.base, True)

    def fails(self, out, words, absent=()):
        """The join failed by each of these words, by none of the absent, and itself ends with the block and the gates
        named beside its count."""
        code, out = out
        self.assertEqual(code, 1, out)
        fails = [l for l in lines_of(out) if l.startswith("FAIL  part ")]
        for w in words:
            self.assertTrue([l for l in fails if w in l], (w, out))
        for w in absent:
            self.assertFalse([l for l in fails if w in l], (w, out))
        self.assertNotIn("is not a whole part's output", out)
        self.assertEqual(lines_of(out)[-len(self.BLOCK) - 3:], [""] + self.BLOCK + ["%d FAILED (%s)" % (len(fails), self.BOTH), ""], out)

    def test_the_run_and_each_part_warn_of_both_kinds_the_stand_ins_first(self):
        """Every last line names the stand-ins' gates, then those at a looser line, every control apart from some but
        not all; the block under the same order; each run warns of all five at its start, in that order."""
        for (code, out), want, last in (
                (self.serial, 0, "all checks passed (4 notes; %s)"),
                (self.parts[0], 3, "part run (a part of a whole run, to be joined: 7 units): no pass given (3 notes; %s)"),
                (self.parts[1], 3, "part run (a part of a whole run, to be joined: 6 units): no pass given (2 notes; %s)")):
            lines = lines_of(out)
            self.assertEqual((code, lines[-len(self.BLOCK) - 3:]), (want, [""] + self.BLOCK + [last % self.BOTH, ""]), out)
            at = [i for i, l in enumerate(lines) if l.startswith("ok    registry: ")][0]
            self.assertEqual(lines[at + 1:at + 6], self.WARNS, out)
            self.assertNotEqual(lines[at + 6][:len(LOOSER)], LOOSER, out)

    def test_a_control_of_both_kinds_is_followed_by_both_warnings_the_stand_ins_first(self):
        """In the serial run and in the part that runs gate A's controls; and gate D's control at a looser line by its own."""
        for out in (self.serial[1], self.parts[1][1]):
            lines = lines_of(out)
            at = lines.index(self.A_PASSED)
            self.assertEqual(lines[at + 1:at + 3], [self.A_STANDS, self.A_LOOSER], out)
            self.assertTrue(lines[at + 3].startswith("ok    gate A, control 'pass 1': the kept run "), out)
            at = lines.index("ok    gate D, control 'pass 1': passed, as it must")
            self.assertEqual(lines[at + 1], self.D_LOOSER, out)
            self.assertTrue(lines[at + 2].startswith("ok    gate D, control 'pass 1': the kept run "), out)

    def test_the_joined_run_is_the_serial_run(self):
        """Byte for byte, its warnings and its last line too."""
        self.assertEqual(self.join(), self.serial)
        self.assertEqual(self.serial[0], 0, self.serial[1])

    def test_a_part_that_lacks_a_looser_lines_warning_at_the_start_in_the_block_or_in_the_last_line_is_a_failure_by_name(self):
        """Each of the three held whole, one at a time, in the part that runs gate M's controls."""
        others = [w for w in self.WARNS if w != M_LOOSER]

        def start(lines, said):
            lines.remove(M_LOOSER)
            said["start"][0] -= 1

        def block(lines, said):
            del lines[len(lines) - 1 - len(self.BLOCK) + self.BLOCK.index(M_LOOSER)]

        def last(lines, said):
            lines[-1] = lines[-1].replace("; " + self.LOOSER_GATES, "")
        for change, words in (
                (start, "does not warn among the start's lines as a run of this tree does there: it owes %s; it has %s"
                        % (" / ".join(self.WARNS), " / ".join(others))),
                (block, "does not warn directly above its last line as a run of this tree does there: it owes %s; it has %s"
                        % (" / ".join(self.BLOCK[1:-1]), " / ".join(self.BLOCK[1:-1][:4] + self.BLOCK[1:-1][5:]))),
                (last, "does not warn in its last line as a run of this tree does there: it owes %s; it has %s"
                       % (self.BOTH, self.BOTH.replace("; " + self.LOOSER_GATES, "")))):
            self.fails(self.join(0, change), [words])

    def test_a_part_whose_warnings_after_a_control_of_both_kinds_are_missing_or_out_of_order_is_a_failure_by_name(self):
        """After gate A's control (in the second part): the two warnings the other way about, the looser line's taken
        out, the stand-in's taken out. Each warning not where it is owed is named, by its kind."""
        stands = "does not say, after the line of gate A's control 'pass 1', that it is a stand-in: it owes " + self.A_STANDS
        looser = ("does not say, after the line of gate A's control 'pass 1', that it is judged at a looser line: it owes "
                  + self.A_LOOSER)
        unit = "ran controls:A, and its lines are not those a whole run prints for it when it passes"

        def swapped(lines, said):
            at = lines.index(self.A_PASSED) + 1
            lines[at:at + 2] = [self.A_LOOSER, self.A_STANDS]

        def no_looser(lines, said):
            lines.pop(lines.index(self.A_PASSED) + 2)
            [r for r in said["ran"] if r[0] == "controls:A"][0][1] -= 1

        def no_stand_in(lines, said):
            lines.pop(lines.index(self.A_PASSED) + 1)
            [r for r in said["ran"] if r[0] == "controls:A"][0][1] -= 1
        self.fails(self.join(1, swapped), [stands, looser, unit])
        self.fails(self.join(1, no_looser), [looser, unit], absent=[stands])
        self.fails(self.join(1, no_stand_in), [stands, unit])

    def test_a_part_that_says_a_gate_passes_which_printed_the_words_on_its_parcels_work_is_a_failure_by_name(self):
        """A part's output in which gate M printed the words of a looser line on the parcel's work, and then both kinds',
        and is said to pass (no run of this command prints that): the join names the part and the gate, once for each
        kind, the stand-in's first, and nothing else fails."""
        for words in ([LOOSER], [LOOSER, STAND_IN]):
            def change(lines, said):
                at = lines.index("PASS  M on its work")
                lines[at:at] = ["%s: made up by a test" % w for w in words]
                [r for r in said["ran"] if r[0] == "gate:M"][0][1] += len(words)
            code, out = self.join(1, change)
            fails = [l for l in lines_of(out) if l.startswith("FAIL  ")]
            self.assertEqual([re.sub(r"\AFAIL  part 2 \([^)]*\) ", "", l) for l in fails], [
                "says that gate M passes, and the gate printed '%s' on the parcel's work, so what passed is no circuit" % STAND_IN,
                "says that gate M passes, and the gate printed '%s' on the parcel's work, so what passed was judged at a looser "
                "line, not the pass line" % LOOSER][2 - len(words):], out)
            self.assertEqual((code, last_line(out)), (1, "%d FAILED (%s)" % (len(words), self.BOTH)), out)

    def test_a_looser_line_that_passes_on_the_parcels_work_fails_the_whole_run_its_part_and_their_join(self):
        """The same as a run makes it, serial, in a part and joined; the other part has no failure."""
        text = self.c.read("model/gate/fake_M_run.py")
        self.c.write("model/gate/fake_M_run.py", "print(%r)\n" % (LOOSER + ": made up by a test") + text)
        try:
            serial = self.c.run("--controls", with_tests=True)
            parts = [self.c.run("--part=" + ",".join(units), with_tests=True) for units in self.UNITS]
            joined = self.c.run("--join", *[self.kept(*q) for q in parts], with_tests=True)
        finally:
            self.c.write("model/gate/fake_M_run.py", text)
        for code, out in (serial, parts[1]):
            self.assertEqual([l for l in lines_of(out) if l.startswith("FAIL  ")], ["FAIL  " + L_WORK_FAILS], out)
            self.assertEqual((code, last_line(out)), (1, "1 FAILED (%s)" % self.BOTH), out)
        self.assertEqual(parts[0][0], 3, parts[0][1])
        code, out = joined
        self.assertIn("FAIL  " + L_WORK_FAILS, lines_of(out))
        self.assertIn("named 1 failure by its own count", out)
        self.assertNotIn("ok    gate M passes", out)
        self.assertNotIn("says that gate M passes", out)
        self.assertEqual(code, 1, out)
        self.assertRegex(last_line(out), r"\A[0-9]+ FAILED \(%s\)\Z" % re.escape(self.BOTH))


if __name__ == "__main__":
    unittest.main()
