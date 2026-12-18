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
(`WORDS`), each with a file and the words as they stand there; none of them says which parcel's work is in the
tree. The words that name a merged parcel's work stand in a second table (`BUILT`), each from that parcel's own
README: for M, `model/README.md`; for A, `tools/profile/README.md`; for X, `calib/README.md`; for D,
`rtl/README.md`. They are cited only when that parcel is merged. Each figure's description, and every text that
names a row of the fourth table (below), is made of the words of a third (`TX`), the cited words, the data and
the counts the program writes in words, and of no words written elsewhere in the program; no other text a
figure draws repeats a sentence of `TX`'s. The fourth (`STATES`) says which texts depend on the tree, what each
can say, what chooses it, and the kinds of fact it rests on, and quotes those texts from `TX`. A script of
VIS5's held this over the whole program on 2026-12-18 (recorded in the lead's working ledger, below); the
program itself does not hold it, so a later edit can break it unseen.

Held on every run (all by the program's code; nothing here is held by a reader's say-so):

- **Cited words.** Each pair (file, words) is looked up in the file, every run of white space made one space on both
  sides. A pair that is not there stops the program, naming the file and the words. This holds that the words
  stand in the file. It does not hold that they still mean what the figure says.
- **Tested facts.** Where a text rests on a fact that no words of the tree say (a registered gate's directory
  exists, a work file is or is not there, a parcel is or is not marked merged, the manifests and profiles of the
  kits exist), the program tests the tree itself; the source of such a text is shown as "(tested)" in
  `SOURCES.md`. Each test is given the kinds of fact it is (work, reserved, profile, groups, gates, exists,
  controls).
