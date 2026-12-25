# OpenPHY

OpenPHY is meant to become an open-source serial PHY, built as a generator: a designer gives it a process kit
and it gives back a lane. It aims first at PCI Express Gen2 (5 Gb/s) on open process kits, with adapters for
other protocols placed above one shared lane. In the owner's words (PLAN.md, section 1), it is to be "a fully
open source high speed PHY set, beginning with a unified SerDes aiming to allow different adapters to be placed
with it for different protocols", built "in such a way that it serves as a generator to allow designers to plug
in their PDK information to generate a compatible design".

The plan of record is [PLAN.md](PLAN.md). Read it first; nothing here outranks it.

![The aim: a row of six adapters, one for each protocol name in spec/rates.json, above the lane's written interface, above one shared lane; a process kit goes into a process profile, of which each kit has one, and a generator, which gives back a lane. Solid outlines exist today: the interface, the kits and their profiles. Dashed outlines are the aim and are not built: the adapters, the lane and the generator. Two notes say that parcel R's generator makes reference circuits and not a lane, and that parcel D's Verilog is an adapter skeleton and no adapter.](docs/figures/fig-aim.svg)

*The aim, drawn. Solid outlines exist today; dashed outlines are not built: no adapter, no lane and no
generator of a lane exists yet (parcel D's Verilog is the adapter skeleton, and parcel R's generator makes
reference circuits; State below). This file's four figures are drawn by a program from the tree's data; what each
rests on and what it does not show is in [docs/figures/README.md](docs/figures/README.md).*

## State

This section tells the state of the tree it stands in; a fact of a given day says its date. No program or test reads
its sentences against the tree, nor holds that a sentence counting a pass carries its condition in it
(`docs/figures/make.py` only looks for a few of its words to stand here).

**The lane and the adapters do not exist yet; of the lane's cells, three are in the tree, as schematics.** Of the
lane's parts, the four cell parcels (`cells/`: the ring oscillator, the sampler, the output stage, the phase rotator
and dividers) have their gates written and registered in `gates/parcels.json`, and the work of three of them is there,
each marked merged in that registry and each described in its own README: parcel F1's generator of the stage of a
four-stage differential ring with eight phases, and of a prediction of its frequency (`cells/ring/`); parcel F2's
sampler, the clocked comparator of the receiver's data path (`cells/sampler/`); and parcel F3's output stage, the
transmitter's last stage: the 4-to-1 multiplexer, its predrivers and the driver into 50 ohm, with the de-emphasis
(`cells/txstage/`). Each is a generator that writes its cell's netlist from a kit's process profile, for the kits its
README names, and each cell is a schematic, with no layout. **Gate F1 passes on the ring, with check 4 on devices split
six ways (each transistor six instances, each resistor two); with every device one instance, check 4 is not decided
at 1.62 GHz (`cells/ring/README.md`). The owner accepted the pass on the split on 2026-12-24, on the condition that it
is stated loudly.** By their READMEs, gate F2 passed on the sampler, and gate F3 on the output stage **with the
gate's own control that must pass judged at a looser line, not at the pass line**; each with the limits the list of
gates below gives. The work of F4, the phase rotator and dividers, is not there. No lane of this PHY exists. No
adapter for a protocol is written, and the layout route and the planner are only reserved. The work of five more
parcels is in the tree, each marked merged in that registry and each described in its own README: parcel M's time-step model of
the lane's receive clock recovery, with the pieces around the loop (`model/`); parcel A's process profile tool, which
writes a kit's profile from the kit's own files, and the profile it wrote for each of the three kits
(`tools/profile/`, `profiles/`); parcel X's extraction flow, which runs a layout extractor on a structure of a GDS
file it is given (gate X's simple structures, which the gate draws, and the parcel's own in `calib/compare.py`),
writes its netlist and offers gate X one extractor, Magic, on SG13G2 and sky130A, with the ring's prediction, the
periods of another design's ring oscillator on gf180mcu predicted from that design's published extraction, which the
parcel did not extract itself and which is no oscillator of this PHY (`calib/`); parcel D's adapter skeleton, 8b/10b
coding, comma alignment and a pattern generator and checker in plain Verilog (`rtl/`, `tb/`), of which PLAN.md (D3)
says that it "tests the first coding layer only; the full test is each adapter as it is written"; and parcel R's
generator of the reference circuits, which writes the netlists gate R asks for, of devices, resistors, pairs of
devices and one ring whose figures others have published, on the three kits, none of them a circuit of this PHY
(`reference/`). By its code, the one command runs the gates of M, A, X, D, R, F1, F2 and F3 on that work, and reports
the gate of F4 as not run because its parcel's work does not exist.

What exists:

