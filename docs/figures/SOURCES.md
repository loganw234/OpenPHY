# Sources of the texts in the figures

Written whole by `python3 -I -B docs/figures/make.py`; `--check` compares it with what the program would write.
Every title, description and text of every figure has a row, with the file of the tree and the words there.
Each pair is looked up in the tree whenever the program runs (white space made one space on both sides) and
the program stops if the words are not there. The check holds that the words stand in the file, not that
they still mean what the figure says. A source shown as (tested) is a test of the tree itself; a source
shown as (own to the figure) is a text that no words of the tree say. No line number is kept here, since a
line moves when a file is edited: `python3 -I -B docs/figures/make.py --sources` prints the line where each
pair stands now.

Drawn for this state of the tree: merged, M, A and D; not there yet, X and R (gates/parcels.json and the work files).

## fig-aim.svg

Rows written by the program: 37. Titles, descriptions and texts found by parsing the written SVG: 37.

| # | What | Text in the figure | Source: file, and the words there |
|---|---|---|---|
| 1 | title | `The aim: one lane under many protocols` | README.md: "with adapters for other protocols placed above one shared lane" |
| 2 | description | `Diagram of OpenPHY's aim. A row of six protocol adapters sits on a written-down interface, which sits on one shared lane. A process kit goes into a process profile and then a generator, which gives back the lane. Solid outlines mark what exists today (the interface, the three kits and a process profile for each); dashed outlines mark the aim, which is not built. Parcel A's tool that writes a kit's process profile is in the tree. No adapter is built: parcel D's Verilog is the adapter skeleton.` | README.md: "with adapters for other protocols placed above one shared lane"<br>README.md: "OpenPHY is meant to become an open-source serial PHY, built as a generator: a designer gives it a process kit and it gives back a lane"<br>(own to the figure): "the figure's own description of its drawing"<br>(tested): "spec/interface.json and docs/interface.md exist, and the manifest of each kit of env/kits.json exists"<br>(tested): "each kit's profile file of env/kits.json is a file of the tree (profiles/ihp-sg13g2.json, profiles/sky130A.json, profiles/gf180mcuD.json), and parcel A is merged"<br>(tested): "parcel A's work file tools/profile/liberty.py is a file of the tree and gates/parcels.json marks A merged"<br>tools/profile/README.md: "# tools/profile: the process profile tool (parcel A)"<br>tools/profile/README.md: "`write_profile.py KIT OUT.json`, the command that writes a kit's profile"<br>tools/profile/README.md: "`profiles/<kit>.json` at the root of the tree is what it wrote, byte for byte."<br>env/kits.json: ""profile": "profiles/ihp-sg13g2.json""<br>env/kits.json: ""profile": "profiles/sky130A.json""<br>env/kits.json: ""profile": "profiles/gf180mcuD.json""<br>(tested): "parcel D's work file rtl/enc8b10b.v is a file of the tree and gates/parcels.json marks D merged"<br>PLAN.md: "Round 1's adapter skeleton tests the first coding layer only; the full test is each adapter as it is written."<br>rtl/README.md: "# Parcel D: the adapter skeleton (8b/10b, comma aligner, pattern generator and checker)"<br>rtl/README.md: "Plain Verilog-2001" |
| 3 | text | `The aim: one lane under many protocols` | README.md: "with adapters for other protocols placed above one shared lane" |
| 4 | text | `A designer gives it a process kit; it gives back a lane.` | README.md: "OpenPHY is meant to become an open-source serial PHY, built as a generator: a designer gives it a process kit and it gives back a lane" |
| 5 | text | `exists today` | (tested): "spec/interface.json and docs/interface.md exist, and the manifest of each kit of env/kits.json exists"<br>(tested): "each kit's profile file of env/kits.json is a file of the tree (profiles/ihp-sg13g2.json, profiles/sky130A.json, profiles/gf180mcuD.json), and parcel A is merged" |
| 6 | text | `the aim: not built` | README.md: "a unified SerDes aiming to allow different adapters"<br>PLAN.md: "Round 1's adapter skeleton tests the first coding layer only; the full test is each adapter as it is written."<br>(tested): "no reserved parcel's directory is in the tree (cells/ring/, cells/sampler/, cells/txstage/, cells/rotator/, layout/, tools/planner/)"<br>(tested): "the work file of every registered parcel not merged is absent (calib/flow.py, reference/generator.py)" |
| 7 | text | `Adapters, one per protocol (aim)` | docs/interface.md: "one per protocol"<br>PLAN.md: "Round 1's adapter skeleton tests the first coding layer only; the full test is each adapter as it is written."<br>(tested): "parcel D's work file rtl/enc8b10b.v is a file of the tree and gates/parcels.json marks D merged"<br>rtl/README.md: "# Parcel D: the adapter skeleton (8b/10b, comma aligner, pattern generator and checker)"<br>rtl/README.md: "Plain Verilog-2001" |
| 8 | text | `An adapter owns: encoding, elastic buffer, loopback, scrambling, link training.` | spec/interface.json: ""adapter_owns": ["encoding", "elastic buffer", "loopback", "scrambling", "link training"]" |
| 9 | text | `PCI Express` | spec/rates.json: ""PCI Express"" |
| 10 | text | `first aim` | README.md: "It aims first at PCI Express Gen2 (5 Gb/s) on open process kits" |
| 11 | text | `USB` | spec/rates.json: ""USB"" |
| 12 | text | `SATA` | spec/rates.json: ""SATA"" |
| 13 | text | `DisplayPort` | spec/rates.json: ""DisplayPort"" |
| 14 | text | `1000BASE-X` | spec/rates.json: ""1000BASE-X"" |
| 15 | text | `XAUI` | spec/rates.json: ""XAUI"" |
| 16 | text | `The lane's interface, written down` | docs/interface.md: "# The lane's interface"<br>(tested): "spec/interface.json and docs/interface.md exist, and the manifest of each kit of env/kits.json exists" |
| 17 | text | `a raw parallel word of 10, 20 or 40 bits, transmit and receive` | docs/interface.md: "A lane carries a raw parallel word with its clock, in each direction: transmit and receive. The word is 10, 20 or 40 bits wide." |
| 18 | text | `and five services: receiver_detect, signal_detect, transmit_idle,` | spec/interface.json: ""services": ["<br>spec/interface.json: ""id": "receiver_detect""<br>spec/interface.json: ""id": "signal_detect""<br>spec/interface.json: ""id": "transmit_idle"" |
| 19 | text | `transmit_level, termination_calibration` | spec/interface.json: ""id": "transmit_level""<br>spec/interface.json: ""id": "termination_calibration"" |
| 20 | text | `One shared lane, a unified SerDes (aim)` | README.md: "a unified SerDes aiming to allow different adapters" |
| 21 | text | `The lane does not know what the bits mean.` | docs/interface.md: "The lane does not know what the bits mean." |
| 22 | text | `The three open kits` | README.md: "the three open kits in it"<br>env/kits.json: ""kits": [" |
| 23 | text | `ihp-sg13g2` | env/kits.json: ""id": "ihp-sg13g2"" |
| 24 | text | `sky130A` | env/kits.json: ""id": "sky130A"" |
| 25 | text | `gf180mcuD` | env/kits.json: ""id": "gf180mcuD"" |
| 26 | text | `Process profile` | README.md: "layer and device files and writes its process profile"<br>(tested): "each kit's profile file of env/kits.json is a file of the tree (profiles/ihp-sg13g2.json, profiles/sky130A.json, profiles/gf180mcuD.json), and parcel A is merged"<br>(tested): "parcel A's work file tools/profile/liberty.py is a file of the tree and gates/parcels.json marks A merged"<br>tools/profile/README.md: "# tools/profile: the process profile tool (parcel A)"<br>tools/profile/README.md: "`write_profile.py KIT OUT.json`, the command that writes a kit's profile"<br>tools/profile/README.md: "`profiles/<kit>.json` at the root of the tree is what it wrote, byte for byte."<br>env/kits.json: ""profile": "profiles/ihp-sg13g2.json""<br>env/kits.json: ""profile": "profiles/sky130A.json""<br>env/kits.json: ""profile": "profiles/gf180mcuD.json"" |
| 27 | text | `a profile of numbers` | PLAN.md: "a profile of numbers" |
| 28 | text | `one for each kit` | (tested): "each kit's profile file of env/kits.json is a file of the tree (profiles/ihp-sg13g2.json, profiles/sky130A.json, profiles/gf180mcuD.json), and parcel A is merged"<br>(tested): "parcel A's work file tools/profile/liberty.py is a file of the tree and gates/parcels.json marks A merged"<br>tools/profile/README.md: "# tools/profile: the process profile tool (parcel A)"<br>tools/profile/README.md: "`write_profile.py KIT OUT.json`, the command that writes a kit's profile"<br>tools/profile/README.md: "`profiles/<kit>.json` at the root of the tree is what it wrote, byte for byte."<br>env/kits.json: ""profile": "profiles/ihp-sg13g2.json""<br>env/kits.json: ""profile": "profiles/sky130A.json""<br>env/kits.json: ""profile": "profiles/gf180mcuD.json"" |
| 29 | text | `Generator` | README.md: "OpenPHY is meant to become an open-source serial PHY, built as a generator: a designer gives it a process kit and it gives back a lane" |
| 30 | text | `(aim)` | README.md: "OpenPHY is meant to become an open-source serial PHY, built as a generator: a designer gives it a process kit and it gives back a lane" |
| 31 | text | `gives back a lane` | README.md: "OpenPHY is meant to become an open-source serial PHY, built as a generator: a designer gives it a process kit and it gives back a lane" |
| 32 | text | `First aim: PCI Express Gen2 (5 Gb/s) on open process kits.` | README.md: "It aims first at PCI Express Gen2 (5 Gb/s) on open process kits" |
| 33 | text | `The first kit for silicon is not decided.` | README.md: "The first kit for silicon is not decided" |
| 34 | text | `The tool that writes a kit's process profile is in the tree: tools/profile/ (parcel A).` | (tested): "each kit's profile file of env/kits.json is a file of the tree (profiles/ihp-sg13g2.json, profiles/sky130A.json, profiles/gf180mcuD.json), and parcel A is merged"<br>(tested): "parcel A's work file tools/profile/liberty.py is a file of the tree and gates/parcels.json marks A merged"<br>tools/profile/README.md: "# tools/profile: the process profile tool (parcel A)"<br>tools/profile/README.md: "`write_profile.py KIT OUT.json`, the command that writes a kit's profile"<br>tools/profile/README.md: "`profiles/<kit>.json` at the root of the tree is what it wrote, byte for byte."<br>env/kits.json: ""profile": "profiles/ihp-sg13g2.json""<br>env/kits.json: ""profile": "profiles/sky130A.json""<br>env/kits.json: ""profile": "profiles/gf180mcuD.json"" |
| 35 | text | `No adapter is built: parcel D's Verilog (rtl/) is the adapter skeleton,` | (tested): "parcel D's work file rtl/enc8b10b.v is a file of the tree and gates/parcels.json marks D merged"<br>PLAN.md: "Round 1's adapter skeleton tests the first coding layer only; the full test is each adapter as it is written."<br>rtl/README.md: "# Parcel D: the adapter skeleton (8b/10b, comma aligner, pattern generator and checker)"<br>rtl/README.md: "Plain Verilog-2001" |
| 36 | text | `8b/10b coding, comma alignment, a pattern generator and checker.` | (tested): "parcel D's work file rtl/enc8b10b.v is a file of the tree and gates/parcels.json marks D merged"<br>PLAN.md: "Round 1's adapter skeleton tests the first coding layer only; the full test is each adapter as it is written."<br>rtl/README.md: "# Parcel D: the adapter skeleton (8b/10b, comma aligner, pattern generator and checker)"<br>rtl/README.md: "Plain Verilog-2001" |
| 37 | text | `The protocols are those of spec/rates.json.` | spec/rates.json: ""protocols"" |

