# Sources of the texts in the figures

Written whole by `python3 -I -B docs/figures/make.py`; `--check` compares it with what the program would write.
Every text of every figure stands in a row, found by script from the figure's SVG, with the file of the tree
and the words there. Each pair is looked up in the tree whenever the program runs (white space made one space
on both sides) and the program stops if the words are not there. The check holds that the words stand in the
file, not that they still mean what the figure says. No line number is kept here, since a line moves when a
file is edited: `python3 -I -B docs/figures/make.py --sources` prints the line where each stands now.

## fig-aim.svg

Texts found in the SVG by script: 31. Rows of the table: 31.

| # | Text in the figure | File | The words there |
|---|---|---|---|
| 1 | `The aim: one lane under many protocols` | README.md | "OpenPHY is meant to become an open-source serial PHY" |
| 2 | `A designer gives it a process kit; it gives back a lane. Dashed: not built.` | README.md | "a designer gives it a process kit and it gives back a lane" |
| 3 | `exists today` | docs/interface.md | "This is OpenPHY's own description of what a lane offers the logic above it." |
| 4 | `the aim: not built` | README.md | "No circuit of the PHY exists yet." |
| 5 | `Adapters, one per protocol (aim)` | docs/interface.md | "one per protocol" |
| 6 | `An adapter owns: encoding, elastic buffer, loopback, scrambling, link training.` | spec/interface.json | "adapter_owns" |
| 7 | `PCI Express` | spec/rates.json | ""PCI Express"" |
| 8 | `first aim` | README.md | "It aims first at PCI Express Gen2 (5 Gb/s) on open process kits" |
| 9 | `USB` | spec/rates.json | ""USB"" |
| 10 | `SATA` | spec/rates.json | ""SATA"" |
| 11 | `DisplayPort` | spec/rates.json | ""DisplayPort"" |
| 12 | `1000BASE-X` | spec/rates.json | ""1000BASE-X"" |
| 13 | `XAUI` | spec/rates.json | ""XAUI"" |
| 14 | `The lane's interface, written down` | docs/interface.md | "A lane carries a raw parallel word with its clock" |
| 15 | `a raw parallel word of 10, 20 or 40 bits, transmit and receive` | spec/interface.json | "word_widths_bits" |
| 16 | `and five services: receiver_detect, signal_detect, transmit_idle,` | spec/interface.json | ""id": "receiver_detect"" |
| 17 | `transmit_level, termination_calibration` | spec/interface.json | ""id": "termination_calibration"" |
| 18 | `One shared lane, a unified SerDes (aim)` | README.md | "a unified SerDes aiming to allow different adapters" |
| 19 | `The lane does not know what the bits mean.` | docs/interface.md | "The lane does not know what the bits mean." |
| 20 | `Open process kits, in the pinned image` | README.md | "the three open kits in it" |
| 21 | `ihp-sg13g2` | env/kits.json | ""id": "ihp-sg13g2"" |
| 22 | `sky130A` | env/kits.json | ""id": "sky130A"" |
| 23 | `gf180mcuD` | env/kits.json | ""id": "gf180mcuD"" |
| 24 | `Process profile` | PLAN.md | "a profile of numbers" |
| 25 | `a profile of numbers` | PLAN.md | "a profile of numbers" |
| 26 | `Generator` | README.md | "a designer gives it a process kit and it gives back a lane" |
| 27 | `(aim)` | README.md | "a designer gives it a process kit and it gives back a lane" |
| 28 | `gives back a lane` | README.md | "a designer gives it a process kit and it gives back a lane" |
| 29 | `First aim: PCI Express Gen2 (5 Gb/s) on open process kits.` | README.md | "It aims first at PCI Express Gen2 (5 Gb/s) on open process kits" |
| 30 | `The first kit for silicon is not decided.` | README.md | "The first kit for silicon is not decided" |
| 31 | `No circuit of the PHY exists yet. The protocols are those of spec/rates.json.` | README.md | "No circuit of the PHY exists yet." |

## fig-rates.svg

