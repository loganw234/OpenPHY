"""The README's figures (docs/figures/): what the lead's tests hold of them, and what they do not.

Run with the lead's other tests by the one command, or alone:

    python -I -B -m unittest discover -s tests -p 'test_figures.py' -t .

The figures are drawn by one program, docs/figures/make.py, from the tree's data files. Started with --check it
writes nothing, compares each committed figure with what it would write today, looks up the words it cites in
the files it cites them from, and exits 0 only if all of that holds. This test starts that program and reads
its exit code and its lines; it does not repeat the program's work.

Holds, and no more:
1. On the tree, the program's --check exits 0.
2. In a copy of the tree with one character of one figure changed, --check does not exit 0 and its lines name
   that figure's file. (So a figure edited by hand, and not through the program, is seen.)
3. In a copy of the tree with one line rate of spec/rates.json changed, --check does not exit 0. (So a figure
   the tree's data has moved away from is seen, until it is drawn again.)
4. README.md shows every .svg file of docs/figures/ exactly once, as a Markdown image with an alternative text
   of twenty characters or more, and shows no image that is not one of those files. The rule is a function of
   this file, tried here on texts made wrong in each of those four ways as well as on the README.
5. The registry has one or more controls that must pass of a gate whose every such control has a looser_line in
   gates/parcels.json (the gates the figures warn of at a looser line), and for each of them: in a copy of the
   tree with that looser_line taken away, --check does not exit 0 and names the parcels figure and the method
   figure as changed; in a copy with the words "judged at a looser line" taken out of it, --check does not exit 0
   and a FAIL line names the gate. (So a looser line that the registry no longer says, or says in other words, is
   seen.)
6. In a copy of the tree whose first such looser_line has a quotation mark and a letter outside ASCII added to it,
   written as JSON writes them (\\" and a \\u escape), the program draws the figures with exit 0 and no FAIL line;
   the parcels and method figures hold the words added, SOURCES.md cites the looser_line as the file spells it, and
   --check then exits 0. (So the program finds a value of the registry however JSON writes it, and does not stop on
   it.)

Does not hold: that a figure says what the tree says and no more (that is a reader's judgement, and a
verifier's); that the words the program cites mean what the figure makes of them; how a figure looks in any
program that draws it; that an alternative text or a caption in README.md is true of its figure. A copy is made
without third_party/, build/ and what version control does not hold (.git, .ledger): the program reads none of them.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGURES = "docs/figures"
PROGRAM = FIGURES + "/make.py"
LEFT_OUT = (".git", ".ledger", ".claude", "build", "third_party", "__pycache__")
IMAGE = re.compile(r"!\[([^\]\n]*)\]\(([^)\s]+)\)")
ALT_AT_LEAST = 20
REGISTRY = "gates/parcels.json"
LOOSER = "looser_line"
LOOSER_WORDS = "judged at a looser line"
ESCAPED_TAIL = ", the \"lower line\" of the gate\u2019s README"   # a quotation mark, and a letter outside ASCII


def check(root):
    """Start the program's comparison in the tree at root; its exit code and what it printed."""
    done = subprocess.run([sys.executable, "-I", "-B", os.path.join(root, *PROGRAM.split("/")), "--check"],
                          cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
    return done.returncode, done.stdout.decode("utf-8", "replace")


def draw(root):
    """Start the program in the tree at root, to write the figures and SOURCES.md; its exit code and what it printed."""
    done = subprocess.run([sys.executable, "-I", "-B", os.path.join(root, *PROGRAM.split("/"))],
                          cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
    return done.returncode, done.stdout.decode("utf-8", "replace")


def figure_files(root):
    return sorted(FIGURES + "/" + name for name in os.listdir(os.path.join(root, *FIGURES.split("/")))
                  if name.endswith(".svg"))


def faults_of_showing(readme_text, figures):
    """What is wrong between a README's images and the figures: a list of sentences, empty if nothing is."""
    faults = []
    shown = IMAGE.findall(readme_text)
    targets = [target for _, target in shown]
    for figure in figures:
        times = targets.count(figure)
        if times != 1:
            faults.append("README.md shows %s %d times, not once" % (figure, times))
    for alt, target in shown:
        if target not in figures:
            faults.append("README.md shows an image that is no figure of %s/: %s" % (FIGURES, target))
        elif len(alt.strip()) < ALT_AT_LEAST:
            faults.append("README.md shows %s with an alternative text of %d characters, fewer than %d"
                          % (target, len(alt.strip()), ALT_AT_LEAST))
    return faults


def warned_at_a_looser_line(registry):
    """The controls the figures warn of as judged at a looser line, by the program's rule: each control that must pass
    of a registered gate whose every such control has a looser_line; as (gate id, its looser_line)."""
    out = []
    for gate in registry["registered"]:
        must_pass = [c for c in gate["controls"] if c["must"] == "pass"]
        if must_pass and all(c.get(LOOSER) for c in must_pass):
            out += [(gate["id"], c[LOOSER]) for c in must_pass]
    return out


class TheFigures(unittest.TestCase):

    def setUp(self):
        self.made = []

    def tearDown(self):
        for place in self.made:
            shutil.rmtree(place, ignore_errors=True)

    def copy(self):
        """A copy of the tree in a new directory outside it, without what the program does not read."""
        place = tempfile.mkdtemp(prefix="openphy-figures-")
        self.made.append(place)
        tree = os.path.join(place, "tree")
        shutil.copytree(ROOT, tree, symlinks=True, ignore=shutil.ignore_patterns(*LEFT_OUT))
        return tree

    def read(self, root, rel):
        with open(os.path.join(root, *rel.split("/")), "rb") as f:
            return f.read()

    def write(self, root, rel, data):
        with open(os.path.join(root, *rel.split("/")), "wb") as f:
            f.write(data)

    def test_1_the_figures_are_what_the_program_writes_from_the_tree(self):
        code, printed = check(ROOT)
        self.assertEqual(code, 0, "docs/figures/make.py --check does not exit 0 on the tree:\n" + printed)
        figures = figure_files(ROOT)
        self.assertTrue(figures, "no figure in %s: this test reads nothing" % FIGURES)
        for figure in figures:
            self.assertIn(figure, printed, "the program's lines do not name %s, so it was not compared" % figure)

    def test_2_a_figure_changed_by_hand_is_seen(self):
        tree = self.copy()
        self.assertEqual(check(tree)[0], 0, "the copy does not pass before it is changed: this test shows nothing")
        for figure in figure_files(ROOT):
            with self.subTest(figure=figure):
                tree = self.copy()
                data = self.read(tree, figure)
                at = data.index(b"</text>")
                self.assertNotEqual(data[at - 1:at], b"X", "the character before the mark is already the one put in")
                self.write(tree, figure, data[:at - 1] + b"X" + data[at:])
                code, printed = check(tree)
                self.assertNotEqual(code, 0, "one character of %s was changed and --check exits 0:\n%s"
                                    % (figure, printed))
                self.assertIn(figure, printed, "--check does not name the changed figure:\n" + printed)

    def test_3_a_rate_changed_in_the_data_is_seen(self):
        tree = self.copy()
        rel = "spec/rates.json"
        data = self.read(tree, rel)
        old, new = b'"line_rate_gbps": 5.0', b'"line_rate_gbps": 5.5'
        self.assertEqual(data.count(old), 1, "%s does not hold %r once: this test changes nothing" % (rel, old))
        self.write(tree, rel, data.replace(old, new))
        code, printed = check(tree)
        self.assertNotEqual(code, 0, "a line rate was changed in %s and --check exits 0:\n%s" % (rel, printed))

    def test_4_the_readme_shows_each_figure_once_and_nothing_else(self):
        figures = figure_files(ROOT)
        self.assertTrue(figures, "no figure in %s: this test reads nothing" % FIGURES)
        readme = self.read(ROOT, "README.md").decode("utf-8")
        self.assertEqual(faults_of_showing(readme, figures), [])

    def test_4_the_rule_of_showing_fails_in_each_of_its_ways(self):
        figures = ["docs/figures/a.svg", "docs/figures/b.svg"]
        alt = "a text that says what the figure shows"
        good = "![%s](docs/figures/a.svg)\ntext\n![%s](docs/figures/b.svg)\n" % (alt, alt)
        self.assertEqual(faults_of_showing(good, figures), [], "the rule fails a text that is right")
        wrong = {
            "a figure not shown": ("![%s](docs/figures/a.svg)\n" % alt, "docs/figures/b.svg 0 times"),
            "a figure shown twice": (good + "![%s](docs/figures/a.svg)\n" % alt, "docs/figures/a.svg 2 times"),
            "an image that is no figure": (good + "![%s](docs/other.svg)\n" % alt, "no figure of docs/figures/: docs/other.svg"),
            "an alternative text too short": (good.replace("![%s](docs/figures/b.svg)" % alt, "![%s](docs/figures/b.svg)" % ("x" * (ALT_AT_LEAST - 1))),
                                              "docs/figures/b.svg with an alternative text of %d characters" % (ALT_AT_LEAST - 1)),
            "an alternative text of blanks": (good.replace("![%s](docs/figures/b.svg)" % alt, "![%s](docs/figures/b.svg)" % (" " * 40)),
                                              "docs/figures/b.svg with an alternative text of 0 characters"),
        }
        for name, (text, words) in wrong.items():
            with self.subTest(case=name):
                faults = faults_of_showing(text, figures)
                self.assertEqual(len(faults), 1, "%s: %r" % (name, faults))
                self.assertIn(words, faults[0])
        at_bound = good.replace("![%s](docs/figures/b.svg)" % alt, "![%s](docs/figures/b.svg)" % ("x" * ALT_AT_LEAST))
        self.assertEqual(faults_of_showing(at_bound, figures), [], "an alternative text of exactly the least length fails")

    def test_5_a_looser_line_taken_from_the_registry_is_seen(self):
        text = self.read(ROOT, REGISTRY).decode("utf-8")
        warned = warned_at_a_looser_line(json.loads(text))
        self.assertTrue(warned, "no registered gate has a %s on every control that must pass: this test reads nothing"
                        % LOOSER)
        for gate, line in warned:
            said = json.dumps(line, ensure_ascii=False)
            entry = re.compile(r',\s*"%s":\s*%s' % (LOOSER, re.escape(said)))
            self.assertEqual(len(entry.findall(text)), 1, "%s does not hold gate %s's %s once as this test looks for it: "
                             "this test changes nothing" % (REGISTRY, gate, LOOSER))
            self.assertIn(LOOSER_WORDS, line, "gate %s's %s does not say %r as this test looks for it"
                          % (gate, LOOSER, LOOSER_WORDS))
            with self.subTest(gate=gate, taken="the key"):
                tree = self.copy()
                self.write(tree, REGISTRY, entry.sub("", text, count=1).encode("utf-8"))
                code, printed = check(tree)
                self.assertNotEqual(code, 0, "gate %s's %s was taken away and --check exits 0:\n%s"
                                    % (gate, LOOSER, printed))
                for figure in (FIGURES + "/fig-parcels.svg", FIGURES + "/fig-method.svg"):
                    self.assertIn("DIFF  " + figure, printed, "--check does not find %s changed:\n%s" % (figure, printed))
            with self.subTest(gate=gate, taken="the words"):
                tree = self.copy()
                other = json.dumps(line.replace(LOOSER_WORDS, "held to another line"), ensure_ascii=False)
                self.write(tree, REGISTRY, entry.sub(lambda m: m.group(0).replace(said, other), text, count=1)
                           .encode("utf-8"))
                code, printed = check(tree)
                self.assertNotEqual(code, 0, "the words %r were taken out of gate %s's %s and --check exits 0:\n%s"
                                    % (LOOSER_WORDS, gate, LOOSER, printed))
                self.assertIn("FAIL", printed)
                self.assertIn("gate %s is judged at a looser line, and its %s" % (gate, LOOSER), printed,
                              "--check's FAIL line does not name the gate:\n" + printed)

    def test_6_a_looser_line_that_json_writes_escaped_is_drawn(self):
        text = self.read(ROOT, REGISTRY).decode("utf-8")
        warned = warned_at_a_looser_line(json.loads(text))
        self.assertTrue(warned, "no registered gate has a %s on every control that must pass: this test reads nothing"
                        % LOOSER)
        gate, line = warned[0]
        said = json.dumps(line, ensure_ascii=False)
        entry = re.compile(r',\s*"%s":\s*%s' % (LOOSER, re.escape(said)))
        self.assertEqual(len(entry.findall(text)), 1, "%s does not hold gate %s's %s once as this test looks for it: "
                         "this test changes nothing" % (REGISTRY, gate, LOOSER))
        escaped = json.dumps(line + ESCAPED_TAIL)    # as JSON writes it: \" for the quotation mark, \u2019 for the letter
        for mark in ('\\"', "\\u2019"):
            self.assertIn(mark, escaped, "the sentence put in is not written with %s: this test shows nothing" % mark)
        tree = self.copy()
        self.write(tree, REGISTRY, entry.sub(lambda m: m.group(0).replace(said, escaped), text, count=1).encode("utf-8"))
        code, printed = draw(tree)
        self.assertEqual(code, 0, "gate %s's %s holds %s and the program does not exit 0:\n%s"
                         % (gate, LOOSER, escaped, printed))
        self.assertNotIn("FAIL", printed)
        for figure in (FIGURES + "/fig-parcels.svg", FIGURES + "/fig-method.svg"):
            drawn = self.read(tree, figure).decode("utf-8")
            for word in ('"lower', 'line"', "gate\u2019s"):
                self.assertIn(word, drawn, "%s does not hold %r of the sentence put in" % (figure, word))
        self.assertIn('"%s": %s' % (LOOSER, escaped), self.read(tree, FIGURES + "/SOURCES.md").decode("utf-8"),
                      "SOURCES.md does not cite the %s as the registry spells it" % LOOSER)
        code, printed = check(tree)
        self.assertEqual(code, 0, "--check does not exit 0 on what the program drew:\n" + printed)


if __name__ == "__main__":
    unittest.main()