- **Own texts.** The numbers 1 to 5 in the method figure are the figure's own; their source is shown as
  "(own to the figure)". So is one of the sources of the aim figure's description and of the method figure's
  (`SOURCES.md`, #2 of each): "the figure's own description of its drawing", beside the words it rests on.
- **What the SVG may hold.** Element names: `svg`, `title`, `desc`, `rect`, `line`, `polygon`, `text` (so no picture,
  script, `foreignObject`, style sheet, link or animation can be in a figure: none is in the list). Attribute names:
  `xmlns`, `viewBox`, `width`, `height`, `role`, `aria-labelledby`, `font-family`, `id`, `x`, `y`, `rx`, `fill`, `stroke`,
  `stroke-width`, `stroke-dasharray`, `x1`, `y1`, `x2`, `y2`, `points`, `font-size`, `text-anchor`, `font-weight`; names
  are compared as written, so `SCRIPT` or `onload` fails. The namespace `http://www.w3.org/2000/svg` is the only address
  (the value of `xmlns`); no other attribute value holds `//`, a colon followed by `/`, `data:`, `javascript:` or `url(`;
  no comment, declaration or processing instruction; no entity but `&amp;`, `&lt;` and `&gt;`.
- **Bytes.** LF line endings only, a final newline, no byte-order mark, and not over 40,000 bytes.
- **Text.** No text under 14 units in the 760-unit-wide drawing (12.9 pixels at 700 wide).
- **Length.** A text given a width of its own (`maxw`) is held to it by an estimate: its characters times its size
  times a mean width for its kind (`CHAR`: plain, bold, monospaced). A text estimated wider stops the program with
  a `FAIL` line, "a text is too long for its place", naming it. The estimate is the program's, not a measure of a
  font (below).
- **The directory.** `--check` and a drawing both fail, naming it, if `docs/figures/` holds a name other than the
  four figures, `SOURCES.md` (which the program writes), `README.md` and `make.py` (which it names), and a directory
  named `__pycache__` (what Python writes there when `make.py` is imported without `-B`), which is passed over. An
  editor's backup such as `make.py~`, or a `.DS_Store`, fails it.
- **The groups of reserved parcels.** The parcels figure draws the reserved parcels in two groups, the cell
  parcels and the second wave. Each reserved parcel is sorted by its own entry in `gates/parcels.json`, never by
  its place in the list: a cell parcel has every directory under `cells/` (the directory the README's words on the
  cell parcels give) and does not enter the second wave; a parcel of the second wave has `"enters": "second wave"`
  and no directory under `cells/`. The cell parcels must be as many as those words say ("the four cell parcels"),
  and the second wave must be the parcels the README names ("then a second wave, the layout route and the
  planner"), by the registry's names, in any order. A parcel in neither group, or a group other than the words,
  stops the program with one `FAIL` line naming the parcel or the group. A reserved parcel whose entry lists
  other than one directory stops it too, naming the parcel and its directories: its card has room for one, under
  a heading that says "a name and a directory only". Within a group the cards are drawn in the registry's order.
- **Each text names its row.** Every text that rests on a test of the tree names its row of the `STATES` table (the
  What column of `SOURCES.md` gives it as "row ..."), and the program holds, on every run, that the row is of the
  text's own figure and that its facts take in the kind of every test the text rests on; so a `FAIL` line for a
  state of that kind names the text. A text that rests on a test and names no row stops the program. This is held in
  the state the program draws, and in no other: in another state a text rests on other tests.
- **The tables.** `--check` compares `SOURCES.md` with what the program would write from the figures it writes:
  every title, description and text of every figure has a row, and no row is of a text not in its figure. Under each
  figure's heading `SOURCES.md` gives two counts made two ways: the rows the program writes, and the titles,
  descriptions and texts found by parsing the written SVG. Above them it names the state it was drawn for.
- **Texts chosen from the tree.** Each registered parcel is in one of two states the program has sentences for:
  *not there yet* (its work file absent and no `"merged"` mark in `gates/parcels.json`) or *merged* (its work file a
  regular file of the tree, the mark set, and words for it in `BUILT`). The kits' profile files are all absent while
  the parcel they are due with (`kit_profiles`, A) is not merged, and all regular files once it is. With M, A, X and
  D each merged or not there yet, and R not there yet, that is sixteen states, each drawn: the aim figure's process
  profile box and its note on the tool follow A; its note on circuits and adapters, and the rates figure's note,
  follow D; the parcels figure's note on X's ring (two lines under the registered cards, and a sentence of its
  description) follows X; the parcels figure's subtitle, description and cards and the method figure's last lines
  follow every parcel. The texts that X's ring could be taken to contradict (the rates figure's "no oscillator ...
  is built yet" in its description and subtitle, its note under the grid, and the aim figure's note on circuits,
  "No circuit of the PHY exists yet.", which is drawn only while D is not merged) are drawn the same whether X is
  merged or not; once it is, each is held by X's state and by `calib/README.md`'s words on the ring as well. Once
  D is merged the aim figure's note is on adapters ("No adapter is built: ..."), not on circuits, and X's state
  holds nothing of it. Every other state has no sentence. These are all such states, in the order the program
  looks for them: a registered gate's directory, a kit's manifest or a file of the interface missing; a parcel
  `BUILT` names that the registry does not register; a merged parcel whose README no longer holds the words
  `BUILT` cites (its README gone among them); a reserved parcel's directory, or anything at its name, in the tree
  (a directory, a file, a link, a broken link); a work file, a kit profile file or a reserved directory present in
  another letter case (only where the file system tells case apart); a reserved parcel in neither group; a
  reserved parcel with other than one directory; cell parcels other in number than the README's words; a second
  wave other than the parcels the README names; a gate with no control that must fail or none that must pass; a
  work file present that is not a regular file, present and not marked, or marked and absent; a parcel merged
  that `BUILT` has no words for (R's among them); the kits' profiles due with another parcel than A; some kit
  profile files present while A is not merged, or one missing once it is; every parcel merged. In such a state
  the program draws nothing and stops with one `FAIL` line that names the state and the texts of the `STATES`
  table whose facts are of its kind. That table is the last of `SOURCES.md`.

Limits of the checks, stated plainly:

- The contrast check (4.5 to 1 or more, the WCAG formula) takes the ground a text stands on from what the program
  declares for that text (its `bg`), not from the drawing, and applies 4.5 to every text size. A text drawn on a
  ground the program does not declare for it would not be seen. The check is of texts only: the colours of lines,
  outlines and shapes on their ground are not checked.
- Not tested, because no file of the tree is named for it: that the lane or the generator does not exist (the aim
  figure's "(aim)" boxes for them), and that no adapter exists. Once D is merged, "No adapter is built" and the
  adapters' "(aim)" rest on words, not on a test: PLAN.md D3's "Round 1's adapter skeleton tests the first coding
  layer only; the full test is each adapter as it is written", and `rtl/README.md`'s heading, "the adapter
  skeleton". Before it, the work file of parcel D is tested as well. A sentence that says "not built" is tested
  through the proxies here, not through the thing itself. Once X is merged, that X's ring is another design's and no
  oscillator of this PHY rests on `calib/README.md`'s words ("the design's published extraction of the whole tile",
  "its author's Magic extraction of the tile's GDS", "This parcel did not extract the ring itself"), on the top
  README's ("a gf180mcu ring oscillator") and on the test that no reserved directory, `cells/ring/` among them, is in
  the tree; nothing tests the ring's files themselves.
- The choice of a text looks at the one work file the registry names for each registered parcel, at each reserved
  parcel's directories and `enters`, at each kit's profile file and at a registered parcel's `"merged"` mark, and
  at nothing else. Work that comes into the tree under another name or in another directory is not seen, and a
  sentence that says it is not built then stands untrue with `--check` passing. A merged parcel is held to its
  work file and the mark, and to its README by the words cited from it; a merged parcel whose other files are gone
  is not seen.
- The tests of what is there passed four forms that are not what the figures say, found by the verifier WVIS2. Two
  of them, and two more found by the verifier WVIS3, now stop the program (VIS4's runs, below): anything at a
  reserved directory's name is seen, a regular file (`cells/ring`, no slash), a link or a broken link among them,
  since the name is looked at with its slash taken off; and a work file, a kit's profile file or a reserved
  directory in another letter case (`calib/Flow.py`, `cells/Ring/`) is looked for, part by part, wherever the
  name itself has nothing, so that where the file system tells case apart it stops the program, and where it does
  not the name is seen as itself. Two still pass: a `"merged"` mark of any value Python takes as true, the string
  `"false"` among them, counts as the mark (run by WVIS2), as `gates/run` reads it too; and a kit's manifest file
  that is a directory counts as there (run by WVIS2). Only those three kinds of name are looked for in another
  case: a registered gate's directory, a kit's manifest, the interface's two files, the cited files and the files
  of `docs/figures/` are not, so where the file system does not tell case apart a name in another case
  (`model/Gate/`) is seen as the name.
- A directory is under `cells/` by the first characters of its name as the registry writes it: a name such as
  `cells/../layout/` counts as under it. `gates/run`'s check of the registry refuses a directory that does not end
  in a slash, and two that overlap (so `cells/` itself beside `cells/ring/`); by VIS5's reading of it, not run,
  it does not refuse a `..` part in a reserved parcel's directory.
- A pair of a data file is words found anywhere in the file: `"id": "M"`, `"enters": "second wave"`,
  `"PCI Express"` or `"profile": "..."` is found whatever entry holds it. What a figure draws from a data file is
  read from it by key; the pair is only its citation.
- The method figure's "run against stubs" is held to the registry: each registered gate has one or more controls
  that must fail and one or more that must pass in `gates/parcels.json`. Whether they were ever run is not looked
  at.
- The kinds a test of the tree is given, and the facts of each row of `STATES`, are the program's word: nothing
  checks that a test reads only facts of its kinds. The table's prose (what each text can say, the test that
  chooses or holds it) is the program's word too: its quotations of the drawn texts are made from `TX` (the
  script above), and nothing compares the rest with what the code does. A row that no text names in the state
  drawn is not refused: some rows are named only in some states (aim-tool while A is merged, par-x while X is
  merged), and a row named in no state would pass as well.
- The top `README.md`'s images (each figure shown once, as an image with an alternative text) are held by
  `tests/test_figures.py`, its test 4, not by the program.
- The layout is made for the tree's counts: three kits, three dividers, six protocols, four cell parcels and two of
  the second wave. A fourth kit's box is drawn over the aim figure's note on the first aim, and a fourth divider's
  column past the rates figure's right edge, with `--check` passing (WVIS2's runs, in cairosvg's drawing). Nothing
  checks where a text lies: that it stays inside the drawing or clear of another. A text given a width is held
  only to the estimate of its length above, which is no font's measure. Four cell parcels and two of the second
  wave are held to the README's words (above), so a fifth cell parcel or a third of the second wave stops the
  program until the words and the drawing are changed; a group's place in the drawing is the program's.
- A protocol added to or dropped from `spec/rates.json` stops the program with one `FAIL` line that names the six
  the aim figure draws and the texts drawn for them (the row of adapters, the description's count, the rates
  figure's cells): a stop on data, not on a parcel's work, until `make.py` is given the new list. A data file that
  is gone, or is not valid JSON, stops it with one `FAIL` line naming the file alone; a key of a data file that is
  gone, naming the file and the key; neither names a text. One file is not so: `spec/interface.json` is also one
  of the interface's two files (with `docs/interface.md`), which the aim figure shows as existing, so its absence
  is a state of the tree, looked for before the file is read: the `FAIL` line names the file and the texts that
  rest on it (the list of states above). Two rates of `spec/rates.json` with one oscillator frequency and
  one divider stop it naming the rates (the grid has one cell for them, with room for one rate), and so does a
  committed alternative whose oscillator frequency is not below the band of `spec/targets.json` (the footnote
  says "below the band"). A count the figures write in words has a word from one to ten; a count of none, or
  over ten, stops the program naming the text it is drawn in, since no sentence is written for none.
- "Merged" in a figure is the registry's mark and the work file's presence: it says nothing of whether the parcel's
  gate passes, nor of whether its work is what its README says. No figure says that a gate passes.
- `BUILT`'s words are each parcel's own README's; "No adapter is built" rests on PLAN.md D3's words as well (in
  `WORDS`). The program holds that the words stand there, not that a README is true of the work.
- The states other than the one of the tree are drawn by no test of the tree: `tests/test_figures.py` runs `--check`
  on the tree as it stands and on copies with one figure or one rate changed. The states VIS2 drew in copies on
  2026-12-15 (main before the merges, byte for byte as e0336f5 drew it; each of the six mixes of M, A and D between
  none and all three merged; and the tree itself) and the eight stops it made are recorded in the lead's working
  ledger, not in the tree (the copy of that ledger in `ledger/` ends on 2026-12-11). The verifier WVIS2 ran 122
  states in copies the same day, recorded there too. The states VIS3 drew in copies on 2026-12-16 (the sixteen
  mixes of M, A, X and D merged or not, and in each of the eight without X the four figures byte for byte as
  e5b0dc6's program drew them in the same copy; among them main before X's merge, whose four figures are byte for
  byte e5b0dc6's committed ones and whose `SOURCES.md` is not, as it names X's words; and the tree itself) and the
  nine stops it made are recorded in the lead's working ledger too. The states VIS4 drew in copies on 2026-12-17,
  in the image on aibox, are recorded there as well: the sixteen mixes, each drawn by 6045f88's program too in the
  same copy, whose figures differ from this program's only by the method figure's first step; three orders of the
  reserved parcels other than the registry's (two on the tree, one with no parcel merged), where 6045f88's program
  writes two cell parcels and four of the second wave; twenty-six stops, each one `FAIL` line; five states of this
  directory; and six breaks of the program, each ending as it should (four stopped by its check of its rows).
  The states VIS5 drew in copies on 2026-12-18, in the image on aibox, are recorded there as well: the sixteen
  mixes, each drawn by 4fb0f61's program too in the same copy, whose four figures are byte for byte this
  program's and whose `SOURCES.md` differs from this program's in one line, its paragraph on the program's words;
  twenty-two stops, each one `FAIL` line (sixteen of the data files: each of the five gone, a key of each gone,
  each not valid JSON, and `docs/interface.md` gone; three of a reserved parcel's directories, two or none; three
  of the rates: two in one cell, the alternative above the band or in it), 4fb0f61's program, run in the last six,
  drawing the figures in five and stopping in the one with no directory; and four breaks of
  the program's check of its rows, each ending as it should. VIS5's scripts that hold the sentences of `TX`
  (above) and the lists of the stops to the program ran on the desktop on the same day, and are recorded there.
- A parcel that is registered later, or R, has no sentence for its work: when its work file comes into the tree,
  marked or not, the program stops, and its words go into `BUILT` (and any text its work makes untrue into `TX`
  and `STATES`) before the figures are drawn again. So `tests/test_figures.py` fails on a seam that brings R's work
  into the tree until `make.py` is changed in that seam; and a run with any parcel's work in the tree before its
  mark is set stops the program the same way, M, A, X and D included.
- The lists of "What the SVG may hold" and the rule on attribute values are applied to what the program writes. A
  committed figure is held to them only through the byte comparison with that: a figure changed by hand fails as
  a difference, with no cause named. The rule on values names five forms and no others: a value such as `file:x`
  or `mailto:a` would pass it.
- A figure's meaning in a browser is not seen: the first figures were rendered with cairosvg only, with room left
  around every text; the figures of the merged tree were rendered with cairosvg by the verifier WVIS2, 700 and
  1400 pixels wide, which found no text out of its box or over another; those of the tree with X merged were
  rendered the same way by VIS3 on 2026-12-16 and looked at by eye, with nothing measured; no browser's rendering
  has been looked at.
- The colour pairs are the program's declared pairs; colour is never the only carrier of a meaning (a state is also a
  word or a dashed against a solid outline), but a dashed outline is explained by the legend of the figure that uses
  it (aim and parcels), not by a word inside each box. While A is not merged, the Process profile box has no word
  inside it that says it is not built, and the heading of its row has none either: only its dashed outline and the
  legend say so. Once A is merged its outline is solid and its words say "one for each kit".
- Colours, fonts, sizes, line weights and the corner radius `RX` are defined once at the head of `make.py`; two
  other radii are typed where used (`rx=2` on the small squares of the parcel cards, `rx=19` on the numbered circles).

Each figure has its own opaque white ground, so that it reads the same on GitHub's light and dark pages.

The captions and alternative texts below are the figure writer's. The top `README.md` shows each figure with an
alternative text of its own, and the first with a caption of its own; they differ from these in wording.

## fig-aim.svg: the aim

**Caption.** What OpenPHY aims to be: one shared lane under adapters for several protocols, made by a generator
from a process kit. The lane's written interface, the three kits, a process profile of each and the tool that
writes one exist today; everything dashed is the aim. No adapter is built: parcel D's Verilog is the adapter
skeleton.

**Alt text.** Diagram: a row of six protocol adapters (PCI Express, marked first aim, USB, SATA, DisplayPort,
1000BASE-X, XAUI) above the lane's written interface, above one shared lane. A process kit goes into a process
profile, one for each kit, and a generator, which gives back the lane. Solid outlines exist today; dashed outlines
are not built. Notes say that the tool that writes a kit's process profile is in the tree, and that parcel D's
Verilog is the adapter skeleton, not an adapter.

**Where.** In the top `README.md`, after the paragraph that ends "Read it first; nothing here outranks it."

**What it does not show.** The adapters are shown one per protocol because `docs/interface.md` says an adapter is one
per protocol; the tree does not say which adapters will be built, nor that all six names get one. Parcel D's
Verilog, 8b/10b coding, comma alignment, a pattern generator and checker (`rtl/README.md`), is not drawn as an
adapter: PLAN.md D3 calls it the adapter skeleton, which "tests the first coding layer only". The six names are
those that `spec/rates.json` gives for the ten rates, in an order of the figure's own (PCI Express first because
the README names it as the first aim). It shows no circuit, size, timing or schedule, and says nothing of which kit
comes first for silicon (the README says that is not decided). It does not draw parcel M's model: a time-step model
of the lane's receive clock recovery (`model/README.md`) is not the lane. Nor does it draw parcel X's work, "the
extraction flow, and the ring's prediction" (`calib/README.md`): the flow is not the generator, and the ring is
another design's. "Process profile" is drawn solid because
each kit's profile file is in the tree and parcel A, whose tool wrote them (`tools/profile/README.md`: "`profiles/<kit>.json`
at the root of the tree is what it wrote, byte for byte"), is merged; what a profile holds, and whether it is
right, the figure does not show. "Generator" is an aim box. The arrows are the README's one sentence, "a designer
gives it a process kit and it gives back a lane", drawn. "Exists today" is held to the existence of the
interface's two files, each kit's manifest and each kit's profile file, not to the interface or a profile being
complete. Not tested: that no adapter, no lane and no generator exists (see above).