## fig-rates.svg

Rows written by the program: 41. Titles, descriptions and texts found by parsing the written SVG: 41.

| # | What | Text in the figure | Source: file, and the words there |
|---|---|---|---|
| 1 | title | `Ten line rates from five oscillator frequencies` | spec/rates.json: "The ten line rates of the first range"<br>spec/rates.json: ""f_osc_ghz": 1.25,"<br>spec/rates.json: ""f_osc_ghz": 1.35,"<br>spec/rates.json: ""f_osc_ghz": 1.5,"<br>spec/rates.json: ""f_osc_ghz": 1.5625,"<br>spec/rates.json: ""f_osc_ghz": 1.62," |
| 2 | description | `Grid of the ten line rates of the plan's first range. Each row is one oscillator frequency and each column one divider; a cell shows the line rate and the protocols that use it. Five oscillators between 1.25 and 1.62 gigahertz give all ten rates, with N = 4. It is the plan; no oscillator or divider is built yet.` | spec/rates.json: "The ten line rates of the first range"<br>spec/targets.json: ""band_ghz": [ 1.25, 1.62 ]"<br>spec/targets.json: ""n_interleave": 4"<br>README.md: "the four cell parcels (`cells/`: the ring oscillator, the sampler, the output stage, the phase rotator and dividers) are only reserved"<br>(tested): "no reserved parcel's directory is in the tree (cells/ring/, cells/sampler/, cells/txstage/, cells/rotator/, layout/, tools/planner/)"<br>(tested): "the work file of every registered parcel not merged is absent (calib/flow.py, reference/generator.py)" |
| 3 | text | `Ten line rates from five oscillator frequencies` | spec/rates.json: "The ten line rates of the first range" |
| 4 | text | `Line rate = N x f_osc / divider, with N = 4. The plan: no oscillator is built yet.` | spec/rates.json: "Line rate = N x f_osc / divider"<br>spec/targets.json: ""n_interleave": 4"<br>README.md: "the four cell parcels (`cells/`: the ring oscillator, the sampler, the output stage, the phase rotator and dividers) are only reserved"<br>(tested): "no reserved parcel's directory is in the tree (cells/ring/, cells/sampler/, cells/txstage/, cells/rotator/, layout/, tools/planner/)"<br>(tested): "the work file of every registered parcel not merged is absent (calib/flow.py, reference/generator.py)" |
| 5 | text | `oscillator` | spec/rates.json: ""f_osc_ghz"" |
| 6 | text | `divider 4` | spec/targets.json: ""dividers": [ 1, 2, 4 ]" |
| 7 | text | `divider 2` | spec/targets.json: ""dividers": [ 1, 2, 4 ]" |
| 8 | text | `divider 1` | spec/targets.json: ""dividers": [ 1, 2, 4 ]" |
| 9 | text | `1.25 GHz` | spec/rates.json: ""f_osc_ghz": 1.25," |
| 10 | text | `serves 3 rates` | spec/rates.json: "{"id": "1g25", "line_rate_gbps": 1.25, "protocols": ["1000BASE-X"], "f_osc_ghz": 1.25, "divider": 4}"<br>spec/rates.json: "{"id": "2g5", "line_rate_gbps": 2.5, "protocols": ["PCI Express"], "f_osc_ghz": 1.25, "divider": 2}"<br>spec/rates.json: "{"id": "5g0", "line_rate_gbps": 5.0, "protocols": ["PCI Express", "USB"], "f_osc_ghz": 1.25, "divider": 1}" |
| 11 | text | `1.25 Gb/s` | spec/rates.json: "{"id": "1g25", "line_rate_gbps": 1.25, "protocols": ["1000BASE-X"], "f_osc_ghz": 1.25, "divider": 4}" |
| 12 | text | `1000BASE-X` | spec/rates.json: "{"id": "1g25", "line_rate_gbps": 1.25, "protocols": ["1000BASE-X"], "f_osc_ghz": 1.25, "divider": 4}" |
| 13 | text | `2.5 Gb/s` | spec/rates.json: "{"id": "2g5", "line_rate_gbps": 2.5, "protocols": ["PCI Express"], "f_osc_ghz": 1.25, "divider": 2}" |
| 14 | text | `PCI Express` | spec/rates.json: "{"id": "2g5", "line_rate_gbps": 2.5, "protocols": ["PCI Express"], "f_osc_ghz": 1.25, "divider": 2}" |
| 15 | text | `5 Gb/s` | spec/rates.json: "{"id": "5g0", "line_rate_gbps": 5.0, "protocols": ["PCI Express", "USB"], "f_osc_ghz": 1.25, "divider": 1}" |
| 16 | text | `PCI Express, USB` | spec/rates.json: "{"id": "5g0", "line_rate_gbps": 5.0, "protocols": ["PCI Express", "USB"], "f_osc_ghz": 1.25, "divider": 1}" |
| 17 | text | `1.35 GHz` | spec/rates.json: ""f_osc_ghz": 1.35," |
| 18 | text | `serves 2 rates` | spec/rates.json: "{"id": "2g7", "line_rate_gbps": 2.7, "protocols": ["DisplayPort"], "f_osc_ghz": 1.35, "divider": 2}"<br>spec/rates.json: "{"id": "5g4", "line_rate_gbps": 5.4, "protocols": ["DisplayPort"], "f_osc_ghz": 1.35, "divider": 1}" |
| 19 | text | `2.7 Gb/s` | spec/rates.json: "{"id": "2g7", "line_rate_gbps": 2.7, "protocols": ["DisplayPort"], "f_osc_ghz": 1.35, "divider": 2}" |
| 20 | text | `DisplayPort` | spec/rates.json: "{"id": "2g7", "line_rate_gbps": 2.7, "protocols": ["DisplayPort"], "f_osc_ghz": 1.35, "divider": 2}" |
| 21 | text | `5.4 Gb/s` | spec/rates.json: "{"id": "5g4", "line_rate_gbps": 5.4, "protocols": ["DisplayPort"], "f_osc_ghz": 1.35, "divider": 1}" |
| 22 | text | `DisplayPort` | spec/rates.json: "{"id": "5g4", "line_rate_gbps": 5.4, "protocols": ["DisplayPort"], "f_osc_ghz": 1.35, "divider": 1}" |
| 23 | text | `1.5 GHz` | spec/rates.json: ""f_osc_ghz": 1.5," |
| 24 | text | `serves 3 rates` | spec/rates.json: "{"id": "1g5", "line_rate_gbps": 1.5, "protocols": ["SATA"], "f_osc_ghz": 1.5, "divider": 4}"<br>spec/rates.json: "{"id": "3g0", "line_rate_gbps": 3.0, "protocols": ["SATA"], "f_osc_ghz": 1.5, "divider": 2}"<br>spec/rates.json: "{"id": "6g0", "line_rate_gbps": 6.0, "protocols": ["SATA"], "f_osc_ghz": 1.5, "divider": 1}" |
| 25 | text | `1.5 Gb/s` | spec/rates.json: "{"id": "1g5", "line_rate_gbps": 1.5, "protocols": ["SATA"], "f_osc_ghz": 1.5, "divider": 4}" |
| 26 | text | `SATA` | spec/rates.json: "{"id": "1g5", "line_rate_gbps": 1.5, "protocols": ["SATA"], "f_osc_ghz": 1.5, "divider": 4}" |
| 27 | text | `3 Gb/s` | spec/rates.json: "{"id": "3g0", "line_rate_gbps": 3.0, "protocols": ["SATA"], "f_osc_ghz": 1.5, "divider": 2}" |
| 28 | text | `SATA` | spec/rates.json: "{"id": "3g0", "line_rate_gbps": 3.0, "protocols": ["SATA"], "f_osc_ghz": 1.5, "divider": 2}" |
| 29 | text | `6 Gb/s` | spec/rates.json: "{"id": "6g0", "line_rate_gbps": 6.0, "protocols": ["SATA"], "f_osc_ghz": 1.5, "divider": 1}" |
| 30 | text | `SATA` | spec/rates.json: "{"id": "6g0", "line_rate_gbps": 6.0, "protocols": ["SATA"], "f_osc_ghz": 1.5, "divider": 1}" |
| 31 | text | `1.5625 GHz` | spec/rates.json: ""f_osc_ghz": 1.5625," |
| 32 | text | `serves 1 rate` | spec/rates.json: "{"id": "3g125", "line_rate_gbps": 3.125, "protocols": ["XAUI"], "f_osc_ghz": 1.5625, "divider": 2}" |
| 33 | text | `3.125 Gb/s` | spec/rates.json: "{"id": "3g125", "line_rate_gbps": 3.125, "protocols": ["XAUI"], "f_osc_ghz": 1.5625, "divider": 2}" |
| 34 | text | `XAUI` | spec/rates.json: "{"id": "3g125", "line_rate_gbps": 3.125, "protocols": ["XAUI"], "f_osc_ghz": 1.5625, "divider": 2}" |
| 35 | text | `1.62 GHz` | spec/rates.json: ""f_osc_ghz": 1.62," |
| 36 | text | `serves 1 rate` | spec/rates.json: "{"id": "1g62", "line_rate_gbps": 1.62, "protocols": ["DisplayPort"], "f_osc_ghz": 1.62, "divider": 4}" |
| 37 | text | `1.62 Gb/s` | spec/rates.json: "{"id": "1g62", "line_rate_gbps": 1.62, "protocols": ["DisplayPort"], "f_osc_ghz": 1.62, "divider": 4}" |
| 38 | text | `DisplayPort` | spec/rates.json: "{"id": "1g62", "line_rate_gbps": 1.62, "protocols": ["DisplayPort"], "f_osc_ghz": 1.62, "divider": 4}" |
| 39 | text | `Oscillator band 1.25 to 1.62 GHz; dividers 1, 2, 4 (spec/targets.json).` | spec/targets.json: ""band_ghz": [ 1.25, 1.62 ]"<br>spec/targets.json: ""dividers": [ 1, 2, 4 ]" |
| 40 | text | `Reported, not adopted: 2.5 Gb/s from 0.625 GHz with divider 1, below the band.` | spec/rates.json: "It is outside the band below and is reported, not adopted."<br>spec/rates.json: ""line_rate_gbps": 2.5, "f_osc_ghz": 0.625, "divider": 1" |
| 41 | text | `No oscillator, divider or other cell of the lane is built yet.` | README.md: "the four cell parcels (`cells/`: the ring oscillator, the sampler, the output stage, the phase rotator and dividers) are only reserved"<br>(tested): "no reserved parcel's directory is in the tree (cells/ring/, cells/sampler/, cells/txstage/, cells/rotator/, layout/, tools/planner/)"<br>(tested): "parcel D's work file rtl/enc8b10b.v is a file of the tree and gates/parcels.json marks D merged" |

