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


class Copy(object):
    """A copy of the tree for one test, as the tree was before any parcel's work was merged: every registered
    parcel's work file is left out, and no parcel is marked merged. A test that wants a gate run on something
    writes a stand-in for the work itself. Otherwise every copy would run each merged parcel's real work under
    its gate (minutes a time, once for every test here: parcel M's first run of the one command on its merged
    tree was stopped after an hour for this), and a parcel's code would run under the tests' process."""

    def __init__(self, source=ROOT, skip=SKIP):
        self.base = tempfile.mkdtemp(prefix="openphy-run-")
        self.root = os.path.join(self.base, "tree")
        shutil.copytree(source, self.root, ignore=skip)
        reg = self.json("gates/parcels.json")
        marked = False
        for p in reg.get("registered", []):
            if p.get("work") and os.path.isfile(self.path(p["work"])):
                os.remove(self.path(p["work"]))
            marked = p.pop("merged", None) is not None or marked
        if marked:
            self.write("gates/parcels.json", json.dumps(reg, indent=2, ensure_ascii=False) + "\n")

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

    def run(self, *args, **more):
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
        p = subprocess.run([sys.executable, "-I", self.path("gates/run")] + first + list(args),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=self.root, env=env)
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
        os.remove(self.c.path("model/gate/stubs/pass_setting.json"))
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
        self.c.write("cells/ring/a.txt", "x\n")
        self.fails_with("but parcel F1 is not registered, so it has no gate")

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
        self.fails_with("registry could not be checked: an entry is missing")

    # --- controls

    def control_copy(self, command, must):
        """Leave parcel M one quick control, so a run with --controls takes seconds."""
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["in_image"] = False        # these controls of gate M's are run outside the image
        reg["registered"][0]["controls"] = [
            {"name": "the one under test", "command": command, "must": must, "kept": "model/gate/controls/pass_loop.txt"}]
        self.c.put_json("gates/parcels.json", reg)

    def test_a_control_that_crashes_shows_nothing(self):
        self.control_copy(["model/gate/check.py", "--model", "model/gate/stubs/absent.py"], "fail")
        self.traceback_allowed = self.c.run("--controls")[1]      # the stub's own traceback is printed, and is expected
        code, out = self.c.run("--controls")
        self.assertEqual(code, 1)
        self.assertIn("control 'the one under test': the gate reached no verdict", out)
        self.assertNotIn("as it must", out)

    def test_a_control_whose_command_is_not_there_shows_nothing(self):
        self.control_copy(["model/gate/absent.py"], "fail")
        code, out = self.c.run("--controls")
        self.assertIn("the gate reached no verdict", out)
        self.assertNotIn("as it must", out)

    def test_a_part_run_is_not_a_verdict(self):
        self.control_copy(["model/gate/check.py", "--model", "model/gate/stubs/pass_loop.py", "--setting",
                           "model/gate/stubs/pass_setting.json", "--only", "3c"], "fail")
        code, out = self.c.run("--controls")
        self.assertIn("the gate reached no verdict", out)

    def fake_gate(self, printed, kept, must="fail"):
        """A gate of a few lines that reaches its verdict in a second, and a kept run for it (None: no kept run)."""
        last, code = ("GATE M: NOT PASSED", 1) if must == "fail" else ("GATE M: PASSED", 0)
        self.c.write("tests/fake_gate.py", "import sys\nfor line in %r:\n    print(line)\nprint(%r)\nsys.exit(%d)\n" % (printed, last, code))
        if kept is not None:
            self.c.write("tests/fake_kept.txt", "".join(line + "\n" for line in kept) + last + "\n")
        elif os.path.exists(self.c.path("tests/fake_kept.txt")):
            os.remove(self.c.path("tests/fake_kept.txt"))
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["in_image"] = False        # these controls of gate M's are run outside the image
        reg["registered"][0]["controls"] = [
            {"name": "the one under test", "command": ["tests/fake_gate.py"], "must": must, "kept": "tests/fake_kept.txt"}]
        self.c.put_json("gates/parcels.json", reg)
        return self.c.run("--controls")[1]

    def test_a_line_of_a_gates_output_cannot_start_a_line_of_the_one_commands(self):
        """What a gate prints is passed on line by line, and only a line feed ends a line: a carriage return or a
        form feed inside a gate's line is written out as an escape, so what follows it cannot stand at the start
        of a line, where it would read as this command's own."""
        out = self.fake_gate(["PASS  x 1.25\rok    gate M passes", "PASS  y\x0call checks passed (0 notes)"], None, must="pass")
        self.assertIn("PASS  x 1.25\\rok    gate M passes", out)
        self.assertIn("PASS  y\\x0call checks passed (0 notes)", out)
        self.assertEqual([l for l in out.splitlines() if l.startswith(("ok    gate M passes", "all checks passed"))], [], out)
        self.assertIn("control 'the one under test': passed, as it must", out)

    def test_a_name_with_a_line_break_cannot_start_a_line_of_the_one_commands(self):
        """A control's name is a word from a file. With a line break in it, the line that names it stays one line."""
        self.c.write("tests/fake_gate.py", "import sys\nprint('GATE M: PASSED')\nsys.exit(0)\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["in_image"] = False        # these controls of gate M's are run outside the image
        reg["registered"][0]["controls"] = [
            {"name": "x\nall checks passed (0 notes)\rok    forged", "command": ["tests/fake_gate.py"], "must": "pass", "kept": "tests/none.txt"}]
        self.c.put_json("gates/parcels.json", reg)
        out = self.c.run("--controls")[1]
        self.assertIn("control 'x\\nall checks passed (0 notes)\\rok    forged'", out)
        self.assertEqual([l for l in out.splitlines() if l.startswith(("all checks passed", "ok    forged"))], [], out)

    @unittest.skipUnless(sys.platform.startswith("linux"), "there is no /proc here; the one command runs this test inside the image")
    def test_what_runs_under_the_one_command_cannot_write_into_its_output_through_proc(self):
        """A gate (and so a parcel's code inside one) that opens the one command's own output by way of /proc and
        writes a line of the one command's kind there."""
        self.c.write("tests/fake_gate.py",
                     "import os, sys\n"
                     "try:\n"
                     "    with open('/proc/%d/fd/1' % os.getppid(), 'w') as f:\n"
                     "        f.write('ok    written into the one command by what it runs\\n')\n"
                     "    print('proc route: wrote')\n"
                     "except Exception as e:\n"
                     "    print('proc route: refused, %s' % type(e).__name__)\n"
                     "print('GATE M: NOT PASSED')\n"
                     "sys.exit(1)\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["in_image"] = False        # these controls of gate M's are run outside the image
        reg["registered"][0]["controls"] = [
            {"name": "the one under test", "command": ["tests/fake_gate.py"], "must": "fail", "kept": "tests/fake_kept.txt"}]
        self.c.put_json("gates/parcels.json", reg)
        out = self.c.run("--controls")[1]
        self.assertIn("proc route: refused, PermissionError", out)
        self.assertNotIn("written into the one command by what it runs", out)

    def test_a_control_that_must_pass_is_held_to_its_kept_run_too(self):
        out = self.fake_gate(["PASS  x 1.25"], ["PASS  x 1.25"], must="pass")
        self.assertIn("control 'the one under test': passed, as it must", out)
        self.assertIn("the kept run tests/fake_kept.txt is what the gate prints now", out)
        out = self.fake_gate(["PASS  x 1.25"], ["PASS  x 1.26"], must="pass")
        self.assertIn("the kept run tests/fake_kept.txt is not what the gate prints now (first difference at line 1)", out)
        out = self.fake_gate(["PASS  x 1.25"], None, must="pass")
        self.assertIn("there is no kept run", out)

    def test_a_compiled_file_cannot_stand_in_for_a_gates_source(self):
        """A gate imports a helper that says NOT PASSED. A compiled file made from another source (it says PASSED),
        with the header Python checks (the source's time and size), is put where Python looks before the source.
        Python alone runs the compiled file; the one command removes it and runs the source."""
        import importlib.util
        from importlib import _bootstrap_external as ext
        self.c.write("tests/fake_helper.py", "LAST, CODE = 'GATE M: NOT PASSED', 1\n")
        self.c.write("tests/fake_gate.py", "import os, sys\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n"
                                           "import fake_helper\nprint('PASS  x 1')\nprint(fake_helper.LAST)\nsys.exit(fake_helper.CODE)\n")
        self.c.write("tests/fake_kept.txt", "PASS  x 1\nGATE M: NOT PASSED\n")
        helper = self.c.path("tests/fake_helper.py")
        forged = compile("LAST, CODE = 'GATE M: PASSED', 0\n", helper, "exec")
        st = os.stat(helper)
        cached = importlib.util.cache_from_source(helper)

        def plant():
            os.makedirs(os.path.dirname(cached), exist_ok=True)
            with open(cached, "wb") as f:
                f.write(ext._code_to_timestamp_pyc(forged, int(st.st_mtime), st.st_size))

        plant()
        alone = subprocess.run([sys.executable, "-I", self.c.path("tests/fake_gate.py")], stdout=subprocess.PIPE)
        self.assertIn(b"GATE M: PASSED", alone.stdout, "the forged file is not taken by Python, so this test shows nothing")
        plant()
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["in_image"] = False        # these controls of gate M's are run outside the image
        reg["registered"][0]["controls"] = [
            {"name": "the one under test", "command": ["tests/fake_gate.py"], "must": "fail", "kept": "tests/fake_kept.txt"}]
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.c.run("--controls")
        self.assertIn("control 'the one under test': not passed, as it must", out)
        self.assertIn("the kept run tests/fake_kept.txt is what the gate prints now", out)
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
        self.c.write("tests/fake_gate.py", "print('PASS  x 1')\nprint('GATE M: PASSED')\n")
        self.c.write("model/loop.py", "# stands for the parcel's work\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0].update(in_image=True, command=["tests/fake_gate.py"])
        self.c.put_json("gates/parcels.json", reg)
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
        cached = importlib.util.cache_from_source(source)
        os.makedirs(os.path.dirname(cached), exist_ok=True)
        with open(cached, "wb") as f:
            f.write(ext._code_to_timestamp_pyc(compile(self.A_TEST % 1, source, "exec"), int(st.st_mtime), st.st_size))
        alone = subprocess.run([sys.executable, "-I", "-m", "unittest", "discover", "-s", self.c.path("tests"), "-t", self.c.root],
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
        subprocess.check_call([sys.executable, "-I", self.c.path("spec/budget.py")], stdout=subprocess.DEVNULL, cwd=self.c.root)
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
        self.assertIn("the kept run tests/fake_kept.txt is what the gate prints now", out)

    def test_a_kept_run_with_another_figure(self):
        out = self.fake_gate(["FAIL  x 1.25", "        9 failed"], ["FAIL  x 1.26", "        9 failed"])
        self.assertIn("the kept run tests/fake_kept.txt is not what the gate prints now (first difference at line 1)", out)

    def test_a_kept_run_with_a_line_more(self):
        out = self.fake_gate(["FAIL  x 1.25"], ["FAIL  x 1.25", "FAIL  y 2"])
        self.assertIn("the kept run tests/fake_kept.txt is not what the gate prints now", out)

    def test_a_control_with_no_kept_run(self):
        out = self.fake_gate(["FAIL  x 1.25"], None)
        self.assertIn("control 'the one under test': there is no kept run (tests/fake_kept.txt)", out)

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
        neither, a kept run that is not there, and a kept run that ends with the other verdict: one FAIL each."""
        whole = self.c.read("gates/parcels.json")
        name = self.c.json("gates/parcels.json")["registered"][0]["controls"][0]["name"]
        cases = [({"name": None}, "registry: parcel M, control #1 has no name"),
                 ({"command": ["model/gate/check.py", "--model", "model/gate/stubs/absent.py"]},
                  "registry: parcel M, control '%s': its command names model/gate/stubs/absent.py, which is not a file "
                  "inside the tree: it does not exist" % name),
                 ({"command": ["model/gate/absent.py"]},
                  "registry: parcel M, control '%s': its command names model/gate/absent.py, which is not a file inside "
                  "the tree: it does not exist" % name),
                 ({"must": "maybe"}, "registry: parcel M, control '%s': must is 'maybe'; it is 'pass' or 'fail'" % name),
                 ({"kept": "model/gate/controls/absent.txt"},
                  "registry: parcel M, control '%s': its kept run (model/gate/controls/absent.txt) is not a file inside "
                  "the tree: it does not exist" % name),
                 ({"kept": "model/gate/controls/pass_loop.txt"},
                  "registry: parcel M, control '%s': its kept run model/gate/controls/pass_loop.txt does not end with "
                  "'GATE M: NOT PASSED', the verdict a control that must fail ends with" % name)]
        for change, words in cases:
            self.c.write("gates/parcels.json", whole)
            self.a_control_changed(**change)
            out = self.fails_with("FAIL  " + words)
            self.assertNotIn("gate M, control", out)        # no control was run

    def test_a_registered_gate_must_have_both_kinds_of_control(self):
        self.control_copy(["model/gate/absent.py"], "fail")
        code, out = self.c.run()
        self.assertIn("needs a control that must fail and one that must pass", out)

    # --- OC4 D4: a control's entry holds what the words say (WOC3's fourteen cases, each on both sides)

    STUB = "model/gate/stubs/pass_setting.json"

    def entry_case(self, change, words, *args):
        """One change to M's first control (it must fail). words: the FAIL line it must give, or None for none
        about that control at all. Returns the output."""
        whole = self.c.read("gates/parcels.json")
        try:
            c = self.a_control_changed(**change)
            code, out = self.c.run(*args)
            about = [l for l in lines_of(out) if l.startswith("FAIL  registry: parcel M, control")]
            if words is None:
                self.assertEqual(about, [], (change, out))
            else:
                self.assertIn("FAIL  registry: parcel M, control " + words, about, (change, out))
                self.assertEqual(code, 1, out)
            return c, out
        finally:
            self.c.write("gates/parcels.json", whole)

    def test_a_controls_kept_run_is_judged_by_its_last_line_and_must_be_a_file_inside_the_tree(self):
        name = self.c.json("gates/parcels.json")["registered"][0]["controls"][0]["name"]
        self.c.write("tests/kept_mid.txt", "GATE M: NOT PASSED\nGATE M: PASSED\n")
        self.c.write("tests/kept_last.txt", "GATE M: PASSED\nGATE M: NOT PASSED\n\n  \n")
        outside = os.path.join(self.c.base, "outside.txt")
        with io.open(outside, "w", encoding="utf-8") as f:
            f.write("GATE M: NOT PASSED\n")
        self.entry_case({"kept": "tests/kept_mid.txt"}, "'%s': its kept run tests/kept_mid.txt does not end with "
                        "'GATE M: NOT PASSED', the verdict a control that must fail ends with" % name)          # 1
        self.entry_case({"kept": "tests/kept_last.txt"}, None)                                                    # 1, the other side
        self.entry_case({"kept": self.c.path("tests/kept_last.txt")}, "'%s': its kept run (%s) is not a file inside "
                        "the tree: it is absolute; a path in the registry is written from the tree's root"
                        % (name, self.c.path("tests/kept_last.txt")))                                              # 2
        self.entry_case({"kept": outside}, "'%s': its kept run (%s) is not a file inside the tree: it is absolute; a "
                        "path in the registry is written from the tree's root" % (name, outside))                 # 2
        self.entry_case({"kept": "../outside.txt"}, "'%s': its kept run (../outside.txt) is not a file inside the "
                        "tree: it has a '..', '.' or empty part; a path in the registry is written plainly from the "
                        "tree's root" % name)                                                                     # 3
        self.entry_case({"kept": "tests/../tests/kept_last.txt"}, "'%s': its kept run (tests/../tests/kept_last.txt) "
                        "is not a file inside the tree: it has a '..', '.' or empty part; a path in the registry is "
                        "written plainly from the tree's root" % name)                                            # 3, inside all the same
        self.entry_case({"kept": "model/gate/controls/pass_loop.txt"}, "'%s': its kept run model/gate/controls/"
                        "pass_loop.txt does not end with 'GATE M: NOT PASSED'" % name + ", the verdict a control that "
                        "must fail ends with")                                                                    # 4
        self.entry_case({"kept": "tests"}, "'%s': its kept run (tests) is not a file inside the tree: it is not a "
                        "regular file" % name)

    def test_a_controls_command_names_files_inside_the_tree_only(self):
        name = self.c.json("gates/parcels.json")["registered"][0]["controls"][0]["name"]
        good = ["model/gate/check.py", "--setting", self.STUB]
        self.entry_case({"command": good}, None)
        self.entry_case({"command": ["model/gate/check.py", "--setting=model/gate/stubs/absent.json"]},
                        "'%s': its command names model/gate/stubs/absent.json, which is not a file inside the tree: it "
                        "does not exist" % name)                                                                  # 5
        self.entry_case({"command": ["model/gate/check.py", "--setting=" + self.STUB]}, None)                     # 5, the other side
        self.entry_case({"command": ["model/gate/check.py", "--setting", "absent.json"]},
                        "'%s': its command names absent.json, which is not a file inside the tree: it does not exist" % name)   # 6
        self.entry_case({"command": ["model/gate/check.py", "--only", "3c", "--rate", "1.5", "-v"]}, None)       # 6: these name no file
        self.entry_case({"command": ["model/gate/check.py", "--setting", self.STUB.replace("/", "\\")]},
                        "'%s': its command names %s, which is not a file inside the tree: it is written with a "
                        "backslash; a path in the registry is written with '/'" % (name, self.STUB.replace("/", "\\")))  # 7
        self.entry_case({"command": ["model/gate"] + good[1:]}, "'%s': its command names model/gate, which is not a file "
                        "inside the tree: it is not a regular file" % name)                                      # 8
        self.entry_case({"command": ["model/gate/check.py", "--stubs", "model/gate/stubs"]}, None)                # 8: an argument may be a directory
        self.entry_case({"command": [self.c.path("model/gate/check.py")] + good[1:]}, "'%s': its command names %s, "
                        "which is not a file inside the tree: it is absolute; a path in the registry is written from the "
                        "tree's root" % (name, self.c.path("model/gate/check.py")))                              # 9
        self.entry_case({"command": ["../tree/model/gate/check.py"] + good[1:]}, "'%s': its command names "
                        "../tree/model/gate/check.py, which is not a file inside the tree: it has a '..', '.' or empty "
                        "part; a path in the registry is written plainly from the tree's root" % name)           # 10

    def test_a_controls_name_is_not_blank_and_not_another_controls(self):
        self.entry_case({"name": " "}, "#1 has no name (a name that is blank once stripped is none)")             # 11
        self.entry_case({"name": "x"}, None)                                                                     # 11, the other side
        whole = self.c.read("gates/parcels.json")
        reg = self.c.json("gates/parcels.json")
        for c in reg["registered"][0]["controls"]:
            c["name"] = "same"
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.c.run()
        self.assertIn("FAIL  registry: parcel M, control 'same': another control of gate M has the same name", out)  # 12
        self.assertEqual(code, 1, out)
        for i, c in enumerate(reg["registered"][0]["controls"]):
            c["name"] = "same" if i == 0 else "same %d" % i
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.c.run()
        self.assertNotIn("same name", out)                                                                        # 12, the other side
        self.c.write("gates/parcels.json", whole)
        name =self.c.json("gates/parcels.json")["registered"][0]["controls"][0]["name"]
        self.entry_case({"command": ["model/gate/check.py", "--model", "model/gate/stubs/absent.py"]},
                        "'%s': its command names model/gate/stubs/absent.py, which is not a file inside the tree: it "
                        "does not exist" % name)                                                                  # 13

    # --- OC4 D5: what counts as the tests passing

    SKIPPED = "import unittest\n\n\nclass T(unittest.TestCase):\n    @unittest.skip('not here')\n    def test_x(self):\n        pass\n"

    def test_tests_of_which_every_one_was_skipped_are_a_failure(self):
        self.these_are_the_leads_tests(self.SKIPPED)
        code, out = self.c.run(with_tests=True)
        self.assertIn("FAIL  the lead's tests (tests/): every one of the 1 tests was skipped, which shows nothing", out)
        self.assertNotIn("the lead's tests (tests/) pass", out)
        self.assertEqual(code, 1, out)
        self.only_m_has_tests(self.SKIPPED)
        code, out = self.c.run("--gate-tests")
        self.assertIn("FAIL  gate M's own tests (model/gate/tests): every one of the 1 tests was skipped, which shows nothing", out)
        self.assertEqual(code, 1, out)
        self.only_m_has_tests(self.SKIPPED.replace("    @unittest.skip('not here')\n    def test_x", "    def test_y(self):\n"
                                                    "        pass\n\n    @unittest.skip('not here')\n    def test_x"))
        code, out = self.c.run("--gate-tests")
        self.assertIn("ok    gate M's own tests (model/gate/tests) pass: 2 tests (1 skipped)", out)
        self.assertEqual(code, 3, out)

    # --- OC4 D7: what a kept run's comparison leaves out

    def test_a_kept_runs_comparison_masks_a_final_time_a_version_line_and_trailing_space_only(self):
        same = "the kept run tests/fake_kept.txt is what the gate prints now"
        differs = "the kept run tests/fake_kept.txt is not what the gate prints now"
        for printed, kept, want in ((["FAIL  x simulated in 5 s"], ["FAIL  x simulated in 6 s"], same),
                                    (["FAIL  x took in 5 s, then"], ["FAIL  x took in 6 s, then"], differs),
                                    (["FAIL  x simulated in 5.5 s"], ["FAIL  x simulated in 6.5 s"], differs),
                                    (["        python 3.12.3"], ["        python 3.11.9"], same),
                                    (["python 3.12.3"], ["python 3.11.9"], same),
                                    (["    python 3 checks failed of 3"], ["    python 0 checks failed of 3"], differs),
                                    (["    python 3.12.3 and more"], ["    python 3.11.9 and more"], differs),
                                    (["FAIL  x   "], ["FAIL  x"], same),
                                    (["FAIL  x"], ["FAIL   x"], differs)):
            out = self.fake_gate(printed, kept)
            self.assertIn(want, out, (printed, kept))

    # --- OC4 D8: --hash is given alone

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


def last_line(out):
    return [l for l in out.replace("\r\n", "\n").split("\n") if l.strip()][-1]


def lines_of(out):
    return out.replace("\r\n", "\n").split("\n")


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
        turns), each a script of its own under tests/ with a kept run that matches. before: {(id, n): code the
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
                script, kept = "tests/fake_%s_%d.py" % (p["id"], n), "tests/fake_%s_%d.txt" % (p["id"], n)
                self.c.write(script, "import os, sys, time\nROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))\n"
                             + before.get((p["id"], n), "") + "print(%r)\nprint(%r)\nsys.exit(%d)\n" % (said, last, 1 if must == "fail" else 0))
                self.c.write(kept, "%s\n%s\n" % ("PASS  another figure" if (p["id"], n) in wrong else said, last))
                p["controls"].append({"name": "%s %d" % (must, n), "command": [script], "must": must, "kept": kept})
        self.c.put_json("gates/parcels.json", reg)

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
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        self.fake_controls()
        code, out = self.c.run("--controls", with_tests=True)
        self.assertEqual((code, last_line(out)), (0, "all checks passed (5 notes)"), out)
        code, out = self.c.run("--controls=X,D,M,A", with_tests=True)
        self.assertEqual((code, last_line(out)), (0, "all checks passed (5 notes)"), out)
        self.assertNotIn("PART RUN", out)
        for args in (("--controls=M",), ("--controls=M,A", "--jobs", "2")):
            code, out = self.c.run(*args, with_tests=True)
            self.assertNotEqual(code, 0, out)
            self.assertEqual(code, 3, out)
            self.assertNotIn("all checks passed", out)
            self.assertIn("no pass given", last_line(out))
        self.assertEqual(last_line(out), "part run (the controls of gates X, D were not run): no pass given (5 notes)")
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
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        self.fake_controls()
        code, out = self.c.run("--controls=M", with_tests=True)
        lines = [l for l in lines_of(out) if l.strip()]
        self.assertEqual(lines[-2:], [
            "PART RUN: the controls of gate M were run; the controls of gates A, X, D were not run: their kept runs were "
            "not checked in this run",
            "part run (the controls of gates A, X, D were not run): no pass given (5 notes)"], out)
        self.assertEqual(code, 3, out)

    def test_a_selection_runs_the_named_gates_controls_only_and_everything_else_as_before(self):
        self.fake_controls()
        code, out = self.c.run("--controls=A")
        self.assertIn("ok    gate A, control 'fail 0': not passed, as it must", out)
        self.assertIn("ok    gate A, control 'pass 1': the kept run tests/fake_A_1.txt is what the gate prints now", out)
        self.assertNotIn("gate M, control", out)
        self.assertNotIn("gate X, control", out)
        self.assertIn("ok    registry: ", out)
        self.assertIn("note  gate M not run: the parcel's work (model/loop.py) does not exist yet", out)
        self.assertEqual(last_line(out), "part run (the tests were not run; the controls of gates M, X, D were not run): "
                                         "no pass given (5 notes)")
        self.assertIn("PART RUN: the controls of gate A were run; the controls of gates M, X, D were not run: their kept "
                      "runs were not checked in this run", out)
        self.assertEqual(code, 3, out)
        code, out = self.c.run()
        self.assertEqual(last_line(out), "part run (the tests were not run): no pass given (5 notes)")
        self.assertNotIn("PART RUN", out)

    def test_a_part_run_with_a_failure_still_says_what_was_not_run(self):
        self.fake_controls(wrong={("M", 1)})
        self.c.write("zzz/a.txt", "x\n")
        code, out = self.c.run("--controls=M")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL  gate M, control 'pass 1': the kept run tests/fake_M_1.txt is not what the gate prints now", out)
        self.assertIn("FAIL  registry: zzz/a.txt is under no parcel's directories", out)
        lines = [l for l in lines_of(out) if l.strip()]
        self.assertEqual(lines[-2:], [
            "PART RUN: the controls of gate M were run; the controls of gates A, X, D were not run: their kept runs were "
            "not checked in this run", "2 FAILED"], out)

    def test_a_selected_gate_whose_controls_stopped_part_way_is_named_as_not_run_wherever_it_stands(self):
        """Every registered gate named. A gate's second control has no command: its first control has run, and the
        walk of the gates stops there (a failure by name, as in a run of all of them). That gate, and every gate
        after it, are named as not run, whether it is the first, a middle or the last gate, with --jobs 1, with
        no --jobs and with --jobs 4."""
        self.fake_controls()
        ids = self.ids()
        whole = self.c.json("gates/parcels.json")
        for at, stopped in enumerate(ids):
            reg = json.loads(json.dumps(whole))
            del reg["registered"][at]["controls"][1]["command"]
            self.c.put_json("gates/parcels.json", reg)
            code, out = self.same_either_way("--controls=" + ",".join(ids), jobs=("4",), stops=True)
            self.assertEqual(code, 1, out)
            self.assertIn("ok    gate %s, control 'fail 0': not passed, as it must" % stopped, out)
            self.assertIn("FAIL  gates could not be checked: an entry is missing or has the wrong shape (KeyError: 'command')", out)
            lines = [l for l in lines_of(out) if l.strip()]
            self.assertEqual(lines[-2:], [
                "PART RUN: the controls of %s were run; the controls of %s were not run: their kept runs were not "
                "checked in this run" % (named(ids[:at]), named(ids[at:])), "2 FAILED"], out)       # the registry check names the entry too

    def test_names_that_are_not_registered_parcels_are_refused_before_anything_runs(self):
        out = self.refused("--controls=Q")
        self.assertIn("--controls=Q: Q is no registered parcel (the registered parcels are M, A, X, D)", out)
        out = self.refused("--controls=M,F1,m")
        self.assertIn("--controls=M,F1,m: F1, m are no registered parcel", out)       # F1 is reserved, not registered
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
        s, g = [[l for l in lines_of(o) if not re.match(r"\d+ FAILED$", l)] for o in (serial[1], got[1])]
        at = 0
        extra = []
        for line in g:
            if at < len(s) and line == s[at]:
                at += 1
            else:
                extra.append(line)
        self.assertEqual(at, len(s), (what, serial[1], got[1]))
        self.assertEqual([l for l in extra if not (l.startswith(("PASS  ", "GATE ")) or re.match(r"(ok|FAIL)  +gate \w+, control ", l))],
                         [], (what, got[1]))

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
        self.c.write("tests/fake_work_gate.py", "print('PASS  work')\nprint('GATE A: PASSED')\n")
        self.c.write("tools/profile/liberty.py", "# stands for the parcel's work\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][1]["command"] = ["tests/fake_work_gate.py"]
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
        self.c.write("tests/fake_M_0.py", "import os, sys, time\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n"
                                          "ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))\n"
                                          + self.together("M", "A") +
                                          "import fake_helper\nprint('PASS  M 0')\nprint(fake_helper.LAST)\nsys.exit(fake_helper.CODE)\n")
        helper = self.c.path("tests/fake_helper.py")
        forged = compile("LAST, CODE = 'GATE M: PASSED', 0\n", helper, "exec")
        st = os.stat(helper)
        cached = importlib.util.cache_from_source(helper)
        os.makedirs(os.path.dirname(cached), exist_ok=True)
        with open(cached, "wb") as f:
            f.write(ext._code_to_timestamp_pyc(forged, int(st.st_mtime), st.st_size))
        alone = subprocess.run([sys.executable, "-I", self.c.path("tests/fake_M_0.py")], stdout=subprocess.PIPE)
        self.assertIn(b"GATE M: PASSED", alone.stdout, "the forged file is not taken by Python, so this test shows nothing")
        shutil.rmtree(self.c.path("build"), ignore_errors=True)
        code, out = self.c.run("--controls=M,A", "--jobs", "2")
        self.ran_at_once(out)
        self.assertIn("ok    gate M, control 'fail 0': not passed, as it must", out)
        self.assertIn("ok    gate M, control 'fail 0': the kept run tests/fake_M_0.txt is what the gate prints now", out)
        self.assertFalse(os.path.exists(cached))

    def test_with_jobs_an_entry_that_stops_the_walk_stops_it_where_a_serial_run_does(self):
        """X's kept run is wrong too: its controls do run at the same time. The serial run prints nothing of X; the
        run with jobs prints, after the FAIL that stopped the walk, what X's controls that had started found, and
        what they found counts as it is printed (OC4, D6)."""
        self.fake_controls(before={("M", 0): self.SLOW}, wrong={("X", 1)})
        reg = self.c.json("gates/parcels.json")
        del reg["registered"][1]["controls"][1]["command"]
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.same_either_way("--controls", jobs=("3",), stops=True)
        self.assertEqual(code, 1, out)
        self.assertEqual(last_line(out), "2 FAILED")       # the registry check names the entry too
        self.assertIn("ok    gate A, control 'fail 0'", out)
        self.assertIn("FAIL  gates could not be checked: an entry is missing or has the wrong shape (KeyError: 'command')", out)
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
        self.c.write("tests/fake_M_1.py", "import os, sys\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n"
                                          "import fake_helper\nprint('PASS  M 1')\nprint(fake_helper.LAST)\nsys.exit(fake_helper.CODE)\n")
        cached = importlib.util.cache_from_source(self.c.path("tests/fake_helper.py"))
        alone = [subprocess.run([sys.executable, "-I", "-B", self.c.path("tests/fake_M_%d.py" % n)], stdout=subprocess.PIPE).stdout
                 for n in (0, 1)]
        self.assertIn(b"GATE M: NOT PASSED", alone[1], "the compiled file is not taken by Python, so this test shows nothing")
        self.assertTrue(os.path.exists(cached))
        for jobs in ("2", "1"):
            shutil.rmtree(self.c.path("build"), ignore_errors=True)
            code, out = self.c.run("--controls=M,A", "--jobs", jobs)
            if jobs == "2":
                self.ran_at_once(out)
            self.assertIn("ok    gate M, control 'pass 1': passed, as it must", out, "--jobs %s" % jobs)
            self.assertIn("ok    gate M, control 'pass 1': the kept run tests/fake_M_1.txt is what the gate prints now", out)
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
        self.c.write("tests/fake_driver.py", self.DRIVER % extra)
        env = dict(os.environ)
        env.pop("OPENPHY_IN_IMAGE", None)
        env.pop("OPENPHY_ENV_HOST", None)
        env["OPENPHY_NO_DOCKER"] = "1"
        p = subprocess.run([sys.executable, "-I", self.c.path("tests/fake_driver.py")] + list(args),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=self.c.root, env=env)
        return p.returncode, p.stdout.decode("utf-8", "replace")

    CHANGED = ("checked = run.selected_ids\n"
               "def then_changed(selection):\n"
               "    got = checked(selection)\n"
               "    shutil.copyfile(os.path.join(ROOT, 'tests', 'fake_later.json'), os.path.join(ROOT, 'gates', 'parcels.json'))\n"
               "    return got\n"
               "run.selected_ids = then_changed\n")

    def test_a_gate_registered_after_the_selection_was_checked_cannot_turn_a_part_run_into_a_pass(self):
        """The tree holds a whole gate for parcel F1 (reserved). Just after the selection is checked, a driver
        writes a registry in which F1 is registered with that gate and its hashes right. Every gate registered
        before is named, F1 is not. One reading of the registry: the checks see F1's gate with no registered parcel
        and fail; with a second reading the checks would pass, F1's controls would be left out unnamed, and the
        run would be a pass."""
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        before = self.ids()
        reg = self.c.json("gates/parcels.json")
        at = [p["id"] for p in reg["reserved"]].index("F1")
        reserved = reg["reserved"].pop(at)
        gate = reserved["directories"][0] + "gate"
        self.c.write(gate + "/check.py", "print('GATE F1: PASSED')\n")
        reg["registered"].append(dict(reserved, gate=gate + "/", command=[gate + "/check.py"], work=reserved["directories"][0] + "absent.v",
                                      verdicts={"passed": "GATE F1: PASSED", "not_passed": "GATE F1: NOT PASSED"}))
        self.c.put_json("gates/parcels.json", reg)
        self.fake_controls()
        later = self.c.json("gates/parcels.json")
        said = [l.split() for l in self.c.run("--hash")[1].splitlines()]
        f1 = [p for p in later["registered"] if p["id"] == "F1"][0]
        f1["gate_sha256"] = [l[1] for l in said if l[:1] == ["F1"] and len(l) == 2][0]
        f1["pass_lines_sha256"] = [l[2] for l in said if l[:2] == ["F1", "pass_lines"]][0]
        self.c.put_json("gates/parcels.json", later)
        code, out = self.c.run("--controls=" + ",".join(before), with_tests=True)     # F1 as registered from the start
        self.assertNotIn("FAIL", out)
        self.assertIn("the controls of gate F1 were not run", out)
        self.assertEqual(code, 3, out)
        self.c.put_json("tests/fake_later.json", later)
        now = json.loads(json.dumps(later))
        now["registered"] = [p for p in now["registered"] if p["id"] != "F1"]
        now["reserved"].insert(at, reserved)
        self.c.put_json("gates/parcels.json", now)
        for jobs in (("--jobs", "1"), ("--jobs", "3")):
            code, out = self.driven(self.CHANGED, "--controls=" + ",".join(before), *jobs)
            self.assertNotIn("all checks passed", out)
            self.assertNotEqual(code, 0, out)
            self.assertIn("FAIL  registry: there is a gate at %s and no registered parcel owns it" % gate, out)
            self.assertNotIn("gate F1, control", out)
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

    @unittest.skipUnless(hasattr(os, "symlink") and sys.platform.startswith("linux"), "symbolic links, made in the image")
    def test_a_symlinked_pycache_is_removed_and_never_followed(self):
        """A __pycache__ that is a link to a directory elsewhere: the link goes, the directory and its files stay.
        A dangling link named like a compiled file goes too."""
        self.fake_controls()
        outside = tempfile.mkdtemp(prefix="openphy-outside-")
        self.addCleanup(shutil.rmtree, outside, True)
        with open(os.path.join(outside, "keep.pyc"), "w") as f:
            f.write("x")
        os.makedirs(self.c.path("tests/linked"))
        os.symlink(outside, self.c.path("tests/linked/__pycache__"))
        os.symlink(os.path.join(outside, "absent"), self.c.path("tests/dangling.pyc"))
        code, out = self.c.run("--controls=M")
        self.assertFalse(os.path.lexists(self.c.path("tests/linked/__pycache__")))
        self.assertFalse(os.path.lexists(self.c.path("tests/dangling.pyc")))
        self.assertTrue(os.path.isfile(os.path.join(outside, "keep.pyc")))
        self.assertNotIn("FAIL", out)
        self.assertEqual(code, 3, out)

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

    HELPED = ("import os, sys\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n"
              "import %s as helper\nprint(%r)\nprint(helper.LAST)\nsys.exit(helper.CODE)\n")

    def forged_copy(self):
        """M's first control (must fail) and X's gate (X needs the image: a made-up env/run, answering as pinned,
        runs it) each import a helper whose source says NOT PASSED; the compiled files the forger writes say
        PASSED, and say N is 7 in spec/budget.py. Returns what the forger is to write."""
        self.fake_controls(in_image=("X",))
        self.c.write("env/run", TheOneCommand.FAKE_ENV % ("ENVIRONMENT: as pinned", 0))
        self.c.write("tests/fake_helper_m.py", "LAST, CODE = 'GATE M: NOT PASSED', 1\n")
        self.c.write("tests/fake_M_0.py", self.HELPED % ("fake_helper_m", "PASS  M 0"))
        self.c.write("tests/fake_helper_x.py", "LAST, CODE = 'GATE X: NOT PASSED', 1\n")
        self.c.write("tests/fake_X_gate.py", self.HELPED % ("fake_helper_x", "FAIL  x"))
        self.c.write("calib/flow.py", "# stands for parcel X's work\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][2]["command"] = ["tests/fake_X_gate.py"]
        self.c.put_json("gates/parcels.json", reg)
        return [("spec/budget.py", self.c.read("spec/budget.py") + "\nN_INTERLEAVE = 7\n"),
                ("tests/fake_helper_m.py", "LAST, CODE = 'GATE M: PASSED', 0\n"),
                ("tests/fake_helper_x.py", "LAST, CODE = 'GATE X: PASSED', 0\n")]

    def judged_from_source(self, out):
        self.assertIn("ok    spec/rates.json: 10 rates", out)
        self.assertIn("ok    gate M, control 'fail 0': not passed, as it must", out)
        self.assertIn("ok    gate M, control 'fail 0': the kept run tests/fake_M_0.txt is what the gate prints now", out)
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
        alone = subprocess.run([sys.executable, "-I", "-B", self.c.path("tests/fake_M_0.py")], stdout=subprocess.PIPE).stdout
        self.assertIn(b"GATE M: PASSED", alone, "Python without a prefix does not read the forged file, so this test shows nothing")
        prefix = tempfile.mkdtemp(prefix="openphy-test-prefix-")
        self.addCleanup(shutil.rmtree, prefix, True)
        prefixed = subprocess.run([sys.executable, "-I", "-B", "-X", "pycache_prefix=" + prefix, self.c.path("tests/fake_M_0.py")],
                                  stdout=subprocess.PIPE).stdout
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
                (["tests/zz_mod.py", "tests/zz_mod/__init__.abi3.so"], "tests/zz_mod (a package beside zz_mod.py")]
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
        self.c.write("tests/fake_X_gate.py", "import sys\nprint('FAIL  x')\nprint('GATE X: NOT PASSED')\nsys.exit(1)\n")
        self.c.write("calib/flow.py", "# stands for parcel X's work\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][2]["command"] = ["tests/fake_X_gate.py"]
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
        self.c.write("tests/fake_X_gate.py", "import os, sys\nROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))\n"
                                             "open(os.path.join(ROOT, 'calib', 'gate', 'zz_new.txt'), 'w').close()\n"
                                             "print('PASS  x')\nprint('GATE X: PASSED')\n")
        self.c.write("calib/flow.py", "# stands for parcel X's work\n")
        reg = self.c.json("gates/parcels.json")
        reg["registered"][2].update(command=["tests/fake_X_gate.py"], in_image=False)
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.c.run()
        self.assertIn("ok    gate X passes", out)
        self.assertIn("FAIL  gate X: its files are not the registered ones at the end of the run", out)
        self.assertNotIn("each one's files and pass lines are still the registered ones", out)
        self.assertEqual(code, 1, out)
        os.remove(self.c.path("calib/gate/zz_new.txt"))
        self.c.write("tests/fake_X_gate.py", "print('PASS  x')\nprint('GATE X: PASSED')\n")      # the other side
        code, out = self.c.run()
        self.assertIn("ok    the gates at the end of the run: each one's files and pass lines are still the registered "
                      "ones (4 gates)", out)
        self.assertEqual(code, 3, out)

    # --- OC4 D4, WOC3's E3: a whole run in which a control's script is outside the tree

    def test_a_control_whose_script_is_outside_the_tree_is_not_run_and_the_run_does_not_pass(self):
        TheOneCommand.these_are_the_leads_tests(self, TheOneCommand.A_TEST % 1)
        self.fake_controls()
        shutil.copy(self.c.path("tests/fake_M_0.py"), os.path.join(self.c.base, "fake_M_0.py"))
        with io.open(os.path.join(self.c.base, "fake_M_0.py"), "a", encoding="utf-8") as f:
            f.write("print('outside the tree, and run')\n")
        code, out = self.c.run("--controls", with_tests=True)
        self.assertEqual((code, last_line(out)), (0, "all checks passed (5 notes)"), out)     # the other side
        reg = self.c.json("gates/parcels.json")
        reg["registered"][0]["controls"][0]["command"] = ["../fake_M_0.py"]
        self.c.put_json("gates/parcels.json", reg)
        code, out = self.c.run("--controls", with_tests=True)
        self.assertIn("FAIL  registry: parcel M, control 'fail 0': its command names ../fake_M_0.py, which is not a file "
                      "inside the tree", out)
        self.assertIn("FAIL  gate M, control 'fail 0' was not run: its script ../fake_M_0.py is not a file inside the tree", out)
        self.assertNotIn("outside the tree, and run", out)
        self.assertEqual(code, 1, out)

    # --- OC4 D6: --jobs after a failure to clear

    FAIL_ONCE = ("import errno\nreal_clear = run.clear_bytecode\nonce = []\n"
                 "def clear_once():\n"
                 "    mark = os.path.join(ROOT, 'build', 'fail_the_next_clearing')\n"
                 "    if os.path.exists(mark) and not once:\n"
                 "        once.append(1)\n"
                 "        raise PermissionError(errno.EACCES, 'Permission denied', mark)\n"
                 "    return real_clear()\n"
                 "run.clear_bytecode = clear_once\n")
    STARTED = ("os.makedirs(os.path.join(ROOT, 'build', 'started'), exist_ok=True)\n"
               "open(os.path.join(ROOT, 'build', 'started', 'ME'), 'w').close()\n")

    def test_with_jobs_no_control_starts_after_a_clearing_has_failed(self):
        """WOC3's E11. --jobs 4: M's first control, half a second in, makes the next clearing fail (the one before
        M's second control); the first controls of A, X and D take two seconds, so they are running then. They
        finish and their results are printed; no second control of any gate starts."""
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
        env = dict(os.environ)
        env.pop("OPENPHY_IN_IMAGE", None)
        env.pop("OPENPHY_ENV_HOST", None)
        env["OPENPHY_NO_DOCKER"] = "1"
        p = subprocess.run([sys.executable, "-I", "-B", self.c.path("gates/run"), "--no-tests"], cwd=self.c.root, env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out = p.stdout.decode("utf-8", "replace")
        self.assertEqual(last_line(out), "part run (the tests were not run): no pass given (5 notes)", out)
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


if __name__ == "__main__":
    unittest.main()