Texts found in the SVG by script: 39. Rows of the table: 39.

| # | Text in the figure | File | The words there |
|---|---|---|---|
| 1 | `Ten line rates from five oscillator frequencies` | spec/rates.json | "The ten line rates of the first range" |
| 2 | `Line rate = N x f_osc / divider, with N = 4. The plan: no oscillator is built yet.` | spec/rates.json | "Line rate = N x f_osc / divider" |
| 3 | `oscillator` | spec/rates.json | ""f_osc_ghz"" |
| 4 | `divider 4` | spec/targets.json | ""dividers"" |
| 5 | `divider 2` | spec/targets.json | ""dividers"" |
| 6 | `divider 1` | spec/targets.json | ""dividers"" |
| 7 | `1.25 GHz` | spec/rates.json | ""f_osc_ghz": 1.25," |
| 8 | `serves 3 rates` | spec/rates.json | ""f_osc_ghz": 1.25," |
| 9 | `1.25 Gb/s` | spec/rates.json | "{"id": "1g25"" |
| 10 | `1000BASE-X` | spec/rates.json | "{"id": "1g25"" |
| 11 | `2.5 Gb/s` | spec/rates.json | "{"id": "2g5"" |
| 12 | `PCI Express` | spec/rates.json | "{"id": "2g5"" |
| 13 | `5 Gb/s` | spec/rates.json | "{"id": "5g0"" |
| 14 | `PCI Express, USB` | spec/rates.json | "{"id": "5g0"" |
| 15 | `1.35 GHz` | spec/rates.json | ""f_osc_ghz": 1.35," |
| 16 | `serves 2 rates` | spec/rates.json | ""f_osc_ghz": 1.35," |
| 17 | `2.7 Gb/s` | spec/rates.json | "{"id": "2g7"" |
| 18 | `DisplayPort` | spec/rates.json | "{"id": "2g7"" |
| 19 | `5.4 Gb/s` | spec/rates.json | "{"id": "5g4"" |
| 20 | `DisplayPort` | spec/rates.json | "{"id": "5g4"" |
| 21 | `1.5 GHz` | spec/rates.json | ""f_osc_ghz": 1.5," |
| 22 | `serves 3 rates` | spec/rates.json | ""f_osc_ghz": 1.5," |
| 23 | `1.5 Gb/s` | spec/rates.json | "{"id": "1g5"" |
| 24 | `SATA` | spec/rates.json | "{"id": "1g5"" |
| 25 | `3 Gb/s` | spec/rates.json | "{"id": "3g0"" |
| 26 | `SATA` | spec/rates.json | "{"id": "3g0"" |
| 27 | `6 Gb/s` | spec/rates.json | "{"id": "6g0"" |
| 28 | `SATA` | spec/rates.json | "{"id": "6g0"" |
| 29 | `1.5625 GHz` | spec/rates.json | ""f_osc_ghz": 1.5625," |
| 30 | `serves 1 rate` | spec/rates.json | ""f_osc_ghz": 1.5625," |
| 31 | `3.125 Gb/s` | spec/rates.json | "{"id": "3g125"" |
| 32 | `XAUI` | spec/rates.json | "{"id": "3g125"" |
| 33 | `1.62 GHz` | spec/rates.json | ""f_osc_ghz": 1.62," |
| 34 | `serves 1 rate` | spec/rates.json | ""f_osc_ghz": 1.62," |
| 35 | `1.62 Gb/s` | spec/rates.json | "{"id": "1g62"" |
| 36 | `DisplayPort` | spec/rates.json | "{"id": "1g62"" |
| 37 | `Oscillator band 1.25 to 1.62 GHz; dividers 1, 2, 4 (spec/targets.json).` | spec/targets.json | ""band_ghz"" |
| 38 | `Reported, not adopted: 2.5 Gb/s from 0.625 GHz with divider 1, below the band.` | spec/rates.json | "It is outside the band below and is reported, not adopted." |
| 39 | `No circuit of the PHY exists yet.` | README.md | "No circuit of the PHY exists yet." |

## fig-parcels.svg