## fig-parcels.svg

Rows written by the program: 65. Titles, descriptions and texts found by parsing the written SVG: 65.

| # | What | Text in the figure | Source: file, and the words there |
|---|---|---|---|
| 1 | title | `Parcels and their gates` | gates/parcels.json: ""registered"" |
| 2 | description | `Cards for the parcels of gates/parcels.json. Five registered parcels, M, A, X, D and R, each have a gate written and registered; the work of M, A and D is in the tree and marked merged, and the work of X and R is not there yet. Four cell parcels and two second-wave parcels are only reserved: a name and a directory, nothing more.` | gates/parcels.json: ""registered""<br>gates/parcels.json: ""reserved""<br>README.md: "each written before the work it judges"<br>gates/run: "not run: the parcel's work (%s) does not exist yet"<br>gates/parcels.json: "when the lead merges its work; from then on its work must exist"<br>(tested): "parcel M's work file model/loop.py is a file of the tree and gates/parcels.json marks M merged"<br>(tested): "parcel A's work file tools/profile/liberty.py is a file of the tree and gates/parcels.json marks A merged"<br>(tested): "parcel D's work file rtl/enc8b10b.v is a file of the tree and gates/parcels.json marks D merged"<br>(tested): "parcel X's work file calib/flow.py is absent and gates/parcels.json does not mark X merged"<br>(tested): "parcel R's work file reference/generator.py is absent and gates/parcels.json does not mark R merged"<br>README.md: "the four cell parcels (`cells/`: the ring oscillator, the sampler, the output stage, the phase rotator and dividers) are only reserved"<br>(tested): "the gate directory of every registered parcel exists (model/gate, tools/profile/gate, calib/gate, rtl/gate, reference/gate)"<br>(tested): "no reserved parcel's directory exists (cells/ring/, cells/sampler/, cells/txstage/, cells/rotator/, layout/, tools/planner/)" |
| 3 | text | `Parcels and their gates` | gates/parcels.json: ""registered"" |
| 4 | text | `Every registered gate is written. Work merged: M, A and D; not there yet: X and R.` | README.md: "each written before the work it judges"<br>(tested): "the gate directory of every registered parcel exists (model/gate, tools/profile/gate, calib/gate, rtl/gate, reference/gate)"<br>gates/run: "not run: the parcel's work (%s) does not exist yet"<br>gates/parcels.json: "when the lead merges its work; from then on its work must exist"<br>(tested): "parcel M's work file model/loop.py is a file of the tree and gates/parcels.json marks M merged"<br>(tested): "parcel A's work file tools/profile/liberty.py is a file of the tree and gates/parcels.json marks A merged"<br>(tested): "parcel D's work file rtl/enc8b10b.v is a file of the tree and gates/parcels.json marks D merged"<br>(tested): "parcel X's work file calib/flow.py is absent and gates/parcels.json does not mark X merged"<br>(tested): "parcel R's work file reference/generator.py is absent and gates/parcels.json does not mark R merged" |
| 5 | text | `written, in the tree` | README.md: "each written before the work it judges"<br>(tested): "the gate directory of every registered parcel exists (model/gate, tools/profile/gate, calib/gate, rtl/gate, reference/gate)"<br>gates/parcels.json: "when the lead merges its work; from then on its work must exist" |
| 6 | text | `not there yet` | gates/run: "not run: the parcel's work (%s) does not exist yet"<br>(tested): "the work file of every registered parcel not merged is absent (calib/flow.py, reference/generator.py)" |
| 7 | text | `Registered: the gate is written and registered` | gates/parcels.json: ""registered""<br>README.md: "each written before the work it judges"<br>(tested): "the gate directory of every registered parcel exists (model/gate, tools/profile/gate, calib/gate, rtl/gate, reference/gate)" |
| 8 | text | `M` | gates/parcels.json: ""id": "M"" |
| 9 | text | `Loop and link model` | gates/parcels.json: ""name": "Loop and link model"" |
| 10 | text | `model/gate` | gates/parcels.json: ""gate": "model/gate"" |
| 11 | text | `written, registered` | README.md: "each written before the work it judges"<br>gates/parcels.json: ""gate": "model/gate""<br>(tested): "the gate directory of every registered parcel exists (model/gate, tools/profile/gate, calib/gate, rtl/gate, reference/gate)" |
| 12 | text | `model/loop.py` | gates/parcels.json: ""work": "model/loop.py"" |
| 13 | text | `in the tree, merged` | gates/parcels.json: "when the lead merges its work; from then on its work must exist"<br>gates/parcels.json: ""work": "model/loop.py""<br>(tested): "parcel M's work file model/loop.py is a file of the tree and gates/parcels.json marks M merged"<br>model/README.md: "`model/loop.py` is a time-step model of the lane's receive clock recovery"<br>model/README.md: "`model/link/` holds the pieces around the loop" |
| 14 | text | `A` | gates/parcels.json: ""id": "A"" |
| 15 | text | `Process profile` | gates/parcels.json: ""name": "Process profile"" |
| 16 | text | `tools/profile/gate` | gates/parcels.json: ""gate": "tools/profile/gate"" |
| 17 | text | `written, registered` | README.md: "each written before the work it judges"<br>gates/parcels.json: ""gate": "tools/profile/gate""<br>(tested): "the gate directory of every registered parcel exists (model/gate, tools/profile/gate, calib/gate, rtl/gate, reference/gate)" |
| 18 | text | `tools/profile/liberty.py` | gates/parcels.json: ""work": "tools/profile/liberty.py"" |
| 19 | text | `in the tree, merged` | gates/parcels.json: "when the lead merges its work; from then on its work must exist"<br>gates/parcels.json: ""work": "tools/profile/liberty.py""<br>(tested): "parcel A's work file tools/profile/liberty.py is a file of the tree and gates/parcels.json marks A merged"<br>tools/profile/README.md: "# tools/profile: the process profile tool (parcel A)"<br>tools/profile/README.md: "`write_profile.py KIT OUT.json`, the command that writes a kit's profile"<br>tools/profile/README.md: "`profiles/<kit>.json` at the root of the tree is what it wrote, byte for byte." |
| 20 | text | `X` | gates/parcels.json: ""id": "X"" |
| 21 | text | `Extraction and one` | gates/parcels.json: ""name": "Extraction and one ring"" |
| 22 | text | `ring` | gates/parcels.json: ""name": "Extraction and one ring"" |
| 23 | text | `calib/gate` | gates/parcels.json: ""gate": "calib/gate"" |
| 24 | text | `written, registered` | README.md: "each written before the work it judges"<br>gates/parcels.json: ""gate": "calib/gate""<br>(tested): "the gate directory of every registered parcel exists (model/gate, tools/profile/gate, calib/gate, rtl/gate, reference/gate)" |
| 25 | text | `calib/flow.py` | gates/parcels.json: ""work": "calib/flow.py"" |
| 26 | text | `not there yet` | gates/run: "not run: the parcel's work (%s) does not exist yet"<br>gates/parcels.json: ""work": "calib/flow.py""<br>(tested): "parcel X's work file calib/flow.py is absent and gates/parcels.json does not mark X merged" |
| 27 | text | `D` | gates/parcels.json: ""id": "D"" |
| 28 | text | `Adapter skeleton` | gates/parcels.json: ""name": "Adapter skeleton"" |
| 29 | text | `rtl/gate` | gates/parcels.json: ""gate": "rtl/gate"" |
| 30 | text | `written, registered` | README.md: "each written before the work it judges"<br>gates/parcels.json: ""gate": "rtl/gate""<br>(tested): "the gate directory of every registered parcel exists (model/gate, tools/profile/gate, calib/gate, rtl/gate, reference/gate)" |
| 31 | text | `rtl/enc8b10b.v` | gates/parcels.json: ""work": "rtl/enc8b10b.v"" |
| 32 | text | `in the tree, merged` | gates/parcels.json: "when the lead merges its work; from then on its work must exist"<br>gates/parcels.json: ""work": "rtl/enc8b10b.v""<br>(tested): "parcel D's work file rtl/enc8b10b.v is a file of the tree and gates/parcels.json marks D merged"<br>rtl/README.md: "# Parcel D: the adapter skeleton (8b/10b, comma aligner, pattern generator and checker)"<br>rtl/README.md: "Plain Verilog-2001" |
| 33 | text | `R` | gates/parcels.json: ""id": "R"" |
| 34 | text | `Reference circuits` | gates/parcels.json: ""name": "Reference circuits"" |
| 35 | text | `reference/gate` | gates/parcels.json: ""gate": "reference/gate"" |
| 36 | text | `written, registered` | README.md: "each written before the work it judges"<br>gates/parcels.json: ""gate": "reference/gate""<br>(tested): "the gate directory of every registered parcel exists (model/gate, tools/profile/gate, calib/gate, rtl/gate, reference/gate)" |
| 37 | text | `reference/generator.py` | gates/parcels.json: ""work": "reference/generator.py"" |
| 38 | text | `not there yet` | gates/run: "not run: the parcel's work (%s) does not exist yet"<br>gates/parcels.json: ""work": "reference/generator.py""<br>(tested): "parcel R's work file reference/generator.py is absent and gates/parcels.json does not mark R merged" |
| 39 | text | `Reserved, the cell parcels: a name and a directory only` | README.md: "the four cell parcels (`cells/`: the ring oscillator, the sampler, the output stage, the phase rotator and dividers) are only reserved"<br>(tested): "no reserved parcel's directory exists (cells/ring/, cells/sampler/, cells/txstage/, cells/rotator/, layout/, tools/planner/)" |
| 40 | text | `They start when A's SG13G2 profile has passed its seam test.` | README.md: "start when A's SG13G2 profile has passed its seam test" |
| 41 | text | `F1` | gates/parcels.json: ""id": "F1"" |
| 42 | text | `Ring` | gates/parcels.json: ""name": "Ring"" |
| 43 | text | `cells/ring/` | gates/parcels.json: ""cells/ring/"" |
| 44 | text | `F2` | gates/parcels.json: ""id": "F2"" |
| 45 | text | `Sampler` | gates/parcels.json: ""name": "Sampler"" |
| 46 | text | `cells/sampler/` | gates/parcels.json: ""cells/sampler/"" |
| 47 | text | `F3` | gates/parcels.json: ""id": "F3"" |
| 48 | text | `Output` | gates/parcels.json: ""name": "Output stage"" |
| 49 | text | `stage` | gates/parcels.json: ""name": "Output stage"" |
| 50 | text | `cells/txstage/` | gates/parcels.json: ""cells/txstage/"" |
| 51 | text | `F4` | gates/parcels.json: ""id": "F4"" |
| 52 | text | `Rotator` | gates/parcels.json: ""name": "Rotator and dividers"" |
| 53 | text | `and` | gates/parcels.json: ""name": "Rotator and dividers"" |
| 54 | text | `dividers` | gates/parcels.json: ""name": "Rotator and dividers"" |
| 55 | text | `cells/rotator/` | gates/parcels.json: ""cells/rotator/"" |
| 56 | text | `Reserved, the second wave` | README.md: "then a second wave, the layout route and the"<br>gates/parcels.json: ""enters": "second wave"" |
| 57 | text | `L` | gates/parcels.json: ""id": "L"" |
| 58 | text | `Layout` | gates/parcels.json: ""name": "Layout route"" |
| 59 | text | `route` | gates/parcels.json: ""name": "Layout route"" |
| 60 | text | `layout/` | gates/parcels.json: ""layout/"" |
| 61 | text | `C` | gates/parcels.json: ""id": "C"" |
| 62 | text | `Planner` | gates/parcels.json: ""name": "Planner"" |
| 63 | text | `tools/planner/` | gates/parcels.json: ""tools/planner/"" |
| 64 | text | `A reserved parcel has no gate yet:` | gates/parcels.json: "A parcel is 'registered' once its gate exists; before that its directories are only reserved"<br>(tested): "no reserved parcel's directory exists (cells/ring/, cells/sampler/, cells/txstage/, cells/rotator/, layout/, tools/planner/)" |
| 65 | text | `its directories are only reserved.` | gates/parcels.json: "A parcel is 'registered' once its gate exists; before that its directories are only reserved"<br>(tested): "no reserved parcel's directory exists (cells/ring/, cells/sampler/, cells/txstage/, cells/rotator/, layout/, tools/planner/)" |

