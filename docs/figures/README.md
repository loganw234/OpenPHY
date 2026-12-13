# Figures for the README

Four original drawings, one program. `python3 -I -B docs/figures/make.py` writes them and `SOURCES.md`;
`python3 -I -B docs/figures/make.py --check` writes nothing, prints one line a file and exits 0 if all holds, 1 if
not; `python3 -I -B docs/figures/make.py --sources` prints every cited pair with the line where it stands now.
No fault of the tree or of the program ends in a traceback: each ends in one line beginning `FAIL` and exit 1.

## What the program holds, member by member

The program reads the tree's data files (`spec/rates.json`, `spec/interface.json`, `spec/targets.json`,
`gates/parcels.json`, `env/kits.json`) for every number and name they hold, including the counts and lists in
each figure's title and description. A key of those files that is gone, a file that is missing, or a protocol
dropped from the rates ends in one `FAIL` line naming it. The words the data files cannot give stand in one table
(`WORDS`), each with a file and the words as they stand there.

Held on every run (all by the program's code; nothing here is held by a reader's say-so):

- **Cited words.** Each pair (file, words) is looked up in the file, every run of white space made one space on both
  sides. A pair that is not there stops the program, naming the file and the words. This holds that the words
  stand in the file. It does not hold that they still mean what the figure says.
- **Tested facts.** Where a text rests on a fact that no words of the tree say (a registered gate's directory
  exists, a work file does not, the manifests of the kits exist), the program tests the tree itself; the source of
  such a text is shown as "(tested)" in `SOURCES.md`.
- **Own texts.** The numbers 1 to 5 in the method figure are the figure's own; their source is shown as
  "(own to the figure)".
- **What the SVG may hold.** Element names: `svg`, `title`, `desc`, `rect`, `line`, `polygon`, `text` (so no picture,
  script, `foreignObject`, style sheet, link or animation can be in a figure: none is in the list). Attribute names:
  `xmlns`, `viewBox`, `width`, `height`, `role`, `aria-labelledby`, `font-family`, `id`, `x`, `y`, `rx`, `fill`, `stroke`,
  `stroke-width`, `stroke-dasharray`, `x1`, `y1`, `x2`, `y2`, `points`, `font-size`, `text-anchor`, `font-weight`; names
  are compared as written, so `SCRIPT` or `onload` fails. The namespace `http://www.w3.org/2000/svg` is the only address
  (the value of `xmlns`); no other attribute value holds `//`, a colon followed by `/`, `data:`, `javascript:` or `url(`;
  no comment, declaration or processing instruction; no entity but `&amp;`, `&lt;` and `&gt;`.
- **Bytes.** LF line endings only, a final newline, no byte-order mark, and not over 40,000 bytes.
- **Text.** No text under 14 units in the 760-unit-wide drawing (12.9 pixels at 700 wide).
- **The directory.** `--check` fails, naming it, if `docs/figures/` holds a file other than the four figures,
  `SOURCES.md` (which the program writes), `README.md` and `make.py` (which it names).
- **The tables.** `--check` compares `SOURCES.md` with what the program would write from the figures it writes:
  every title, description and text of every figure has a row, and no row is of a text not in its figure. Under each
  figure's heading `SOURCES.md` gives two counts made two ways: the rows the program writes, and the titles,
  descriptions and texts found by parsing the written SVG.
- **Sentences that say what is not built.** If a registered parcel's work file, a reserved parcel's directory, a
  kit's profile file or a "merged" mark is in the tree, the program stops with one `FAIL` line that names those
  sentences; it does not write sentences of its own. The sentences and what would make each false are in the last
  table of `SOURCES.md`.

Limits of the checks, stated plainly:

- The contrast check (4.5 to 1 or more, the WCAG formula) takes the ground a text stands on from what the program
  declares for that text (its `bg`), not from the drawing, and applies 4.5 to every text size. A text drawn on a
  ground the program does not declare for it would not be seen.
