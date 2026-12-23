"""What the generator cannot do it refuses by name, writes no answer and ends with 1; and the program as it is run."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from common import KITS, ROOT, Checks, Netlist, answered, ask, drawn, notes, reference
from reference import generator, kitbook


class Requests(Checks, unittest.TestCase):
    def test_members(self):
        self.refused(["no-such", "no such member"], ["no-such"])
        self.refused(["sky-k-idn", "corner", "hot"], {"sky-k-idn": ["hot"]})
        self.refused(["sky-k-idn", "corners"], {"sky-k-idn": []})
        self.refused(["sky-k-idn", "corners"], {"sky-k-idn": "typical"})

    def test_members_of_another_builder(self):
        others = [r["id"] for r in reference()["members"] if r["built_by"] != "R"]
        self.assertEqual(sorted(others), ["gf-k-plate", "gf-k-wire", "gf-s-ring"])
        for m in others:
            self.refused([m, "built by X"], [m])

    def test_drawn_words(self):
        good = drawn("sky130A", "nmos", 1, 0.5)
        for key, value, words in (("kit", "sky130B", ["sky130B", "sky130A"]), ("kind", "nfet", ["nfet", "nmos"]), ("kind", "resistor", ["resistor", "nmos"]),
                                  ("corner", "hot", ["hot"]), ("corner", "tt", ["tt"]), ("kit", 7, ["kit"])):
            self.refused(["mine"] + words, drawn=[dict(good, **{key: value})])

    def test_drawn_numbers(self):
        good = drawn("ihp-sg13g2", "pmos", 1, 0.5)
        for key in ("w_um", "l_um", "vgs_v", "vds_v", "vbs_v", "temperature_c"):
            for value in ("1", None, True, float("nan"), float("inf")):
                self.refused(["mine", key], drawn=[dict(good, **{key: value})])
        self.refused(["mine", "W -1 um"], drawn=[dict(good, w_um=-1)])
        self.refused(["mine", "L 0 um"], drawn=[dict(good, l_um=0)])

    def test_drawn_keys(self):
        good = drawn("gf180mcuD", "nmos", 1, 0.5)
        for key in good:
            less = {k: v for k, v in good.items() if k != key}
            self.refused("name" if key == "name" else key, drawn=[less])
        self.refused(["mine", "fingers"], drawn=[dict(good, fingers=4)])
        self.refused("twice", drawn=[good, dict(good)])
        self.refused("name", drawn=[dict(good, name="a\nVx d 0 DC 1")])

    def test_pairs(self):
        for pairs in ({}, {"gf-s-match": {}}, {"gf-s-match": {"copies": 0}}, {"gf-s-match": {"copies": 2.5}}, {"gf-s-match": {"copies": True}}):
            with self.assertRaises(kitbook.Refused) as caught:
                generator.answer({"members": {"gf-s-match": ["typical"]}, "pairs": pairs}, reference())
            self.assertIn("gf-s-match", str(caught.exception))
        with self.assertRaises(kitbook.Refused) as caught:
            generator.answer({"members": {}, "pairs": {"gf-s-match": {"copies": 2}}}, reference())
        self.assertIn("does not ask for it", str(caught.exception))

    def test_what_else_the_pairs_hold(self):
        """An unknown key beside the count, and a count for a member that is no pair."""
        for member, pairs, words in (("gf-s-match", {"gf-s-match": {"copies": 2, "seed": 1}}, "nothing else"), ("gf-s-match", {"gf-s-match": 2}, "nothing else"),
                                     ("sky-k-idn", {"sky-k-idn": {"copies": 2}}, "no pair")):
            with self.assertRaises(kitbook.Refused) as caught:
                generator.answer({"members": {member: ["typical"]}, "pairs": pairs}, reference())
            self.assertIn(member, str(caught.exception))
            self.assertIn(words, str(caught.exception))

    def test_drawn_alone_reads_no_row(self):
        """A row without one of its words refuses a request that asks for a member, and not one of drawn devices alone."""
        rows = reference()
        del [r for r in rows["members"] if r["id"] == "gf-k-plate"][0]["made"]
        ask(drawn=[drawn("sky130A", "nmos", 1, 0.5)], rows=rows)
        self.refused(["gf-k-plate", "gives no made"], ["sky-k-idn"], rows=rows)

    def test_unknown_part_of_a_request(self):
        with self.assertRaises(kitbook.Refused):
            generator.answer({"members": {}, "drawn": [], "sizes": []}, reference())

    def test_every_refusal_is_named(self):
        with self.assertRaises(kitbook.Refused) as caught:
            answered(["no-such", "sky-k-idn", "gf-k-wire"], [drawn("no-kit", "nmos", 1, 1, name="first"), drawn("sky130A", "nmos", 0.1, 1, name="second")])
        lines = str(caught.exception).split("\n")
        self.assertEqual([x.split(":")[0] for x in lines], ["no-such", "gf-k-wire", "first", "second"])


class KitFiles(Checks, unittest.TestCase):
    """The kit's figures come from its files: a changed file changes the answer or is refused."""

    def kit(self, name, path, old, new, count=1):
        kit = kitbook.Kit(name)
        text = kit.text(path)
        self.assertEqual(text.count(old), count, "%s in %s" % (old, path))
        kit._text[path] = text.replace(old, new)
        return lambda _: kit

    def test_scale(self):
        book = kitbook.BOOK["sky130A"]["scale_file"]
        for old, new, word in ((".option scale=1.0u", "", "scale"), (".option scale=1.0u", ".option scale=1.0", "wrong"), (".option scale=1.0u", ".option scale=0.5u", "scale")):
            opened = self.kit("sky130A", book, old, new)
            if word == "wrong":                          # a kit in metres: the size is then written with its scale
                net = Netlist(ask(drawn=[drawn("sky130A", "nmos", 5, 1)], kit=opened)["drawn"]["mine"]["netlist"])
                self.assertEqual(list(net.devices.values())[0][2]["w"], "5u")
            else:
                self.refused(["mine", word], drawn=[drawn("sky130A", "nmos", 5, 1)], kit=opened)

    def limit_moves(self, name, kind, path, change, outside, inside):
        """The kit's own file allows both sizes; with the file changed the first is refused and the second made."""
        kit = kitbook.Kit(name)
        text = kit.text(path)
        kit._text[path] = change(text)
        self.assertNotEqual(kit._text[path], text, path)
        for size in (outside, inside):
            ask(drawn=[drawn(name, kind, *size)])
        self.refused([name, "W %s um" % outside[0] if outside[0] != inside[0] else "L %s um" % outside[1]], drawn=[drawn(name, kind, *outside)], kit=lambda _: kit)
        ask(drawn=[drawn(name, kind, *inside)], kit=lambda _: kit)

    def test_least_sizes(self):
        """Each kit's least W and L, from its layout generator, made 0.6 um."""
        for name, w, l in (("sky130A", "0.42", "0.15"), ("gf180mcuD", "0.22", "0.28"), ("ihp-sg13g2", "0.15", "0.13")):
            path = kitbook.BOOK[name]["fet_least"]
            for kind in ("nmos", "pmos"):
                self.limit_moves(name, kind, path, lambda t: re.sub(r"\bwmin %s\b" % re.escape(w), "wmin 0.6", t), (0.5, 1), (0.7, 1))
                self.limit_moves(name, kind, path, lambda t: re.sub(r"\blmin %s\b" % re.escape(l), "lmin 0.6", t), (1, 0.5), (1, 0.7))

    def test_greatest_sizes(self):
        """The three ways a kit's model files give the greatest W and L: bins, bins of a section's own file, a range in words."""
        def least_of(name, over):              # each figure of the name that is greater than `over` made 30 um
            return lambda t: re.sub(r"(\b%s\s*=\s*)([0-9][0-9.e+-]*)" % name, lambda m: m.group(1) + "3.0e-05" if float(m.group(2)) > over else m.group(0), t)

        for kind in ("nmos", "pmos"):
            for name in ("sky130A", "gf180mcuD"):
                kit = kitbook.Kit(name)
                path = kit.fet(kind, kit.section("typical")).range_where
                self.limit_moves(name, kind, path, least_of("wmax", 9e-5), (40, 1), (20, 1))
                self.limit_moves(name, kind, path, least_of("lmax", 4e-5), (1, 40), (1, 25))
            path = kitbook.BOOK["ihp-sg13g2"]["fet_range"][1]
            self.limit_moves("ihp-sg13g2", kind, path, lambda t: t.replace("W = (0.15 - 10)um", "W = (0.15 - 6)um"), (8, 1), (5, 1))
            self.limit_moves("ihp-sg13g2", kind, path, lambda t: t.replace("L = (0.13 - 10)um", "L = (0.13 - 6)um"), (1, 8), (1, 5))

    def test_parameter_gone(self):
        path = kitbook.BOOK["ihp-sg13g2"]["fet_file"]
        text = kitbook.Kit("ihp-sg13g2").text(path)
        self.refused(["sg13_lv_nmos", "ng"], drawn=[drawn("ihp-sg13g2", "nmos", 1, 0.5)],
                     kit=self.kit("ihp-sg13g2", path, "ng=1 ", "fingers=1 ", text.count("ng=1 ")))

    def test_terminals_in_the_files_order(self):
        """The nodes go by the terminals' names, in the order of the kit's own line; another set of terminals is refused."""
        path = kitbook.BOOK["ihp-sg13g2"]["fet_file"]
        opened = self.kit("ihp-sg13g2", path, ".subckt sg13_lv_nmos d g s b", ".subckt sg13_lv_nmos s b d g")
        net = Netlist(ask(drawn=[drawn("ihp-sg13g2", "nmos", 1, 0.5, 0.9, 0.7, -0.2)], kit=opened)["drawn"]["mine"]["netlist"])
        self.assertEqual([net.volts[n] for n in list(net.devices.values())[0][1]], [0.0, -0.2, 0.7, 0.9])
        self.refused(["sg13_lv_nmos", "terminals"], drawn=[drawn("ihp-sg13g2", "nmos", 1, 0.5)],
                     kit=self.kit("ihp-sg13g2", path, ".subckt sg13_lv_nmos d g s b", ".subckt sg13_lv_nmos d g s b t"))


