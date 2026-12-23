# Figures for the README

Four original drawings, one program. `python3 -I -B docs/figures/make.py` writes them and `SOURCES.md`;
`python3 -I -B docs/figures/make.py --check` writes nothing, prints one line a file and exits 0 if all holds, 1 if
not; `python3 -I -B docs/figures/make.py --sources` prints every cited pair with the line where it stands now.
It takes one of the two, or none: any other argument, or more than one (`--check --sources` among them), is refused
with one line beginning `FAIL` and exit 2, before anything is read or written.
No fault of the tree or of the program ends in a traceback: each ends in one line beginning `FAIL` and exit 1.

## What the program holds, member by member

The program reads the tree's data files (`spec/rates.json`, `spec/interface.json`, `spec/targets.json`,
`gates/parcels.json`, `env/kits.json`) for every number and name they hold, including the counts and lists in each
figure's title and description. A key it reads there that is gone, a file that is missing, or a protocol dropped from
the rates ends in one `FAIL` line naming it. The words the data files cannot give stand in one table (`WORDS`), each
with a file and the words as they stand there; none of them says which parcel's work is in the tree. The words that
name a merged parcel's work stand in a second table (`BUILT`), each from that parcel's own README: for M,
`model/README.md`; for A, `tools/profile/README.md`; for X, `calib/README.md`; for D, `rtl/README.md`; for R,
`reference/README.md`. They are cited only when that parcel is merged. Each figure's description, and every text that
names a row of the fourth table (below), is made of the words of a third (`TX`), the cited words, the data and the
counts the program writes in words, and of no words written elsewhere in the program; no other text a figure draws
repeats a sentence of `TX`'s. The fourth (`STATES`) says which texts depend on the tree, what each can say, what
chooses it, and the kinds of fact it rests on, and quotes those texts from `TX`. A script of VIS5's held this over the
whole program on 2026-12-18, and over the program as VIS6 and as VIS7 left it on 2026-12-21 (recorded in the lead's
working ledger, below), and not over it as SH1 changed it later that day (the warning of a looser line); the
program itself does not hold it, so a later edit can break it unseen.

Held on every run (all by the program's code; nothing here is held by a reader's say-so):