## fig-method.svg

Rows written by the program: 28. Titles, descriptions and texts found by parsing the written SVG: 28.

| # | What | Text in the figure | Source: file, and the words there |
|---|---|---|---|
| 1 | title | `How the work is done` | README.md: "How the work is done" |
| 2 | description | `Five steps: the lead writes a gate before the work; the parcel builds what must pass it and may not change it; a verifier told to refute checks copies with planted errors; the work is merged through a staging branch; the one command, python -I gates/run, checks the tree against its registry and every registered gate.` | README.md: "Each parcel's gate is the lead's"<br>PLAN.md: "The parcel builds what must pass the gate; it may add tests and may not change the gate"<br>PLAN.md: "A verifier is given claims and files, not conclusions, and is told to refute"<br>PLAN.md: "Each merge goes through a staging branch, with the full suite run at the staging commit before main moves"<br>README.md: "python -I gates/run"<br>README.md: "It fails by name if the tree and the registry disagree"<br>README.md: "if a registered parcel's gate does not pass"<br>(own to the figure): "the figure's own description of its drawing" |
| 3 | text | `How the work is done` | README.md: "How the work is done" |
| 4 | text | `"No claim rests on an agent's say-so." (PLAN.md section 8)` | PLAN.md: "No claim rests on an agent's say-so."<br>PLAN.md: "## 8. How a round is held" |
| 5 | text | `1` | (own to the figure): "the figure's own numbering of its boxes; the tree gives only that a gate is written before the work it judges and that a merge goes past a verifier" |
| 6 | text | `The lead writes the gate first` | README.md: "Each parcel's gate is the lead's"<br>README.md: "each written before the work it judges" |
| 7 | text | `Each parcel's gate is the lead's, written before the work it judges,` | README.md: "Each parcel's gate is the lead's"<br>README.md: "each written before the work it judges" |
| 8 | text | `and run against a stub that must fail and one that must pass.` | README.md: "is run against a stub that must fail and one that must pass before the parcel starts" |
| 9 | text | `2` | (own to the figure): "the figure's own numbering of its boxes; the tree gives only that a gate is written before the work it judges and that a merge goes past a verifier" |
| 10 | text | `The parcel builds what must pass the gate` | PLAN.md: "The parcel builds what must pass the gate; it may add tests and may not change the gate" |
| 11 | text | `A brief lists the parcel's files.` | PLAN.md: "the briefs list the files" |
| 12 | text | `It may add tests and may not change the gate.` | PLAN.md: "The parcel builds what must pass the gate; it may add tests and may not change the gate" |
| 13 | text | `3` | (own to the figure): "the figure's own numbering of its boxes; the tree gives only that a gate is written before the work it judges and that a merge goes past a verifier" |
| 14 | text | `A verifier is told to refute` | PLAN.md: "A verifier is given claims and files, not conclusions, and is told to refute" |
| 15 | text | `It is given claims and files, not conclusions, on copies with planted errors.` | README.md: "A verifier is given claims and files, not conclusions"<br>README.md: "Verifiers told to refute, on copies with planted errors." |
| 16 | text | `The lead writes the key first and discloses it after the verifier reports.` | README.md: "the lead alters lines in what it hands over, writes the key first, and discloses it after the verifier reports" |
| 17 | text | `4` | (own to the figure): "the figure's own numbering of its boxes; the tree gives only that a gate is written before the work it judges and that a merge goes past a verifier" |
| 18 | text | `The work is merged` | PLAN.md: "Each merge goes through a staging branch, with the full suite run at the staging commit before main moves" |
| 19 | text | `Through a staging branch, with the full suite run before main moves.` | PLAN.md: "Each merge goes through a staging branch, with the full suite run at the staging commit before main moves" |
| 20 | text | `A later change to spec/ or a gate is a seam commit and goes past a verifier.` | PLAN.md: "Any later change to a file under `spec/` or to a gate is a seam commit and goes past a verifier too." |
| 21 | text | `5` | (own to the figure): "the figure's own numbering of its boxes; the tree gives only that a gate is written before the work it judges and that a merge goes past a verifier" |
| 22 | text | `The one command:` | README.md: "python -I gates/run" |
| 23 | text | `python -I gates/run` | README.md: "python -I gates/run" |
| 24 | text | `It fails by name if the tree and the registry disagree,` | README.md: "It fails by name if the tree and the registry disagree" |
| 25 | text | `if a gate's file has changed without the registry changing,` | README.md: "if any file of a gate (code or data) has changed without the registry changing" |
| 26 | text | `or if a registered parcel's gate does not pass.` | README.md: "if a registered parcel's gate does not pass" |
| 27 | text | `Today gates X and R are reported as not run: their parcels' work does not exist yet.` | gates/run: "not run: the parcel's work (%s) does not exist yet"<br>(tested): "parcel X's work file calib/flow.py is absent and gates/parcels.json does not mark X merged"<br>(tested): "parcel R's work file reference/generator.py is absent and gates/parcels.json does not mark R merged" |
| 28 | text | `The gates of M, A and D are run on their parcels' work, which is in the tree.` | gates/run: "before it was run on the parcel's work"<br>README.md: "if a registered parcel's gate does not pass"<br>(tested): "parcel M's work file model/loop.py is a file of the tree and gates/parcels.json marks M merged"<br>(tested): "parcel A's work file tools/profile/liberty.py is a file of the tree and gates/parcels.json marks A merged"<br>(tested): "parcel D's work file rtl/enc8b10b.v is a file of the tree and gates/parcels.json marks D merged" |