- **The plan**, `PLAN.md`, approved by the owner on 2026-12-09. Its section 12 records what has changed since
  his approval. On 2026-12-11, after this repository was first published, he wrote that he had reviewed that
  section and that there was nothing to do there (his words are in its A13). The lead reads them as said
  of the section as it was then published; on 2026-12-16 he had not read what it had gained since then (this
  README's word of that day).
- **The surveys' findings**, `research/FINDINGS.md`: what two surveys of the field, the protocols, the open
  kits and the routes to silicon established, each item with its standing.
- **The budget and the targets.** `spec/budget.py` writes `spec/targets.json`, which holds every pass line of
  round 1, each with the words it rests on. The rest of `spec/` holds the other shared facts (the rates, the
  interface, the shape of a process profile and its loader).
- **The pinned environment**, `env/`: a tool image named by digest, the three open kits in it (IHP SG13G2,
  sky130A, gf180mcuD) with a hash of each kit file this project reads, and `env/run`.
- **The simulator path**, `sim/`: the one SPICE runner, what each kit's models need to be read, the ideal
  eight-phase clock source, and a smoke test (Layout, below).
- **The one command**, `gates/run`, and its registry, `gates/parcels.json` (below).
- **A frozen copy of the working ledger**, `ledger/`: the record of how the work was done, every file of it as
  it stood at 2026-12-11 20:35:08 -0700, changed only as its own README says ("How the work is done", below).
- **The gates that judge the first parcels**, each written before the work it judges:
  - *M*, `model/gate/`: drives the parcel's time-step model of the receiver's clock-recovery loop with a
    published loop's parameters, and holds it to that paper's calculated peaking and bandwidth and to two
    readings of its measured jitter tolerance.
  - *A*, `tools/profile/gate/`: holds the parcel's tool, which reads a kit's timing, layer and device files and
    writes its process profile, to table lookups worked by hand from the pinned files and to SPICE
    simulations of the kit's cells.
  - *X*, `calib/gate/`: holds each layout extractor, on SG13G2 and sky130, to hand figures for simple
    structures and to a field solver; and reports a gf180mcu ring oscillator predicted from its public
    extracted netlist against its measured fit.
  - *D*, `rtl/gate/`: holds 8b/10b coding, comma alignment and a pattern generator and checker in plain Verilog
    to a published 8b/10b table, and checks that the netlist Yosys writes prints what the source prints.
  - *R*, `reference/gate/`: holds the netlists the parcel's generator gives for nineteen reference circuits of
    the three kits (`spec/reference.json`; PLAN.md A17 to A21) to each row's device, size and bias, simulates
    and measures them itself, and judges each result by its row's line, written before any was simulated. One
    row has no line and is reported only.
  - *F1*, `cells/ring/gate/`: runs the parcel's generator, closes the stage it writes into a ring of four with the
    load assumed for four interpolators on each phase, and simulates that on SG13G2. It holds how fast the ring runs
    at the slow corner, that it covers the band at the slow and the fast corner, the spacing of its eight phases under
    mismatch, and the random jitter between neighbouring edges. It does not see the typical corner, layout, noise on
    the supplies, the ring's own noise as it is (it injects sources of its own) or a start from rest. The parcel's
    work (`cells/ring/`) is merged. **Gate F1 passed on it at `core_regulated`, on commit bc31132, with check 4 (the
    phases' spacing under mismatch) on devices split six ways (each transistor six instances, each resistor two):
    upper bounds 0.00494, 0.00564 and 0.00609 against 0.0075 at 1.25, 1.5 and 1.62 GHz. With every device one
    instance, check 4 is not decided at 1.62 GHz (upper bound 0.00781 against 0.0075, at 50 seeds). The owner
    accepted the pass on the split on 2026-12-24 on the condition that it is stated loudly** (`cells/ring/README.md`).
  - *F2*, `cells/sampler/gate/`: clocks the parcel's sampler at 1.5 GHz, the lane clock of 6 Gb/s, with a tone on the
    common mode of its inputs, at SG13G2's slow corner. It holds that small inputs are resolved in the time allowed,
    the offset under mismatch, and the response to a sine of 3 GHz. It does not see noise, another corner or kit,
    layout, jitter on the clock or the sampler's load on it, or what stands between the pins and the sampler. The
    parcel's work (`cells/sampler/`) is merged. By its README's runs, the gate gave "GATE F2: PASSED" on it (run g02:
    21 passed, 0 failed), and "GATE F2: NOT PASSED" at -40 C and at 27 C on a profile whose slow corner's supply is
    1.026 V (run g03), conditions the gate does not run (`cells/sampler/README.md`, "Runs counted here").
  - *F3*, `cells/txstage/gate/`: drives the parcel's 4-to-1 stage and driver into the pad's model at 2.5 and 5 Gb/s
    with two levels of de-emphasis and with errors on the clocks' phases and duty cycles, at SG13G2's slow corner. It
    holds the eye's width and height, the swing, the de-emphasis, the common mode, the jitter that the data do not
    cause, and how far three times the pad's capacitance closes the 5 Gb/s eye, against a closure that a model
    written first (`authority.json` `control_model`) predicts in each run from the stage's own runs. That model
    replaced the gate's hand model on the owner's ruling "Revise the control" (2026-12-24), and a control that must
    fail runs the passing control on a bench that does not triple the pad. It runs 64 of the 256 combinations of
    clock errors and predicts the rest from a fit, so what four or more edges do together it can miss; it does not
    see mismatch, another corner, layout or a channel; and its pad control no longer judges the stage's own edge,
    which the eye's width and height lines judge (that gate's README). The parcel's work (`cells/txstage/`) is merged,
    and gate F3 as registered PASSED it, judging the stage at the gate's own lines with no looser line, while the
    gate's own control that must pass is judged at a looser line, not at the pass line (the warning below): 56
    passed, 0 failed, 32 reported (run r5g1, `cells/txstage/README.md`); under the gate as first registered, with
    the hand model, it was NOT PASSED on the pad control's one line. **WARNING: LOOSER LINE, NOT THE PASS LINE.**
    The gate's control that must pass, a hand-made stage, is judged at a looser line than the gate's: at 2.5 Gb/s
    only, and at 0.08 UI of that jitter where the gate's line is 0.01. At the gate's own lines that hand-made stage
    does not pass. The owner accepted it on 2026-12-21 on the condition that it is said loudly (that gate's README;
    and below, "A control judged at a looser line").
  - *F4*, `cells/rotator/gate/`: gives the parcel's rotator and dividers an ideal source of eight phases at 1.25 GHz
    and turns the rotator through codes drawn for the run, at SG13G2's slow corner. It holds that each step up moves
    the edges later, how far the phase strays from its code, that no pulse is cut short, the spacing of the phases
    at each divider with and without mismatch, that the lane clocks leave reset in the state named, and two lanes on
    one reset beside each other. It does not see the codes it did not draw, the top of the band, the real ring,
    another corner or layout. **WARNING: STAND-IN, NOT A CIRCUIT.** Its only control that must pass has an
    interpolator of ideal elements in place of transistors and is judged at a looser line (a spacing of 0.15 UI, where
    the pass line is 0.02). No circuit has been shown to pass this gate, and that control shows nothing about any. The
    owner accepted it on 2026-12-21 on the condition that it says so loudly (that gate's README; and below, "A control
    that is a stand-in").

  The four cell gates judge a schematic, with no layout, by the lines of `spec/targets.json` and by some of their
  own (each gate's `authority.json`).

  Each gate's README says what it checks, what it cannot see, and how to run it. Who has read or verified a
  gate, the plan or the budget, and what was found, is recorded in PLAN.md section 12 ("What has and has not
  been checked") and in each gate's README; this file does not summarise it.

![The parcels and their gates, in three kinds of card. Gate and work in the tree: M, A, X, D and R, each marked merged; notes say that X's ring is another design's ring oscillator, on gf180mcu, whose periods are predicted from that design's published extraction, and that R's circuits are reference circuits with published figures, none of them a circuit of this PHY. Then the cell parcels F1, F2 and F3, each marked merged: F1's card says, in an amber box, that gate F1 passes with check 4 on devices split six ways (each transistor six instances, each resistor two), and that with every device one instance check 4 is not decided at 1.62 GHz; F3's card says WARNING: LOOSER LINE, NOT THE PASS LINE, its gate's control that must pass is judged at a looser line: 2.5 Gb/s only, where the gate also runs 5 Gb/s, and the uncorrelated jitter held to 0.08 UI, where the pass line is 0.01 UI; notes say what each of the three writes or is, and that each cell is a schematic, with no layout. Gate only, waiting for its work: F4, whose card says WARNING: STAND-IN, NOT A CIRCUIT, only an interpolator of ideal elements has passed this gate, at a looser line. Only reserved: the two parcels of the second wave, L and C.](docs/figures/fig-parcels.svg)

What is decided. The owner's two answers of 2026-12-10, quoted under O2 in PLAN.md section 5, with the lead's
question and the lead's reading of each beside them. On the first rate:

> Try for 5Gb/s, accepting 2.5 if unable

On the sampler's clock:

> Hold to 6 if able, settling with 5 if unable

The first kit for silicon is not decided (O2's other half is open). The licence is decided (below, and PLAN.md
section 12, A10; the ledger's copy has a licence of its own, A15).

![The rates of spec/rates.json: ten line rates, each from one of five oscillator frequencies and a divider of 4, 2 or 1, with the protocols each rate serves. It is the plan: no divider of this PHY is built, and the work of F1, F2 and F3, parcel F1's ring among it, is merged as schematics with no layout.](docs/figures/fig-rates.svg)

The plan's order (PLAN.md section 6, "Order") is this: parcels M, A, D and X build what must pass their gates;
the four cell parcels (the ring oscillator, the sampler, the output stage, the phase rotator and dividers) start
when A's SG13G2 profile has passed its seam test; then a second wave, the layout route and the planner. Of the
first four, the work of each is in the tree (above); of the cell parcels, the gate of each is, and the work of F1, F2
and F3 (the ring, the sampler and the output stage), not of F4 (the phase rotator and dividers); of the second wave,
nothing. Section 7 gives the later rounds, as intent only. Six amendments of
2026-12-12 stand beside that order (PLAN.md section 12): by A16 the one command was to be made faster before A, D
and X went on (a whole run can now be
made in parts and joined, below; A16 leaves open whether such a run may decide a seam, and the lead decided on
2026-12-13, in its working ledger, that a joined run of a seam's last commit decides the merge while the one
command's own files stay as they are on `main` and the seam adds no test module or gate, and that every push
waits for a whole run made one step after another), and by A17 each kit is to
get a set of reference circuits, simple circuits and devices with published figures, to be run through the
generator before a cell made on that kit is trusted. By A18 the first sets are named: nineteen members over the
three kits, each with its published figure, and with its line or the words that it has none, written before any
is simulated. By A19 a twentieth is named, a ring measured on SG13G2 whose report the owner allowed to be read,
with the words that it has no line. By A20 a fuller report of that measurement was read as well, also on his
word; it leaves the ring with no line. By A21, after a sixth survey, SG13G2's two members for a device's
threshold have a line each, and two members are added on gf180mcuD, its maker's own measured currents of two
devices: twenty-two in all. The nineteen that `spec/reference.json` gives to parcel R are made by its generator, as
netlists with no layout, and gate R measures them (`reference/README.md`, which also tells of three figures that lie
far from the measured ones, none of the three with a line). Two are not made: gf180mcuD's wire and plate are gate
X's kind of check, "the wire and the plate only if an extractor is run on that kit", where X's flow offers no
gf180mcu extraction (`calib/README.md`). The twenty-second, gf-s-ring, is "the ring of section 6's row for parcel X, predicted from
its public extracted netlist": X's merged work predicts that ring's periods from its author's published
extraction, which X did not make, and gate X sets them beside the ring's measured fit with no line
(`calib/README.md`, "The ring"); no file of `calib/` names it as a member. That ring is another design's. Of this
PHY's circuits only the three cells above are in the tree, as schematics; and this project has drawn or extracted no
member's layout.
By the surveyors' one reading no measured figure was found for
jitter, noise, a comparator's offset, a line driver, a pad's capacitance or any circuit at 1 GHz or above, and no
set has a member for them; A18 lists places that the surveyors saw and did not read, where such a figure may
stand, and A21 says which of them the sixth survey read. What a pass of a set does not show is listed in A17 to
A21, which say more than this passage.

## How the work is done

Read this before anything else here is judged.

![How the work is done, in five steps: the lead writes the gate first and runs it against stubs, with the warnings that gate F4's is a stand-in and not a circuit, and that gate F3's control that must pass is judged at a looser line, not the pass line: 2.5 Gb/s only, where the gate also runs 5 Gb/s, and the uncorrelated jitter held to 0.08 UI, where the pass line is 0.01 UI; the parcel builds what must pass the gate; a verifier is told to refute it; the work is merged; the one command checks the tree.](docs/figures/fig-method.svg)

- **The text and code here are written by AI agents** (Anthropic's Claude models), working to the owner's
  direction and decisions, with nothing accepted on an agent's say-so: "No claim rests on an agent's say-so. A
  result is a gate's output, a file and line, or a source's own words." (PLAN.md section 8.) The owner's first
  message, quoted in section 1, points to his two method repositories as "how I prefer to work with AI";
  section 8 says what the plan takes from them. Asked which models the subagents use, he
  answered "Sonnet as default subagent, more complex work goes to Opus" (section 1).
- **A plan of record.** PLAN.md was read draft by draft by reviewers told to refute it, and the owner approved
  its seventh draft, whose last changes no reviewer read (section 11). It changes only through its section 12,
  which says what changed, whose each decision is, and what nobody has checked; a test,
  `tests/test_plan_amendments.py`, holds that section to the targets file and holds every non-blank line of the
  approved plan outside its header's first paragraph still in the plan word for word (the lead's notes taken out,
  every run of white space made one space), though not the lines' order or place.
- **Gates written before the work they judge.** Each parcel's gate is the lead's, is run against stubs, one or
  more that must fail and one or more that must pass, before the parcel starts, and may not be changed by the
  parcel (section 6, "The gates"; each gate's controls are listed in `gates/parcels.json`). Of two gates the stub
  that must pass shows less than of the others: gate F4's is a stand-in of ideal elements at a looser line,
  **not a circuit**, and gate F3's is a hand-made circuit at a looser line (What exists, above).
- **Verifiers told to refute, on copies with planted errors.** A verifier is given claims and files, not
  conclusions; the lead alters lines in what it hands over, writes the key first, and discloses it after the
  verifier reports (section 8).
- **A working record, and a frozen copy of it here.** The ledger is append-only, one file per author, stamped
  from the clock (section 8). It lives in `.ledger/`, which `.gitignore` keeps out of version control. By the
  owner's word of 2026-12-11 a copy of it is in this repository, under `ledger/`: every file as it stood when the
  copy was frozen, changed only as [ledger/README.md](ledger/README.md) says and counts: passages cut that were
  not ours to publish or were private; the owner's private names and anything shaped like a key, written as
  stand-ins; words that held nothing private but would stop the checks run before anything is published; the
  SHA-256 of files that are not published; and, since a name is replaced wherever its words stand, some longer
  words that held one. PLAN.md section 12, A14, says how the copy was made and checked, and what nobody has
  checked of it.

## Layout

| Place | What it is |
|---|---|
| `README.md` | This file. |
| `PLAN.md` | The plan of record, approved by the owner on 2026-12-09; section 12 holds the amendments since. |
| `LICENSE` | The text of the CERN-OHL-W v2. |
| `docs/` | `interface.md`, the lane's interface in words; `figures/`: this file's four figures, the program that draws them from the tree's data (`make.py`), and what each figure rests on and does not show; `licence/`: the notice (`NOTICE`), the record of changes (`CHANGES.txt`), CERN's guide to the licence, and the MIT License's text (`MIT.txt`), which is the licence of `ledger/` alone. |
| `research/` | `FINDINGS.md`, the surveys' findings; `plan_numbers.py`, which computes the plan's figures, and its output `plan_numbers.txt`. |
| `spec/` | The owning files. Each shared fact lives in one of them: the rates, the interface, the shape of a process profile and its one loader, the budget and the targets it writes, and the answer to whether a layout extractor may be used. |
| `env/` | The tool image, pinned by digest, the three kits with a hash of each kit file this project reads (`env/manifests/`), and `env/run`, which runs a command inside that image with the network off and never pulls. It holds each program there to one OpenMP thread (ngspice otherwise takes about seven cores a run, for the same figures). `python -I env/run --check` says whether the environment is as pinned. With `OPENPHY_ENV_HOST=NAME` in front, the same command runs on another machine that has the image (the tree is copied there over ssh, what the command wrote comes back, nothing is left there). |
| `sim/` | The one SPICE runner, what each kit's models need to be read, the ideal eight-phase clock source, and a smoke test: `python -I env/run -- python3 sim/smoke.py`. |
| `model/` | Parcel M's work, a time-step model of the lane's receive clock recovery and the pieces around the loop (`model/README.md`); and parcel M's gate (`model/gate/`), its authority, its stubs and the kept runs of its controls. |
| `tools/`, `profiles/` | Parcel A's work, the process profile tool (`tools/profile/README.md`), and in `profiles/` the profile it wrote for each kit; and parcel A's gate (`tools/profile/gate/`), the same. |
| `calib/` | Parcel X's work, the extraction flow and the ring's prediction (`calib/README.md`), with the parcel's own structures (`compare.py`), its results (`passed.json`) and its tests in `calib/tests/`; and parcel X's gate (`calib/gate/`), the same. |
| `rtl/`, `tb/` | Parcel D's work, the adapter skeleton in plain Verilog (`rtl/README.md`), and its tests in `tb/`; and parcel D's gate (`rtl/gate/`), the same. |
| `reference/` | Parcel R's work, the generator of the reference circuits (`reference/README.md`), and its tests in `reference/tests/`; and parcel R's gate (`reference/gate/`), the same, and three probes of that gate with their kept outputs. |
| `cells/` | The four cell parcels, each with its gate, the same: `cells/ring/` (F1), `cells/sampler/` (F2) and `cells/txstage/` (F3), each the parcel's work, a generator of its cell's netlist with its tests (each directory's `README.md`), beside its gate (`gate/`); and `cells/rotator/gate/` (F4), whose parcel's work, which goes beside it, is not there yet. Each cell is a schematic, with no layout. |
| `third_party/` | Files fetched from others and kept byte for byte, each listed in `third_party/MANIFEST.json` with its source, licence and hash; the manifest's own hash is in the registry. |
| `ledger/` | A frozen copy of the working ledger: the plan's record, the two surveys and the rounds, every file as it stood at 2026-12-11 20:35:08 -0700, changed only as `ledger/README.md` says. It is a record, not a part of the design: no program of the tree takes anything from it, and the one command reads it only to hold it (each file's bytes against the manifest, each file under an owner, no file changed by a step of a run). Its files are kept byte for byte and listed with their hashes in `ledger/MANIFEST.json`, whose own hash is in the registry: the one command holds this directory as it holds `third_party/`, and where this file says "the fetched files" or "the fetched directories" of what the one command does, `ledger/` is among them. It alone is licensed under the MIT License (Licence, below). |
| `gates/` | The registry of parcels and the one command; `parts`, which runs a whole run in parts on another machine and joins them, and `parts.json`, the lead's parts (below, "A whole run in parts"). |
| `tests/` | The lead's tests of the files above, and of the one command itself (each test breaks one thing in a copy of the tree and looks for the failure by name; a copy holds the four gates those tests were written with, M, A, X and D, and leaves out the gates registered since, R, F1, F2, F3 and F4, with their directories, so those tests show nothing of what the command does with these five). |
| `.gitignore`, `.gitattributes` | What version control leaves out (among it `.ledger/` and `build/`, where runs write), and LF line endings for every text file but those under `third_party/` and `ledger/`, which are left byte for byte. |

## How to run it

What is needed: Python 3 with numpy (3.12 is what the one command has been run on). Gates that
simulate need the pinned tool image, `hpretl/iic-osic-tools` at the digest in `env/kits.json` (about 4 GB, and
about 20 GB of free disk, PLAN.md section 2, item 9), in Docker; `env/run` uses it and never pulls it.

The commonest forms of the one command, from the root of the tree:

```
python -I gates/run                 everything: the tree, the registry, the lead's tests, the gates
python -I gates/run --no-tests      the same without the tests (gives no pass: exit code 3)
python -I gates/run --controls      also each gate's controls, against the kept runs
python -I gates/run --hash          each gate's hash, for the registry
python -I env/run --check           whether the tool image and the kits are as pinned
OPENPHY_ENV_HOST=NAME python -I -B gates/parts gates/parts.json OUTDIR
                                    a whole run with every control, in parts at the same time on NAME, joined
```

A first run prints the Python version, then one line for each check: `ok` for a check that holds (line
endings, the fetched files, the rates, the targets file against its script, the standings, the interface, the
registry), `FAIL` and the reason for one that does not, and `note` for what was not run and why. Today, by the
command's code, the gate of F4 is noted as not run, because its parcel's work does not exist yet, and the gates of
M, A, X, D, R, F1, F2 and F3 are run on their parcels' work. Where a control that must pass is a stand-in and no circuit, every run
that reaches its last line says so in lines that begin `WARNING: STAND-IN, NOT A CIRCUIT`, in a block above its last
line and in the last line itself (below, "A control that is a stand-in"); gate F4 has one today, its only control that
must pass, and no other registered gate has any. Where a control that must pass is said to be judged at a looser line
than the pass line (its gate prints the words and its entry says so), every run that reaches its last line says so in
the same places, in lines that begin `WARNING: LOOSER LINE, NOT THE PASS LINE` (below, "A control judged at a looser
line"); gate F3 has one today, its only control that must pass, and no other registered gate has any. Before any
parcel's work was in the tree, a run with
`--no-tests` on 2026-12-10 printed, among its lines,

```
note  gate M not run: the parcel's work (model/loop.py) does not exist yet
```

and the same for gates A, X and D, and ended with a line beginning `part run (the tests were not run): no pass
given`, exit code 3: a record of that day's tree. A run without `--no-tests` also runs the lead's tests under
`tests/` and each gate's own tests, and gives a pass only if nothing failed.

It has been run only on the owner's machines; the tree records no run anywhere else.

## The one command

```
python -I gates/run
```

It fails by name if the tree and the registry disagree, if any file of a gate (code or data) has changed
without the registry changing, if a parcel's pass lines or the manifest of fetched files have changed without
the registry changing, if a file under `third_party/` or `ledger/` (whatever its name) is not the listed file, if a file sits
under no owner, if a text file outside the fetched directories has a carriage return in it, if an owning file is not what its script writes or
uses a standing word outside `spec/standings.json`, or if a registered parcel's gate does not pass.
`python -I gates/run --controls` also runs each gate against its stubs: those that must fail and those that must
pass, one or more of each (gate D has two that must pass; gate F4's one is a stand-in and no circuit, and gate F3's one is judged at a looser line, not the pass line, below). A control counts only if the gate reached its verdict, and its output must be its kept run, a file under
the gate. `--controls=M,X` runs the controls of the named gates only (ids as in `gates/parcels.json`; an id that
is no registered parcel is refused before anything runs). A run that leaves out any registered gate's controls
is a part run: it gives no pass (exit code 3 if nothing failed), and a line beginning `PART RUN:` says whose
controls were run and whose were not; a gate whose controls stopped part-way (or were stopped by a changed hash)
counts as not run. `--jobs N` (N from 1 to 9999; only with `--controls` or `--controls=...`, and refused
otherwise or with `--hash`) runs the controls of up to N gates at the same time (one gate's controls still one
after another); each gate's output is held and printed whole, in the registry's order, the same lines a run with
`--jobs 1` (the default) prints, except where the walk of the gates stops (see R5 below): there the results of
controls that had started are printed after the FAIL that stopped it, and what they found counts; and a control
of any gate, an earlier gate's too, that had not started is not run, where a serial run would have run it, and
its gate counts as not run. The environment check is asked once, before they start. `python -I gates/run --hash`
is given alone (with any other option it is refused, exit code 2, nothing run): it prints each gate's hash, the
hash of its pass lines and the hash of each manifest of fetched files, which the lead enters in the registry when
one changes; a registry or a file it cannot read is a FAIL line by name, exit code 1.

Its rules, each held by a test in `tests/test_run.py`:

- **R1. Under the tree there are regular files and directories, and nothing else.** At the start of a run and at
  every clearing the whole tree is walked, passing over the tree's own top-level `.git` and nothing else of that
  name (the directories of fetched files are walked too), and a symbolic link of any kind, a regular file with
  more than one link, a FIFO, a socket, a device, or a `.git` below the top (a directory or a file: nothing in this
  tree has one) is a FAIL naming each, and nothing more is run. A gate's hash covers every file under its
  directory, whatever its name (one ending `.pyc`, one in a `__pycache__` or under a `.git` included).
- **R2. What the command hands to Python as a script is source text.** Just before each run of a gate's command or
  a control's script, the file is read and refused by name unless it is a regular file, decodes as UTF-8, holds no
  NUL byte, and begins neither as a compiled file does (two bytes, then a carriage return and a line feed) nor as
  a zip does (`PK` and 3 4, 5 6 or 7 8); that run is not run, a FAIL says why, and the walk goes on.
- **R3. A gate's own command is held as a control's is, and both live under the gate.** Before anything runs, the
  first word of every registered gate's `command` and of every control's `command`, and every `kept`, must be a
  regular file under that gate's own registered `gate` directory (and so under its hash), and every other argument
  that names a file must be a file or directory inside the tree; a registry that does not meet this is refused,
  each fault a FAIL line naming the gate and the entry, exit code 1, nothing run. A control's `stand_in` or
  `looser_line`, where it has one, that is no sentence on one line is refused in the same way ("A control that is a
  stand-in" and "A control judged at a looser line", below). That promise is of R3's fields (`gate`, `command`, a
  control's `command`, `kept`, `stand_in` and `looser_line`): a field of the wrong
  shape elsewhere in the registry is a FAIL that names the check it broke (`registry could not be checked: ...`), not
  always the gate or the entry. The
  entries of a registered gate whose directory does not exist are not looked at by R3 (the registry's check names
  the gate as missing). A key given twice in one object, in the registry or in any JSON file the command reads, is a
  FAIL by name.
- **R4. An expected failure is not a pass.** The lead's tests and a gate's own tests pass only if unittest's last
  count is followed by `OK` alone or `OK (skipped=N)`, the exit code is 0 and not every test counted was skipped;
  `expected failures` or `unexpected successes` beside `OK` is a FAIL that says which, and the line for tests all
  skipped gives unittest's two counts and no more. A kept run that is not UTF-8 is a FAIL by name.
- **R5. Under `--jobs`, seeing that the walk has stopped and starting a control are one step.** Every stop of the
  walk of the gates (a failure to clear, or an entry that stops it) is marked under one lock, and a control's
  process is started under the same lock only if no stop is marked; so no control starts after a stop, in any
  gate, and a control that had started finishes and its result is printed and counts.
- **R6. A kept run is compared with what the gate prints line by line, lines ending at a line feed only; at the end
  of each line a space, a tab and a carriage return are dropped, and no other character; a time written ` in N s`
  (N ASCII digits) at the very end of a line is masked; and a line that is, whole, eight spaces, `python`, one
  space and a version of ASCII digits and dots (two numbers at least) with nothing after (as gates print
  `        python 3.12.3`) is masked whole; every other difference is seen.** A byte of the output that is not UTF-8
  is compared as itself (never as U+FFFD). A gate's verdict is read from the same lines a reader is shown: the last
  that is not blank, cut at line feeds only, a space, a tab and a carriage return dropped from its ends and nothing
  else; a kept run's last line is read so too.

A path in the registry is written from the tree's root with `/`: one that is empty, absolute, has a `..`, `.` or
empty part, or has a backslash is a failure by name. A gate's path so too (it may end with one `/`; one holding
white space, or naming no directory, is a failure too), before anything runs, and the registry is read once a run:
every check and the walk use that reading, and a change to it during the run is a failure at its end. The script a
command names is worked out once, and R2 judges the file Python is then started on; an absolute one is refused.
With `-I` Python does not put the script's own directory on its path (measured on 2026-12-10 in Python 3.12.15 on
the desktop, and on 2026-12-17 in the image's Python 3.12.3 on aibox, the script named from another directory and
from its own: `json.py` beside a script is not imported in its place; with `-E` in place of `-I` it is), so a
module of the tree shadows a standard one only in a process that puts the tree on its own path (below); a gate's process that does is the gate's. A
file a control's other arguments name need only be inside the tree: one outside the gate's directory is under no
hash of that gate. An argument names a file when its value (the whole argument;
for one beginning with `-`, what follows its first `=`; a `-` argument with no `=` names nothing) holds a `/` or a
`\`, or ends with a dot, an ASCII letter and ASCII letters or digits (`absent.py` does; `1.5`, `3c`, `x.7z` and
`absent.pý` do not). Every run also checks each control's entry: a name that is not blank once stripped and is no
other control's of the same gate, compared stripped; a `must` of `pass` or `fail`; and a kept run whose last line
that is not blank is the verdict its `must` calls for. The gates a run owes are those of the one reading of the
registry: a registered gate whose directory is not there when its turn comes (its controls, its own tests, or the
gate itself), whatever was printed about it before, is a failure by name each time, never dropped. A hash taken
earlier is not trusted later: just before a gate's own tests, each of its controls, and its run on the parcel's
work, the tree is cleared and then its hash and the hash of its pass lines are taken again and compared with the
registry; before a control and the gate's run, its script is then read (R2) and its process started (R5). A gate's
own tests have no script of their own for R2 to read (`python -m unittest discover` finds and loads them) and are
started without R5's lock (`gates/run`, `run_gate_tests`); at the end of the run the tree is
cleared once more and every registered gate's hashes are taken again. A difference is a failure naming the gate
and the step, and that step is not run. A gate with no tests of its own (and its hash unchanged) gets a line
saying so.

**A control that is a stand-in.** Every gate needs a control that must pass, so that the gate is known able to pass.
Where no circuit passes, that control can run the gate on something that is no circuit (ideal elements, say, judged
at a looser line than the pass line). It is a stand-in, and three things say so together. The gate prints a line that
holds the words `WARNING: STAND-IN, NOT A CIRCUIT`; the control's kept run holds that line; and the control's entry in
the registry has a key `stand_in`, a sentence that says what stands in for what. The sentence is a string that is not
blank and is one line; any other value is refused by name with R3's faults, before anything runs. (Of a gate whose
directory is not there no entry is looked at: the registry's check names the gate as missing.)

- *Neither can be left out quietly.* In every run that checks the registry, whatever its options, a control whose kept
  run holds those words and whose entry has no `stand_in` is a FAIL that names the gate and the control, and so is one
  whose entry has a `stand_in` and whose kept run does not hold them. That is held of a control only where the
  registry's check reaches its entry: a check that stops, as on an entry that is missing or of the wrong shape (a FAIL
  that says so), holds no kept run's words that it had not reached, and the run fails all the same. When the control
  is run, what the gate prints now is held to the entry in the same way, whatever its verdict (a gate that printed
  nothing at all is only said to have reached no verdict). This holds for a control that must fail as for one that
  must pass.
- *On a parcel's own work a stand-in never passes.* A gate that prints those words while it judges its parcel's work
  and whose verdict there is passed has said that what passed is no circuit: a FAIL that names the gate and says so
  stands in place of its `ok` line, whatever the registry's entries say. With any other verdict the FAIL that is there
  stands alone. The join holds a part to the same.
- *Every run that reaches its last line says it*, for each stand-in that must pass, with one warning in the same words
  everywhere: in a block directly above the last line; before that, if the run comes so far, after the registry's check;
  and after the control's own `ok` line (`passed, as it must`) when the control is run and does as it must. A stand-in
  that must fail is said after its own `ok` line only. A run that is interrupted, or that ends in a traceback, has no
  last line and no block. A run ends so (the two lines of `!` are longer):

  ```
  !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
  WARNING: STAND-IN, NOT A CIRCUIT: gate ID, control 'NAME', which must pass: SENTENCE
           This control is there to show that the gate can pass. Whatever it gives, it shows nothing about any circuit.
  !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
  all checks passed (5 notes; IN 1 GATE EVERY CONTROL THAT MUST PASS IS A STAND-IN, NOT A CIRCUIT: ID)
  ```

- *The last line names the gates* whichever it is: beside the count of notes, as here, for a pass, every kind of part
  run and a part; after the count of failures otherwise (`2 FAILED (IN 1 GATE EVERY CONTROL ...: ID)`); and the join's
  as a run's. A gate of whose controls that must pass some have a `stand_in` and some have none is named apart (`IN 1
  GATE SOME BUT NOT ALL CONTROLS THAT MUST PASS ARE STAND-INS, NOT CIRCUITS: ID`). The block and the last line speak of
  the registry's entries alone. They are the same whether the control passed, failed or was not run, and they say
  nothing of what the gate gave on its parcel's work, which its own lines say. A run that stops before the registry is
  checked has them too, once `gates/parcels.json` has been read.
- The warnings, the block, what the last line says of stand-ins and the sentence wherever it is quoted are printed in
  ASCII: a letter outside it is written out as an escape (`\xb1`), so that these lines are the same whatever letters the
  output stream can hold, and the same in every part. (A control's name in its other lines is printed as it stands.)
- A control that is a stand-in is no failure and no note, and it changes no exit code. `--hash`, a refusal and the usage
  text are no runs, and say nothing of it. Where no registered gate has a stand-in, and no gate prints the words, no
  line has a word of this.

What the command does not find, and does not say:

- a stand-in of which neither the gate nor the entry says a word;
- the words in another case, with a second space or cut by a line's end: they are matched exactly, within one line; and
  words that a gate only quotes count as said;
- without `--controls`, a gate that prints the words now, where neither its kept run nor its entry has them;
- the words in what the lead's tests or a gate's own tests print: they are not looked for there;
- whether the sentence is true;
- a control whose `stand_in` is missing or malformed, in the block and the last line: it has its FAIL, and they leave it
  out, and with it its gate if that gate has no other stand-in that must pass;
- a warning beside the FAIL line of a control that did not do as it must;
- a control whose `must` is neither word, in the block and the last line: it has its FAIL.

**A control judged at a looser line.** A control that must pass can also run the gate on a circuit and judge it at a
looser line than the gate's pass line. It is said as a stand-in is, by three things together: the gate prints a line
that holds the words `WARNING: LOOSER LINE, NOT THE PASS LINE`; the control's kept run holds that line; and the
control's entry in the registry has a key `looser_line`, a sentence that says at which lines it is judged. All that is
said above of a stand-in holds of it, in the same places and by the same rules, with its own words: a `looser_line`
that is no sentence on one line is refused before anything runs; the words without the key, or the key without the
words, are a FAIL by name, in the kept run wherever the registry's check reaches the control's entry (a check that
stops, as on an entry that is missing or of the wrong shape, holds no kept run's words that it had not reached, and
the run fails all the same) and in what the gate prints now when the control is run; a gate that prints the words
on its parcel's work and passes there is a FAIL that says that what passed was judged at a looser line, not the pass
line; and every run that reaches its last line warns of each such control that must pass in the same places as of a
stand-in, with these words. Its line in the block is `This control is judged at a looser line than the pass line. A
pass there says nothing of the pass line.`, and its last line says `IN 1 GATE EVERY CONTROL THAT MUST PASS IS JUDGED
AT A LOOSER LINE, NOT THE PASS LINE: ID`, or, of a gate of whose controls that must pass some have a `looser_line` and
some have none, `IN 1 GATE SOME BUT NOT ALL CONTROLS THAT MUST PASS ARE JUDGED AT A LOOSER LINE, NOT THE PASS LINE:
ID`. These words say what the registry holds: that the control is judged at a looser line, not that it passes there
only. What the command does not find of a stand-in, above, it does not find of these words either.

Where a tree has both kinds, the stand-ins are said first, then the controls at a looser line, each kind in the
registry's order: among the start's lines, in the block and in the last line. A control may be of both kinds, its entry
with both keys and its gate printing both lines; then each kind is held and said on its own, and after the control's
`ok` line its two warnings follow, the stand-in's first. A stand-in's own sentence says the lines it is judged at:
gate F4's control that must pass is judged at a looser line too, says so in its `stand_in` (a spacing of 0.15 UI, where
the pass line is 0.02), and has no `looser_line`; its gate says that line in its own lines that begin `WARNING:
STAND-IN, NOT A CIRCUIT`, and prints no `WARNING: LOOSER LINE, NOT THE PASS LINE`. A run whose registry has one control
of each kind that must pass ends so (the two lines of `!` are longer, as above):

```
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
WARNING: STAND-IN, NOT A CIRCUIT: gate ID, control 'NAME', which must pass: SENTENCE
         This control is there to show that the gate can pass. Whatever it gives, it shows nothing about any circuit.
WARNING: LOOSER LINE, NOT THE PASS LINE: gate ID2, control 'NAME2', which must pass: SENTENCE2
         This control is judged at a looser line than the pass line. A pass there says nothing of the pass line.
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
all checks passed (5 notes; IN 1 GATE EVERY CONTROL THAT MUST PASS IS A STAND-IN, NOT A CIRCUIT: ID; IN 1 GATE EVERY CONTROL THAT MUST PASS IS JUDGED AT A LOOSER LINE, NOT THE PASS LINE: ID2)
```

The judge runs from source, in three ways, beside R1 and R2. First, `gates/run` imports nothing from the tree in
its own process: N, the band and the dividers of `spec/budget.py` are asked of a child process. Second, every
Python process the one command starts (the frame's, the budget's check, the lead's tests, a gate's own tests, a
gate, a control, the environment check, and on the far side of `env/run` the Python it starts in the image) runs
with `-I -B -X pycache_prefix=<dir>`, `<dir>` a fresh empty directory outside the tree made for that one process
and removed when it ends (in the image, a new name under the container's `/tmp`, which nothing has made); `env/run`
runs its own Python processes, on either side of `ssh`, so too, and `env/inside.py` starts its version check's
Python so too. Its two other Python children are the probes of what the image's Python says of itself
(`python_faults`): started on purpose as a process of a gate might start one, the first without `-I` and the
second with it, neither with `-B` nor with the prefix, each running only the probe's own `-c` text, in the
environment `env/run` gives (which they hold to `PYTHONDONTWRITEBYTECODE=1`). With the prefix, Python reads a
module's compiled file only under that directory, never from a `__pycache__` beside the source, so a compiled
file under the tree is not read by the processes started with it, however often and by whatever process it is
written there (measured in the image's Python 3.12.3 on 2026-12-10, and held by a test there). Third, at the
start of a run and at every clearing (before every run of a gate, each control included, before each gate's own
tests, before the lead's tests, and at the end), what Python would load in place of a source is refused by name:
found by experiment in the image's Python, a compiled file (`.pyc`) outside a `__pycache__` (loaded where no source of its name is; refused whether one is or not), an extension module (a name
ending `.so`, as `.cpython-312-x86_64-linux-gnu.so`, `.abi3.so` and `.so`, or `.pyd`; loaded before a source of the
same name), and a package directory (with an `__init__` of any of those kinds) beside a module of the same name
(the package is loaded). Measured as not loaded in place of a source: a `.pyc` beside its source, a `.pyo`, an
`opt-` compiled file, a `.pth` file, a `.pyw` and a `.zip` in a directory a module is imported from. Found by
experiment in the image's Python 3.12.3 (2026-12-10) for R2, given a path as its script it runs: a compiled file
under any name (`.py`, `.txt`) whose magic number is its own; a zip under any name holding `__main__.py` or
`__main__.pyc`; text with a zip after it (the zip's code runs); a directory holding `__main__.py`; and text that
is not UTF-8 under a coding line. R3 refuses the directory (it is not a regular file) and R2 the others (a zip's
headers hold NUL bytes, so text with a zip after it holds them too). The directories of fetched files are walked
for R1 and neither searched nor cleared otherwise: what is in them is held byte for byte by their manifests, and
they are compared by whole path components (`third_party2/` is not `third_party/`). At the start a find of R1 or
of the third way stops the run (exit code 1, nothing that runs Python from the tree run); at a later clearing it
is a failure as any failure to clear is. The clearing stays: every compiled Python file in the tree outside the
fetched directories is removed at each of those points; under `--jobs` each gate's thread does the same before
each of its controls, while the others run: a file another thread or process removed first is passed over, and a
`__pycache__` directory that a file has just been written into is emptied and tried, three times in all, then left,
its new file removed by the next clearing. A name that a process makes a directory between the clearing's look
and its remove (a `__pycache__` written again just after it was taken), or a file where a directory was, is
removed as what it is then; one that changes kind at each of three tries is a FAIL by name. A symbolic link is
named (R1) and neither followed nor removed. Any other error (a file or directory that cannot be removed or listed) is a FAIL line naming the path and the error,
exit code 1. Before the lead's tests or a gate's own tests, those tests are then not run and the run goes on.
Before a control or a gate, the walk of the gates stops there: in a serial run no control of that gate or of a
later one is run; under `--jobs`, R5. Because the run ends with a clearing, `python -I -B gates/run` leaves no
compiled file in the tree outside the fetched directories that was written before its end: every walk names a
directory it cannot list, so none is passed over (below).

Every walk of the tree (R1's and the clearing, the gates' hashes, the tree's list, the fetched files') fails by name
on a directory it cannot list and on a file it cannot read: no pass, and at the start nothing of that tree is run.
R1 names too a file whose mode forbids reading and a name that is not UTF-8. A file or directory gone between the
listing of its directory and the look at it is passed over (another clearing took it); one that appears in a
directory after that directory was listed is not seen by that walk, and is by the next. No file of the tree is
opened by `gates/run` unless it is a regular file: every read (the registry and the other JSON files, `.gitignore`,
`docs/interface.md`, a kept run, a script R2 judges, the line endings, the manifests, the hashes and the comparison
of the tree's bytes) looks at the name without following a link, opens it without following a link and without
waiting (a FIFO opened so returns at once), and looks again at what it opened; a link, a FIFO, a socket, a device
or a directory there is a failure by name, never a wait. So a FIFO that takes a regular file's place between a
walk's listing and its open is named, not waited on. That is of `gates/run`'s own reads only: the processes it
starts (the lead's tests and a gate's own tests, which unittest finds and loads; a gate and a control, with the
modules and data they open; the frame's and the budget's children; `env/inside.py`, which reads `env/kits.json`
and the manifests) open files of the tree with plain opens, guarded only by the clearing just before their step
(R1 then finds the tree holds nothing but regular files and directories); a FIFO put in place after that
clearing, by a process still running, can make one of them wait. `env/run` reads two files of the tree itself
(`env/kits.json` and the command it carries) the same way; it copies the tree to another machine with `tar`, which stores a FIFO
or a link as what it is without opening it: the far side's unpacking (its `data` filter) refuses a FIFO or a
device, and a link to a file, or a broken link, that stays inside the tree arrives as a link, which the run there
names (R1). A link to a directory is not sent at all (`env/run`'s `tree_members` walks the tree without following
links and lists only what the walk gives as files), so the run there does not see it. What stays open there: `tar` looks at a file and then opens it, so a FIFO that takes a regular file's place in between makes that
copy wait. After the last step, what
was checked at the start is checked again: the registry is still the reading the run was judged by, and the tree is
listed again and its owners, its line endings, its fetched files and the registry's checks are taken again; a
failure the start did not give is a failure of that run, `at the end of the run: ` and the start's words (on the
tree as it stood on 2026-12-10, 405 files, that took 0.08 s; it is not done between gates). Between gates the
bytes are compared: once the start's checks have read the tree, the hash of every listed file outside `build/` is
taken, and after the start's other checks (the frame's and the budget's children run from the tree), after every
step that runs a process of a gate (its own command or a control) or of tests (the lead's, a gate's own), and at
the end, it is taken again; a file changed, added or removed is a FAIL naming the file and the
step after which it was seen (`after gate M, control 'fail 0': sim/chain.py was changed; ...`), so a file of the
lead's (`sim/`, `spec/`, `tests/`, `env/`) changed by one gate's parcel is named before the end, though the next
gate may already have imported it. What stays open: a file changed and changed back within one step (what a gate
leaves in its process group is ended when it returns, so a change after that is by a process outside the group, or
by the command's own); a file under a name the listing leaves out (below, "What the listing leaves out"), which is
not listed; and under `--jobs` the step named, which is
the one after which the change was seen, not always the one that made it. The comparison takes in neither a file's mode nor an empty directory. The tree's top `.git` is
passed over by the listing; that it appears, goes or changes kind after the first taking is a FAIL at the next
comparison, but a file written into a `.git` directory that was there from the start is not seen. If the first
taking fails (a file of the tree cannot be read), that is a FAIL and no later comparison is made in that run. A
listed file that a step makes a link, a FIFO or unreadable makes that comparison one FAIL that names it, and the
other changes of that step are then not named one by one. With
`--jobs` above 1 two gates' steps run at the same time, so one gate's child can change another gate's files after
that gate's hash is taken and while it loads them; the run that counts is one with `--jobs 1`, as the lead's
deciding run is made. The one command's own children put the tree's top on `sys.path`: the frame's (`gates/run`, `FRAME`) and
`spec/budget.py` (its line 48), each run after the first clearing and before the lead's tests or any gate, so
before any parcel's process can have written into the tree; a gate that puts the tree's top on its own `sys.path`
imports what is there when it runs, which is that gate's to close.

Gates whose controls run at the same time must not write the same files. Read from their code on the seam at
ae11624 (2026-12-10), during its controls: gate M writes nothing in the tree (it and its child process run with
`-B`); gate A writes under `build/` (each tool process's working directory, `build/gateA_tool_*`, and
`build/sim/gateA_*` in its check 6, which the controls leave out) and no compiled file: it runs `toolworker.py`
with `-I -B`, which runs a stub's `write_profile.py` by `runpy` in its own process; gate X writes under
`build/gateX/` only (its child processes run with `-B`); gate D writes nothing in the tree (its scratch is a
temporary directory outside it). Gate R, registered on 2026-12-13 and read by the lead from its code on its seam,
writes under `build/reference-gate/` (a directory for each run, named by the seed and the process, for the request
and the work's answer) and, through `sim/spice.py`, under `build/sim/gateR-*`, and no compiled file (the work runs
with `-I -B`). The four cell gates, read from their code at 68e50a2, write under `build/gate-F1/`, `build/gate-F2/`,
`build/txstage_gate/` (F3) and `build/gate-f4/`, and through `sim/spice.py` under `build/sim/` in directories whose
names begin `f1_`, `f2_`, `f3_` and `f4_`, and no compiled file (each starts the work with `-I -B`); by the registry's
commands each runs up to four simulators at once, whatever `--jobs` says of the gates. No two write the same file.
A gate registered later is to be read for the same before it is run with others.

What it cannot show. A pass shows what the command saw at its looks, and no more: a process a gate's or a
control's child starts that leaves its process group stays alive into the next steps, and between two looks of
the command it can change and put back anything a later step reads (the next gate's files after their hash is
taken, a file of the lead's the next gate imports, a kept run before it is compared, `build/`), or stop the command
with a signal and let it go on at a moment it chooses; nothing the command checks sees such a change once it is
undone, so a pass is worth what each step is known to have left nothing alive behind it.
A run without `--controls` runs no control, and can pass. A registered gate whose parcel's
work is not there yet is not run: a note says so, and the run can still pass. The registry
(`gates/parcels.json`) and `gates/run` itself are under no hash: they are the lead's, held by review and by
version control. A gate's run on a parcel's work has no kept run to be compared with: only its verdict and exit
code are read. A difference in a kept run that R6 masks (a final time, the interpreter's line, a space, tab or
carriage return at a line's end) is not seen. A hash is taken again at each step's start and at the end: a gate's
file changed and changed back between two of those is not seen. Nor is one changed within a step, after its hash
is taken and before the gate's process reads it, and put back after. What a Python process the command
does not start itself runs without the prefix: a gate's own child processes, the children of the lead's tests and
of a gate's own tests (those of `tests/test_gate_m.py`, read at ae11624, run with `-I -B` and no prefix) and the
check `tools/profile/gate/check.py` makes of `env/inside.py`; such a process can read a compiled file written under
the tree since the last clearing, and what it reads is the gate's or the test's to answer for. A file of the kinds
R1 or the third way refuses that is written after a clearing, before the process that would meet it starts, is
not seen; nor is a process that one of those starts and leaves running, which can write into the tree after the
run's last clearing. R2 judges the script handed to Python and nothing that script then loads (that is the
prefix's and the clearing's), and it holds a script to being text, not to being what it should be: UTF-8 text that
loads code by other means (`exec`, `marshal`) is run. A file's mode and an empty directory are in no hash; each
file goes into its gate's hash as the length of its path, the path, the length of its bytes and the bytes, so no
two different sets of files give the same hash input. `--hash` walks the tree for R1 and clears it first, as a run
does: on a tree a run refuses (a link or a FIFO under a gate, a directory that cannot be listed) it fails by name and
prints no hash. No step of a run has a time limit: a gate, a test or a control that never ends holds the run (the
lead's own tests, `tests/test_run.py` and `tests/test_env.py`, end any child they start that has not ended in 300 s
and fail by name). Where process groups hold (Linux, Python 3.11 or newer), a
process a gate or a control leaves behind, outside its process group, that holds the gate's output open does not:
10 s after the gate's process has returned that gate's step is a failure by name, with no verdict; elsewhere the
gate's output is read to its end with no limit, so such a process holds the run. The gate's own
process is waited for apart from its output, so it is reaped as soon as it returns: a process left in its group
that holds its output, or that waits for the gate to be gone, is ended then, and what it would have written after
the gate's last line is not read (a test with each kind of leftover). A gate's own tests and the lead's tests are
not so held: they run in no process group of their own, their output is read to its end before their process is
waited for, with no limit, so a process they leave that holds it holds the run. Of a run of tests that does not
pass, only its last 40 lines are shown (behind `    | `); what it printed before them is not, and unittest's own
lines for the failure may not be among them (a test's prints that reach the pipe after unittest's report fill the
40). R5's lock is held
by reading: no test fails with the lock taken out and the look at the stop kept (the window between the two is too
short to be hit). A device under the tree is named by R1 in a test that fakes what `lstat` says; no test makes one
(it needs root). The tree is listed by one walk, in the image and outside it, in a git checkout or not: `git` is
never run, so no ignore rule but the top `.gitignore`'s is obeyed (not a `.gitignore` below the top, which is a
file like any other, nor `.git/info/exclude`, nor a user's `core.excludesFile`), and a file git tracks that the
top `.gitignore`'s rules leave out is not listed.
A caller who sets `OPENPHY_IN_IMAGE=1` makes the machine it runs on count as the image: the
environment check and the gates that need the image are then run there directly. Inside the image `env/run`
starts the command under a login shell (`bash -lc`), so the image's own login files run before it, in the
container's first process before it closes itself; they are the pinned image's. That shell then sets `PATH` and
`PYTHONPATH` to the lists `env/kits.json` pins (below), turns off Python's user site directory and its compiled-file
prefix and has a Python started without `-I` put no script's or working directory on its path, and becomes (the
same process) the Python, found on that list and started with `-I` and `-S`, that watches the container's input;
that process closes itself to other processes, and looks at what every other Python of the container takes at its
start (below), before the command is started.

What the listing leaves out. The walk reads three shapes of rule in the top `.gitignore`, and any other (a `!`, a
path with a `/` inside it, a plain name, a pattern with `*`, `?` or `[` elsewhere, `.` or `..`) is a FAIL by name
and nothing of the tree is listed: `name/` and `/name/` leave out a directory of that name at the tree's top only,
never below it; `*.ending` leaves out a file whose name ends with the dot and the ending, anywhere (`catalog` is not
left out by `*.log`). A line is read as it stands: one that is empty or begins `#` is passed over, and any other
that is not exactly one of the three shapes, with white space before or after it (git would read `' *.py'` as a
pattern beginning with a space, and drops a trailing space), a byte-order mark or a line separator in front, is a
FAIL by name. A `.gitignore` that cannot be read as rules (not UTF-8, a NUL in it, not a regular file, unreadable,
gone between the look and the open) is a FAIL that says which, wherever the tree is listed. Every listing of a run
uses the rules as they stood at the run's first listing: a rule added or changed during the run hides nothing from
the later checks (and `.gitignore` itself, a listed file, is named as changed). With the `.gitignore` of today, a
file can hide under these names and no others, each one by one:
- `.git` at the tree's top, as a directory or a regular file (a worktree's); a top `.git` of any other kind (a link,
  a FIFO, a socket, a device) is refused by R1, and a `.git` anywhere below the top is refused by R1;
- `__pycache__`, a directory of that name anywhere (it is left out whatever `.gitignore` says; the clearing
  removes every one outside the fetched directories before each step);
- `.ledger/` at the top (`.ledger/` in `.gitignore`); a `.ledger` below the top is listed;
- `build/` at the top (`/build/`); a `build` below the top is listed; the comparison of the tree's bytes leaves out
  `build/` at the top too, and only it;
- `__pycache__/` at the top (`__pycache__/`; already left out above);
- a file whose name ends `.pyc`, `.raw` or `.log`, anywhere (`*.pyc`, `*.raw`, `*.log`).

A file so hidden is not listed: it has no owner, its line endings are not checked, it is in no comparison of the
tree's bytes, and a change to it is never named, but under a gate's directory, whose hash takes in every file
whatever its name. Can a gate or a test be made to load it? Not by the one command: unittest discovers only
`test*.py`, and every Python process the command starts reads no `__pycache__` (the prefix). A process the
command does not start itself, without the prefix, can load a compiled file from a `__pycache__` written since the
last clearing; a gate's code can read a hidden file by name, or put `build/` on its path (a module a gate's process
writes under `build/` is one): that is the gate's, its code under its hash. What
counts as tests passing is read from unittest's own summary and the exit code: a test that prints a summary of its
own (`Ran 635 tests ... OK`) after unittest's and ends its process with exit code 0 is believed; the tests are the
lead's and the gate-writers' own code. A command argument that holds no `/` or `\` and has no ending by the rule
above (as `absent`, `Makefile`, `x.7z`) is not taken for a file and is not checked. The refusal of what Python
loads in place of a source, and R2, are of what was found in the image's Python 3.12.3 (and the `.pyd` of
Windows); two names that differ only in case, on a file system that does not tell them apart, are not looked for.
The environment is checked once a run, before the first gate that needs it. A file is checked for line endings as
text unless its name ends in a known binary type (`.png`, `.pdf`, `.gds`, `.gz` and the like) or a NUL byte is in
its first 8192 bytes: a text file under such a name, or with a NUL near its start, is not checked.

What its output can be trusted for. The one command closes its own process to other processes on Linux only, and
in a container started by `env/run` the process above it (the container's first, which watches its input) is
closed too (tests in `tests/test_env.py`, class `Tied`): a process a gate or a control starts, of the same user,
cannot reach the run's output through `/proc` or a device file, nor open the memory of either process for writing.
It can still send either a signal (they are of the same user): the one command then ends with a code that is not 0
(137 for SIGKILL), whatever it printed last, or stop it (SIGSTOP), which holds the run; process 1 of a container ignores every signal sent from inside it,
so no process a gate starts can make the run's exit code 0. A transcript saved by whoever started the run,
outside the container (from `env/run`'s own output, or that of ssh or Docker), may be relied on for the exit code
and for the last line, and only those are the command's beyond doubt. A gate's output is printed whole, with no
mark, between the command's own lines: what the gate's processes wrote into it, the gate's own children included,
is printed as theirs, and they can print whole lines that read exactly as the command's own (`ok    gate M
passes`, `all checks passed (0 notes)`). So any line before the last may be a gate's, whatever it says. Not
covered: a person watching at a terminal, where a process can write to the terminal itself (on a machine with no
container, or with `OPENPHY_IN_IMAGE=1`); output saved to a file that a parcel's process can name and write (a
file under the tree, or under `/tmp` inside the container); a process with the right to trace others (root with
`CAP_SYS_PTRACE`, which Docker does not give by default); and a command that is not the one command (`env/run --
sh -c '...'`, a run of the tests), whose own processes (the shell, the test runner) hold its output and are open
to their children unless they close themselves. When a gate's or a control's process returns, every process left in
its process group is ended (Linux, Python 3.11 or newer); one that left the group (`setsid`) is not, and can go on
while later gates run, as can one started by the lead's tests. Inside a container, everything left is ended when
the container's first process ends.

Two
of the tests under `--jobs` ("a selection can never give a pass", "the environment is asked once") do not depend on
controls running at the same time and do not show that they did: the first because a part run is worked out after
every thread has ended, the second because the environment is asked before any thread starts; the tests of the
clearing and of R5 under `--jobs` do show it.

It needs Python 3 (3.12 is what it has been run on) with numpy. It lists the tree by walking it with the top
`.gitignore`'s rules, in a git checkout or not, and never runs `git`. Gates that need a simulator run
inside the pinned tool image, through `env/run`. Started without `-I`, or with a compiled-file prefix (`-X
pycache_prefix=...`), it refuses by name, exit code 2, before it imports anything but `sys`: without `-I` its own
directory, `PYTHONPATH` and the user's site directory are on its path, and under a prefix a compiled module written
there would be read. Started without `-B`, or with `-X dev`, `-X importtime` or `-X frozen_modules=off`, it goes on.
Imported as a module, or by `runpy` under another name, it runs nothing.

The times of a run. Every run that begins (not `--hash`, `--join`, a refusal or the usage text) writes
`build/gates-run-times.txt`, written again whole after each step: one line for each step, its seconds by a clock
that does not go back (`time.monotonic`), a tab, and the step as its own `ok` or `FAIL` line names it (the lead's
tests, a gate's own tests, a control, a gate's run on its parcel's work); one line for each unit of a whole run
(below; `unit controls:D`), one for the start's checks and one for the end's, and last one for the whole run. A file
that cannot be written (`build/` not writable, a directory where the file or its `.new` goes) is passed over
in silence: it changes no line the run prints and no exit code (a directory at the file's own name leaves the
written `.new` file beside it). Nothing checks its figures, and it lies
under `build/`, which a gate's process can write. Where the system can open a directory and rename a file within it
(`os.rename` among Python's `os.supports_dir_fd`, as on Linux, and so in the image), the run opens `build/` without
following a link and writes the file there: a symbolic link at `build/` itself, to a directory, to a file or to
nothing, is not followed, and no times file is written (since OC11; before, the code asked for `os.replace` there,
which is never among `os.supports_dir_fd`, so the run followed such a link and wrote the times file into the
directory the link names, which can lie outside the tree: shown in OC10's round and again by its verifier, on the
image's Python, 3.12). Where the system has no such way (Windows: its `os.supports_dir_fd` is empty), the run writes
through the path `build/`, and a link at `build/` itself is followed there. Where the system has `O_NOFOLLOW` (as
Linux has), a link at either of the file's own two names is not followed, and a FIFO at either is not waited on;
Windows has no `O_NOFOLLOW`, and there a link at `.new` is followed and the times are written where it points (read
from the code, not tried). Only the last name, `build`, is opened without following a link, so a tree reached
through a link has its times file in its own `build/`. The tests of `TheTimes` in `tests/test_parts.py` hold each
of these on Linux; none of them holds what a system without the directory way or without `O_NOFOLLOW` does.

## A whole run in parts

A whole run with every control (`python -I gates/run --controls`) runs every step one after another. It can be
cut into parts, each a run of the one command on a copy of the tree of its own, in a container of its own, run at
the same time, and joined into the lines and the one verdict of a whole run:

```
OPENPHY_ENV_HOST=NAME python -I -B gates/parts gates/parts.json OUTDIR
```

**Units.** What a whole run with every control owes beyond the start's checks is a list of units, made by
`gates/run` (`units_of`) from its one reading of `gates/parcels.json` and a listing of `tests/`, in the order a serial
run runs them: each module of the lead's tests (`tests/test_run.py`: a file of `tests/`, or of a package below it,
whose name unittest's discover takes with the pattern `test*.py`; two modules of one name are a failure by name);
each registered gate's own tests (`own-tests:M`); and, for each registered gate that gives its verdicts, its controls
(`controls:M`) and its run on its parcel's work (`gate:M`, which is the note that the work is not there yet when it is
not). A gate's units are there whatever is on the disk. On the tree of 2026-12-12 there are 28: 16 modules, then four
of each of the three kinds of a gate's units. Since gate R was registered (2026-12-13) there are 31: the same 16
modules, then five of each kind. With the four cell gates registered too there are 43: the same 16, then nine of
each kind.

**A part** is `python -I gates/run --part=UNIT,UNIT,...`, given alone: with any other option it is refused, as a
unit that is no unit of the tree, a unit named twice and an empty name are, exit code 2, before anything runs. It
makes the start's checks as every run does, runs its units as a serial run runs them and in a serial run's order,
whatever order they were given in (the same clearing, the same look at each gate's hashes before each step, the same
comparison of the tree's bytes after each), makes the end's checks, and prints for each unit the lines a whole run
prints for it, with one difference: each module of the lead's tests is run in a unittest process of its own
(`discover` with the module's name as its pattern) and its line names the module (`ok    the lead's tests
(tests/test_run.py) pass: N tests (0 skipped)`), where a whole run runs every module in one process and prints one
line. Before its last line a part prints two lines of its own. `PART UNITS: ` and an object: the units it was told,
the units it ran, each with the count of lines, notes and failures it printed, the same counts for the start's checks
and for the end's, and where the environment check's lines stand. `PART TREE: ` and an object: the digest of the tree
when the run first takes its bytes (the SHA-256 of every file `env/run` alone would send of it, below, by its path and
the SHA-256 of its bytes) and each registered gate's hash, taken after the end's checks. Its last line is `N FAILED`
(exit code 1) or `part run (a part of a whole run, to be joined: N units): no pass given (N notes)` (exit code 3): a
part gives no pass. Where a control that must pass is a stand-in or is judged at a looser line, the block of warnings
stands between those two lines and the last, which names the gate, as in a whole run. A part that stops at the start
(R1 or the clearing, R3, a tree that cannot be listed) ends as a whole run does there, without its own two lines, and
the join names it as not whole.

**The join** is `python -I gates/run --join PARTDIR ...`, given alone; each directory holds a part's output as it
came (`output.txt`) and its exit code (`exit.txt`). It runs nothing. It prints the start's lines once, each unit's
lines in a serial run's order (the lead's tests as one line, their counts added, when every module passed), the
environment check's lines once (in the unit where a serial run would print them: the first, in a serial run's order,
of the units that asked), the end's lines once, then its own failures, a blank line and its verdict, under the block of
warnings and naming their gates where the tree it stands in has a stand-in or a control at a looser line. The verdict is
`all checks passed (N notes)`, exit code 0, only if every one of these holds; each that does not is a FAIL by name,
the last line `N FAILED`, exit code 1:

- every part's output is whole: it is UTF-8, it ends with a line feed and with a part's own last lines, and its own
  counts of its lines add up to the lines it has; a line before its first line (`python ...`) or after its last line
  is quoted as no line of a run; its exit code is 3. A part's 3 is told from `env/run`'s own 3 (the image or its pins
  are not there) by the part's last lines, which `env/run`'s 3 comes without; `env/run`'s 4 and 5 are failures by
  name too, with what each means;
- no part named a failure by its own count. A gate's own lines often begin `FAIL`: the join does not look for such
  lines, and counts the command's own failures as each part counted them;
- every part stood on the tree the join stands in (one digest) and gives every registered gate's hash as the
  registry has it; every part that printed the environment check's lines printed the same lines; every part's lines
  of the start's checks are the same, and so are its lines of the end's checks;
- the join's own list of units, made from the tree it stands in, is covered by the units the parts were told, each
  exactly once (none missing, none twice, none unknown), and each part ran exactly the units it was told, in a serial
  run's order;
- for each unit a part ran, its lines hold what a whole run prints for it when it passes: a module's ok line, a
  gate's own tests' one ok line (its pass line, with its own id and its own directory of tests, where that directory
  is there in the tree the join stands in, and the line that it has none where it is not: since OC11 by the one
  function, `gate_tests_there`, that a serial run asks), each control's two ok lines in the registry's order (between
  them the warning of a stand-in and the warning of a looser line, where the control is of either kind, the stand-in's
  first) with the last control's last, the gate's note or, last, its `ok    gate M passes`;
- every part warns of stand-ins and of looser lines as the registry of the tree the join stands in owes. Three things
  are held whole, and a FAIL names the part, the place, what is owed and what is there: the warnings among the start's
  lines (these and no others, in the order a run prints them), the lines of the block directly above its last line,
  and the gates named in its last line. Of a control that it ran and that is of either kind, the warnings must stand
  directly after the control's `ok` line, the stand-in's first; where one does not, a FAIL names the part, the control,
  its kind and what is owed;
- no part says that a gate passes which printed the words of a stand-in or of a looser line on its parcel's work: a
  FAIL names the part and the gate, one for each kind of words;
- a part's directory is read once (two arguments naming one directory are a failure), and one part at least is given.

Two faults in a part's warnings fail for another reason than that: a warning given twice after a control (the
unit's lines are not those of a whole run) and a block that lacks one of its two lines of `!`, or has one changed (no
whole part's output). Three are not found, and no run of the command makes them: a warning that stands at another place
among the start's lines, in the same way in every part; one too many among the end's lines, in every part alike; and one
too many among the lines a gate printed in a control, which are that gate's own.

For a tree on which a serial whole run passes, the join prints that run's lines byte for byte, but for what any two
runs print differently (a line that ends in its time); a test holds it on a copy of made-up gates, tests and
controls. On the real tree one comparison was made, by the lead on 2026-12-12; the figures below were counted again
from the two files by OC10's own script and again by its verifier WOC10 and by OC11, each with a script of its own
(none of the three scripts is in the tree; OC10's is `count_times.py`, kept with its output in that round's scratch
space), and the three counts agree: a serial whole run with every control and the joined run of the five parts of
that day, on one tree (e123756), a passing one, both through `env/run` on aibox, one run of each way. Each printed
4,099 lines; 4,050 are the same as they stand, and each of the other 49 differs only in the one whole number of
seconds that ends it (` in N s`); with that figure taken out none differs, and both end
`all checks passed (5 notes)`. It does not show the same of a tree on which a serial run fails, of another tree
or of another machine, nor that the figures of time
agree (they are the 49). Where a unit fails in its part as it fails in a serial run, the joined run fails too; it may name more
failures, since a part goes on where a serial run stops: a failure to clear before a control stops the units after
it in that part only. A failure that comes only from one unit meeting what an earlier unit left may not show (below).

**The start**, `gates/parts`, runs on the machine that holds the tree, outside the image. It reads the parts file
(`gates/parts.json`, the lead's: `{"parts": [[unit, ...], ...]}`) and refuses it by name unless its parts cover the
tree's units each exactly once. With no `OPENPHY_ENV_HOST`, or with it `local`, it refuses: parts on one machine
with no containers are what the limit on `--jobs` above is about. It takes the files `env/run` alone would send of the
tree (below), reads each once, writes them into a copy for each part under OUTDIR (outside the tree and not the tree's
root, not a symbolic link, empty or not yet there; each refused by name otherwise), starts one `env/run` for each
part at the same time, each in its own copy (`env/run -- python3 -I -B gates/run --part=...`, standard error
joined to standard output), waits for all, keeps each part's output, exit code and what came back under its copy's
`build/`, runs the join from the tree, prints what it prints and exits with its code. A
part whose `env/run` did not run (its codes 3, 4 and 5) is a failure by name, never a part left out. It starts no
container itself, and writes what it did, and when, in `OUTDIR/start.txt`, and the id of each process it started in
`OUTDIR/pids.txt`. `gates/parts.json` holds five parts for a machine of six cores: gate A's own tests alone, gate D's
controls (`controls:D`) alone, the two longest modules of the lead's tests together, the rest, gate A's controls
(`controls:A`) among it, and, since the four cell gates were registered, their twelve units together (below).
Its five parts of 2026-12-12 had gate A's controls alone too; they were set from the seconds
of every unit but those two controls in part runs on 2026-12-12, and, for the two controls, which were not measured
so, from the lead's approximate minutes for them in one serial whole run on the tree f8741f9, read from the times of
the files it left (gate D's 71, gate A's 67). The lead's two whole runs of 2026-12-12 through `env/run` on aibox, on
the tree e123756, one serial and one in those five parts, measure them in their times files
(`build/gates-run-times.txt`; counted by OC10's own script, and again by WOC10 and by OC11 with scripts of their own,
none of them in the tree; the three counts agree): gate D's controls 4,418 s in the serial run and 4,051 s
in their part (about 74 and 68 minutes), gate A's 1,381 s and 1,505 s (about 23 and 25 minutes). By the same files the
last part's whole run took 2,781 s and gate A's controls 1,505 s in theirs: added, 4,286 s, under 4,500 s, and so is
every other part but gate A's own tests (7,873 s that part's whole run), which bounds the whole. The sum is no
measured run: no run is recorded here of the four parts of 2026-12-13 (OC10's, gate A's controls in the last part)
together, nor of the five that stand now. `tests/test_parts.py`, in the last part, grew in OC10's
round from 54 tests to 77; its 77 took from 143 s to 150 s in four runs of the harness on the unbroken tree in the
image on 2026-12-13 (how loaded the machine was then is not known), where the last part of 2026-12-12 gave its 54 167 s.
It grew in OC11's round to 97 tests; its 97 took 289 s in one run in the image on 2026-12-13, alone in its process,
while three other containers of the project's image ran on the machine (the lead's count at the start), so under
load. Put in the last part's sum above in place of its 167 s, the 289 s give 4,408 s, still under 4,500 s; the two
times were measured on different days under different loads, so this is no measured run either.
Since gate R was registered (2026-12-13) the last part also holds that gate's three units, which have not been measured
in a part run: by the figures of that gate's README they add some 630 s, which makes that part about 5,000 s
(the 4,408 s and those 630 s), over the 4,500 s and under gate A's own tests. That sum leaves out the runs of
gates M, A, X and D on their parcels' work, which the last part also holds (`gate:M`, `gate:A`, `gate:X` and
`gate:D` in `gates/parts.json`) and which, since those parcels were merged (2026-12-16 and 2026-12-17), run on
work that is there. None of the four has been measured in a part run. In one of the lead's serial whole runs of a
tree with all four merged, that of 508e5c3 (the tree of 6045f88, `gates/run --controls --jobs 1` in the image on
aibox; the lead's working ledger, 2026-12-17), which ended "all checks passed (1 notes)" and took 6 h 27 min by its
container's clock at its start and end, the four gates printed at the end of their runs on the work 248 s (M),
567 s (A), 75 s (X) and 171 s (D), 1,061 s in all. Added to the 5,000 s above they make that part about 6,100 s,
still under gate A's own tests; but the four were timed one after another in a serial run, not beside the other
parts, and by what each gate prints of itself, so the last part's time on the tree as it stands is not known.
Since the four cell gates were registered their twelve units (`own-tests:F1` to `own-tests:F4`,
`controls:F1` to `controls:F4` and `gate:F1` to `gate:F4`) are the fifth part, together. Not in the last part: that
part is put at about 6,100 s above, and by the figures below these would take it past gate A's own tests. In a part
of their own they run one after another, so that part runs one gate's simulators at a time (by the registry's
commands each runs up to four at once, above). None of the twelve has been measured in a part run beside other
parts. Gate F4's controls took about 31 minutes, on an earlier commit (the lead's draft e3ef151, before ffc8b1a
changed `spec/targets.json`), and gate F3's six of then about 30, each in a part run of that unit alone on aibox
with the start's and end's checks (the lead's runs of 2026-12-21). Gate F3's revision of 2026-12-24 added a seventh
control; by the kept run of each, its seven took 2,750 s together and the new one 1,058 s, by the gate's own count
on aibox, four simulators at once (`cells/txstage/gate/README.md`, "Time"). Gate F1's controls and own tests took 26
minutes in one part run of those two units on aibox, on an earlier commit (`cells/ring/gate/README.md`, "Time").
Gate F2's four kept controls took 246, 255, 242 and 0 s by the gate's own count on aibox, four simulators at once,
and its own tests 20 s to two minutes (`cells/sampler/gate/README.md`). Gate F4's own tests took 113 s in the image
(`cells/rotator/gate/README.md`); gate F3's README gives no time for its own. Since parcels F1, F2 and F3 were
merged (`PLAN.md`, A23), `gate:F1`, `gate:F2` and `gate:F3` run their gates on that work, and `gate:F4` is still the
note that the work is not there. None of the three has been measured in a part run. By each parcel's README: a full
run of gate F1 took 1,512 s, most of it the gate's sky130A report, against 453 s without it
(`cells/ring/README.md`, which names neither the commit nor how many simulators ran at once); gate F2 on the
sampler 234 s by the gate's own count, three simulators at once (its run g02, `cells/sampler/README.md`); gate F3 as
revised on the output stage 329 s, four simulators at once (132 simulator runs; its run r5g1, at a seed of its own),
and 469 s at three under the gate as it stood before its revision (`cells/txstage/README.md`, "Runs"). Added,
with gate F3's controls at 2,750 s in place of the 30 minutes above, about 9,200 s and gate F3's own tests: over
gate A's own tests (7,873 s), so by these figures this part, not gate A's own tests, would bound the whole; but they
were measured apart, at different loads and numbers of simulators, some by a gate's own count, so that part's time
is not known.

What a joined pass rests on that a serial pass does not, and what it does not show:

- The join believes each part's own counts: which lines are which unit's, and how many notes and failures each
  printed. A line among a unit's lines is that unit's whatever it says, and a failure a part did not count is not
  seen. A unit's pass lines are checked by their words, which a gate's process can print (as in a serial run, any
  line before the last may be a gate's).
- The verdict is the join's, made on the machine that holds the tree from files the start wrote there, not the
  command's own in the container. What must be trusted grows by the start (`gates/parts`), the join (`gates/run
  --join`, run outside the image), the part directories under OUTDIR until the join has read them (any process of
  that user can write them), and one stream through `env/run`, `ssh` and Docker for each part in place of one for the
  run. The transcript that may be relied on for the exit code and the last line ("What its output can be trusted
  for", above) is the start's.
- What `env/run` or `ssh` writes on its standard error goes into the part's output; a line of it after the part's
  last line is quoted as no line of a run, and fails the join.
- A part none of whose units needs the image does not ask the environment check, so nothing of its own shows its
  container was as pinned beyond `env/run` starting the image by its digest; the check's lines are compared among the
  parts that asked only.
- The lead's tests run in one process for each module: a test that depends on another module having run in the same
  process (the state of a module, a file left in `/tmp`, an environment variable) can end otherwise, and a module
  whose every test is skipped fails as its unit (R4) where a whole run passes. A test in `tests/__init__.py` is
  loaded by each module's own discover, and by a whole run's one discover once, so the joined line of the lead's
  tests counts it once for each module and the serial line once: the two lines differ, both runs pass, and the
  joined run is not the serial run byte for byte. A test holds this on a made tree whose two modules are both in
  `tests/` itself (it adds one test to a whole run's count and two to the join's). A test in the `__init__.py` of a
  package below `tests/` is counted in the unit of every module that stands in that package or in a directory above
  it, not only in the units of the package's own modules: each module's discover starts at the module's own
  directory and loads the `__init__.py` of that directory and of every package below it, whatever its pattern (read
  from unittest's `_find_tests`); so a package directly below `tests/` is counted in the unit of every module in
  `tests/` itself and of every module in that package; and once in a whole run. A test holds this on a made
  tree with a package directly below `tests/` that holds no module of its own (OC11: it adds one test to a whole
  run's count and two to the join's, one for each of the tree's two modules, both in `tests/` itself); a module in
  a directory below `tests/` was not tried with it. The tree has no test in a package's `__init__.py` today.
- What one unit leaves for the next (a file under `build/`, a compiled file, a process left outside its group, a
  file changed) reaches only the units after it in the same part: a failure that shows only when two units run one
  after the other in one container shows in a joined run only if they share a part in that order; and a unit no
  longer meets what a unit of another part leaves.
- Parts run at the same time on one machine and share its processors, memory and disk: a step with a time in it (a
  test's 300 s limit on a child, the 10 s a gate's output is waited for after its process returned, a gate's own
  limits) can end otherwise than in a serial run.
- The join's digest is of the tree as it stands when the join runs: a file changed after the copies were made and
  put back before the join is not seen (the copies are what ran). The join makes no R1 walk and no clearing of the
  tree it stands in; it takes the files `env/run` would send of it and reads them, and fails by name on one that is
  not a regular file or cannot be read, and on two that are one file (a hard link).
- The copies hold what `env/run` alone would send of the tree, which is not the listing: every file but one under a
  directory named `.git`, `.ledger` or `__pycache__` anywhere or under the top `build/`, one of one of those three
  names, one named `.env-run-argv.json` and one whose name ends `.pyc` (`sent_files` in `gates/run`, set beside
  `env/run`'s own rule by a test). So a part's container holds the files a serial run's container holds, a `*.raw` or
  `*.log` file among them, and the join's digest covers them, a top `build` that is a file too; so do the parts'
  digests, but for a `*.pyo` file (the next item), which a part's first walk removes before its digest is taken:
  where a serial run through `env/run` would fail at the start's checks, each part fails as it would, and the joined
  run fails and names the serial run's failures; a tree changed after the parts ran in any of those files fails the
  join. Where
  a serial run's container would hold a link, or would not be made, the start refuses by name, exit code 2, and runs
  nothing: a file among them that is a symbolic link, is not a regular file or cannot be read, two that are one file
  (a hard link, which `env/run`'s tar sends as a link when it sends both names, and R1 refuses); and it refuses a
  directory that cannot be listed, which `env/run` passes over in silence, so that there it refuses a tree a serial
  run may pass. This holds against a serial run through `env/run`, the run that counts: a serial run started on the
  machine that holds the tree, outside `env/run`, also meets what `env/run` leaves out (a `*.pyc` file outside a
  `__pycache__`, a `.git` below the top), refuses it, and no part sees it. A file's mode and an empty directory are not
  copied (`env/run` sends no empty directory either; its tar carries a mode, which the copy loses: that no mode can
  make a serial run's start's checks fail where a part's pass is read from the code, not measured). Through `env/run`
  each copy is at the image's mount point, where a serial run's tree is: gate X prints the tree's absolute path in its
  lines, and its kept runs hold `/foss/designs/...`, so a part run from a copy anywhere else fails that control
  (measured on 2026-12-12).
- Three trees on which the joined way and a serial run through `env/run` part (WOC9m's findings 4 and 7). A `*.pyo`
  file: `env/run` sends it (its rule leaves out a name ending `.pyc`, not `.pyo`), and every run's first walk removes
  it (R1's clearing takes both), so a serial run passes over it; but each part takes its digest after that walk,
  without the file, and the join takes its own of the tree as it stands, with it, so the join names every part as
  having stood on another tree and the joined run fails where the serial run passes. Two names that differ only in
  case, with OUTDIR on a file system that folds case: the start writes both into one file of each copy (the later
  one's bytes under the earlier one's name), so the parts' digests are not the join's and the join fails by name,
  where a serial run's container, whose file system does not fold case, holds both. A name that is not UTF-8 (one a
  serial run's R1 refuses): the start ends in a traceback (a UnicodeEncodeError, exit code 1) where it takes the
  digest of the files it read (`tree_digest` writes each path as UTF-8), before OUTDIR is made, and runs nothing; it
  is no refusal by name. The first was run by the verifier WOC9m on its made tree; the other two were read from the
  code, by it and in OC10's round. None of the three was run in OC10's round, and no test holds any of them.
- A fourth such tree, since OC11: a gate's directory of tests that holds no file `env/run` sends (only a
  `__pycache__`, a `.git`, a `.ledger` or a `*.pyc` file, or nothing). The start copies no such directory, so each
  part prints that the gate has no tests of its own to run; the join, which asks whether the directory is there in
  the tree it stands in (as a serial run started there asks), takes only the gate's pass line, and the joined run
  fails by name where a serial run through `env/run`, whose container would not hold the directory either, passes.
  The joined way fails there; it does not pass. A test holds it for a directory that holds only a compiled file in
  its `__pycache__`.
- `gates/parts.json` is the lead's and under no hash; the start and the join check only that its parts cover the
  units. No part has a time limit: a part that never ends holds the start. What comes back under each part's
  `build/` (its times file among it) is kept, and nothing reads it.
- `tests/test_parts.py` holds the join and the start on a made-up tree whose `env/run` is a stand-in that runs each
  part on the same machine: nothing of the real `env/run` but its rule of which files it sends, `ssh`, the other
  machine, the image or the real gates. Three of its tests (OC10) make a failure of the file system in their own
  process instead (`os.lstat` failing for one file, `os.listdir` for one package of the lead's tests) and call
  `gates/run` and `gates/parts` loaded as modules: they hold what the code says of such a failure, not that a real
  file system fails that way; and of "cannot be read" for a sent file they hold `sent_tree`'s words and the start's,
  not the join's or a part's. Of the two with `os.lstat`, each also holds which call met the failure (`sent_tree`'s
  own look, not `read_bytes`'s, whose refusal has the same words; since OC11). Of its 97 tests, 14 can skip, each
  by its decorator or by a `skipTest` (counted by OC11's script over the file, not in the tree): eight need hard
  links and skip where the system has none (`os.link`); two need symbolic links, `O_NOFOLLOW` and a posix system,
  two symbolic links and a posix system, one a FIFO and a posix system, and each of those five skips where the system
  is not posix even where it has symbolic links; one needs symbolic links (`os.symlink`) and skips too where a link
  cannot be made; and the two of four names, among the eight, skip too where the file system folds case. One more
  leaves out a case without skipping: the times test of a `build/` that cannot be written makes that case only where
  the tests do not run as root. The runs of these tests that OC10's and OC11's rounds record were made in the Linux
  image; the start is run on the machine that holds the tree, whatever its system, and neither round records a run
  of these tests on another system.
  The refusal harness (`tests/fixtures/refusals/mutate.py`) names three test files for a removal from
  `gates/run`: `tests/test_run.py` and `tests/test_parts.py` as its existing tests, and
  `tests/test_refusals_run.py` as its new ones; and, since OC10, it searches `gates/parts` as its ninth file, with
  `tests/test_parts.py` as both its existing and its new tests. Seventeen of the refusals that its list finds in
  `gates/run` by the syntax tree came with the parts (158 against 141 in the tree before them). One run of the
  harness, on 2026-12-12, took each of the seventeen out and ran the 54 tests of `tests/test_parts.py` and no
  others: twelve removals were caught and five were not. The five: "cannot be read" where the files `env/run`
  would send are looked at one by one; the two "could not be checked" of `--part`; "cannot be listed" for a
  directory of the lead's tests; and "were not run" for one module of them. OC10 added tests for the five, and one
  run of the harness on 2026-12-13 took each of the five out and ran the 77 tests of `tests/test_parts.py` and no
  others: all five were caught. In `gates/parts` the harness's list finds 19 removals: 16 by the syntax tree (its
  14 `raise` and the two `return 2` of its main) and three by hand (the two conditions of its own look at its start
  and its `sys.exit(2)`); one run on 2026-12-13 took each out and ran `tests/test_parts.py`: all 19 were caught.
  Those two runs of 2026-12-13 (OC10's) were made on a tree that is none of that round's commits: the hash on
  their records' tree line (the harness's own hash of the files it names there) is that of none of a3e4e71,
  fd2ecc6, 56e2180, 3f08cf0 and 5bc58fb (counted by OC11's script, not in the tree). OC11 ran the harness again on
  its commit 5641d51, whose tree line's hash (4562a7f6...) is that commit's (counted by OC11's script); its later
  commits change only these two READMEs, which the hash does not cover. Two runs in the image on 2026-12-13, each
  with three workers, under load (other runs of the project were on the machine; no count of them was made then):
  the 19 of
  `gates/parts`, each with the 97 tests of `tests/test_parts.py` and no others: all 19 caught; and OC10's five of
  `gates/run` (AR1128, AR1881, AR2098, AR2100, AR2132 on that commit), with the same tests and no others: all five
  caught. No removal of the harness's list stands on a line of `gates/run` that OC11 changed (counted by OC11's
  script over the list and the diff). None of these runs ran `tests/test_run.py` or `tests/test_refusals_run.py`
  with a removal in place, and no run of the harness over the other refusals of `gates/run` has been made on this
  tree; OC11 ran those two modules once each on the unbroken tree, and both passed. The join's failures, which are
  no `fail` or `raise`, are not removed by it at all; nor is the start's own line for a part whose `env/run` could
  not be started (written to its `exit.txt`, which the join then names), and a refusal that is no `raise` of
  `Refused`, no `return` of a number in its main and not written out by hand is not removed either.

## The programs a command finds by name

The rule: no gate and no command of the project runs code from a place a parcel's process can write. In the
pinned image a gate runs as uid 1000, whose home `/headless` (and `/headless/.local`) is mode 777, and the image's
login shell puts `/headless/.local/bin`, which does not exist, first on `PATH`. A parcel's process could make it and
put a program there named as a tool, and everything the gate started by name after that process would run it (the
simulator, which `sim/spice.py` started as `ngspice`, among them). Python has the same door: the image's
`PYTHONPATH` puts `/headless/.local/lib/python3.12/site-packages` (which does not exist and can be made) first, the
same directory is the user's site directory (a `.pth` file there runs at every start of Python), and its
`PYTHONPYCACHEPREFIX` is `/tmp/pycache`, where anyone can put a compiled file that Python loads in place of a
module's source; every Python started without `-I` (or `-E`) would load what a parcel's process put there. Two
mends, each standing alone:

- **`env/run`** sets, after the login shell's own and before that shell becomes the container's Python, the `PATH`
  that `env/kits.json` pins beside the image's digest
  (`image.path`: the image's own `PATH` less `/headless/.local/bin`; 11 entries, each a directory root owns, mode
  755, or a link root owns in `/` to one). It refuses, with exit code 3 and nothing run, a pinned list that is
  missing, empty, or has an entry that is not absolute, holds a character other than a letter, a digit or one of
  `/ . _ + -`, or has a part that is empty (`/` alone, `//`, a trailing `/`), `.` or `..`. It refuses an entry
  there twice the same way. The length of a list is not limited. A directory the user can write (`/tmp`, the home's)
  is not refused there, since `env/run` cannot see the image's directories; the container's first process refuses it
  (below). **`env/inside.py check`** then fails by name (`FAIL   path   ...`), before it looks at
  any tool, on a `PATH` entry that is empty or relative, does not exist, is not a directory, or that the user it runs
  as can write, itself or through a directory above it (as written or as resolved); it finds each tool on that
  `PATH` itself and runs it by the absolute path found, failing (`FAIL   tool ...`) one whose file or a directory
  above it the user can write. In the same way and at the same place `env/run` sets `PYTHONPATH` to the list
  `env/kits.json` pins (`image.pythonpath`: the image's own, in its order, less the home's directory and two
  entries that are not directories; 10 entries, each a directory root owns, mode 755), sets `PYTHONNOUSERSITE=1`,
  `PYTHONDONTWRITEBYTECODE=1` and `PYTHONSAFEPATH=1` (no script's directory and no working directory on the path of a
  Python started without `-I`), and takes `PYTHONPYCACHEPREFIX` away; it refuses a bad `pythonpath` as it does a bad
  `path` (exit code 3, nothing run).
- **The relative name, and the container's first process.** A `.pth` file of the image's
  (`/usr/local/lib/python3.12/dist-packages/__editable__.kqcircuits-4.9.14.pth`) installs a finder that puts
  `__editable__.kqcircuits-4.9.14.finder.__path_hook__` on the search path of every Python, `-I` included. The name
  is relative, so it is taken in whatever directory a Python starts in. The image's `sitecustomize` imports
  `apport_python_hook` at every start, and under `-I` no entry ahead of the relative one has it. So a directory of
  that name made in the tree, holding that module, was run at the start of every `python3 -I` started at the tree's
  top, before its first line: the container's first process while it could still be traced, `gates/run`, each gate's
  checker, and `env/inside.py check`. `env/kits.json` now pins every `.pth` file of the image's
  site directories by the sha256 of its bytes (`image.site.pth`), and names that one as masked (`image.site.masked`).
  `env/run` has Docker put `/dev/null` over each masked file, read-only, so every Python of the container reads it
  empty and the name is on no search path. It refuses a pin that is missing or malformed (exit code 3, nothing run).
  The container's first process is `python3 -I -S`: no site directory, no `.pth` file, no `sitecustomize`. It
  starts nothing (exit code 125, the fault named) unless it was itself started with `-I` and `-S`. It also starts
  nothing unless every `.pth` file it reads, as bytes, in the site directories of `python3`
  (`site.getsitepackages()`) is the one pinned, and no other is there. And it starts nothing if an entry of `PATH`
  or `PYTHONPATH`, or a site directory, can be written or made by the user.
  This costs one package: the editable install the masked file served, `kqcircuits`
  (`/foss/tools/kqcircuits/klayout_package/python/kqcircuits`), cannot be imported in the container. No file of the
  tree imports it.
- **`env/inside.py check`** fails by name (`FAIL   python ...`) on a `PYTHONPATH` entry as on a `PATH` entry, on any
  of the three settings missing or the prefix set, and on what `python3` (found on the `PATH`, started in the working
  directory once without `-I` and once with it) says of itself. Each start must end with exit code 0 and print its
  one line and nothing else, on either output; a start that does not is a fault by name. In that line it fails on
  its user site on, a compiled-file prefix, safe-path off, or any entry of its search path that is relative
  (whatever stands in the working directory) or that the user can write or make. It fails (`FAIL   loader ...`) on
  any of `LD_PRELOAD`, `LD_AUDIT`, `GCONV_PATH`, `LOCPATH`, `NLSPATH`, `TZDIR`, `HOSTALIASES` and
  `OMP_TOOL_LIBRARIES` set (the variables by which the C library or `libgomp` is told to load code, or to read a
  file or directory of the caller's naming). It fails on an `LD_LIBRARY_PATH` entry empty, relative, or one the user
  can write or make. Every other variable passes as it is (`TZ`, `TMPDIR`, `LANG`, `LC_ALL` among them). What a
  probe says is believed: nothing of a parcel's is on its search path when it starts, since the first process has
  read the `.pth` files and the entries. A Python started any other way could be made to print anything.
- **`sim/spice.py`** finds the simulator once, when it is loaded (each gate that simulates loads it before its
  first process of a parcel's), and refuses each run by name (`SpiceError`) when none was found, when its file or a
  directory above it can be written, when a `PATH` entry ahead of the one it was found in is not absolute, does not
  exist, is not a directory, or can be written or made, when `LD_PRELOAD` is set, when an `LD_LIBRARY_PATH` entry is
  empty, not absolute or can be written or made, or when any of `LD_AUDIT`, `GCONV_PATH`, `LOCPATH`, `NLSPATH`,
  `TZDIR`, `HOSTALIASES` and `OMP_TOOL_LIBRARIES` is set, or a variable named `SPICE_...` or `NGSPICE_...` other
  than `SPICE_USERINIT_DIR` (each names something the loader, the C library or the simulator reads; the image sets
  none). It starts the simulator by its absolute path, with a `PATH` of the entries that exist and cannot be written
  or made. The rest of the gate's environment passes as it is, and nothing holds it: `HOME` (the home), `TMPDIR`,
  `TZ`, `LANG`, `LC_ALL` and every variable not named above. The list of variables ngspice itself asks for was not
  got (no `ltrace` in the image). It reads
  the kits' start-up files (`.spiceinit`) when loaded, and only then (a kit whose file could not be read at load is
  refused by name at each run). At each load it compares the sha256 of each file's bytes with the one
  `env/kits.json` pins for that kit (`init_sha256`), and refuses by name, at each run, a kit whose file is not the
  pinned one. Every process that loads it reads the files again, and one container runs many such processes (each
  gate, each gate's children): sky130A's file is `/headless/.spiceinit`, mode 666, which a parcel's process can
  rewrite for the next process to load. It writes the deck,
  the start-up file and the log as new files, removing whatever was in their place (a link, say). Under the image's
  own `PATH` (not through `env/run`) every simulation is refused, since its first entry can be made.

"Can write" is either of: the access check says so (`os.access`, which counts groups and ACLs), or the user owns
it (an owner can change the mode). As root everything can be written, so as root both refuse.

### What this does not cover

- A process of a parcel's that is still alive while the gate goes on. Running as the same user, it can rewrite the
  deck or the start-up file between `sim/spice.py`'s writing and the simulator's reading of them, and any other
  file the gate writes and reads back. Stopping such processes is each gate's. For the simulator's new directory
  (below): such a process can list `/tmp`, find it, and write into it whatever its mode, since it runs as the same
  user. The listing before the start refuses what it put there by then; the listing after the end refuses what it
  left there and a change to the deck or the start-up file; neither sees a file it put there and took away again
  between the two listings, which the simulator may have read. It can also rewrite the copy under `build/sim/`
  after `run()` returns (no caller in the tree reads files there; `Result.workdir` names it), or put a link in place
  of the directory there between its making and the copies into it, which then land where the link points. It can
  also put a FIFO in place of a file of the new directory between the look and the open when `sim/spice.py` reads
  the deck and the start-up file back or copies them out: the open then waits with no limit (the files are opened
  without `O_NONBLOCK`). The simulator's own run is bounded (`timeout`, 600 s unless the caller gives another),
  and so is whatever the simulator itself opens under `/tmp` while it runs.
- A gate that loads `sim/spice.py` after a parcel's process has run: the checks above still refuse a simulator or a
  `PATH` the parcel could have made, and a start-up file the parcel changed (sky130A's, `/headless/.spiceinit`, mode
  666) is refused by its pin; but the parcel can thereby leave that kit refused at every later run in that container,
  as it can by removing the file. It can also put a FIFO there (the home is mode 777, so root's file can be removed
  and another thing made at its name): the next load of `sim/spice.py` opens it without looking at its kind and
  waits with no limit. The pin is the file of the image as read in one run: a new image's file needs a new pin.
- Programs that gates start themselves by name (`calib/gate/check.py`, `calib/gate/fieldsolve.py`,
  `rtl/gate/check.py` through `shutil.which`): they are the gates' files. Under `env/run` they are found on the
  pinned `PATH`, which no parcel's process can add to; run any other way, they are not covered.
- Files a tool reads at start from a place the user can write, other than the simulator's start-up file: the
  home's other files (`.magicrc`, `.klayout/`, `.xschem/` and the like, all writable) are read by the tools that
  use them. A tool's start-up file in its working directory, when that is the tree (Magic reads `./.magicrc`), is
  not held either. The only Magic a gate starts itself is `magic --version` (in `calib/gate/check.py` and
  `env/inside.py check`); that it reads no start-up file was checked by the verifier WSP3 in the image ("`magic
  --version` reads no rc; `magic -dnull -noconsole` reads both rc files", `ledger/round-1/WSP3-report.md`). The
  Magic of an extraction is started by the parcel's flow (`calib/flow.py`, with `-rcfile /dev/null`, in a working
  directory of its own outside the tree), in the gate's controls by its stub `calib/gate/stubs/pass_flow.py` (with
  `-rcfile`), and by `tools/profile/gate/pex.py`, an experiment of gate A's writer ("Experiment, not part of the
  verdict", its docstring), run by hand (`python -I env/run -- python3 -I -B tools/profile/gate/pex.py`): no gate's
  command, no control and no entry of `gates/parcels.json` names it. It stands in gate A's directory, and gate A's
  README says of it and of two programs beside it "`loads.py`, `pex.py`, `diagnose.py`, none part of the verdict"
  and "`diagnose.py`, `loads.py` and `pex.py` are not part of the gate. They are kept so the figures in the
  finding can be read from a command."; what it printed is kept there as `controls/pex.txt`. It starts Magic
  with the gf180mcuD kit's own start-up file (`-rcfile`) on the kit's layout of one standard cell, in the working
  directory it was started in, which under `env/run` is the tree's top; whether Magic then reads a `.magicrc`
  there as well was not checked. A login or interactive shell started after a
  parcel's process would read the home's `.bashrc` (mode 666) or a `.profile` the process made; no command of `env/run`, `env/inside.py` or `sim/spice.py` starts one then
  (`env/run`'s login shell is the container's first process and runs before the command exists, then becomes
  Python; `env/inside.py` no longer asks `bash` where a tool is).
- What the image's login files start by name, before the pinned `PATH` is set. They run with the login shell's own
  `PATH`, whose first entry is `/headless/.local/bin`; the user can make it. In a trace under a near-empty
  environment (`env -i HOME=/headless bash -lc true`), with a planted program of each name there, they started
  `uname` and `id` from it by name, and both planted copies ran. They also started `locale-check`, `tr`, `cat` and
  `/bin/python3` by absolute path or from other entries, and opened no file under the tree. The two `python3 -c`
  they start run in the tree's top (Docker's working directory), before the container's first process: with the
  relative name's `.pth` not masked, both imported a module planted under that name (a run); with the mask they
  read it empty, as every Python of the container does. That trace was not
  made under Docker's own environment, which cannot be read from inside a container (its first process is closed).
  In the command's environment the image's setup script is skipped (`FOSS_INIT_DONE=1`), and only two programs
  were started. What holds this is that the container is new at each start: `/headless/.local/bin` is not there
  when the login files run, and nothing a parcel's process wrote in an earlier container is. The tree is mounted,
  and a login file that read or ran a file of the tree would take it as it is.
- A Python that a gate's process starts with an environment of its own making, or with `-E` and without `-I`
  (`-E` drops `PYTHONNOUSERSITE` and turns the user site directory in the home back on): it is the gate's to start
  its children with `-I`.
- A Python of another prefix than the image's `/usr/bin/python3` (another site directory, whose `.pth` files the
  container's first process does not read). Two were found by the verifier WSP3 in the image
  (`ledger/round-1/WSP3-report.md`, G2-1): `/foss/tools/charlib/bin/` and `/foss/tools/vlsirtools/bin/` each hold
  `python`, `python3` and `python3.12`, each a virtual environment with its own `pyvenv.cfg`. Neither directory is
  on the pinned `PATH` (`env/kits.json`). Of the tree's files, only this README and three of the ledger's copy
  (`ledger/round-1/WSP3-report.md`, `WFT1-report.md` and `lead.md`) name either (VIS5's search of every file of
  the tree, `ledger/` and `third_party/` among them, 2026-12-18).
- KLayout's own Python. In a run (`klayout -b -r`) its search path held the image's relative name before the mask
  (not with it, in two runs), and two directories under the home, `/headless/.klayout/salt/KLayoutPluginUtils/python` and
  `/headless/.klayout/salt/klayout_em_export/python`, which the user can write. Beside `klayout -v` in
  `env/inside.py check`, the tree starts KLayout through KLayout-PEX: `calib/flow.py` gives `kpex extract` a GDS
  file and no LVS database (for the parcel's own comparisons; the gate never calls it), and KLayout-PEX's code in
  the image (`klayout_pex/kpex_cli.py`, `klayout_pex/klayout/lvs_runner.py`) then starts KLayout's program for its
  LVS run (`klayout -b -r`), by the name `klayout` unless `KPEX_KLAYOUT_EXE` names another; its cache of such runs
  is under the flow's new output directory, so none is reused. That code also starts the same program for its
  version: `kpex_cli.py`'s `lvs_input_fingerprint` calls `detect_version` (`klayout_pex/tool_version_constraints.py`),
  which runs it with its version argument by `subprocess.run` (VIS4's reading of the image's files on 2026-12-17;
  at which point of the flow's run that call is made was not traced).
- A container not started by `env/run` (a caller that sets `OPENPHY_IN_IMAGE=1` on a machine of its own): no mask
  and no first process of `env/run`'s there.
- Other places the image's environment names that the user can write: `KLAYOUT_HOME` and the first entry of
  `KLAYOUT_PATH`, `/headless/.klayout` (mode 777), where KLayout looks for macros. Whether `klayout -v` would run an
  autorun macro planted there was not shown: a run with one planted showed none run, but whether that run could
  have seen one run was not shown either.
  `XDG_RUNTIME_DIR` (`/tmp/runtime-1000`, the user's own) and `HOME` (above). `CPATH` and `LIBRARY_PATH` end with an
  empty entry (the working directory) for a C compiler, which nothing in the tree starts.
- The tree itself, under `/foss/designs`, which a parcel's process can write: a gate that starts a Python child
  on a file of the tree after such a process runs that file as it is then. Holding a gate's files to what was
  registered is the gate's and `gates/run`'s (hashes, the clearing), not this.
- **The files a kit names by relative name: mended in `sim/spice.py`, within these limits.** The kits' files the
  deck reads are root's, but they name further model files by relative names (`cap_cmomf.lib`,
  `../../../../libs.ref/...`), and ngspice-47 in the image looks for each, before the kit's own, in its working
  directory, in the deck's directory and in the start-up file's directory (`SPICE_USERINIT_DIR`), and up to four
  levels above them (sky130A); one trace with each of the three moved alone showed each followed. Until SP1b all
  three were the run's directory under `build/sim/`, whose name (the run's name and the deck's hash) a parcel can
  work out, so a file a parcel's process put there or in the tree above it was read in place of the kit's. Now each
  `run()` makes a new directory (`tempfile.mkdtemp`, prefix `openphy-sim-`, mode 700, refused if inside the tree)
  and runs the simulator 8 levels below it (each level mode 700; the deepest a kit was seen to go is 4, the margin
  is 4 more), with the deck, the start-up file, the working directory and `SPICE_USERINIT_DIR` there. Directly
  before the start the new directory is listed whole: anything but what the call made (real directories of mode
  700 and two regular files with one link, all the user's) is refused by name and the simulator is not started.
  Directly after it ends it is listed again: a file the call did not write and the deck does not name in a line
  that writes one (`wrdata`, `write`, `wrs2p`), or a deck or start-up file changed since, is refused by name. The
  deck, the start-up file, the files the deck wrote and the log are then copied as new files into
  `build/sim/<name>-<hash>`, which the call empties or makes first (a link or a file there, or at `build/` or
  `build/sim/`, is removed, never followed), and the new directory is removed (also on a refusal; a run killed
  outright leaves it, mode 700, in the temporary directory). Tests: `tests/test_sim.py` `Apart` (a stand-in
  simulator that looks for six relative names, up to 8 levels up, from each of the three directories) and
  `ApartInTheImage` (the real simulator, files planted where it used to run). In the image, for the three kits'
  decks and a deck of standard cells each, every name looked for was under the new directory or in a place this
  user can neither write nor make, but for `/tmp` itself and the simulator's own scratch file in it, the home's
  `.ngspice_history` and `.terminfo` (below), and the process's own `/proc/self/statm`; for those decks none was
  under the tree. A deck that includes a file of the tree by its path has that file, and what it names, read where
  they are: two of the tree's callers do, `calib/gate/tie.py` and `tools/profile/gate/pex.py`, each a file its gate
  wrote under `build/` just before (a process still alive could change it: first item above). A file a deck
  includes is code to the simulator, as the deck is. A `.control` block in it can run a command (`shell`; a run
  showed one run), load a library (`pre_osdi`, `codemodel`) or read further files (`source`). `sim/spice.py` does not
  hold such a file. What holds it is its writer: the gate's code, under the gate's hash in `gates/run`. The file
  itself is under `build/`, which no hash takes in.
- What the log is read for. A line of the log of a measurement's form (`name = number`) counts as that
  measurement, whoever printed it: an `echo` in the deck or in a file it includes can print one. A measurement the
  caller names as needed (`need`) that is missing or printed twice is refused by name; one printed by `echo` where
  the `.meas` printed none is taken; and of any other name printed twice, the last is kept without a word
  (`sim/spice.py`, `measures_of`). A run is taken
  as failed when the simulator's exit code is not 0 or its log holds `fatal`, `simulation interrupted` or
  `could not find include`; a deck can print those words, or fail without them.
- What the checks walk, and what they leave. The first process reads the `.pth` files of `python3`'s site
  directories. It does not read the modules those files or `sitecustomize` import: they are root's, in directories
  it holds unwritable. It does not read a finder such a module installs either: the image's `_distutils_hack`, from
  a pinned `.pth`, is setuptools' own. Nor does it read a `._pth` file or a `pyvenv.cfg` beside a Python. The
  probes of `env/inside.py check` look at the settings named above, not at `PYTHONHOME`, `PYTHONSTARTUP`,
  `PYTHONPLATLIBDIR` and the like: the image sets none, and a gate that sets them for a child has made an environment
  of its own. The loader's check looks at variables. It does not look at a program's own library paths (`RPATH`,
  `RUNPATH`, `$ORIGIN`), nor at `/etc/ld.so.preload` (root's). `written_by` reads the deck's own lines. It does not
  read the lines of a file the deck includes, nor `print >`, `echo >`, `hardcopy` or `wrnoise`. A file any of these
  writes in the new directory is refused after the run, as one the call did not write. So is a file named in quotes,
  which is taken with its quote. A file such a line writes elsewhere is not seen.
  Files planted at every place the old way looked, before and after the
  gate's process loads `sim.spice`, and under `/tmp` and the home, did not change the figure. Not covered: a
  process of a parcel's still alive while the simulator runs (first item above); a kit whose relative names go up
  more than 8 levels (they would leave the new directory for `/tmp` and above); a kit that names a file by an
  absolute path a parcel's process can write; any machine but the pinned image.
- The kits' own files (found under `PDK_ROOT`, which root owns; `env/inside.py check` holds them to their
  manifests) and the simulator's own libraries and code models (under `/foss/tools`, root's). The simulator also
  looks in the home for `.ngspice_history` and `.terminfo` (absent in the image, and makeable), and makes its own
  scratch file in `/tmp`.
- Any machine but the pinned image, and a user who is root.

## What is not in this repository, and why

- **The working ledger itself** (`.ledger/`): the record of how the work was done is kept out of version control
  by the method (PLAN.md section 5, O3). What is here is a frozen copy of it, `ledger/` (PLAN.md section 12,
  A14): what the ledger has gained since 2026-12-11 20:35:08 -0700 is not in it, and neither is what the copy's own
  [README](ledger/README.md) says was taken out.
- **The reports behind `research/FINDINGS.md`** (the surveyors' and verifiers' reports) and **the reviews of the
  plan**. The owner keeps them; the plan and the findings cite them by name, and those citations are not links
  to files here. The other reports the plan cites by name (for example in section 12) are files of the ledger:
  one written before the copy was frozen is under `ledger/round-1/` by its name, with its lines numbered as the
  copy has them, which is not as the plan cites them wherever the copy has a cut above the line; a cited line
  that lies inside a cut is not in the copy.
- **The specifications** whose figures the targets file cites (the PCI Express Base Specification and the USB
  3.2 Specification). They are their owners'. Only figures from them are here, each with its unit and where it
  stands, and a few short labels of their own.
- **The process kits and the tool image.** They are named and pinned in `env/`; whoever runs the gates that
  simulate must have the image.

This repository carries the project's working history, commit for commit, with its original authors, dates and
messages. The private research reports and a few machine-local strings (the name of the owner's computer and
paths into his user folder) have been taken out of every commit; under `ledger/` alone, folder paths stand as
they were written, by the owner's word (PLAN.md section 12, A14). Each commit's last message line,
`Original-commit: <hash>`, gives the hash it had in the private history, so a hash cited in the text is found
with `git log --grep=<hash>`. A commit of this history may not pass its own tests where a test read one of the
changed files.

## Licence

Copyright Logan W. 2026.

This source describes Open Hardware and is licensed under the CERN-OHL-W v2.

You may redistribute and modify this source and make products using it under the terms of the CERN-OHL-W v2
(https://cern.ch/cern-ohl). This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF
MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-W v2 for
applicable conditions.

Source location: https://github.com/loganw234/OpenPHY

That notice covers OpenPHY's own files but for the ledger's copy: every file of this tree except the files under
`ledger/` (next paragraph) and the material of others, which
[docs/licence/NOTICE](docs/licence/NOTICE) lists item by item with the licence its own files state, or that
they state none. The same
notice stands at the head of that file. The licence's text is [LICENSE](LICENSE). CERN's guide to the licence is
[docs/licence/cern_ohl_w_v2_howto.pdf](docs/licence/cern_ohl_w_v2_howto.pdf), and changes are recorded in
[docs/licence/CHANGES.txt](docs/licence/CHANGES.txt).

The ledger's public copy, every file under `ledger/`, is licensed under the MIT License, by the owner's word of
2026-12-12 (PLAN.md section 12, A15): Copyright (c) 2026 Logan W. The licence's text is
[docs/licence/MIT.txt](docs/licence/MIT.txt), and a copy of `ledger/` alone needs that file beside it. No file
under `ledger/` says so, since the copy is kept byte for byte and was frozen before he chose: part 5 of the
notice says it. It also says what that licence does not cover there, which is what the ledger quotes from
others, and that lines of this tree's other files quoted in the ledger are under it as they stand in the copy,
while those files themselves stay under the CERN-OHL-W v2. Before that change this tree stated the CERN-OHL-W v2
for the copy as for every other file, and the copy was first published so, earlier the same day.