- Not tested, because no file of the tree is named for it: that an adapter, the lane or the generator does not exist
  (the aim figure's "(aim)" boxes). Of adapters only the work file of parcel D is tested. A sentence that says "not
  built" is tested through the proxies above, not through the thing itself.
- The stop of "Sentences that say what is not built" looks at the one work file the registry names for each
  registered parcel, at each reserved parcel's directories, at each kit's profile file and at a registered parcel's
  "merged" mark, and at nothing else. Work that comes into the tree under another name or in another directory is
  not seen, and those sentences then stand untrue with `--check` passing.
- The lists of "What the SVG may hold" and the rule on attribute values are applied to what the program writes. A
  committed figure is held to them only through the byte comparison with that: a figure changed by hand fails as
  a difference, with no cause named. The rule on values names five forms and no others: a value such as `file:x`
  or `mailto:a` would pass it.
- A figure's meaning in a browser is not seen: they were rendered with cairosvg only, with room left around every
  text, and no browser's rendering has been looked at.
- The colour pairs are the program's declared pairs; colour is never the only carrier of a meaning (a state is also a
  word or a dashed against a solid outline), but a dashed outline is explained by the legend of the figure that uses
  it (aim and parcels), not by a word inside each box; the Process profile box has no word inside it that says it is
  not built, and the heading of its row has none either: only its dashed outline and the legend say so.
- Colours, fonts, sizes, line weights and the corner radius `RX` are defined once at the head of `make.py`; two
  other radii are typed where used (`rx=2` on the small squares of the parcel cards, `rx=19` on the numbered circles).

Each figure has its own opaque white ground, so that it reads the same on GitHub's light and dark pages.

The captions and alternative texts below are the figure writer's. The top `README.md` shows each figure with an
alternative text of the lead's, and the first with a caption of the lead's; they differ from these in wording.

## fig-aim.svg: the aim

**Caption.** What OpenPHY aims to be: one shared lane under adapters for several protocols, made by a generator
from a process kit. Only the lane's written interface and the three kits exist today; everything dashed is the aim.

**Alt text.** Diagram: a row of six protocol adapters (PCI Express, marked first aim, USB, SATA, DisplayPort,
1000BASE-X, XAUI) above the lane's written interface, above one shared lane. A process kit goes into a process
profile and a generator, which gives back the lane. Solid outlines exist today; dashed outlines are not built.

**Where.** In the top `README.md`, after the paragraph that ends "Read it first; nothing here outranks it."

**What it does not show.** The adapters are shown one per protocol because `docs/interface.md` says an adapter is one
per protocol; the tree does not say which adapters will be built, nor that all six names get one (parcel D is
only an adapter skeleton, 8b/10b coding). The six names are those that `spec/rates.json` gives for the ten rates,
in an order of the figure's own (PCI Express first because the README names it as the first aim). It shows no
circuit, size, timing or schedule, and says nothing of which kit comes first for silicon (the README says that is
not decided). "Process profile" and "Generator" are aim boxes: the profile's shape is defined in `spec/`, but the
tool that writes one and the generator are not built. The arrows are the README's one sentence, "a designer gives it
a process kit and it gives back a lane", drawn. "Exists today" is held to the existence of the interface's two files
and each kit's manifest, not to the interface being complete. Not tested: that no adapter, no lane and no generator
exists (see above).

## fig-rates.svg: the rates

**Caption.** The ten line rates of the plan's first range, each from an oscillator frequency and a divider (rate = N x
f_osc / divider, N = 4). Five oscillators serve all ten rates.

**Alt text.** Grid with five rows, one for each oscillator frequency (1.25, 1.35, 1.5, 1.5625 and 1.62 GHz) and three
columns, divider 4, 2 and 1. Each filled cell gives a line rate and its protocols, for example 1.25 GHz with divider
2 gives 2.5 Gb/s for PCI Express. Ten cells are filled.

