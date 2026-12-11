# Figures for the README

Four original drawings, one program. `python3 -I -B docs/figures/make.py` writes them;
`python3 -I -B docs/figures/make.py --check` writes nothing, prints one line a file and exits 0 if each committed
file is what the program would write, 1 if not. The program reads the tree's data files (`spec/rates.json`,
`spec/interface.json`, `spec/targets.json`, `gates/parcels.json`, `env/kits.json`) for every number and name they
hold, keeps the few words they cannot give in one table (`WORDS`) with the file and line each rests on, and
looks each of those words up in the tree every time it runs: a pair the tree does not bear out stops it. It also
checks, on every run, text contrast (4.5 to 1 or more), no text under 14 units in a 760-unit-wide drawing (12.9
pixels at 700 wide), line endings, size, and that no figure holds a web address, script, picture or style sheet.

Each figure has its own opaque white ground, so that it reads the same on GitHub's light and dark pages. Meaning is
never in colour alone: a solid outline and a dashed outline each come with words. Colours, fonts, line weights and
corner radii are defined once, at the head of `make.py`. No browser's rendering of these files has been seen; they
were rendered with cairosvg only, with room left around every text.

Each figure is a claim, and each text in it is traced below to a file and line of the tree. The table of each figure
is made by a script from the SVG's own `<text>` elements; the script's count and the table's count stand beside it.
A word in the tables from a data file is quoted as the single key or value the figure uses, at the line it stands on.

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
a process kit and it gives back a lane", drawn.

## fig-rates.svg: the rates

**Caption.** The ten line rates of the plan's first range, each from an oscillator frequency and a divider (rate = N x
f_osc / divider, N = 4). Five oscillators serve all ten rates.

**Alt text.** Grid with five rows, one for each oscillator frequency (1.25, 1.35, 1.5, 1.5625 and 1.62 GHz) and three
columns, divider 4, 2 and 1. Each filled cell gives a line rate and its protocols, for example 1.25 GHz with divider
2 gives 2.5 Gb/s for PCI Express. Ten cells are filled.

**Where.** After the paragraph that begins "The first kit for silicon is not decided" in "State, 2026-12-11".