## Texts that depend on the tree

Each sentence stands once in the program (the TX table) and is drawn from there; this table is the program's STATES table. A registered parcel is merged when its work file is a file of the tree, gates/parcels.json marks it merged and the program has words for its work (BUILT: M, A and D); it is not there yet when its work file is absent and it is not marked. In any other state (a reserved parcel's directory in the tree; a work file present and not marked, marked and absent, or not a regular file; a merged parcel BUILT has no words for; some kit profile files present, or one missing once parcel A is merged; every parcel merged), the program draws nothing and stops with one FAIL line naming the state and the texts of this table that depend on it.

| Figure | Text | The sentences it can take, and when | The test that chooses or holds it |
|---|---|---|---|
| fig-aim.svg | description: what the solid outlines mark | A not merged: 'Solid outlines mark what exists today (the interface and the three kits)'. A merged: '(the interface, the three kits and a process profile for each)', and the sentence 'Parcel A's tool that writes a kit's process profile is in the tree.'. D merged: the sentence 'No adapter is built: parcel D's Verilog is the adapter skeleton.' | A merged, D merged (as in the rows below) |
| fig-aim.svg | legend `the aim: not built` | one sentence in every state | held by: no reserved parcel's directory in the tree, and the work file of each registered parcel that is not merged absent |
| fig-aim.svg | `Adapters, one per protocol (aim)` | one sentence in every state | D merged: held by PLAN.md D3's words on the adapter skeleton and rtl/README.md's heading, not by a test (no file of the tree is named for an adapter); D not merged: also by the test that D's work file is absent |
| fig-aim.svg | `One shared lane, a unified SerDes (aim)` | one sentence in every state | not tested: no file of the tree is named for the lane |
| fig-aim.svg | the process profile box: its outline and texts | A not merged: dashed, 'Process profile', 'a profile of numbers'. A merged: solid, the same two and 'one for each kit' | A merged: A's work file is a file of the tree, A is marked merged, and every kit's profile file of env/kits.json is a file of the tree; A not merged: A's work file absent, no mark, no kit's profile file |
| fig-aim.svg | the generator's `(aim)` | one sentence in every state | not tested: no file of the tree is named for the lane's generator (parcel R's work file, reference/generator.py, would stop the program: R is not in BUILT) |
| fig-aim.svg | the note on the tool | A merged: 'The tool that writes a kit's process profile is in the tree: tools/profile/ (parcel A).'; A not merged: no such text | A merged, as above |
| fig-aim.svg | the note on circuits and adapters | D not merged: 'No circuit of the PHY exists yet.'. D merged: 'No adapter is built: parcel D's Verilog (rtl/) is the adapter skeleton,' and '8b/10b coding, comma alignment, a pattern generator and checker.' | D merged: D's work file is a file of the tree and D is marked merged; D not merged: its work file absent and no mark (with no reserved directory, and no work file of a parcel that is not merged) |
| fig-rates.svg | description's 'no oscillator or divider is built yet', and the subtitle `The plan: no oscillator is built yet.` | one sentence each in every state | held by: no reserved parcel's directory in the tree (cells/ring/ and cells/rotator/ among them), and the work file of each registered parcel that is not merged absent |
| fig-rates.svg | the note under the grid | D not merged: 'No circuit of the PHY exists yet.'. D merged: 'No oscillator, divider or other cell of the lane is built yet.' | D merged, as for the aim figure's note; either sentence also held by no reserved directory |
| fig-parcels.svg | description: the parcels' work | none merged: 'the work of each is not there yet'. Some merged: 'the work of {merged} is in the tree and marked merged, and the work of {not yet} is not there yet' | each registered parcel's state (merged or not there yet) |
| fig-parcels.svg | subtitle | none merged: 'Every registered gate is written; no parcel's work is in the tree yet.'. Some merged: 'Every registered gate is written. Work merged: {merged}; not there yet: {not yet}.' | each registered parcel's state, and every registered gate's directory present |
| fig-parcels.svg | legend `not there yet` | one sentence in every state | the work file of each registered parcel that is not merged absent |
| fig-parcels.svg | each registered parcel's card: the square and the words beside its work file | not there yet: dashed square, 'not there yet'. Merged: solid square, 'in the tree, merged' | that parcel's state |
| fig-parcels.svg | `Reserved, the cell parcels: a name and a directory only`, `A reserved parcel has no gate yet:` `its directories are only reserved.` | one sentence each in every state | no reserved parcel's directory in the tree |
| fig-method.svg | the line under the steps | none merged: 'Today every registered gate is reported as not run: no parcel's work exists yet.'. Some merged: 'Today gates {not yet} are reported as not run: their parcels' work does not exist yet.' (or, for one, 'Today gate {not yet} is reported as not run: its parcel's work does not exist yet.'), and 'The gates of {merged} are run on their parcels' work, which is in the tree.' (or, for one, 'The gate of {merged} is run on its parcel's work, which is in the tree.') | each registered parcel's state |