## fig-rates.svg: the rates

**Caption.** The ten line rates of the plan's first range, each from an oscillator frequency and a divider (rate = N x
f_osc / divider, N = 4). Five oscillators serve all ten rates.

**Alt text.** Grid with five rows, one for each oscillator frequency (1.25, 1.35, 1.5, 1.5625 and 1.62 GHz) and three
columns, divider 4, 2 and 1. Each filled cell gives a line rate and its protocols, for example 1.25 GHz with divider
2 gives 2.5 Gb/s for PCI Express. Ten cells are filled.

**Where.** After the paragraph that begins "The first kit for silicon is not decided" in "State".

**What it does not show.** It is the plan: no oscillator, divider or lane exists (README: "The lane, its cells and
the adapters do not exist yet."). "No oscillator is built yet", and the note "No oscillator, divider or other cell
of the lane is built yet." (drawn once D is merged, in place of "No circuit of the PHY exists yet."), are held to
the test that no reserved parcel's directory (the ring, the rotator and dividers among them) is in the tree, and
that the work file of each registered parcel not merged is absent; no file of the tree is named for an oscillator.
Parcel M's model has a rotator at the oscillator's frequency in it (`model/README.md`): a model, not an
oscillator. Parcel X's ring is not drawn: it is another design's ring oscillator, on gf180mcu, whose periods
`calib/ring.py` predicts from that design's published extraction, which the parcel did not extract itself
(`calib/README.md`, "The ring"); it is no oscillator of this PHY and none of these five. Once X is merged, "No
oscillator is built yet" and the note are held by X's state and those words as well, and are drawn as before. It shows no jitter, phase noise or margin: whether a ring oscillator reaches these frequencies is the
open question of the first cell parcels. It shows the one route per rate that `spec/rates.json` holds, and the one
alternative route (2.5 Gb/s from 0.625 GHz) only as a footnote. The first aim is 5 Gb/s (2.5 accepted if unable),
which the grid does not mark. The figure computes N x f / divider for every cell from the data and stops if one
does not equal the file's rate; it stops too if two rates fall in one cell, or if the alternative is not below
the band (above). Each "serves N rates" count is held to the rows it counts.

## fig-parcels.svg: the parcels and their gates

**Caption.** The parcels of `gates/parcels.json`: five registered, each with its gate written; the work of M, A, X
and D is in the tree and marked merged, that of R not there yet; X's ring is another design's, not an oscillator of
this PHY; six reserved, a name and a directory only.

**Alt text.** Cards for five registered parcels (M, A, X, D, R) showing each parcel's gate directory as written and
registered and its work file, as in the tree and merged for M, A, X and D and as not there yet for R; a note under
them that X's ring is another design's ring oscillator, on gf180mcu, no oscillator of this PHY, its periods
predicted from that design's published extraction, which X did not extract; below, four reserved cell parcels (F1
to F4) and two reserved second-wave parcels (L and C), each with only its name and directory.