class Program(unittest.TestCase):
    """The program, in a copy of the tree with one file of it changed."""

    def tree(self, change=None):
        top = tempfile.mkdtemp(prefix="reference-tests-")
        self.addCleanup(shutil.rmtree, top)
        for d in os.listdir(ROOT):
            if d not in ("reference", ".git", "build") and not (change and change[0].startswith(d + "/")):
                os.symlink(os.path.join(ROOT, d), os.path.join(top, d))
        os.mkdir(os.path.join(top, "reference"))
        for f in os.listdir(os.path.join(ROOT, "reference")):
            if os.path.isfile(os.path.join(ROOT, "reference", f)):
                shutil.copyfile(os.path.join(ROOT, "reference", f), os.path.join(top, "reference", f))
        if change:
            path, old, new = change
            if not path.startswith("reference/"):
                shutil.copytree(os.path.join(ROOT, path.split("/")[0]), os.path.join(top, path.split("/")[0]))
            with open(os.path.join(top, path), encoding="utf-8") as f:
                text = f.read()
            self.assertEqual(text.count(old), 1, "%s in %s" % (old, path))
            with open(os.path.join(top, path), "w", encoding="utf-8", newline="\n") as f:
                f.write(text.replace(old, new))
        return top

    def run_it(self, request, change=None, raw=None, answer="answer.json", old=None):
        """(the exit code, what was printed, the answer or None). old: an answer file that is there before the run."""
        top = self.tree(change)
        q, a = os.path.join(top, "request.json"), os.path.join(top, answer)
        with open(q, "w", encoding="utf-8") as f:
            f.write(raw if raw is not None else json.dumps(request))
        if old is not None:
            with open(a, "w", encoding="utf-8") as f:
                json.dump(old, f)
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(top, "reference", "generator.py"), q, a], cwd=top,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        out = p.stdout.decode("utf-8", "replace")
        self.assertNotIn("Traceback", out)
        if not os.path.exists(a):
            return p.returncode, out, None
        with open(a, encoding="utf-8") as f:
            return p.returncode, out, json.load(f)

    REQUEST = {"members": {"sky-k-idn": ["slow"], "sky-k-rpoly": ["typical"]}, "drawn": [drawn("ihp-sg13g2", "pmos", 2, 0.5, -1, -0.4, 0.1)]}

    def test_an_answer(self):
        code, out, got = self.run_it(self.REQUEST)
        self.assertEqual(code, 0, out)
        want = ask(self.REQUEST["members"], self.REQUEST["drawn"])
        self.assertEqual(got, want)
        self.assertEqual(out.split("\n"), ["note sky-k-rpoly: " + n for n in notes("sky-k-rpoly")] + ["made 2 members and 1 drawn devices", ""])
        self.assertEqual(len(out.split("\n")), 5, out)

    def test_refusals_write_no_answer(self):
        for more, word in (({"members": {"sky-k-idn": ["slow"], "gf-k-wire": ["typical"]}}, "REFUSED gf-k-wire"),
                           ({"drawn": [drawn("sky130A", "nmos", 0.1, 1)]}, "REFUSED mine")):
            code, out, got = self.run_it(dict(self.REQUEST, **more))
            self.assertEqual((code, got), (1, None), out)
            self.assertIn(word, out)
            self.assertEqual(out.count(word), 1, out)

    def test_an_old_answer_is_left_as_it_was(self):
        """A refusal does not touch a file that stands where the answer would go: the exit code tells the two apart."""
        code, out, got = self.run_it({"members": {"gf-k-wire": ["typical"]}}, old={"old": 1})
        self.assertEqual((code, got), (1, {"old": 1}), out)

    def test_faults_that_are_no_refusal_of_a_rule(self):
        """A number too large for a float, an answer that cannot be written, a row without one of its words: refused by name."""
        big = json.dumps({"drawn": [drawn("sky130A", "nmos", 77, 1)]}).replace("77", "1" + "0" * 399)
        for request, raw, answer, change, word in (
                (None, big, "answer.json", None, "REFUSED mine: its w_um"), (self.REQUEST, None, "no-such-folder/answer.json", None, "REFUSED the answer cannot be written"),
                (self.REQUEST, None, "answer.json", ("spec/reference.json", '"id": "sky-k-idn",\n   "kit": "sky130A",', '"id": "sky-k-idn",'), "sky-k-idn) gives no kit")):
            code, out, got = self.run_it(request, change, raw, answer)
            self.assertEqual((code, got), (1, None), out)
            self.assertIn(word, out)

    def test_a_request_that_is_no_json(self):
        for raw in ("{", '{"members": {}, "members": {}}', '{"drawn": [{"w_um": NaN}]}', "[]"):
            code, out, got = self.run_it(None, raw=raw)
            self.assertEqual((code, got), (1, None), out)
            self.assertIn("REFUSED", out)

    def test_the_rows_are_read_at_run_time(self):
        got = self.run_it({"members": {"sky-k-idn": ["typical"]}},
                          ("spec/reference.json", "one nfet_01v8, W 7 um and L 0.15 um", "one nfet_01v8, W 6 um and L 0.25 um"))
        self.assertEqual(got[0], 0, got[1])
        params = list(Netlist(got[2]["members"]["sky-k-idn"]["typical"]["netlist"]).devices.values())[0][2]
        self.assertEqual((params["w"], params["l"]), ("6", "0.25"))

    def test_the_profile_is_read_at_run_time(self):
        """The slow corner's section changed in each kit's profile."""
        for kit, name, typical in zip(KITS, ("sky-k-idn", "gf-k-idn", "sg-k-idn"), ("tt", "typical", "tt")):
            got = self.run_it({"members": {name: ["slow", "typical"]}}, ("profiles/%s.json" % kit, '"process_section": "ss"', '"process_section": "sf"'))
            self.assertEqual(got[0], 0, got[1])
            self.assertEqual([got[2]["members"][name][c]["corner"]["process_section"] for c in ("slow", "typical")], ["sf", typical])

    def test_the_supply_is_read_at_run_time(self):
        """core_v changed in a profile: ihp-sg13g2's is followed, by the corner and by an unstated gate, and sky130A's no longer
        agrees with its devices' names."""
        got = self.run_it({"members": {"sg-k-vtn": ["typical"]}}, ("profiles/ihp-sg13g2.json", '"core_v": {\n      "value": 1.2', '"core_v": {\n      "value": 1.3'))
        self.assertEqual(got[0], 0, got[1])
        got = got[2]["members"]["sg-k-vtn"]["typical"]
        self.assertEqual((got["corner"]["supply_v"], Netlist(got["netlist"]).volts["g"]), (1.3, 1.3))
        got = self.run_it({"members": {"sky-k-idn": ["typical"]}}, ("profiles/sky130A.json", '"core_v": {\n      "value": 1.8', '"core_v": {\n      "value": 1.7'))
        self.assertEqual((got[0], got[2]), (1, None), got[1])
        self.assertIn("1.7 V", got[1])

    def test_the_choices_are_held_to_their_form(self):
        """A figure of choices.json written as text, or missing: refused by name."""
        for old, new in (('"resistor_squares": {\n  "value": 10', '"resistor_squares": {\n  "value": "10"'),
                         ('"resistor_width_um": {\n  "value": 10', '"resistor_width_um": {\n  "number": 10')):
            code, out, got = self.run_it({"members": {"sky-k-rpoly": ["typical"]}}, ("reference/choices.json", old, new))
            self.assertEqual((code, got), (1, None), out)
            self.assertIn("REFUSED sky-k-rpoly: reference/choices.json gives no number as", out)

    def test_the_choices_are_read_at_run_time(self):
        for old, new, w, l, note in (('"resistor_squares": {\n  "value": 10', '"resistor_squares": {\n  "value": 7', "10", "70", ": 7 drawn squares"),
                                     ('"resistor_width_um": {\n  "value": 10', '"resistor_width_um": {\n  "value": 8', "8", "80", ": 8 um")):
            got = self.run_it({"members": {"sky-k-rpoly": ["typical"]}}, ("reference/choices.json", old, new))
            self.assertEqual(got[0], 0, got[1])
            params = list(Netlist(got[2]["members"]["sky-k-rpoly"]["typical"]["netlist"]).devices.values())[0][2]
            self.assertEqual((params["w"], params["l"]), (w, l))
            self.assertIn(note, got[1])