**Where.** After the paragraph that begins "The first kit for silicon is not decided" in "State, 2026-12-11".

**What it does not show.** It is the plan: no oscillator, divider or lane exists (README: "No circuit of the PHY exists
yet"). "No oscillator is built yet" is held to that README sentence and to the tests that no reserved parcel's
directory (the ring, the rotator and dividers among them) and no registered parcel's work file is in the tree; no file
of the tree is named for an oscillator. It shows no jitter, phase noise or margin: whether a ring oscillator reaches
these frequencies is the open question of the first cell parcels. It shows the one route per rate that
`spec/rates.json` holds, and the one alternative route (2.5 Gb/s from 0.625 GHz) only as a footnote. The first aim is
5 Gb/s (2.5 accepted if unable), which the grid does not mark. The figure computes N x f / divider for every cell
from the data and stops if one does not equal the file's rate. Each "serves N rates" count is held to the rows it
counts.

## fig-parcels.svg: the parcels and their gates

**Caption.** The parcels of `gates/parcels.json`: five registered, each with its gate written and its work not there
yet; six reserved, a name and a directory only.

**Alt text.** Cards for five registered parcels (M, A, X, D, R) showing each parcel's gate directory as written and
registered and its work file as not there yet; below, four reserved cell parcels (F1 to F4) and two reserved
second-wave parcels (L and C), each with only its name and directory.

**Where.** In "State, 2026-12-11", after the paragraph that ends "this file does not summarise it."

**What it does not show.** What each gate checks (the README gives that), which gate has been verified or what a
verifier found (PLAN.md section 12 and each gate's README record that), the order of the parcels beyond one
sentence, and who writes each parcel. "Written" is held to the words "each written before the work it judges" and to
the test that the gate's directory exists; whether a gate is complete is not shown. "Not there yet" is held to the
README's words and to the test that the work file does not exist; it is not a prediction. If a parcel's work file
appears, the program stops (it writes no card that says "present"), so the figure must be rewritten when a parcel is
merged. The sentence "They start when A's SG13G2 profile has passed its seam test" is the README's for the four cell
parcels only; the figure does not say when the second wave starts beyond its being later.

## fig-method.svg: how the work is done

**Caption.** The method as the README and the plan tell it: the lead's gate first, a parcel that may not change it, a
verifier told to refute on copies with planted errors, a merge through a staging branch, and the one command.

**Alt text.** Five boxes joined by downward arrows: the lead writes the gate first; the parcel builds what must pass
the gate; a verifier is told to refute; the work is merged; the one command, python -I gates/run, checks the tree.

**Where.** In "How the work is done", after "Read this before anything else here is judged."

**What it does not show.** Who the agents are or which model each uses, the ledger, the owner's decisions, how many
rounds a verifier takes, what the verifiers have found (a rate of catches is in PLAN.md section 8, which says it is
a rate for that setting), or how long anything takes. The figure does not draw the working record (the README's
bullet that begins "A working record"). The README gives its steps no order; the numbers 1 to 5 and the arrows are the
figure's own. The tree supports two of the orderings: that a gate is written before the work it judges (step 1
before step 2: "each written before the work it judges") and that a merge goes past a verifier (step 3 before step 4:
PLAN.md section 8). The other placements, and the arrow from each box to the next, are the figure's own. Step 5 sits
last only because the figure stacks the steps; the README does not say when the command is run, beyond that it judges
a registered parcel. A verifier's findings and the lead's answers are not drawn (no loop).

## Sources

[SOURCES.md](SOURCES.md) is the table of every title, description and text of every figure, each with the file of
the tree and the words there, and the table of the sentences that say what is not built. The program writes it
whole, and `--check` compares it. It holds no line number, since lines move when a file is edited;
`python3 -I -B docs/figures/make.py --sources` prints, for every cited pair, the file, the line where the words
stand now, and the words. The check holds that the quoted words stand in the file; it does not hold that they still
mean what the figure says.