- **Cited words.** Each pair (file, words) is looked up in the file, every run of white space made one space on both
  sides. A pair that is not there stops the program, naming the file and the words; a cited file that is gone, cannot
  be read or is not UTF-8 stops it naming the file. This holds that the words stand in the file. It does not hold that
  they still mean what the figure says.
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
- **The cell parcels and the second wave.** A cell parcel is a parcel with every directory under `cells/` (the
  directory the README's words on the cell parcels give), registered or reserved. Registered and reserved together
  they must be as many as those words say ("the four cell parcels"), in any mix: the parcels figure draws a
  registered one on a registered parcel's card and a reserved one on a reserved parcel's. The reserved parcels are
  drawn in two groups, the cell parcels (only when one or more are reserved) and the second wave. Each is sorted by
  its own entry in `gates/parcels.json`, never by its place in the list: a reserved cell parcel does not enter the
  second wave; a parcel of the second wave has `"enters": "second wave"` and no directory under `cells/`. The second
  wave must be the parcels the README names ("then a second wave, the layout route and the planner"), by the
  registry's names, in any order. A parcel in neither group, or a group other than the words, stops the program with
  one `FAIL` line naming the parcel or the group. A reserved parcel whose entry lists other than one directory stops
  it too, naming the parcel and its directories: its card has room for one, under a heading that says "a name and a
  directory only". Within a group the cards are drawn in the registry's order.
- **A registered cell parcel with no work.** Before a cell parcel is registered, anything at its directory's name
  stops the program. Once it is, its gate stands there, and anything beside the gate stops it (a cell written under
  another name than the registry's work file, or before the mark is set, among them), as does a directory of the
  parcel's that is itself a link, with one `FAIL` line naming the parcel and what stands there. The figures say that
  no cell of the lane is built, and this is what holds it. For the other registered parcels only the work file is
  looked at (below).
- **A stand-in is said.** Where every control of a registered gate that must pass has a `stand_in` in
  `gates/parcels.json`, the parcels figure says on that gate's card, and the method figure in its first step, "WARNING:
  STAND-IN, NOT A CIRCUIT", the one command's own words, and that only an interpolator of ideal elements has passed
  the gate, at a looser line; both descriptions say it too. The words are held to each such `stand_in`: one that does
  not say "An interpolator of ideal elements" and "judged at a looser line" stops the program. A gate of which one
  such control has a `stand_in` and another has none gets no warning, nor does a control that must fail: the one
  command says those (the top README, "A control that is a stand-in").
- **A looser line is said.** Where every control of a registered gate that must pass has a `looser_line` in
  `gates/parcels.json`, the parcels figure says on that gate's card, and the method figure in its first step,
  "WARNING: LOOSER LINE, NOT THE PASS LINE", the one command's own words, and of each such control a sentence of
  the program's words with the registry's in it: "Its control that must pass is" on the card, "Gate F3's control
  that must pass is" (with the gate's id) in the method figure, "One of ..." for a gate with more than one, then its
  `looser_line` as the registry has it, over as many lines as it takes. Gate F3's today is "judged at a looser
  line: 2.5 Gb/s only, where the gate also runs 5 Gb/s, and the uncorrelated jitter held to 0.08 UI, where the pass
  line is 0.01 UI". Both descriptions say it too. Each such `looser_line` is held to the words "judged at a looser
  line": one that does not say them stops the program. One taken away takes the warning with it, and `--check` then
  finds the two figures changed; `tests/test_figures.py`, its test 5, holds both in copies of the tree. A gate of
  which one control that must pass has a `looser_line` and another has none gets no warning, nor does a control that
  must fail: the one command says those (the top README, "A control judged at a looser line"). Where a gate has both
  warnings, the stand-in's is drawn first, as the one command says them. The program finds each `looser_line` in
  `gates/parcels.json` as JSON spells it there, as it does every string of a data file that a figure cites by its
  value (an `id`, a `name`, a `gate`, a `work`, an `enters`, a reserved parcel's directory, a kit's `manifest` and
  `profile`, a service, a protocol, the list of what an adapter owns, and each row of the rates figure whole): a
  quotation mark or a backslash written escaped, a slash written `\/`, or any letter written as `\uXXXX` is found, and
  `SOURCES.md` cites the words as the file spells them, but for white space: a value, like every pair, is cited from
  the file's text with each run of white space made one space (`normed`), so two spaces in a row, or a letter that
  Python counts as white space written as it is (U+00A0, U+0085, U+2028 and U+3000 among them), is cited as one space,
  while an escape such as `\t` or `\u00a0` is cited as it is written. That search has no limit of spelling now that
  SH1 knows of. `tests/test_figures.py`, its test 6, holds it on a copy whose gate F3 `looser_line` has a quotation
  mark and a letter outside ASCII added, written so; and SH1 saw it on 2026-12-22 in a copy with every such string of
  the four data files written wholly as escapes, where the four figures came out byte for byte as the tree's and only
  the citations of `SOURCES.md` differed (the program before that day stopped on the first). Limits stand, of drawing
  and not of the search, by SH1's runs on aibox the same day, each in a copy whose gate F3 `looser_line` had one
  character more, written as JSON escapes it, once at its end and once between two letters. A sentence holding half of
  a surrogate pair alone (`\ud800`) stops the program with one `FAIL` line, as UTF-8 cannot write it, and one holding
  a line feed stops it with one `FAIL` line, "the texts of fig-parcels.svg found in its written SVG are not the texts
  the program drew"; both stop before anything is written, so the files on disk are left as they were. One holding a
  carriage return ends with exit 1 and two `FAIL` lines, "fig-parcels.svg: line endings" and the same of
  `fig-method.svg`, after the program has written all four figures and `SOURCES.md`: the parcels and method figures
  and `SOURCES.md` are left on disk holding it, both figures well-formed XML. One holding a character that XML 1.0
  does not allow (every control character from U+0000 to U+001F but the tab, the line feed and the carriage return,
  and U+FFFE and U+FFFF; SH1 ran U+0000, U+0001, U+0008, U+000B, U+000C, U+001F, U+FFFE and U+FFFF) is drawn as it is
  into both figures with exit 0 and no `FAIL` line, and neither figure is then well-formed XML; with U+0001, the one
  SH1 looked for there, `SOURCES.md` holds it too. A tab, U+007F, U+0085, U+00A0 and U+2028 were drawn with exit 0
  into figures that are well-formed XML. Whether `gates/run` takes such a sentence was not tried. The words of `WORDS`
  that the program cites from a data file, and the numbers it cites outside the rates figure's rows, are looked for as
  the program writes them: a data file that writes one of those another way stops the program.
- **Each text names its row.** Every text that rests on a test of the tree names its row of the `STATES` table (the
  What column of `SOURCES.md` gives it as "row ..."), and the program holds, on every run, that the row is of the
  text's own figure and that its facts take in the kind of every test the text rests on; so a `FAIL` line for a
  state of that kind names the text. A text that rests on a test and names no row stops the program. This is held in
  the state the program draws, and in no other: in another state a text rests on other tests. A key that the table
  gives twice, or a fact in it that is none of the kinds, stops the program in every state.
- **The tables.** `--check` compares `SOURCES.md` with what the program would write from the figures it writes:
  every title, description and text of every figure has a row, and no row is of a text not in its figure. Under each
  figure's heading `SOURCES.md` gives two counts made two ways: the rows the program writes, and the titles,
  descriptions and texts found by parsing the written SVG. Above them it names the state it was drawn for.
- **Texts chosen from the tree.** Each registered parcel is in one of two states the program has sentences for: *not
  there yet* (its work file absent and no `"merged"` mark in `gates/parcels.json`) or *merged* (its work file a
  regular file of the tree, the mark set, and words for it in `BUILT`). The kits' profile files are all absent while
  the parcel they are due with (`kit_profiles`, A) is not merged, and all regular files once it is. With M, A, X, D
  and R each merged or not there yet, and each of the four cell parcels registered with no work there or reserved,
  that is 512 states, each with its sentences but one: all five merged and no cell parcel registered is every parcel
  merged, a stop (below). The aim figure's process profile box and its note on the tool follow A; its note on circuits
  and adapters, and the rates figure's note, follow D; its note on the generator of reference circuits follows R; the
  parcels figure's note on X's ring (two lines under the cards of the merged parcels, and a sentence of its
  description) follows X, and its note on R's circuits (one line, and a sentence) follows R; the parcels figure's
  subtitle, description, key, headings and cards and the method figure's last lines follow every parcel. The texts
  that X's ring, or a reference circuit of R's, a ring among them, could be taken to contradict (the rates figure's
  "no oscillator ... of this PHY is built" in its description and subtitle, its note under the grid, and the aim
  figure's note on circuits, "No circuit of the PHY exists yet.", which is drawn only while D is not merged) are drawn
  the same whether X or R is merged or not; once one is, each is held by its state and by its README's words on the
  ring or the circuits as well. Once D is merged the aim figure's note is on adapters ("No adapter is built: ..."),
  not on circuits, and X's state holds nothing of it. Every other state has no sentence. These are all such states, in
  the order the program looks for them: a registered gate's directory, a kit's manifest or a file of the interface
  missing; a registered gate's directory that is a link; a parcel id given twice; a parcel `BUILT` names that the
  registry does not register; a merged parcel whose README no longer holds the words `BUILT` cites (its README gone
  among them); a reserved parcel's directory, or anything at its name, in the tree (a directory, a file, a link, a
  broken link); a registered cell parcel with no work file whose directory is a link or holds anything beside its
  gate; a work file, a kit profile file or a reserved directory present in another letter case (only where the file
  system tells case apart); a reserved parcel in neither group; a reserved parcel with other than one directory; cell
  parcels other in number than the README's words; a second wave other than the parcels the README names; a gate with
  no control that must fail or none that must pass; a gate whose every control that must pass is a stand-in, in other
  words than the figures have; a gate whose every control that must pass is judged at a looser line, in other words
  than the figures have; a work file present that is not a regular file, present and not marked, or marked and
  absent; a parcel merged that `BUILT` has no words for (a cell parcel's among them); the kits' profiles due with
  another parcel than A; some kit profile files present while A is not merged, or one missing once it is; every parcel
  merged. In such a state the program draws nothing and stops with one `FAIL` line that names the state and the texts
  of the `STATES` table whose facts are of its kind. That table is the last of `SOURCES.md`.

Limits of the checks, stated plainly:

- The contrast check (4.5 to 1 or more, the WCAG formula) takes the ground a text stands on from what the program
  declares for that text (its `bg`), not from the drawing, and applies 4.5 to every text size. A text drawn on a
  ground the program does not declare for it would not be seen. The check is of texts only: the colours of lines,
  outlines and shapes on their ground are not checked.
- Not tested, because no file of the tree is named for it: that the lane or the generator does not exist (the aim
  figure's "(aim)" boxes for them), and that no adapter exists. Once D is merged, "No adapter is built" and the
  adapters' "(aim)" rest on words, not on a test: PLAN.md D3's "Round 1's adapter skeleton tests the first coding
  layer only; the full test is each adapter as it is written", and `rtl/README.md`'s heading, "the adapter skeleton".
  Before it, the work file of parcel D is tested as well. A sentence that says "not built" is tested through the
  proxies here, not through the thing itself. Once R is merged, that its generator makes reference circuits and not a
  lane, and that none of them is a circuit of this PHY, rest on `reference/README.md`'s words ("the generator of the
  reference circuits", what it writes) and on the top README's ("a set of reference circuits, simple circuits and
  devices with published figures", "No circuit, oscillator or lane of this PHY exists"). Once X is merged, that X's
  ring is another design's and no oscillator of this PHY rests on `calib/README.md`'s words ("the design's published
  extraction of the whole tile", "its author's Magic extraction of the tile's GDS", "This parcel did not extract the
  ring itself"), on the top README's ("a gf180mcu ring oscillator"; no oscillator of this PHY exists) and on the tests
  that no reserved directory is in the tree and that a registered cell parcel's, `cells/ring/` among them, holds
  nothing but its gate; nothing tests the ring's files themselves.
- The choice of a text looks at the one work file the registry names for each registered parcel, at each reserved
  parcel's directories and `enters`, at what stands beside the gate of a registered cell parcel with no work file, at
  each kit's profile file, at a registered parcel's `"merged"` mark and at the `stand_in` and `looser_line` of its
  controls, and at nothing else. Work that comes into the tree where none of these looks is not seen, and a
  sentence that says it is not built then stands untrue with `--check` passing: a registered parcel's work under
  another name than its work file, or in another directory, unless it is in a directory that is looked at whole. Two
  are: a reserved parcel's (anything at its name stops the program), and a registered cell parcel's with no work
  file (anything beside its gate, under any name, stops it; above, "A registered cell parcel with no work"). A
  merged parcel is held to its work file and the mark, and to its README by the words cited from it; a merged
  parcel whose other files are gone is not seen.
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
  (`model/Gate/`) is seen as the name. A registered gate's directory that is itself a link stops the program (VIS6's
  runs, below); a link higher in its path (`model` for `model/gate`), or in the path of a work file or of a kit's
  profile file, is not looked for, and the figures are drawn (run by VIS6 for `model`). `gates/run` refuses any link
  in the tree (its rule R1; by VIS6's reading of it, not run).
- A directory is under `cells/` by the first characters of its name as the registry writes it: a name such as
  `cells/../layout/` counts as under it. `gates/run`'s check of the registry refuses a directory that does not end
  in a slash, and two that overlap (so `cells/` itself beside `cells/ring/`); by VIS5's reading of it, not run,
  it does not refuse a `..` part in a reserved parcel's directory.
- A pair of a data file is words found anywhere in the file: `"id": "M"`, `"enters": "second wave"`,
  `"PCI Express"` or `"profile": "..."` is found whatever entry holds it. What a figure draws from a data file is
  read from it by key; the pair is only its citation.
- The method figure's "run against stubs" is held to the registry: each registered gate has one or more controls
  that must fail and one or more that must pass in `gates/parcels.json`. Whether they were ever run is not looked
  at, nor is the line a control is judged at but where its entry says it (a `looser_line` or a `stand_in`, above):
  a control that must pass, judged at a looser line, whose entry has no `looser_line` gets no warning.
- The words on a stand-in are cited from anywhere in `gates/parcels.json` and tested in the entries of the gate they
  are said of; whether a `stand_in` is true, and whether a control without one is a circuit, nothing here looks at.
  So are the words "judged at a looser line" for a looser line; each `looser_line` drawn is read from its entry and
  cited as its key and its words, found anywhere in the file. Whether a `looser_line` is true, and whether a
  control without one is judged at the pass line, nothing here looks at.
- The kinds a test of the tree is given, and the facts of each row of `STATES`, are the program's word: nothing
  checks that a test reads only facts of its kinds. The table's prose (what each text can say, the test that
  chooses or holds it) is the program's word too: its quotations of the drawn texts are made from `TX` (the
  script above), and nothing compares the rest with what the code does. A row that no text names in the state
  drawn is not refused: some rows are named only in some states (aim-tool while A is merged, par-x while X is
  merged, par-stand and me-stand while a gate has only stand-ins, par-looser and me-looser while every control
  that must pass of a gate has a `looser_line`, me-desc while either is so), and a row named in no state would pass
  as well.
- The top `README.md`'s images (each figure shown once, as an image with an alternative text) are held by
  `tests/test_figures.py`, its test 4, not by the program.
- The layout is made for the tree's counts: three kits, three dividers, six protocols, nine registered parcels, up to
  four reserved cell parcels and two of the second wave. A fourth kit's box is drawn over the aim figure's note on the
  first aim, and a fourth divider's column past the rates figure's right edge, with `--check` passing (WVIS2's runs,
  in cairosvg's drawing). Nothing checks where a text lies: that it stays inside the drawing or clear of another. A
  text given a width is held only to the estimate of its length above, which is no font's measure. Four cell parcels
  and two of the second wave are held to the README's words (above), so a fifth cell parcel or a third of the second
  wave stops the program until the words and the drawing are changed; a group's place in the drawing is the program's.
- A protocol added to or dropped from `spec/rates.json` stops the program with one `FAIL` line that names the six
  the aim figure draws and the texts drawn for them (the row of adapters, the description's count, the rates
  figure's cells): a stop on data, not on a parcel's work, until `make.py` is given the new list. A data file that
  is gone, or is not valid JSON, stops it with one `FAIL` line naming the file alone; a key that the program reads
  from a data file and that is gone, naming the file and the key; neither names a text. One file is not so:
  `spec/interface.json` is also one of the interface's two files (with `docs/interface.md`), which the aim figure
  shows as existing, so its absence is a state of the tree, looked for before the file is read: the `FAIL` line names
  the file and the texts that rest on it (the list of states above). An `about` key is read by no figure, but words of
  three of them are cited (`WORDS`): that of `spec/rates.json`, that of its committed alternative and that of
  `gates/parcels.json`. One of these that is gone stops the program as any cited words that are gone do, naming the
  file and the words, not the key. A rate of `spec/rates.json` that is not N x f_osc / divider, or whose oscillator
  frequency or divider is outside the band or the dividers of `spec/targets.json`, stops it naming the rate. Two rates
  with one oscillator frequency and one divider stop it naming the rates (the grid has one cell for them, with room
  for one rate), and so does a committed alternative whose oscillator frequency is not below the band of
  `spec/targets.json` (the footnote says "below the band"). A count the figures write in words has a word from one to
  ten; a count of none, or over ten, stops the program naming the text it is drawn in, since no sentence is written
  for none.
- Of the rates' data the program does not hold (each run by VIS6, below): that a rate's `id` is its own (two rates may
  have one; the figure draws no id, and a stop that names a rate by it is then not plain); that the committed
  alternative's line rate is N x f_osc / divider, or that its divider is one of `spec/targets.json`'s (the footnote
  draws what the entry says). `gates/run` refuses each of the three (`check_rates`; by VIS6's reading of it). Of the
  band (`frame.band_ghz` of `spec/targets.json`) the first two numbers are read. A third is not seen and the figures
  are drawn, since the cited pair, the band with two numbers, still stands in gate F4's pass lines; with a third
  number there as well the program stops on the cited words. A band of one number stops it with a line that names
  Python's fault and not the band.
- "Merged" in a figure is the registry's mark and the work file's presence: it says nothing of whether the parcel's
  gate passes, nor of whether its work is what its README says. No figure says that a gate passes on a parcel's
  work. The warning on a stand-in says that a control has passed its gate: that rests on the registry's entry of a
  control that must pass, and no run is looked at. The warning of a looser line says, in the entry's words, the
  line a control that must pass is judged at, and not whether it passed; no run is looked at for it either.
- `BUILT`'s words are each parcel's own README's; "No adapter is built" rests on PLAN.md D3's words as well (in
  `WORDS`). The program holds that the words stand there, not that a README is true of the work.
- The states other than the one of the tree are drawn by no test of the tree but two. `tests/test_figures.py` runs
  `--check` on the tree as it stands and on copies with one figure or one rate changed, whose parcels, registry and
  work are the tree's (its tests 1 to 3). Its test 5 runs `--check` on copies whose registry has lost a `looser_line`,
  a state with no warning of it, or whose `looser_line` has lost the words "judged at a looser line", which stops the
  program; its test 6 runs the program and then `--check` on a copy whose `looser_line` has a quotation mark and a
  letter outside ASCII added, a state whose warning holds them. Neither keeps what it draws: test 5 holds only that
  `--check` finds the parcels and method figures changed, or names the gate in its `FAIL` line, and test 6 that the
  program exits 0 with no `FAIL` line, that those two figures hold the words added and `SOURCES.md` the `looser_line`
  as the copy's registry spells it, and that `--check` then exits 0. The states VIS2 drew in copies on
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
  the program's check of its rows, each ending as it should. VIS5's scripts that hold the sentences of `TX` (above)
  and the lists of the stops to the program ran on the desktop on the same day, and are recorded there. The states
  VIS6 drew in copies on 2026-12-21, in the image on aibox, are recorded there as well: the sixteen mixes, each drawn
  by b5a04b7's program too in the same copy, whose four figures are byte for byte this program's and whose
  `SOURCES.md` differs from this program's in one line, its paragraph on the stops; twenty-four stops, each one `FAIL`
  line and exit 1 (five of R's work or mark, or of every parcel merged; three of a gate's directory: a link, a broken
  link, gone; four of a parcel id given twice; three of an `about` gone; three of a rate; two of a cited file, gone or
  not UTF-8; two of the `STATES` table; two of the band), b5a04b7's program, run in all of them but the two of the
  table, drawing the figures in four (the link, and an id twice registered, twice reserved, and once each); the five
  drawn states that the limits above tell (a link above a gate's directory, two rates with one `id`, the alternative's
  line rate and its divider changed, a third number in the band); and thirteen wrong sets of arguments, each refused
  with exit 2 and nothing written, in a copy with one figure changed and in another with two data files gone too.
  VIS5's two scripts, the second given the two new stops, ran on this program on the desktop on that day. The states
  VIS7 drew in copies on 2026-12-21, in the image on aibox, are recorded there as well: the 512 mixes above, 511
  drawn and the one of every parcel merged stopped; and sixty-two others. Fifty-one of those are stops, each one
  `FAIL` line and exit 1 (among them a cell's work under the registry's name and under another, a directory, a file
  and a link beside a cell's gate, a cell parcel dropped, a fifth one, and a stand-in in other words). Eleven are
  drawn (F3 taken back to reserved; the registered cell parcels in another order; four of the stand-ins: none, one of
  two controls, one gate more, every gate; and five that the limits above tell, among them a file directly in
  `cells/`, which is not seen). In each drawn state VIS7's script held the cards, the notes and the warnings to the
  registry, no text under 14 units, and, by the widths of `CHAR`, no text over another, over a line, over a frame's
  edge or outside the picture. VIS5's two scripts, the second given the two new stops, ran on this program as well.
- A cell parcel, or a parcel registered later, has no sentence for its work: when its work file comes into the tree,
  marked or not, the program stops, and its words go into `BUILT` (and any text its work makes untrue, "No oscillator,
  divider or other cell of the lane is built yet." first, into `TX` and `STATES`) before the figures are drawn again.
  So `tests/test_figures.py` fails on a seam that brings a cell's work into the tree until `make.py` is changed in
  that seam; and a run with any parcel's work in the tree before its mark is set stops the program the same way, M, A,
  X, D and R included. A cell parcel taken back from registered to reserved, its gate's directory out of the tree with
  it, needs no change here: the figures are drawn again by the program (the top `README.md` is then to be changed by
  hand).
- The lists of "What the SVG may hold" and the rule on attribute values are applied to what the program writes. A
  committed figure is held to them only through the byte comparison with that: a figure changed by hand fails as
  a difference, with no cause named. The rule on values names five forms and no others: a value such as `file:x`
  or `mailto:a` would pass it.
- A figure's meaning in a browser is not seen: the first figures were rendered with cairosvg only, with room left
  around every text; the figures of the merged tree were rendered with cairosvg by the verifier WVIS2, 700 and 1400
  pixels wide, which found no text out of its box or over another; those of the tree with X merged were rendered the
  same way by VIS3 on 2026-12-16 and looked at by eye, with nothing measured; and those of the tree with R merged and
  the cell gates registered by VIS7 on 2026-12-21, also on a light and on a dark page, and looked at by eye the same
  way; no browser's rendering has been looked at. The parcels and method figures as SH1 drew them again on
  2026-12-21, with gate F3's warning, were rendered by SH1 the same day with cairosvg 2.9.1, in the image on aibox,
  700 and 1400 pixels wide, on their own white ground, and looked at by eye: no text was seen out of its box or over
  another. Nothing was measured, and no script has looked at where their texts lie.
- The colour pairs are the program's declared pairs; colour is never the only carrier of a meaning (a state is also a
  word or a dashed against a solid outline), but a dashed outline is explained by the legend of the figure that uses
  it (aim and parcels), not by a word inside each box. The parcels figure has three kinds of card, told apart by
  their outline and ground, by the key and by the heading each stands under; that a gate waits is also said on its
  card ("not there yet" beside a dashed square). While A is not merged, the Process profile box has no word
  inside it that says it is not built, and the heading of its row has none either: only its dashed outline and the
  legend say so. Once A is merged its outline is solid and its words say "one for each kit".
- Colours, fonts, sizes, line weights, the three kinds of card and the corner radius `RX` are defined once at the head
  of `make.py`; two other radii are typed where used (`rx=2` on the small squares of the parcel cards, `rx=19` on the
  numbered circles).

Each figure has its own opaque white ground, so that it reads the same on GitHub's light and dark pages.

The captions and alternative texts below are the figure writer's. The top `README.md` shows each figure with an
alternative text of its own, and the first with a caption of its own; they differ from these in wording.

## fig-aim.svg: the aim

**Caption.** What OpenPHY aims to be: one shared lane under adapters for several protocols, made by a generator
from a process kit. The lane's written interface, the three kits, a process profile of each and the tool that
writes one exist today; everything dashed is the aim. No generator of a lane is built: parcel R's makes reference
circuits. No adapter is built: parcel D's Verilog is the adapter skeleton.

**Alt text.** Diagram: a row of six protocol adapters (PCI Express, marked first aim, USB, SATA, DisplayPort,
1000BASE-X, XAUI) above the lane's written interface, above one shared lane. A process kit goes into a process
profile, one for each kit, and a generator, which gives back the lane. Solid outlines exist today; dashed outlines
are not built. Notes say that the tool that writes a kit's process profile is in the tree, that parcel R's generator
makes reference circuits and not a lane, and that parcel D's Verilog is the adapter skeleton, not an adapter.

**Where.** In the top `README.md`, after the paragraph that ends "Read it first; nothing here outranks it."

**What it does not show.** The adapters are shown one per protocol because `docs/interface.md` says an adapter is one
per protocol; the tree does not say which adapters will be built, nor that all six names get one. Parcel D's Verilog,
8b/10b coding, comma alignment, a pattern generator and checker (`rtl/README.md`), is not drawn as an adapter: PLAN.md
D3 calls it the adapter skeleton, which "tests the first coding layer only". The six names are those that
`spec/rates.json` gives for the ten rates, in an order of the figure's own (PCI Express first because the README names
it as the first aim). It shows no circuit, size, timing or schedule, and says nothing of which kit comes first for
silicon (the README says that is not decided). It does not draw parcel M's model: a time-step model of the lane's
receive clock recovery (`model/README.md`) is not the lane. Nor does it draw parcel X's work, "the extraction flow,
and the ring's prediction" (`calib/README.md`): the flow is not the generator, and the ring is another design's.
Parcel R's generator (`reference/README.md`) is told in a note and not drawn: it writes the reference circuits that
gate R asks for, and "Generator" in the figure is the one that gives back a lane. "Process profile" is drawn solid
because each kit's profile file is in the tree and parcel A, whose tool wrote them (`tools/profile/README.md`:
"`profiles/<kit>.json` at the root of the tree is what it wrote, byte for byte"), is merged; what a profile holds, and
whether it is right, the figure does not show. "Generator" is an aim box. The arrows are the README's one sentence, "a
designer gives it a process kit and it gives back a lane", drawn. "Exists today" is held to the existence of the
interface's two files, each kit's manifest and each kit's profile file, not to the interface or a profile being
complete. Not tested: that no adapter, no lane and no generator exists (see above).

## fig-rates.svg: the rates

**Caption.** The ten line rates of the plan's first range, each from an oscillator frequency and a divider (rate = N x
f_osc / divider, N = 4). Five oscillators serve all ten rates.

**Alt text.** Grid with five rows, one for each oscillator frequency (1.25, 1.35, 1.5, 1.5625 and 1.62 GHz) and three
columns, divider 4, 2 and 1. Each filled cell gives a line rate and its protocols, for example 1.25 GHz with divider
2 gives 2.5 Gb/s for PCI Express. Ten cells are filled.

**Where.** After the paragraph that begins "The first kit for silicon is not decided" in "State".

**What it does not show.** It is the plan: no oscillator, divider or lane exists (README: "The lane, its cells and the
adapters do not exist yet."). "No oscillator of this PHY is built", and the note "No oscillator, divider or other cell
of the lane is built yet." (drawn once D is merged, in place of "No circuit of the PHY exists yet."), are held to the
tests that no reserved parcel's directory is in the tree, that the work file of each registered parcel not merged is
absent, and that nothing but its gate stands in the directory of a registered cell parcel (the ring's, and the rotator
and dividers', among them), and to the top README's words that no circuit, oscillator or lane of this PHY exists.
Parcel M's model has a rotator at the oscillator's frequency in it (`model/README.md`): a model, not an oscillator.
Parcel X's ring is not drawn: it is another design's ring oscillator, on gf180mcu, whose periods `calib/ring.py`
predicts from that design's published extraction, which the parcel did not extract itself (`calib/README.md`, "The
ring"); it is no oscillator of this PHY and none of these five. Nor is the ring of 13 stages that parcel R's generator
writes as a reference circuit (`reference/README.md`, sg-s-ring), which is made to be set beside another chip's
measured ring. Once X or R is merged, the two texts are held by its state and those words as well, and are drawn as
before. It shows no jitter, phase noise or margin: whether a ring oscillator reaches these frequencies is the open
question of the first cell parcels. It shows the one route per rate that `spec/rates.json` holds, and the one
alternative route (2.5 Gb/s from 0.625 GHz) only as a footnote. The first aim is 5 Gb/s (2.5 accepted if unable),
which the grid does not mark. The figure computes N x f / divider for every cell from the data and stops if one does
not equal the file's rate; it stops too if two rates fall in one cell, or if the alternative is not below the band
(above). Each "serves N rates" count is held to the rows it counts.

## fig-parcels.svg: the parcels and their gates

**Caption.** The parcels of `gates/parcels.json`: nine registered, each with its gate written. The work of M, A, X, D
and R is in the tree and marked merged; the gates of the four cell parcels, F1 to F4, wait for work that is not there
yet, and only an interpolator of ideal elements has passed F4's, at a looser line: a stand-in, not a circuit. F3's
control that must pass is judged at a looser line, not the pass line: 2.5 Gb/s only, where the gate also runs 5 Gb/s,
and the uncorrelated jitter held to 0.08 UI, where the pass line is 0.01 UI. X's ring is another design's, and R's
circuits are reference circuits: neither is a circuit of this PHY. Two parcels are reserved, a name and a directory
only.

**Alt text.** Cards of three kinds, with a key. Solid blue cards on a blue ground, "gate and work in the tree": M, A, X,
D and R, each with its gate directory, as written and registered, and its work file, as in the tree and merged; under
them, notes that X's ring is another design's ring oscillator, on gf180mcu, no oscillator of this PHY, its periods
predicted from that design's published extraction, which X did not extract, and that R's circuits are reference
circuits with published figures, none a circuit of this PHY. Cards with a solid blue outline on white, "gate only, its
work awaited": F1, F2, F3 and F4, each with its gate directory and, beside a dashed square, its work file, not there
yet; F3's card adds a warning, "LOOSER LINE, NOT THE PASS LINE": its control that must pass is judged at a looser
line: 2.5 Gb/s only, where the gate also runs 5 Gb/s, and the uncorrelated jitter held to 0.08 UI, where the pass line
is 0.01 UI; F4's card adds a warning, "STAND-IN, NOT A CIRCUIT": only an interpolator of ideal elements has passed
this gate, at a looser line. Dashed amber cards, "reserved: neither": L and C of the second wave, each with only its
name and directory.

**Where.** In "State", after the paragraph that ends "this file does not summarise it."

**What it does not show.** What each gate checks (the README gives that), which gate has been verified or what a
verifier found (PLAN.md section 12 and each gate's README record that), whether a gate passes on this tree, the order
of the parcels beyond one sentence, at which line a control that must pass is judged but where its entry says it
(F4's stand-in, and F3's looser line), and who writes each parcel. "Written" is held
to the words "each written before the work it judges" and to the test that the gate's directory exists; whether a gate
is complete is not shown. "Not there yet" is held to the test that the work file does not exist and no mark is set,
and to the words of `gates/run` that print a gate as not run when its parcel's work does not exist; it is not a
prediction. "In the tree, merged" is held to the test that the work file is a regular file and the registry marks the
parcel merged, to the registry's words on the mark ("when the lead merges its work; from then on its work must exist")
and to the words of that parcel's README naming its work; it is not a verdict. The note on X's ring, drawn while X is
merged, is held to X's state, to `calib/README.md`'s words on the ring (the design's published extraction, its
author's, simulated on gf180mcuD, which the parcel did not extract), to the top README's words on gate X's ring ("a
gf180mcu ring oscillator") and that no oscillator of this PHY exists, and to the tests that no reserved parcel's
directory is in the tree and that a registered cell parcel's holds nothing but its gate; it says nothing of whether
the prediction is right, nor of the measurement it is set beside. The note on R's circuits, drawn while R is merged,
is held in the same way to R's state, to `reference/README.md`'s words and to the top README's on the reference
circuits; it does not say how near a circuit comes to its published figure. The warning on F4's card is held to the
registry's `stand_in`, and that on F3's to its `looser_line` (above); neither says what the control gives. The figure
is drawn again for each state the program has sentences for, and is not to be rewritten by hand when M, A, X, D or R
changes state, nor when a cell parcel is registered or reserved; a cell's work in the tree, or a work file and a mark
that disagree, stops the program (it writes no card for that state) until `make.py` is given words for it. The
sentence "By the plan, the cell parcels start when A's SG13G2 profile has passed its seam test" is the README's for
the four cell parcels only; the figure does not say whether that has happened, nor when the second wave starts beyond
its being later.

## fig-method.svg: how the work is done

**Caption.** The method as the README and the plan tell it: the lead's gate first, a parcel that may not change it, a
verifier told to refute on copies with planted errors, a merge through a staging branch, and the one command.

**Alt text.** Five boxes joined by downward arrows: the lead writes the gate first, and runs it against stubs, with
two warnings in the same box, "STAND-IN, NOT A CIRCUIT": only an interpolator of ideal elements has passed gate F4,
at a looser line; and "LOOSER LINE, NOT THE PASS LINE": gate F3's control that must pass is judged at a looser
line: 2.5 Gb/s only, where the gate also runs 5 Gb/s, and the uncorrelated jitter held to 0.08 UI, where the pass line
is 0.01 UI; the parcel builds what must pass the gate; a verifier is told to refute; the work is merged; the one
command, python -I gates/run, checks the tree. Below them, which gates the one command reports as not run and which it
runs on their parcels' work.

**Where.** In "How the work is done", after "Read this before anything else here is judged."

**What it does not show.** Who the agents are or which model each uses, the ledger, the owner's decisions, how many
rounds a verifier takes, what the verifiers have found (a rate of catches is in PLAN.md section 8, which says it is a
rate for that setting), or how long anything takes. The figure does not draw the working record (the README's bullet
that begins "A working record"). The README gives its steps no order; the numbers 1 to 5 and the arrows are the
figure's own. The tree supports two of the orderings: that a gate is written before the work it judges (step 1 before
step 2: "each written before the work it judges") and that a merge goes past a verifier (step 3 before step 4: PLAN.md
section 8). The other placements, and the arrow from each box to the next, are the figure's own. Step 5 sits last only
because the figure stacks the steps; the README does not say when the command is run, beyond that it judges a
registered parcel. A verifier's findings and the lead's answers are not drawn (no loop). The lines under the steps say
which gates the one command reports as not run and which it runs on their parcels' work, by the words of `gates/run`
and the tests of the tree (work file and mark); no run of the one command on the tree is behind them, and they do not
say whether a gate passes. The warnings in the first box are of gate F4, whose one control that must pass is a
stand-in, and of gate F3, whose one control that must pass is judged at a looser line; that F3's is a hand-made
circuit the figure does not say (the README says it).

## Sources

[SOURCES.md](SOURCES.md) is the table of every title, description and text of every figure, each with the file of
the tree and the words there, and the table of the texts that depend on the tree. The program writes it whole, and
`--check` compares it. It holds no line number, since lines move when a file is edited;
`python3 -I -B docs/figures/make.py --sources` prints, for every cited pair, the file, the line where the words
stand now, and the words. The check holds that the quoted words stand in the file; it does not hold that they still
mean what the figure says.