Texts found in the SVG by script: 57. Rows of the table: 57.

| # | Text in the figure | File | The words there |
|---|---|---|---|
| 1 | `Parcels and their gates` | README.md | "State, 2026-12-11" |
| 2 | `Every registered gate is written; no parcel's work is in the tree yet.` | README.md | "No parcel's work is in the tree" |
| 3 | `written, in the tree` | README.md | "each written before the work it judges" |
| 4 | `not there yet` | README.md | "gate as not run because its parcel's work does not exist" |
| 5 | `Registered: the gate is written and registered` | gates/parcels.json | ""registered"" |
| 6 | `M` | gates/parcels.json | ""id": "M"" |
| 7 | `Loop and link model` | gates/parcels.json | ""name": "Loop and link model"" |
| 8 | `model/gate` | gates/parcels.json | ""gate": "model/gate"" |
| 9 | `written, registered` | README.md | "each written before the work it judges" |
| 10 | `model/loop.py` | gates/parcels.json | ""work": "model/loop.py"" |
| 11 | `not there yet` | README.md | "gate as not run because its parcel's work does not exist" |
| 12 | `A` | gates/parcels.json | ""id": "A"" |
| 13 | `Process profile` | gates/parcels.json | ""name": "Process profile"" |
| 14 | `tools/profile/gate` | gates/parcels.json | ""gate": "tools/profile/gate"" |
| 15 | `written, registered` | README.md | "each written before the work it judges" |
| 16 | `tools/profile/liberty.py` | gates/parcels.json | ""work": "tools/profile/liberty.py"" |
| 17 | `not there yet` | README.md | "gate as not run because its parcel's work does not exist" |
| 18 | `X` | gates/parcels.json | ""id": "X"" |
| 19 | `Extraction and one` | gates/parcels.json | ""name": "Extraction and one ring"" |
| 20 | `ring` | gates/parcels.json | ""name": "Extraction and one ring"" |
| 21 | `calib/gate` | gates/parcels.json | ""gate": "calib/gate"" |
| 22 | `written, registered` | README.md | "each written before the work it judges" |
| 23 | `calib/flow.py` | gates/parcels.json | ""work": "calib/flow.py"" |
| 24 | `not there yet` | README.md | "gate as not run because its parcel's work does not exist" |
| 25 | `D` | gates/parcels.json | ""id": "D"" |
| 26 | `Adapter skeleton` | gates/parcels.json | ""name": "Adapter skeleton"" |
| 27 | `rtl/gate` | gates/parcels.json | ""gate": "rtl/gate"" |
| 28 | `written, registered` | README.md | "each written before the work it judges" |
| 29 | `rtl/enc8b10b.v` | gates/parcels.json | ""work": "rtl/enc8b10b.v"" |
| 30 | `not there yet` | README.md | "gate as not run because its parcel's work does not exist" |
| 31 | `Reserved, the cell parcels: a name and a directory only` | README.md | "the four cell parcels (`cells/`) are only reserved" |
| 32 | `They start when A's SG13G2 profile has passed its seam test.` | README.md | "start when A's SG13G2 profile has passed its seam test" |
| 33 | `F1` | gates/parcels.json | ""id": "F1"" |
| 34 | `Ring` | gates/parcels.json | ""name": "Ring"" |
| 35 | `cells/ring/` | gates/parcels.json | ""cells/ring/"" |
| 36 | `F2` | gates/parcels.json | ""id": "F2"" |
| 37 | `Sampler` | gates/parcels.json | ""name": "Sampler"" |
| 38 | `cells/sampler/` | gates/parcels.json | ""cells/sampler/"" |
| 39 | `F3` | gates/parcels.json | ""id": "F3"" |
| 40 | `Output` | gates/parcels.json | ""name": "Output stage"" |
| 41 | `stage` | gates/parcels.json | ""name": "Output stage"" |
| 42 | `cells/txstage/` | gates/parcels.json | ""cells/txstage/"" |
| 43 | `F4` | gates/parcels.json | ""id": "F4"" |
| 44 | `Rotator` | gates/parcels.json | ""name": "Rotator and dividers"" |
| 45 | `and` | gates/parcels.json | ""name": "Rotator and dividers"" |
| 46 | `dividers` | gates/parcels.json | ""name": "Rotator and dividers"" |
| 47 | `cells/rotator/` | gates/parcels.json | ""cells/rotator/"" |
| 48 | `Reserved, the second wave` | README.md | "then a second wave, the layout route and the" |
| 49 | `L` | gates/parcels.json | ""id": "L"" |
| 50 | `Layout` | gates/parcels.json | ""name": "Layout route"" |
| 51 | `route` | gates/parcels.json | ""name": "Layout route"" |
| 52 | `layout/` | gates/parcels.json | ""layout/"" |
| 53 | `C` | gates/parcels.json | ""id": "C"" |
| 54 | `Planner` | gates/parcels.json | ""name": "Planner"" |
| 55 | `tools/planner/` | gates/parcels.json | ""tools/planner/"" |
| 56 | `A reserved parcel has no gate yet:` | gates/parcels.json | "before that its directories are only reserved" |
| 57 | `its directories are only reserved.` | gates/parcels.json | "before that its directories are only reserved" |