**What it does not show.** It is the plan: no oscillator, divider or lane exists (README: "No circuit of the PHY exists
yet"). It shows no jitter, phase noise or margin: whether a ring oscillator reaches these frequencies is the open
question of the first cell parcels. It shows the one route per rate that `spec/rates.json` holds, and the one
alternative route (2.5 Gb/s from 0.625 GHz) only as a footnote. The first aim is 5 Gb/s (2.5 accepted if unable),
which the grid does not mark. The figure computes N x f / divider for every cell from the data and stops if one
does not equal the file's rate. The "serves N rates" counts are the program's counts of that file's rows.

## fig-parcels.svg: the parcels and their gates

**Caption.** The parcels of `gates/parcels.json`: four registered, each with its gate written and its work not there
yet; six reserved, a name and a directory only.

**Alt text.** Cards for four registered parcels (M, A, X, D) showing each parcel's gate directory as written and
registered and its work file as not there yet; below, four reserved cell parcels (F1 to F4) and two reserved
second-wave parcels (L and C), each with only its name and directory.

**Where.** In "State, 2026-12-11", after the paragraph that ends "this file does not summarise it."

**What it does not show.** What each gate checks (the README gives that), which gate has been verified or what a
verifier found (PLAN.md section 12 and each gate's README record that), the order of the parcels beyond one
sentence, and who writes each parcel. "not there yet" is not a prediction. The program tests that the work file does
not exist in the tree and would print "present" if it did, so the figure must be regenerated when a parcel is merged.
The sentence "They start when A's SG13G2 profile has passed its seam test" is the README's for the four cell
parcels only; the figure does not say when the second wave starts beyond its being later.

## fig-method.svg: how the work is done

**Caption.** The method as the README and the plan tell it: the lead's gate first, a writer who may not change it, a
verifier told to refute on copies with planted errors, a merge through a staging branch, and the one command.

**Alt text.** Five boxes joined by downward arrows: the lead writes the gate first; a writer builds the parcel; a
verifier is told to refute; the work is merged; the one command, python -I gates/run, checks the tree.

**Where.** In "How the work is done", after "Read this before anything else here is judged."

**What it does not show.** Who the agents are or which model each uses, the ledger, the owner's decisions, how many
rounds a verifier takes, what the verifiers have found (a rate of catches is in PLAN.md section 8, which says it is
a rate for that setting), or how long anything takes. The arrows show the order the README and plan give, not a
loop: a verifier's findings and the lead's answers are not drawn. Step 5 sits last only because the figure stacks
the steps; the README does not say when the command is run, beyond that it judges a registered parcel. The README's bullet 4 describes the working record, which is not in the repository, and
the figure leaves it out.

## Sources

### fig-aim.svg

Texts found in the SVG by script: 31. Rows of the table: 31.

| # | Text in the figure | Source (file, line) | The words there |
|---|---|---|---|
| 1 | `The aim: one lane under many protocols` | README.md, line 3 | "OpenPHY is meant to become an open-source serial PHY" |
| 2 | `A designer gives it a process kit; it gives back a lane. Dashed: not built.` | README.md, line 3 | "a designer gives it a process kit and it gives back a lane" |
| 3 | `exists today` | docs/interface.md, line 3 | "This is OpenPHY's own description of what a lane offers the logic above it." |
| 4 | `the aim: not built` | README.md, line 14 | "No circuit of the PHY exists yet." |
| 5 | `Adapters, one per protocol (aim)` | docs/interface.md, line 19 | "one per protocol" |
| 6 | `An adapter owns: encoding, elastic buffer, loopback, scrambling, link training.` | spec/interface.json, line 11 | "adapter_owns" |
| 7 | `PCI Express` | spec/rates.json, line 7 | ""PCI Express"" |
| 8 | `first aim` | README.md, line 4 | "It aims first at PCI Express Gen2 (5 Gb/s) on open process kits" |
| 9 | `USB` | spec/rates.json, line 11 | ""USB"" |
| 10 | `SATA` | spec/rates.json, line 5 | ""SATA"" |
| 11 | `DisplayPort` | spec/rates.json, line 6 | ""DisplayPort"" |
| 12 | `1000BASE-X` | spec/rates.json, line 4 | ""1000BASE-X"" |
| 13 | `XAUI` | spec/rates.json, line 10 | ""XAUI"" |
| 14 | `The lane's interface, written down` | docs/interface.md, line 10 | "A lane carries a raw parallel word with its clock" |
| 15 | `a raw parallel word of 10, 20 or 40 bits, transmit and receive` | spec/interface.json, line 3 | "word_widths_bits" |
| 16 | `and five services: receiver_detect, signal_detect, transmit_idle,` | spec/interface.json, line 14 | ""id": "receiver_detect"" |
| 17 | `transmit_level, termination_calibration` | spec/interface.json, line 61 | ""id": "termination_calibration"" |
| 18 | `One shared lane, a unified SerDes (aim)` | README.md, line 6 | "a unified SerDes aiming to allow different adapters" |
| 19 | `The lane does not know what the bits mean.` | docs/interface.md, line 11 | "The lane does not know what the bits mean." |
| 20 | `Open process kits, in the pinned image` | README.md, line 27 | "the three open kits in it" |
| 21 | `ihp-sg13g2` | env/kits.json, line 32 | ""id": "ihp-sg13g2"" |
| 22 | `sky130A` | env/kits.json, line 48 | ""id": "sky130A"" |
| 23 | `gf180mcuD` | env/kits.json, line 65 | ""id": "gf180mcuD"" |
| 24 | `Process profile` | PLAN.md, line 496 | "a profile of numbers" |
| 25 | `a profile of numbers` | PLAN.md, line 496 | "a profile of numbers" |
| 26 | `Generator` | README.md, line 3 | "a designer gives it a process kit and it gives back a lane" |
| 27 | `(aim)` | README.md, line 3 | "a designer gives it a process kit and it gives back a lane" |
| 28 | `gives back a lane` | README.md, line 3 | "a designer gives it a process kit and it gives back a lane" |
| 29 | `First aim: PCI Express Gen2 (5 Gb/s) on open process kits.` | README.md, line 4 | "It aims first at PCI Express Gen2 (5 Gb/s) on open process kits" |
| 30 | `The first kit for silicon is not decided.` | README.md, line 58 | "The first kit for silicon is not decided" |
| 31 | `No circuit of the PHY exists yet. The protocols are those of spec/rates.json.` | README.md, line 14 | "No circuit of the PHY exists yet." |

### fig-rates.svg

Texts found in the SVG by script: 39. Rows of the table: 39.

| # | Text in the figure | Source (file, line) | The words there |
|---|---|---|---|
| 1 | `Ten line rates from five oscillator frequencies` | spec/rates.json, line 2 | "The ten line rates of the first range" |
| 2 | `Line rate = N x f_osc / divider, with N = 4. The plan: no oscillator is built yet.` | spec/rates.json, line 2 | "Line rate = N x f_osc / divider" |
| 3 | `oscillator` | spec/rates.json, line 4 | ""f_osc_ghz"" |
| 4 | `divider 4` | spec/targets.json, line 99 | ""dividers"" |
| 5 | `divider 2` | spec/targets.json, line 99 | ""dividers"" |
| 6 | `divider 1` | spec/targets.json, line 99 | ""dividers"" |
| 7 | `1.25 GHz` | spec/rates.json, line 4 | ""f_osc_ghz": 1.25," |
| 8 | `serves 3 rates` | spec/rates.json, line 4 | ""f_osc_ghz": 1.25," |
| 9 | `1.25 Gb/s` | spec/rates.json, line 4 | "{"id": "1g25"" |
| 10 | `1000BASE-X` | spec/rates.json, line 4 | "{"id": "1g25"" |
| 11 | `2.5 Gb/s` | spec/rates.json, line 7 | "{"id": "2g5"" |
| 12 | `PCI Express` | spec/rates.json, line 7 | "{"id": "2g5"" |
| 13 | `5 Gb/s` | spec/rates.json, line 11 | "{"id": "5g0"" |
| 14 | `PCI Express, USB` | spec/rates.json, line 11 | "{"id": "5g0"" |
| 15 | `1.35 GHz` | spec/rates.json, line 8 | ""f_osc_ghz": 1.35," |
| 16 | `serves 2 rates` | spec/rates.json, line 8 | ""f_osc_ghz": 1.35," |
| 17 | `2.7 Gb/s` | spec/rates.json, line 8 | "{"id": "2g7"" |
| 18 | `DisplayPort` | spec/rates.json, line 8 | "{"id": "2g7"" |
| 19 | `5.4 Gb/s` | spec/rates.json, line 12 | "{"id": "5g4"" |
| 20 | `DisplayPort` | spec/rates.json, line 12 | "{"id": "5g4"" |
| 21 | `1.5 GHz` | spec/rates.json, line 5 | ""f_osc_ghz": 1.5," |
| 22 | `serves 3 rates` | spec/rates.json, line 5 | ""f_osc_ghz": 1.5," |
| 23 | `1.5 Gb/s` | spec/rates.json, line 5 | "{"id": "1g5"" |
| 24 | `SATA` | spec/rates.json, line 5 | "{"id": "1g5"" |
| 25 | `3 Gb/s` | spec/rates.json, line 9 | "{"id": "3g0"" |
| 26 | `SATA` | spec/rates.json, line 9 | "{"id": "3g0"" |
| 27 | `6 Gb/s` | spec/rates.json, line 13 | "{"id": "6g0"" |
| 28 | `SATA` | spec/rates.json, line 13 | "{"id": "6g0"" |
| 29 | `1.5625 GHz` | spec/rates.json, line 10 | ""f_osc_ghz": 1.5625," |
| 30 | `serves 1 rate` | spec/rates.json, line 10 | ""f_osc_ghz": 1.5625," |
| 31 | `3.125 Gb/s` | spec/rates.json, line 10 | "{"id": "3g125"" |
| 32 | `XAUI` | spec/rates.json, line 10 | "{"id": "3g125"" |
| 33 | `1.62 GHz` | spec/rates.json, line 6 | ""f_osc_ghz": 1.62," |
| 34 | `serves 1 rate` | spec/rates.json, line 6 | ""f_osc_ghz": 1.62," |
| 35 | `1.62 Gb/s` | spec/rates.json, line 6 | "{"id": "1g62"" |
| 36 | `DisplayPort` | spec/rates.json, line 6 | "{"id": "1g62"" |
| 37 | `Oscillator band 1.25 to 1.62 GHz; dividers 1, 2, 4 (spec/targets.json).` | spec/targets.json, line 94 | ""band_ghz"" |
| 38 | `Reported, not adopted: 2.5 Gb/s from 0.625 GHz with divider 1, below the band.` | spec/rates.json, line 16 | "It is outside the band below and is reported, not adopted." |
| 39 | `No circuit of the PHY exists yet.` | README.md, line 14 | "No circuit of the PHY exists yet." |

### fig-parcels.svg

Texts found in the SVG by script: 57. Rows of the table: 57.

| # | Text in the figure | Source (file, line) | The words there |
|---|---|---|---|
| 1 | `Parcels and their gates` | README.md, line 12 | "State, 2026-12-11" |
| 2 | `Every registered gate is written; no parcel's work is in the tree yet.` | README.md, line 14 | "No parcel's work is in the tree" |
| 3 | `written, in the tree` | README.md, line 32 | "each written before the work it judges" |
| 4 | `not there yet` | README.md, line 15 | "gate as not run because its parcel's work does not exist" |
| 5 | `Registered: the gate is written and registered` | gates/parcels.json, line 20 | ""registered"" |
| 6 | `M` | gates/parcels.json, line 22 | ""id": "M"" |
| 7 | `Loop and link model` | gates/parcels.json, line 23 | ""name": "Loop and link model"" |
| 8 | `model/gate` | gates/parcels.json, line 27 | ""gate": "model/gate"" |
| 9 | `written, registered` | README.md, line 32 | "each written before the work it judges" |
| 10 | `model/loop.py` | gates/parcels.json, line 30 | ""work": "model/loop.py"" |
| 11 | `not there yet` | README.md, line 15 | "gate as not run because its parcel's work does not exist" |
| 12 | `A` | gates/parcels.json, line 108 | ""id": "A"" |
| 13 | `Process profile` | gates/parcels.json, line 109 | ""name": "Process profile"" |
| 14 | `tools/profile/gate` | gates/parcels.json, line 114 | ""gate": "tools/profile/gate"" |
| 15 | `written, registered` | README.md, line 32 | "each written before the work it judges" |
| 16 | `tools/profile/liberty.py` | gates/parcels.json, line 117 | ""work": "tools/profile/liberty.py"" |
| 17 | `not there yet` | README.md, line 15 | "gate as not run because its parcel's work does not exist" |
| 18 | `X` | gates/parcels.json, line 255 | ""id": "X"" |
| 19 | `Extraction and one` | gates/parcels.json, line 256 | ""name": "Extraction and one ring"" |
| 20 | `ring` | gates/parcels.json, line 256 | ""name": "Extraction and one ring"" |
| 21 | `calib/gate` | gates/parcels.json, line 260 | ""gate": "calib/gate"" |
| 22 | `written, registered` | README.md, line 32 | "each written before the work it judges" |
| 23 | `calib/flow.py` | gates/parcels.json, line 263 | ""work": "calib/flow.py"" |
| 24 | `not there yet` | README.md, line 15 | "gate as not run because its parcel's work does not exist" |
| 25 | `D` | gates/parcels.json, line 437 | ""id": "D"" |
| 26 | `Adapter skeleton` | gates/parcels.json, line 438 | ""name": "Adapter skeleton"" |
| 27 | `rtl/gate` | gates/parcels.json, line 443 | ""gate": "rtl/gate"" |
| 28 | `written, registered` | README.md, line 32 | "each written before the work it judges" |
| 29 | `rtl/enc8b10b.v` | gates/parcels.json, line 446 | ""work": "rtl/enc8b10b.v"" |
| 30 | `not there yet` | README.md, line 15 | "gate as not run because its parcel's work does not exist" |
| 31 | `Reserved, the cell parcels: a name and a directory only` | README.md, line 15 | "the four cell parcels (`cells/`) are only reserved" |
| 32 | `They start when A's SG13G2 profile has passed its seam test.` | README.md, line 62 | "start when A's SG13G2 profile has passed its seam test" |
| 33 | `F1` | gates/parcels.json, line 785 | ""id": "F1"" |
| 34 | `Ring` | gates/parcels.json, line 786 | ""name": "Ring"" |
| 35 | `cells/ring/` | gates/parcels.json, line 788 | ""cells/ring/"" |
| 36 | `F2` | gates/parcels.json, line 793 | ""id": "F2"" |
| 37 | `Sampler` | gates/parcels.json, line 794 | ""name": "Sampler"" |
| 38 | `cells/sampler/` | gates/parcels.json, line 796 | ""cells/sampler/"" |
| 39 | `F3` | gates/parcels.json, line 801 | ""id": "F3"" |
| 40 | `Output` | gates/parcels.json, line 802 | ""name": "Output stage"" |
| 41 | `stage` | gates/parcels.json, line 802 | ""name": "Output stage"" |
| 42 | `cells/txstage/` | gates/parcels.json, line 804 | ""cells/txstage/"" |
| 43 | `F4` | gates/parcels.json, line 809 | ""id": "F4"" |
| 44 | `Rotator` | gates/parcels.json, line 810 | ""name": "Rotator and dividers"" |
| 45 | `and` | gates/parcels.json, line 810 | ""name": "Rotator and dividers"" |
| 46 | `dividers` | gates/parcels.json, line 810 | ""name": "Rotator and dividers"" |
| 47 | `cells/rotator/` | gates/parcels.json, line 812 | ""cells/rotator/"" |
| 48 | `Reserved, the second wave` | README.md, line 63 | "then a second wave, the layout route and the" |
| 49 | `L` | gates/parcels.json, line 817 | ""id": "L"" |
| 50 | `Layout` | gates/parcels.json, line 818 | ""name": "Layout route"" |
| 51 | `route` | gates/parcels.json, line 818 | ""name": "Layout route"" |
| 52 | `layout/` | gates/parcels.json, line 820 | ""layout/"" |
| 53 | `C` | gates/parcels.json, line 825 | ""id": "C"" |
| 54 | `Planner` | gates/parcels.json, line 826 | ""name": "Planner"" |
| 55 | `tools/planner/` | gates/parcels.json, line 828 | ""tools/planner/"" |
| 56 | `A reserved parcel has no gate yet:` | gates/parcels.json, line 2 | "before that its directories are only reserved" |
| 57 | `its directories are only reserved.` | gates/parcels.json, line 2 | "before that its directories are only reserved" |

### fig-method.svg

Texts found in the SVG by script: 25. Rows of the table: 25.

| # | Text in the figure | Source (file, line) | The words there |
|---|---|---|---|
| 1 | `How the work is done` | README.md, line 66 | "How the work is done" |
| 2 | `"No claim rests on an agent's say-so." (PLAN.md section 8)` | PLAN.md, line 819 | "No claim rests on an agent's say-so." |
| 3 | `1` | README.md, line 81 | "Each parcel's gate is the lead's" |
| 4 | `The lead writes the gate first` | README.md, line 81 | "Each parcel's gate is the lead's" |
| 5 | `Each parcel's gate is the lead's, written before the work it judges,` | README.md, line 81 | "Each parcel's gate is the lead's" |
| 6 | `and run against a stub that must fail and one that must pass.` | README.md, line 82 | "must fail and one that must pass before the parcel starts" |
| 7 | `2` | PLAN.md, line 717 | "The parcel builds what must" |
| 8 | `A writer builds the parcel` | PLAN.md, line 717 | "The parcel builds what must" |
| 9 | `A writer works to a brief that lists the files. It builds what must pass` | PLAN.md, line 717 | "The parcel builds what must" |
| 10 | `the gate; it may add tests and may not change the gate.` | PLAN.md, line 718 | "it may add tests and may not change the gate" |
| 11 | `3` | README.md, line 84 | "A verifier is given claims and files, not conclusions" |
| 12 | `A verifier is told to refute` | README.md, line 84 | "A verifier is given claims and files, not conclusions" |
| 13 | `It is given claims and files, not conclusions, on copies with planted errors.` | README.md, line 84 | "A verifier is given claims and files, not conclusions" |
| 14 | `The lead writes the key first and discloses it after the verifier reports.` | README.md, line 85 | "the lead alters lines in what it hands over, writes the key first" |
| 15 | `4` | PLAN.md, line 825 | "with the full suite run at the staging commit before main moves" |
| 16 | `The work is merged` | PLAN.md, line 825 | "with the full suite run at the staging commit before main moves" |
| 17 | `Through a staging branch, with the full suite run before main moves.` | PLAN.md, line 825 | "with the full suite run at the staging commit before main moves" |
| 18 | `A later change to spec/ or to a gate is a seam commit and is verified too.` | PLAN.md, line 659 | "Any later change to a file under `spec/` or to a gate" |
| 19 | `5` | README.md, line 146 | "python -I gates/run" |
| 20 | `The one command:` | README.md, line 146 | "python -I gates/run" |
| 21 | `python -I gates/run` | README.md, line 146 | "python -I gates/run" |
| 22 | `It fails by name if the tree and the registry disagree,` | README.md, line 149 | "It fails by name if the tree and the registry disagree" |
| 23 | `if a gate's file has changed without the registry changing,` | README.md, line 149 | "if any file of a gate (code or data) has changed" |
| 24 | `or if a registered parcel's gate does not pass.` | README.md, line 153 | "if a registered parcel's gate does not pass" |
| 25 | `Today every registered gate is reported as not run: no parcel's work exists yet.` | README.md, line 14 | "the one command reports each registered" |
