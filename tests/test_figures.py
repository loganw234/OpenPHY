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

Does not hold: that a figure says what the tree says and no more (that is a reader's judgement, and a
verifier's); that the words the program cites mean what the figure makes of them; how a figure looks in any
program that draws it; that an alternative text or a caption in README.md is true of its figure. A copy is made
without third_party/, build/ and what version control does not hold (.git, .ledger): the program reads none of them.
"""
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


def check(root):
    """Start the program's comparison in the tree at root; its exit code and what it printed."""
    done = subprocess.run([sys.executable, "-I", "-B", os.path.join(root, *PROGRAM.split("/")), "--check"],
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


if __name__ == "__main__":
    unittest.main()