**Where.** In "State", after the paragraph that ends "this file does not summarise it."

**What it does not show.** What each gate checks (the README gives that), which gate has been verified or what a
verifier found (PLAN.md section 12 and each gate's README record that), whether a gate passes on this tree, the
order of the parcels beyond one sentence, and who writes each parcel. "Written" is held to the words "each written
before the work it judges" and to the test that the gate's directory exists; whether a gate is complete is not
shown. "Not there yet" is held to the test that the work file does not exist and no mark is set, and to the words
of `gates/run` that print a gate as not run when its parcel's work does not exist; it is not a prediction. "In the
tree, merged" is held to the test that the work file is a regular file and the registry marks the parcel merged,
to the registry's words on the mark ("when the lead merges its work; from then on its work must exist") and to
the words of that parcel's README naming its work; it is not a verdict. The note on X's ring, drawn while X is
merged, is held to X's state, to `calib/README.md`'s words on the ring (the design's published extraction, its
author's, simulated on gf180mcuD, which the parcel did not extract), to the top README's words on gate X's ring ("a
gf180mcu ring oscillator") and on the cell parcels, and to the test that no reserved parcel's directory is in the
tree; it says nothing of whether the prediction is right, nor of the measurement it is set beside. The figure is
drawn again for each state the program has sentences for, and is not to be rewritten by hand when M, A, X or D
changes state; R's work in the tree, or a work file and a mark that disagree, stops the program (it writes no card
for that state) until `make.py` is given words for it. The sentence "They start when A's SG13G2 profile has passed its seam test" is the
README's for the four cell parcels only; the figure does not say whether that has happened, nor when the second
wave starts beyond its being later.

## fig-method.svg: how the work is done

**Caption.** The method as the README and the plan tell it: the lead's gate first, a parcel that may not change it, a
verifier told to refute on copies with planted errors, a merge through a staging branch, and the one command.

**Alt text.** Five boxes joined by downward arrows: the lead writes the gate first; the parcel builds what must pass
the gate; a verifier is told to refute; the work is merged; the one command, python -I gates/run, checks the tree.
Below them, which gates the one command reports as not run and which it runs on their parcels' work.

**Where.** In "How the work is done", after "Read this before anything else here is judged."

**What it does not show.** Who the agents are or which model each uses, the ledger, the owner's decisions, how many
rounds a verifier takes, what the verifiers have found (a rate of catches is in PLAN.md section 8, which says it is
a rate for that setting), or how long anything takes. The figure does not draw the working record (the README's
bullet that begins "A working record"). The README gives its steps no order; the numbers 1 to 5 and the arrows are the
figure's own. The tree supports two of the orderings: that a gate is written before the work it judges (step 1
before step 2: "each written before the work it judges") and that a merge goes past a verifier (step 3 before step 4:
PLAN.md section 8). The other placements, and the arrow from each box to the next, are the figure's own. Step 5 sits
last only because the figure stacks the steps; the README does not say when the command is run, beyond that it judges
a registered parcel. A verifier's findings and the lead's answers are not drawn (no loop). The lines under the steps
say which gates the one command reports as not run and which it runs on their parcels' work, by the words of
`gates/run` and the tests of the tree (work file and mark); no run of the one command on the tree is behind them,
and they do not say whether a gate passes.

## Sources

[SOURCES.md](SOURCES.md) is the table of every title, description and text of every figure, each with the file of
the tree and the words there, and the table of the texts that depend on the tree. The program writes it whole, and
`--check` compares it. It holds no line number, since lines move when a file is edited;
`python3 -I -B docs/figures/make.py --sources` prints, for every cited pair, the file, the line where the words
stand now, and the words. The check holds that the quoted words stand in the file; it does not hold that they still
mean what the figure says.
