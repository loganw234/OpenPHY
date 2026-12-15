# Parcel X: the extraction flow, and the ring's prediction

Gate X (`calib/gate/`, its README the contract) judges this directory's flow. This file says what the flow is, how
each extractor is run and why, what happens between the extractor's output and the netlist the gate reads, how
the ring's periods were got, what the parcel's own structures show, what each test holds, and what nothing holds.

Every figure below has a command in the tree that prints it, named where the figure stands, but for the figures
next to which the text says "no command of this tree" (or "by no command"), each with where it comes from: the
verifier WPX's runs of round 1 (its strace and ngspice runs), the tests' decorators, and percentages worked from
printed ratios. All the commands run in the tool image (`python -I env/run -- python3 -I -B <command>`). Where a
run is named, its commit is named with it.

**Status of this round.** This file, and the code and tests it tells of, are the second round of parcel X
(writer PX2, after the verifier WPX's findings on round 1). No verifier has read this round. The one command with
its tests (`gates/run` without `--no-tests`) has not been run on it; the writer runs `gates/run --no-tests` and
the tests on the commit that holds this file, and their outcome is in the writer's ledger and report, not here
(a file cannot hold the run of the commit that holds it). The runs below name their commit.

## What the flow is

`calib/flow.py`, three commands, as the gate's README ("What the parcel provides") asks:

    python3 -I -B calib/flow.py offers <out.json>
    python3 -I -B calib/flow.py files <extractor> <kit> <out.json>
    python3 -I -B calib/flow.py extract <extractor> <kit> <gds> <cell> <out.spice> [<replace.json>]

| extractor | kit | offered | why |
|---|---|---|---|
| magic | ihp-sg13g2 | yes | the gate's expected pair |
| magic | sky130A | yes | the best result there is `passed, coupling unchecked` (the kit's files give no permittivity) |
| kpex | ihp-sg13g2 | no | KLayout-PEX's 2.5D engine, as the image holds it, writes no resistor, and its capacitance tables are its own package's catalog, no kit file whose hash the gate holds (below) |
| kpex | sky130A | no | the same |

The reason the gate prints is `KPEX_REASON` in `flow.py`, typed there with no version in it. It is the flow's
word: the gate prints it and checks only that it is printable text of 1 to 300 characters, nothing of what it
says. Of what it says, `test_kpex_writes_no_resistor` holds that `extract kpex` on SG13G2 writes no R card for a
wire with two pins (on sky130A nothing here runs KLayout-PEX on a wire with pins). `extract kpex` still works, for
the parcel's own comparisons (`calib/compare.py`); the gate never calls it.

Each extractor is called in one place: `run_magic()` and `run_kpex()`. Nothing else in the flow makes a figure: no
figure is computed, scaled, read from a table of the flow's own, or chosen by the cell's name. The flow reads only
the labels' texts from the GDS (`labels_of()`, with gdstk); the shapes are the extractor's to read.

### Versions

| tool | version | printed by |
|---|---|---|
| Magic | 8.3.706 (`magic 8.3.706` as the flow gives it: "magic " and the last line of `magic --version`) | `flow.py offers`; the first line of every netlist the flow writes |
| KLayout-PEX | 0.11.1, its 2.5D engine | the first line of every netlist `extract kpex` writes (`kpex --version`'s last line; `compare.py`'s work directory holds them) |
| FasterCap | 6.4.0 (the parcel's own references) | each solve's `fastercap.log` under the work directory of `compare.py` |
| ngspice | ngspice-47 (the ring) | `calib/ring_sim.json`, field `simulator` of each tap |

What holds Magic's version: `extract magic` reads the banner the extracting Magic prints when it starts (`Magic
8.3 revision 706`) and refuses the extraction (exit 2) when it is not the version `magic --version` gives
(`test_version_held_against_the_extracting_magic`, break F21); `offers` gives the version of the `magic` first on
PATH (`Version.test_offers_give_the_magic_on_path`: a stand-in that prints 9.9.999; break F22, the version typed,
is caught). What does not: both readings come from the program PATH finds, so a `magic` that prints a false
banner and a false version alike passes; the gate takes the version as the flow's word.

## Magic: the command line and the deck

In a working directory of its own, made by `tempfile.mkdtemp` under the system's temporary directory (never in the
tree), the flow makes one symbolic link for each file of the kit's Magic technology and writes `run.tcl`, and
runs there

    magic -dnull -noconsole -rcfile /dev/null run.tcl

(`magic` found on PATH and started by its absolute path; stopped at 900 s, below the gate's 1200 s, after which
the flow ends by FlowFault, exit 2: `Timeout.test_stopped`, break F20). Magic's own files, `<cell>.ext` and
`<cell>.magic.spice`, are read in that directory and copied, with `run.tcl`, beside the output
(`test_magic_files_kept_beside_the_output`, break F31); the directory is then removed (below). `run.tcl`:

    tech load <own>/<kit main>.tech
    puts "PX: tech [tech name], extract style ngspice()"
    set SUB <sub>
    gds read <gds>
    load <cell>
    select top cell
    extract style ngspice()
    extract all
    extresist mindelay 0
    extresist all
    ext2spice format ngspice
    ext2spice cthresh 0
    ext2spice rthresh 0
    ext2spice extresist on
    ext2spice -o <cell>.magic.spice
    quit -noprompt

Line by line, and why:

- `-rcfile /dev/null`: the kit's `.magicrc` is not run; the two things the flow needs from it are written here (the
  technology file and `SUB`), so nothing else of it (search paths, a style) can change the run. Magic still reads
  its own system start-up file, `sys/.magicrc` of its installation, and what that sources, and its `sys/`
  directory's `minimum.tech`: the flow does not choose them, and nothing here holds what they hold (the verifier
  WPX's strace of round 1 shows the reads; no command of this tree shows them).
- `tech load <own>/...`: `<kit main>` is `ihp-sg13g2.tech` or `sky130A.tech`; `<own>` is the flow's working
  directory. It holds, before Magic starts, only `run.tcl` and one symbolic link for each file of the kit's
  technology (its main file and every file it includes, as `magic_files()` follows them), named as the kit names
  it, pointing at the kit's own file or at the copy `replace.json` hands in. Magic looks for an `include <name>`
  first in its working directory, then in its own `sys/` and `sys/current/`, and only then in the directory of the
  file it loaded (the verifier WPX's strace of round 1; no command of this tree shows the order). The first place
  holds the links, so every include is read from them, whatever stands in the output's directory: a file of an
  included name put there (the copy with every `defaultoverlap` figure times 3) leaves the netlist as it is with
  none (`test_planted_include_not_read`; break F19, Magic run in the output's directory as in round 1, is caught by
  it). A file in Magic's own `sys/` directories would be read in place of an include only for a name the working
  directory does not hold, that is an `include` line that `magic_files()` does not follow (it follows lines of
  exactly two words, `include <name>`). Whether a kit's file holds an include line of another form is not checked
  here. The log gives each link's target and its sha256.
- The working directory is removed in a `finally` clause when Magic has ended or failed; a flow that is killed
  (as the gate kills one past 1200 s, or by SIGKILL) skips it and leaves the directory, with its links, under the
  system's temporary directory (the verifier WPX's kills of round 1 left them; nothing here kills a flow). An
  ordinary run leaves nothing (`test_nothing_left_behind`, break F11). KLayout-PEX's directory is the same.
- `set SUB`: `sub!` on SG13G2, `VSUBS` on sky130A, as each kit's own `.magicrc` sets it; the kit's extract section
  names the substrate through it. The netlist's substrate is read back from Magic's own `<cell>.ext` (its
  `substrate` line), never assumed.
- `extract style ngspice()`: the style both kits name `ngspice`, its nominal variant. No other style or corner is
  tried.
- `extract all`, then `extresist mindelay 0` and `extresist all`: Magic's resistance extraction; `mindelay 0` so
  that no net is left out for a delay below Magic's default threshold. It writes the resistor network of a net
  between pins that carry labels (the gate's wire_r, `test_wire_resistance`'s wire: a pin shape and a label on the
  pin purpose at each end). Of a net whose labels stand on the text purpose only, nothing is claimed: the verifier
  WPX found such a net with no R card in round 1, and no test here holds either way. `extract do resistance` is
  not used; that its lumped resistance would not be written as R cards is round 1's word, not tried in this round.
- `ext2spice format ngspice`, `cthresh 0`, `rthresh 0`: every capacitor and resistor is written however small.
  `extresist on`: the resistor networks go into the SPICE.

## KLayout-PEX: the command line, and what the lead would have to pin

    kpex extract --pdk <kit> --gds <gds> --cell <cell> --2.5D --mode RC --threads 1 --out-dir <private temporary directory>

KLayout-PEX runs in that private directory (its working directory and its `--out-dir`). The flow takes the one
`*_k25d_pex_netlist.spice` it writes, and the substrate is the `.subckt` port that is not a label. KLayout-PEX
takes its figures from its own package, `klayout_pex_protobuf`, not from the kit. `flow.py files kpex <kit>` and
the netlist's first line name one file of it, `klayout_pex_protobuf/tech/<kit>/capacitance/nominal.pb.json`; the
engine reads more of the package than that. The verifier WPX's strace of `extract kpex` on SG13G2 in round 1
shows it open ten files of the package (counted by no command of this tree): the four `<kit>_tech.pb.json` at
the package's top (gf180mcuD, ihp-sg13g2, ihp-sg13cmos5l, sky130A) and six under `tech/ihp-sg13g2/`
(`catalog`, `shared`, `resistance/nominal`, `capacitance/nominal`, `process_stack/nominal` and
`device_references/nominal`, each `.pb.json`). The flow cannot hand it a changed copy (`extract kpex ...
replace.json` exits 2).

Why it is not offered: the 2.5D engine, as the image holds it (0.11.1), writes no resistor even with `--mode RC`
(`test_kpex_writes_no_resistor`, on SG13G2), so the gate's wire_r has no R path and (b) cannot be judged; and its
catalog is not the kit and not in `env/manifests`, so the gate holds no hash for the files it reads, and the gate's
copier refuses a `.json` catalog.

For KLayout-PEX to be judged the lead would have to pin:

1. The catalog as files the gate holds a hash of: every file of `klayout_pex_protobuf` the engine reads for the
   kit (above, as WPX's strace found them on SG13G2; on sky130A not traced), with their sha256 in `env/manifests`
   or `authority.json`.
2. A rule in the gate's copier for which figures of that catalog are which of the five kinds, and a way to hand
   KLayout-PEX the copy: `kpex extract --help` lists `--tech-catalog PATH` ("Selects complete R/C tables, physical
   stack and device-capacitance references"), which the flow would then use; the flow does not use it today and
   it has not been tried.
3. Either a KLayout-PEX engine or version that writes resistors, or a result for a pair judged on capacitance only
   (the gate has none today).

## Between the extractor and the netlist, card by card

`to_allowed()` in `flow.py`, and nothing else, stands between the extractor's SPICE and the netlist returned. It
does only what the gate's allow-list forces, and for a card it cannot write as ngspice and the gate's reader would
both read it, it writes the card as the extractor wrote it, for the gate to refuse by name. In the order it takes
them:

| what the extractor writes | what the flow writes | why |
|---|---|---|
| a dot-card (`.subckt`, `.ends`, `.option`, `.end`, any other: `.include`, `.param`) | dropped; one `.subckt <cell> <ports>` and one `.ends` written around the cards | the allow-list takes one `.subckt` whose ports are exactly the structure's labels, and one `.ends` |
| the ports | the texts of the cell's labels in the GDS, in the order first met | the same |
| a `;` comment after a card (Magic's `; **FLOATING`) | cut | ngspice reads `;` as the start of a comment; the allow-list refuses it |
| a C card whose value is written as zero (no digit but 0 before its exponent: `0`, `0.000p`, `-0`) | dropped | ngspice takes it as no capacitor; the allow-list takes only values above zero |
| an R card whose value is written as zero | written as the extractor wrote it | ngspice takes an R of 0 as a short (it sets 1e-12 ohm): dropping it would open its net; the gate refuses it |
| an R or C card of four fields with a signed value (`-3`, `-0.5f`, `+1f`) | written as the extractor wrote it, its nodes untouched, even one joining a node to itself | the gate refuses it by name |
| an R or C card of four fields with a value in mils (`1mil`, `2MIL`: ngspice's scale of 25.4e-6) | written as the extractor wrote it | read as milli and cut to `1m` it would be 1e-3 where ngspice reads 25.4e-6; the gate refuses it |
| the substrate node of an R or C card shaped (the rows below), as the extractor names it (Magic's from its `.ext`, `sub!` or `VSUBS`; KLayout-PEX's extra port), in any case (`SUB!`, `Sub`) | `0` | the allow-list's substrate is node `0`; ngspice and the gate fold names to lower case |
| a node name the allow-list does not take as plain (KLayout-PEX's `\$2`; anything with `$`, `{`, `=`, quotes, brackets of expressions) | `pxn<k>`, a name no line of the file uses in any case, the same for every spelling of the name in any case, and a comment line saying which | the allow-list refuses it; ngspice reads `X$1` and `x$1` as one node |
| letters after a value's scale (`1fF`, `7ohm`, `1q`) | cut (`1f`, `7`, `1`) | ngspice ignores them (but `mil`, above); the allow-list refuses them |
| a value written with a digit not 0 that is below a float's range (`1e-400`, `1e-320`) | written as the extractor wrote it, not taken as zero | the gate refuses it (below a float's normal range) |
| an R or C card joining a node to itself once shaped (also once the substrate is `0`, and names compared in lower case) | dropped | it adds nothing; the allow-list refuses it |
| every other card: a device, a card of other than four fields, a value that is no plain number | written as the extractor wrote it | for the gate to refuse by name |
| a `*` comment line | kept, its unprintable characters taken out | |

That the gate's reader refuses every card the flow passes on, and reads the cards it shapes as the flow means, is
held by `GateReader` (the gate's `strict.py` run on the flow's output). What ngspice makes of `1mil` and of an R
of 0 is from the verifier WPX's ngspice runs of round 1 (no command of this tree runs ngspice on them). No netlist
of the gate's structures held a card that is passed on: in this round's three runs of gate X (below) the flow's
log lines between the extractor and the netlist are of two kinds only, a `;` comment cut and `.option` dropped, so
no card of them was passed on, renamed, cut of letters after its value (`1fF`) or dropped as zero or as a
self-join (the substrate's renaming to `0` is not counted in the log).

Where the flow collects or compares names, and whether it folds case:

| where | what | case |
|---|---|---|
| `labels_of()` | the cell's label texts, each once | as written: two labels `A` and `a` give two ports, which the gate reads as one name twice and refuses |
| `run_magic()` | the substrate's names from Magic's `.ext` (`sub!`, and `sub` without the `!`) | as written; folded where compared (next row) |
| `to_allowed()`, the substrate | a node is the substrate | folded |
| `to_allowed()`, names in use | every word of every line, which a new `pxn<k>` must avoid | folded |
| `to_allowed()`, a name renamed | the key of a name not plain | folded |
| `to_allowed()`, a self-join | the card's two nodes once shaped | folded |
| `extract()`, the log line of a label that is no node | each port against the cards' nodes | folded |
| `run_kpex()` | the `.subckt` port of KLayout-PEX that is not a label | as written |

Each netlist's first line says which extractor and version ran, on which kit and cell, and the files the flow
linked for it (for Magic its technology file and every file that includes, each with its sha256; for KLayout-PEX
the one catalog file above, of those its engine reads). Magic's system files (above) and the GDS are not named
there. The log says what was done between, by count (`PX: between the extractor and the netlist: ...`).

What else comes out of a layout, as the verifier WPX found in round 1 (run G; no test of this tree holds it): every
label is a port, so a label on a layer Magic does not read gives a port with no node (the log says so; the gate's
reader does not look for a port's node); a second shape with the same label text gives a second net that
Magic names `<text>_uq0`, which is no port; a cell with instances comes out flattened, a child's nets as
`<instance>/<net>`, none of them a port.

## The files each extractor reads, and replace.json

`flow.py files magic <kit>` names the files of Magic's technology that hold an `extract` section: on SG13G2
`ihp-sg13g2-extract.tech` (included by `ihp-sg13g2.tech`), on sky130A `sky130A.tech`. Magic reads every file of
the include chain; `replace.json` (`{"replace": {kit file: copy}}`) may replace any of them, each copy keeping its
file's name. A replacement for a file Magic does not read on that kit is refused (exit 2), never ignored. A key
must name the kit's file by the path the flow finds it at (`$PDK_ROOT/<kit>/libs.tech/magic/<name>`, as `files`
prints it, compared after `os.path.normpath`): the same file by another spelling (through a link, or relative) is
refused as a file Magic does not read.

## The ring

`calib/ring.py predict <out.json>` writes the period at each of the 14 measured taps. How each was got (the
module's docstring says the same at more length):

1. The circuit: the design's published extraction of the whole tile,
   `third_party/ttgf0p2-vga-ring-osc/sim/spice/tt_um_algofoogle_vgaringosc.from_gds.sim.spice` (its author's Magic
   extraction of the tile's GDS: 8025 X cards (transistors), 30159 R and 48866 C cards, continuation lines joined,
   as `python3 -I -B calib/ring.py reduce` prints them on its first line and `test_card_counts` holds them; sha256
   375a0075...e47a909), read as it is. This parcel did not extract the ring itself: no gf180mcu extraction is
   offered by the flow.
2. The reduction: nodes joined by an R card are one net. The cone is every transistor whose drain or source is on
   a net of the cone, from the head inverter's output net, adding the gate net of each such transistor in turn, up
   to the tile's pins and the supplies: the head, the chain up to the longest tap (161 inverters), the tap
   multiplexer and the enable logic.
   A transistor outside the cone whose gate is on the cone is kept as a load, its drain and source tied to its
   body's supply. Every R card of a cone net is kept; every C card with a node on a cone net is kept, its other node
   written as the supply it is on, or grounded if it is on no supply and outside the cone (`body_for()`). The
   supplies are ideal (their own R and C cards left out). Kept: 878 transistors, 36 loads, 270 R cards, 3759 C
   cards (1428 with the far node grounded): `python3 -I -B calib/ring.py reduce`, held by `test_counts`. That the
   cone is exactly the parts named is a reading of `reduce()`; no test traces it.
3. The simulation: `sim/spice.py` (the project's SPICE runner), kit gf180mcuD, process section `typical`, 3.3 V,
   25 C; ena high, the tap's clksel on `ui_in[3:0]` (clksel = tap index + 2, from the design's source), the other
   inputs low, rst_n low at the operating point and rising at 0.1 ns.
4. The period: the head's output crossing 1.65 V rising the 2nd, 3rd and 4th time; the period is t4 - t3, and
   t3 - t2 is kept beside it to show the ring had settled. Each transient runs for 6 x (0.4 x tap + 10) ns, a
   length this parcel chose, from no source; `test_t4_inside_the_transient` holds that every kept t4 falls inside
   its deck's transient.

The simulations run for longer than the gate's 600 s for `predict`, so `calib/ring.py simulate` ran them (the
writer PX, on aibox, 2026-12-15, round 1) and kept the result in `calib/ring_sim.json` with the netlist's sha256
and, for each tap, the sha256 of the deck body. `simulate` keeps each deck under `build/sim/` (the name
`deck_kept_in()` gives; not in the tree). `predict` does not run ngspice. It builds every body again from the
netlist and writes the periods only if every check below holds; otherwise it writes nothing and exits 2. The
checks (`check_record()`), in order, each held by a test of `Predict` that changes the kept record and expects
exit 2 and no file:

- the netlist's sha256 is the record's;
- the record's kit is gf180mcuD and its corner the one above;
- for each of the 14 taps (each check tried at all 14): the tap is in the record; its deck body's sha256 is the
  one built again; its clksel is the tap's; its simulator holds the text `ngspice-`;
- for each tap: 0 < t2 < t3 < t4; the period is t4 - t3 and the one before t3 - t2, as written; |period / the one
  before - 1| is below 0.001 (`SETTLED`, this parcel's bound; `test_settled_bound_each_side` takes a record 0.0009
  apart either way and refuses one 0.0011 apart either way).

What these do not hold: the record's crossing times are the simulation's word, read from `ring_sim.json`; that
ngspice gave them is held only by the kept record's naming it, and no test runs the simulation again.

| tap (inverters) | 3 | 5 | 7 | 9 | 13 | 17 | 21 | 25 | 33 | 41 | 49 | 65 | 97 | 161 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| clksel | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
| period, ns | 4.5534 | 5.0834 | 5.7632 | 6.2726 | 7.1202 | 8.1311 | 9.3408 | 10.3501 | 13.1457 | 14.4824 | 16.9121 | 20.1758 | 27.9392 | 42.1170 |

(`python3 -I -B calib/ring.py predict OUT`, which also prints each period with the one before it.) Nothing of
the measurement is read by `ring.py`; the gate sets the prediction beside it and prints the ratios (its lines
`report ring <n> stages: ... predicted/measured`): in this round's gate runs on commit 976987c they run from 0.997
(5 stages) to 1.022 (13 stages), no line judging them. The tie (`calib/gate/tie.py`) is the lead's and has not
been run.

What the prediction does not hold: the extraction is the design author's (its own Magic and deck), not this
parcel's flow; one corner (typical, 3.3 V, 25 C) where the measurement's temperature was not controlled; the
supplies ideal; a C card's far node outside the cone grounded, so a neighbour's switching is not seen; the
measured chip's process position is unknown.

## The parcel's own structures (calib/compare.py)

`python3 -I -B calib/compare.py <work directory>` draws structures the gate does not draw, runs each extractor on
them through `flow.py extract` (the command the gate calls), and sets each figure beside a reference of its own.
The work directory must be new or empty (a used one is refused, `UsedDirectory`), and each extraction gets a
directory of its own in it, so nothing of an earlier run is met. Its module docstring gives every structure and
how its reference is got; in short:

- SG13G2 references: FasterCap 6.4.0 (the first lines of each solve's `fastercap.log`) in two dimensions on the
  kit's ITF (`sg13g2_typ.itf`), read by `itf_stack()`: the stack's bottom is the bottom of the dielectric that
  holds the diffusion (fox), and each metal sits at the bottom of the dielectric listed just above it in the file
  (Metal1 1.04-1.46, Metal2 2.00-2.49, Metal3 3.03-3.52 um, all in er 4.1; printed at the top of the run). Two
  meshes (`-m 0.003` and `0.001`); the finer is given; `compare.json` holds the coarser beside it, and the line
  `SUMMARY mesh` gives how far apart they are at most over the figures that have both (in the run named below:
  at most 1.06 % apart over 98 ROW figures, the most at sky130A's trio_0, C r-v).
  The solve's own check: its Metal2-over-Metal1 plate per area is 68.15 aF/um^2 against the hand 67.23 (+1.37 %)
  (the line `CHECK`). Two-dimensional: wire ends are left out, and that is all a 200 um wire's 3D figure may add.
- SG13G2 resistance: RPSQ x squares, RPSQ and Via1's RPV read from the ITF by `itf_resistance()` (Metal1 0.110,
  Metal2 0.088 ohm/sq, Via1 9 ohm; `ItfResistance.test_sg13g2` holds the reading, break C4), and beside it the
  technology LEF's, read by `lef_figures()` (Metal1 0.135, Metal2 0.103, Via1 20 ohm). A right-angle corner is
  counted 0.56 squares, an assumption of this parcel's, from no file of the kit.
- sky130A: the kit's files give no permittivity, so the solve assumes one dielectric of er 3.9 at the heights
  the kit's Magic file gives. A ratio to it is not a check; only Magic against KLayout-PEX means anything there.
- The copies for the SHIELD, JOINT and SCALE lines (below) are made by `scaled_copy()`, which multiplies, on each
  line whose first word is a kind it scales, the first field after that word that is a plain number, as a whole
  field (`scale_line()`, `ScaleLine.test_cases`, break C5); no test runs it over a kit file.

The run named here is on commit 976987c, into `build/px2compare` (exit 0). The figures (aF over 200 um, ohm) are
from `compare.py`'s ROW lines; a percentage in the prose is worked from the ratios those lines print (1 less the
ratio, or the ratio less 1), by no command:

**A wire under a plane** (a minimum Metal1 wire w under a 20 um plane p), SG13G2:

| figure | reference | Magic | KLayout-PEX | Magic/ref | KLayout-PEX/ref |
|---|---|---|---|---|---|
| lone wire, w to substrate | 17113.2 | 16966.7 | 16966.7 | 0.991 | 0.991 |
| under Metal2: w to substrate | 8704.7 | 16966.7 | 16967.2 | 1.949 | 1.949 |
| under Metal2: p to w | 14914.7 | 14161.4 | 14915.2 | 0.949 | 1.000 |
| under Metal2: w total | 23619.7 | 31128.1 | 31882.4 | 1.318 | 1.350 |
| under Metal3: w to substrate | 11230.0 | 16966.7 | 16967.2 | 1.511 | 1.511 |
| under Metal3: p to w | 7797.0 | 6615.7 | 7803.3 | 0.848 | 1.001 |
| under Metal3: w total | 19027.3 | 23582.4 | 24770.5 | 1.239 | 1.302 |

The lone wire's reference above is the solve's C(v, 0), 17113.20 aF; the same solve's total for the lone wire
(the ROW `lone C v total`) is 16943.33 aF, 1.0 % apart for what is one figure on a lone wire, and Magic is 1.001
of that. Gate X's own solve gives the lone wire 84.75 aF/um (its line `PASS solve minimum Metal1 wire alone`, run
on commit 976987c), that is 16950 aF over 200 um.

Both extractors give a wire under a plane the whole of a lone wire's capacitance to the substrate, and add the
plane's coupling on top: the plane's shielding of the wire's upward fringe is not modelled by either. The wire's
total is 24 to 35 % above the field solve, beyond the gate's 10 % lines, on a layer pair (Metal1 under Metal2 or
Metal3) that the gate holds nothing on.

**A Metal2 wire over a Metal1 plane** (SG13G2): w total Magic 1.080, KLayout-PEX 1.001 of the reference 22504.5;
p to w Magic 0.983, KLayout-PEX 1.037. Magic gives the Metal2 wire 2942.0 aF to the substrate through the plane
(reference 931.0, KLayout-PEX 1.9).

**Three wires** (trio_i: a minimum Metal1 wire v between two like neighbours, spacing 0.18 um x 2^i), SG13G2:

| spacing, um | 0.18 | 0.36 | 0.72 | 1.44 | 2.88 | 5.76 |
|---|---|---|---|---|---|---|
| v to substrate, Magic/ref | 0.525 | 0.612 | 0.720 | 0.814 | 0.865 | 0.901 |
| v to substrate, KLayout-PEX/ref | 0.560 | 0.665 | 0.793 | 0.904 | 0.965 | 1.007 |
| v total, Magic/ref | 1.023 | 0.949 | 0.875 | 0.880 | 0.931 | 0.966 |
| v total, KLayout-PEX/ref | 1.026 | 0.958 | 0.901 | 0.933 | 1.013 | 1.065 |
| l to v, both/ref | 1.070 | 1.020 | 0.954 | 0.963 | 1.185 | 1.819 |
| l to r across v, ref aF (both extractors: 0) | 2302.7 | 1744.7 | 1181.8 | 703.9 | 347.6 | 130.2 |

A wire between two neighbours is short of the field solve by up to 12.5 % in total with Magic (at 0.72 um),
beyond the gate's lines, and by up to 9.9 % with KLayout-PEX; at the minimum spacing, the gate's pair's, Magic's
total is 2.3 % above. Neither extractor couples a wire to the one beyond its neighbour (2302.7 aF at minimum
spacing, 6.4 % of an outer wire's total 35943.7).

**Resistance** (SG13G2, Magic; KLayout-PEX writes none):

| structure | ITF hand | Magic | Magic/ITF | LEF hand |
|---|---|---|---|---|
| r_straight, 0.5 x 100 um | 22.00 | 21.89 | 0.995 | 27.00 |
| r_jog, two 50 um legs | 21.84 | 21.73 | 0.995 | 26.81 |
| r_via, Metal1, one Via1, Metal2 | 16.91 | 16.82 | 0.995 | 29.50 |

Magic measures from the pins' centres, half a pin short at each end (0.995 of 200 squares); with that, the jog's
corner and the via come out as the ITF's figures give them. The kit's two files disagree: the LEF's Metal1 is
0.135 ohm/sq against the ITF's 0.110, its Via1 20 ohm against 9. Magic follows the ITF.

**Magic against KLayout-PEX by more than 10 %** (the gate's lines), 11 of the 140 figures both give (the line
`SUMMARY extractors: 140 ROW figures given by both Magic and KLayout-PEX, 11 of them more than 10 % apart`, each
of the 11 on an `APART` line; a figure that both give as 0 is not counted): on SG13G2,
the Metal3 plane's coupling to the wire under it (Magic/KLayout-PEX 0.848), v to substrate at the two widest
spacings (0.897, 0.895), and the Metal2-over-plane wire's small substrate figure (2942.0 against 1.9 aF); on
sky130A, the lone wire (1.113, its substrate figure and its total) and the substrate figure of a wire under a
Metal2 or Metal3 plane (1.113 each), and the Metal2 wire over a Metal1 plane (substrate 3302.2 against 1.3 aF,
total 1.223, coupling to the plane 1.101). On SG13G2 the ROW lines give Magic/KLayout-PEX 1.000 (to the three
places they print) on the lone wire, on every sidewall coupling and on a plane's own substrate figure; where they
differ there, it is in the shielding of fringe. Where they agree so, KLayout-PEX is no independent check of
Magic.

### Magic's fringe shielding on a wire between two neighbours

Measured on SG13G2 by extracting the lone wire, a pair (duo_0) and the trios again with copies of the kit's
extraction file, one kind of figure times 2 at a time (`compare.py`'s SHIELD lines), with two kinds moved together
(JOINT), and the wire's substrate figure split by what moves with which figure (PARTS, SCALE):

- The sidewall figure moves only the coupling (2.000 times) and never the substrate figure (1.000); the
  sideoverlap figure moves neither for Metal1 wires (1.000).
- The part of C(v, substrate) that moves with `defaultperimeter` is the fringe left after shielding. It moves
  exactly with the perimeter figure (a copy of perimeter and sidewall together gives the sum of the two one-kind
  changes, ratio 1.0000, on every cell).
- The share of an edge's fringe kept falls with the spacing d to the neighbour: 0.081 of the lone wire's at
  0.18 um, then 0.158, 0.298, 0.503, 0.707, 0.845 at 5.76 um (the field solve's whole C(v, 0) is 0.267 to 0.941
  of the lone wire's). It is (2/pi) atan(d / h) with one h at every spacing, 1.415 to 1.427 um (SCALE). Read
  with its free edge keeping all of its fringe, the pair's shielded edge keeps the same share as a trio's edge at
  the same spacing (0.081).
- That share depends on the area figure too: with `defaultareacap` times 2 the fringe part of each trio is the
  fringe part of the trio at twice the spacing with the kit's own file (SCALE). The figures fit a rule in which
  Magic takes a length from the area capacitance and shields the fringe by the spacing measured in that length
  (a reading of the figures, not of Magic's source, which was not read). So a copy that moves the
  area figure moves the shielded wire's substrate figure by more than its area term: with area 2, perimeter 3 and
  sidewall 5 together, trio_0's C(v, 0) is 1.336 times what the one-kind changes add up to, the pair's 1.043.
- What this parcel's runs of the gate show follows: the pair's capacitance to everything but its partner moves by
  more than a lone wire's terms give, and the gate reports it with no line, as it must. On SG13G2, this round's
  runs (on commit 976987c; the gate's line `report extract magic on ihp-sg13g2 control: pair, p to everything but
  n`): 3.974 against 3.708 with no seed, 3.808 against 3.092 at seed 5150, 4.174 against 3.207 at seed 80808
  (where the area factor is 6.00); round 1's: 3.209 against 3.000 at seed 1, 4.243 against 3.263 at seed 1215.

## The tests (calib/tests/)

    python -I env/run -- python3 -I -B calib/tests/run.py            the tests: 77, none skipped in the image
    python -I env/run -- python3 -I -B calib/tests/breaks.py         the break harness: 58 breaks

`run.py` prints `PX tests: <n> run, <n> failed, <n> errors, <n> skipped, <n> files not loaded`; a test file that
does not load is counted, not dropped, and the exit status is 0 only if every test loaded and passed. Outside the
image tests skip: by their decorators (counted by no command of this tree), 21 skip where `PDK_ROOT` is unset or
no `magic` is on PATH (the 18 of `InImage`, `Stack.test_sg13g2_reading`, `ItfResistance.test_sg13g2` and
`Passed.test_version_is_the_flows`), and 2 more on a system that is not POSIX (`Replace.test_good` and
`Version.test_offers_give_the_magic_on_path`): 23 on a Windows desktop.

Every case is written out member by member, but the lines the in-image copier changes (every `defaultoverlap` line
of the kit's file, found by the test). The expected values are typed from the kits' files, the gate's contract or
the writer's own working, and who worked each is said where it is typed; none is read from
`calib/gate/authority.json` or a kept run of the gate. The bounds the tests set (2 %, 1 %, 0.3 ns, 300
characters) are the tests' own; a case at the bound is written only for the ring's `SETTLED` and for zero
(below).

`test_flow.py`:

- `Allowed` (to_allowed, card by card): the head and `.ends`; the ports as the labels in their order; each
  dot-card dropped (8 cases, `.include` and `.param` among them); `;` cut; the substrate as `0` in any case
  (`sub`, `sub!`, `SUB`, `SUB!`, `Sub`, Magic's `VSUBS`) and only the substrate (`subx`, `su` kept); letters after
  the scale cut (`fF`, `pF`, `MEGohm`, `ohm`, `1q`, `1megF`) and not where there are none; a C card written as zero
  dropped (9 spellings), an R card written as zero passed on, and the smallest values kept (`1e-30`, `0.001f`,
  `1e-300`, `5`, `1e-320`, and `1e-400` and `0.0001e-400` passed on, not taken as zero); self-joins dropped (names
  folded: `SUB` and `sub!`, `x$1` and `X$1`) and a signed self-join passed on; the 19 cards that are passed on,
  each unchanged (`PASSED_ON_CASES`: signed values, mils in four spellings, R written as zero in two, a transistor,
  a subcircuit, a fifth field, an inductor, a continuation, three fields, a value no plain number); plain names
  kept and others renamed, a rename never taking a name in use in any case and one name for every spelling of a
  name; comments kept printable.
- `GateReader`: the gate's own reader (`calib/gate/strict.py`, read in, never changed) refuses each card the flow
  passes on (the 19, `1e-400`, `1e-320`), and reads the cards the flow shapes (`1fF`, `SUB!`, `3MEGohm`, `a$b`) as
  the flow means them.
- `Refusals`: 11 ways a command is refused (an extractor, a kit, extractor and kit swapped, a command), each exit 2,
  its message, no output file.
- `Timeout`: a program past its time (1 s here) ends the flow by `FlowFault`, for an extraction and for a version.
- `Replace`: no file is no replacement; a good file (POSIX paths); six refused shapes.
- `Offers`: the four pairs, Magic offered on both kits in that order, and the not-offered reasons printable, 1 to
  300 characters, naming the missing resistor and the catalog, no version typed in them.
- `Version`: `offers` gives the version of a stand-in `magic` put first on PATH.
- `InImage` (18 tests: the flow run as a program with `-I -B`, in a fresh working directory with stdin closed but
  not in a session of its own as the gate runs it, on structures drawn by the test): the extraction files;
  `offers` with Magic's version; the first line names the version of the Magic that extracted, and a Magic whose
  banner gives another is refused; the plate per area within 2 % of the ITF hand 8.854 x 4.1 / 0.54; a copy with
  every `defaultoverlap` figure times 3 moves the plate 3.00 times (within 1 %); the log names the copy, or the
  kit's file when none is handed; a file of an included name in the output's directory not read; Magic's files
  kept beside the output; a 100 um wire's R within 1 % of 0.110 x 199 squares; a netlist the gate's reader takes;
  sky130A's substrate (`VSUBS`) as node `0`; KLayout-PEX writing no R card; a replacement Magic does not read
  refused; a cell with no label refused; five pairs not offered refused by `extract` and `files`, nothing left in
  the work directory; the labels read; no link and no private directory left behind by an ordinary run.

`test_ring.py`: the 14 taps and their clksel; the reachable inputs; the four clksel bits at every tap (14 cases);
ena and rst_n; the measures and the corner; the reduction's counts, the same at every tap; the netlist's card
counts (8025, 30159, 48866, by `read_netlist()`); the netlist's sha256; every load tied to a supply on drain,
source and body; none of five strings of the measurement (`sweep_div8`, `measurements`, `f_ring_Hz`, `0.240`,
`4.19`) in `ring.py`'s source (only those five: another figure of the measurement typed into `ring.py` would pass
it; that `ring.py` reads nothing of the measurement is a reading of its source); `predict` from the kept record
gives the 14 periods; `predict` refuses each check above (the netlist, the kit, three corners, and at each of the
14 taps the body, the clksel, the simulator, the tap absent, the period and the one before, the crossings out of
order) and a missing record, writing nothing; the settling bound on each side of 0.001; each kept t4 inside its
transient; each kept tap settled; `kept()` takes t4 - t3; the periods not a straight line in N (more than 0.3 ns
off the best line: a measured fit written as the prediction would be one).

`test_passed.py`: the file's shape; exactly the two records, with results the gate can print, for offered pairs;
each version the flow's own.

`test_compare.py`: `compare.py`'s effective resistance on five networks (a bridge among them) and on three that do
not join; its value reader (13 cases and 4 refused); the resistance reference from squares and figures; the
copier's line by field (7 cases); the APART and SUMMARY lines; a used work directory refused, left as it was; and
in the image its reading of SG13G2's stack and of the ITF's RPSQ and RPV (0.110, 0.088, 9.0). No test runs the
structures, the field solve, the copier over a kit file, or `main` past its refusal.

The break harness (`breaks.py`, its docstring) copies `calib/`'s own files and its tests to the system's
temporary directory, makes one change at a time, runs the tests on the copy, and counts a break caught only if a
test named as aimed at it fails with the last frame of its traceback in a test file (the test's own assertion).
Every other outcome (an error, a failure raised in the code under test, a failure of a test not aimed, a time-out,
no result, a file that does not compile, a break not applied, nothing) is counted apart and is no catch. The exit
status is 0 only if every break was caught so, 3 otherwise, and 1 if the run with no break fails. 58 breaks: 31 of
`flow.py` (F1-F31), 18 of `ring.py` (R1-R18), 2 of `passed.json` (P1-P2), 7 of `compare.py` (C1-C7). The run on
commit 976987c (below) printed `PX breaks: 58 tried, 58 caught by an aimed test's assertion; by kind: assertion
58`. What it shows is that those 58 changes are caught; a change of another kind may not be.

## The gate's lists, item by item

"What the gate cannot see":

1. A flow that reads each kind's factor off the copy and computes the figures itself. Not held by a test: it is
   the verifier's to read. What the tests hold: Magic reads the handed copy (`test_log_names_the_copy`,
   `test_plate_moves_with_the_handed_copy`), the netlist is what `to_allowed()` makes of Magic's output (`Allowed`),
   and a flow that scales its values fails (break F15).
2. The file the extractor actually reads. Held for this flow by `test_log_names_the_copy` and
   `test_plate_moves_with_the_handed_copy` (break F9: the copy ignored and the kit's file read is caught),
   `test_unread_replacement_refused` (F10) and `test_planted_include_not_read` (F19: a file of an included name in
   the output's directory). The netlist's first line names every file the flow linked, with its sha256; Magic's
   own system files are not among them (above).
3. Each kind held on one layer pair; no via; one wire's resistance; errors under the line. Not held by a test.
   `compare.py`'s structures give figures off those pairs (above): a wire under Metal2 and Metal3 planes, a Metal2
   wire over a plane, three and two wires, a jog, a via.
4. The pair's capacitance to everything but its partner. Not held; what Magic does there is above.

"What the gate does not check":

- KLayout-PEX: not offered (`Offers`); what the lead would pin is above.
- sky130A's plate and coupling: `passed.json` claims `passed, coupling unchecked` there (`test_records`); this
  parcel's sky130A references assume er 3.9 and are no check either.
- (c) shows mostly that the file was read: so does every comparison here on a lone wire. The structures above show
  where Magic leaves the field solve.
- The field solve is two-dimensional and planar: so are this parcel's references.
- The ring is not checked by the gate; the tie leaves out fan-out and the supply mesh: `ring.py`'s reduction keeps
  the cone's loads (`test_loads_tied_to_supply`, break R5) but its supplies are ideal too.
- The reader's cases: what this flow writes is held card by card (`Allowed`), and the gate's reader is run on it
  (`GateReader`); its netlists start with a comment line, never a title card, and keep the extractor's case (the
  gate folds it; the flow folds it where it compares, above).
- A flow that computes the figures itself, and the file the extractor reads: as 1 and 2 above.
- The numbers in `authority.json`: not read by anything here.
- Overflow: the flow writes values as the extractor wrote them; nothing here holds what the gate does with 1e308.
  Underflow: a value with a digit not 0 below a float's range (`1e-400`, `1e-320`) is passed on, and the gate's
  reader refuses it (`GateReader`).
- The gate's own errors: not this parcel's.
- Magic's typical style only: the flow runs `ngspice()` only (`MAGIC_STYLE`), the typical corner only.
- The Metal1 squares have no hand line: not held here either; the plate per area is held to the ITF hand within
  2 % by `test_plate_per_area_against_the_itf`.
- SG13G2's hand plate and field solve rest on one reading of the ITF: this parcel's references rest on the same
  reading (`test_sg13g2_reading` holds it), so they are not independent of it.
- Some of the gate's tests need Linux: 21 of these need the image and 2 more a POSIX system (above: 23 skip on a
  Windows desktop); run in the image, none skips.

## What nothing holds

- That the flow computes nothing itself is a reading of `flow.py`, not a test.
- No test or the gate runs KLayout-PEX against a reference; its figures here are `compare.py`'s only. Where
  KLayout-PEX gives what Magic gives (Magic/KLayout-PEX 1.000 on the lone wire, the sidewall couplings and a
  plane's own substrate figure on SG13G2), it is no independent check of Magic.
- No test runs `ring.py simulate`, ngspice, `compare.py`'s structures, its field solve, or its copier over a kit
  file; Magic on sky130A, its `VSUBS` reading and `run_kpex` are run by `InImage` (on one structure each), and
  the 900 s time-out only at 1 s (`Timeout`).
- A flow that is killed leaves its working directory under the system's temporary directory (above); nothing here
  kills one.
- A net whose labels stand on the text purpose only may get no R card (above); nothing holds it either way.
- What Magic's system start-up file holds, and every file the KLayout-PEX engine reads: not named in the
  netlist's first line and held by nothing.
- The kit's LEF capacitance figures are not compared: `compare.py` reads the LEF's resistances only.
- No structure over polysilicon or diffusion, and no stack of vias (one Via1 only).
- Nothing holds a wire under a plane, a wire between two neighbours at other spacings than the gate's, a via, a
  jog, or any layer but Metal1 and Metal2: the figures above are reports, with errors of 24 to 35 % and up to
  12.5 % that the gate's lines would fail.
- The sky130A references assume a permittivity the kit does not give.
- The ring's periods rest on the design author's extraction and one corner; the gate prints them beside the
  measurement and nothing holds them.
- `passed.json`'s evidence is the writer's word.
- The break harness shows that the 58 changes it makes are caught; a change of another kind may not be.

## The runs

Every run below was on aibox, in the tool image, through `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I
-B <command>`, on 2026-12-15. As said at the top, no verifier has read this round, and the one command with its
tests has not been run on it.

This round's runs, by the writer PX2, each on commit 976987c. The two commits after it (effb49f, and the one
that holds this file) change, beside this file, only the docstring of `breaks.py` and comments of `test_ring.py`
and `test_compare.py`. On effb49f the writer ran the tests (`PX tests: 77 run, 0 failed, 0 errors, 0 skipped, 0
files not loaded`), `calib/ring.py reduce` (its first line gives the netlist's counts above) and `gates/run
--no-tests` (`GATE X: PASSED`, `ok    gate X passes`, no line `FAIL`, exit 3, as a run without the tests gives);
the runs on the commit that holds this file are in the writer's ledger and report.

| command | outcome (its last lines) |
|---|---|
| `calib/tests/run.py` | `PX tests: 77 run, 0 failed, 0 errors, 0 skipped, 0 files not loaded` |
| `calib/tests/breaks.py` | `PX breaks: 58 tried, 58 caught by an aimed test's assertion; by kind: assertion 58` |
| `calib/gate/check.py` (no seed: seed 9552603272762397700 drawn from os.urandom) | area 2.41, overlap 4.79, perimeter 3.80, sideoverlap 6.00, sidewall 3.03; 30 passed, 0 failed, 53 reported; in 84 s / GATE X: PASSED |
| `calib/gate/check.py --seed 5150` | area 4.68, overlap 5.85, perimeter 2.98, sideoverlap 2.38, sidewall 3.73; 30 passed, 0 failed, 53 reported; in 83 s / GATE X: PASSED |
| `calib/gate/check.py --seed 80808` | area 6.00, overlap 3.79, perimeter 3.01, sideoverlap 2.27, sidewall 4.80; 30 passed, 0 failed, 53 reported; in 85 s / GATE X: PASSED |
| `calib/compare.py build/px2compare` | the SUMMARY lines above; exit 0 |

(The factors are the gate's `report  draw` line of the changed-file control.) Each of the three gate runs printed
`PASS    passed   calib/passed.json holds exactly what the gate found`: magic on ihp-sg13g2 `passed`, magic on
sky130A `passed, coupling unchecked`.

Round 1's runs, by the writer PX, listed in PX's ledger with the commit bac8302 that followed them (which state of
the tree each ran on is not named there): gate X, each `calib/gate/check.py --seed N`; the draw line and the last
line of each:

| seed | the changed-file control's factors (report draw) | last line |
|---|---|---|
| 1 | area 2.29, overlap 3.82, perimeter 3.05, sideoverlap 5.99, sidewall 4.79 | 30 passed, 0 failed, 53 reported; in 82 s / GATE X: PASSED |
| 7 | area 3.76, overlap 4.80, perimeter 2.96, sideoverlap 6.00, sidewall 2.35 | 30 passed, 0 failed, 53 reported; in 79 s / GATE X: PASSED |
| 42 | area 4.80, overlap 2.45, perimeter 3.84, sideoverlap 6.00, sidewall 3.07 | 30 passed, 0 failed, 53 reported; in 82 s / GATE X: PASSED |
| 1215 | area 6.00, overlap 3.84, perimeter 3.07, sideoverlap 4.80, sidewall 2.39 | 30 passed, 0 failed, 53 reported; in 83 s / GATE X: PASSED |
| 31337 | area 4.77, overlap 5.98, perimeter 2.41, sideoverlap 3.81, sidewall 3.03 | 30 passed, 0 failed, 53 reported; in 82 s / GATE X: PASSED |

Two development runs before these, of an earlier state of the flow: seed 102, `GATE X: PASSED` (30 passed, 0
failed, 53 reported; in 72 s); seed 101, a part run (`--only inputs,solve,extract`, 8 passed, 0 failed, 52
reported, no verdict). Round 1's one command was run as `gates/run --no-tests` only, and it ended with exit 3 (a
run without the tests gives no pass, as the command says); round 1's tests and breaks (52 tests, 30 breaks) were
of the round-1 code and are not this round's. The pair's figures above at seeds 1 and 1215 are from round 1's
gate runs. PX's ledger and report also record two runs of `compare.py` in round 1 that ran nothing (env/run exit
4, aibox's name not resolved), and PX's report one run of the tests on the desktop, against the rule that every
test goes to aibox.