## fig-method.svg

Texts found in the SVG by script: 25. Rows of the table: 25.

| # | Text in the figure | File | The words there |
|---|---|---|---|
| 1 | `How the work is done` | README.md | "How the work is done" |
| 2 | `"No claim rests on an agent's say-so." (PLAN.md section 8)` | PLAN.md | "No claim rests on an agent's say-so." |
| 3 | `1` | README.md | "Each parcel's gate is the lead's" |
| 4 | `The lead writes the gate first` | README.md | "Each parcel's gate is the lead's" |
| 5 | `Each parcel's gate is the lead's, written before the work it judges,` | README.md | "Each parcel's gate is the lead's" |
| 6 | `and run against a stub that must fail and one that must pass.` | README.md | "must fail and one that must pass before the parcel starts" |
| 7 | `2` | PLAN.md | "The parcel builds what must" |
| 8 | `A writer builds the parcel` | PLAN.md | "The parcel builds what must" |
| 9 | `A writer works to a brief that lists the files. It builds what must pass` | PLAN.md | "The parcel builds what must" |
| 10 | `the gate; it may add tests and may not change the gate.` | PLAN.md | "it may add tests and may not change the gate" |
| 11 | `3` | README.md | "A verifier is given claims and files, not conclusions" |
| 12 | `A verifier is told to refute` | README.md | "A verifier is given claims and files, not conclusions" |
| 13 | `It is given claims and files, not conclusions, on copies with planted errors.` | README.md | "A verifier is given claims and files, not conclusions" |
| 14 | `The lead writes the key first and discloses it after the verifier reports.` | README.md | "the lead alters lines in what it hands over, writes the key first" |
| 15 | `4` | PLAN.md | "with the full suite run at the staging commit before main moves" |
| 16 | `The work is merged` | PLAN.md | "with the full suite run at the staging commit before main moves" |
| 17 | `Through a staging branch, with the full suite run before main moves.` | PLAN.md | "with the full suite run at the staging commit before main moves" |
| 18 | `A later change to spec/ or to a gate is a seam commit and is verified too.` | PLAN.md | "Any later change to a file under `spec/` or to a gate" |
| 19 | `5` | README.md | "python -I gates/run" |
| 20 | `The one command:` | README.md | "python -I gates/run" |
| 21 | `python -I gates/run` | README.md | "python -I gates/run" |
| 22 | `It fails by name if the tree and the registry disagree,` | README.md | "It fails by name if the tree and the registry disagree" |
| 23 | `if a gate's file has changed without the registry changing,` | README.md | "if any file of a gate (code or data) has changed" |
| 24 | `or if a registered parcel's gate does not pass.` | README.md | "if a registered parcel's gate does not pass" |
| 25 | `Today every registered gate is reported as not run: no parcel's work exists yet.` | README.md | "the one command reports each registered" |

