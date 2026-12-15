# Parcel X: the extraction flow, and the ring's prediction

Gate X (`calib/gate/`, its README the contract) judges this directory's flow. This file says what the flow is, how
each extractor is run and why, what happens between the extractor's output and the netlist the gate reads, how
the ring's periods were got, what the parcel's own structures show, what each test holds, and what nothing holds.

Every figure below has a command in the tree that prints it, named where the figure stands. All of them run in
the tool image (`python -I env/run -- python3 -I -B <command>`).

## What the flow is

`calib/flow.py`, three commands, as the gate's README ("What the parcel provides") asks:

    python3 -I -B calib/flow.py offers <out.json>
    python3 -I -B calib/flow.py files <extractor> <kit> <out.json>
    python3 -I -B calib/flow.py extract <extractor> <kit> <gds> <cell> <out.spice> [<replace.json>]

| extractor | kit | offered | why |
|---|---|---|---|
| magic | ihp-sg13g2 | yes | the gate's expected pair |
| magic | sky130A | yes | the best result there is `passed, coupling unchecked` (the kit's files give no permittivity) |
| kpex | ihp-sg13g2 | no | KLayout-PEX 0.11.1's 2.5D engine writes no resistor, and its capacitance tables are its own package's catalog, no kit file whose hash the gate holds (below) |
| kpex | sky130A | no | the same |

The reason the gate prints is `KPEX_REASON` in `flow.py`. `extract kpex` still works, for the parcel's own
comparisons (`calib/compare.py`); the gate never calls it.

Each extractor is called in one place: `run_magic()` and `run_kpex()`. Nothing else in the flow makes a figure: no
figure is computed, scaled, read from a table of the flow's own, or chosen by the cell's name. The flow reads only
the labels' texts from the GDS (`labels_of()`, with gdstk); the shapes are the extractor's to read.

### Versions

| tool | version | printed by |
|---|---|---|
| Magic | 8.3.706 (`magic 8.3.706` as the flow gives it: "magic " and the last line of `magic --version`) | `flow.py offers`; the first line of every netlist the flow writes |
| KLayout-PEX | 0.11.1, its 2.5D engine | the first line of every netlist `extract kpex` writes (`kpex --version`'s last line) |
| FasterCap | 6.4.0 (the parcel's own references) | each solve's `fastercap.log` under the work directory of `compare.py` |
| ngspice | ngspice-47 (the ring) | `calib/ring_sim.json`, field `simulator` of each tap |

## Magic: the command line and the deck

In the directory of the output file the flow writes `run.tcl` and runs

    magic -dnull -noconsole -rcfile /dev/null run.tcl

(`magic` found on PATH and started by its absolute path; stopped at 900 s, below the gate's 1200 s). `run.tcl`:

    tech load <links>/<kit main>.tech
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
  technology file and `SUB`), so nothing else of it (search paths, a style) can change the run.
- `tech load <links>/...`: `<kit main>` is `ihp-sg13g2.tech` or `sky130A.tech`. `<links>` is a private directory
  of symbolic links made by `tempfile.mkdtemp` under the system's temporary directory (never in the tree), one link
  for each file Magic reads, named as the kit names it, pointing at the kit's own file or at the copy
  `replace.json` hands in. Magic takes `include <name>` from the directory of the file it loaded, so the main file
  and every include are then exactly those files. The directory is removed when Magic ends, whatever happens. The
  log gives each link's target and its sha256.
- `set SUB`: `sub!` on SG13G2, `VSUBS` on sky130A, as each kit's own `.magicrc` sets it; the kit's extract section
  names the substrate through it. The netlist's substrate is read back from Magic's own `<cell>.ext` (its
  `substrate` line), never assumed.
- `extract style ngspice()`: the style both kits name `ngspice`, its nominal variant. No other style or corner is
  tried.
- `extract all`, then `extresist mindelay 0` and `extresist all`: Magic's resistance extraction, which writes every
  net's resistor network; `mindelay 0` so that no net is left out for a delay below Magic's default threshold.
  `extract do resistance` is not used: its lumped resistance is not written as R cards.
- `ext2spice format ngspice`, `cthresh 0`, `rthresh 0`: every capacitor and resistor is written however small.
  `extresist on`: the resistor networks go into the SPICE.

## KLayout-PEX: the command line, and what the lead would have to pin

    kpex extract --pdk <kit> --gds <gds> --cell <cell> --2.5D --mode RC --threads 1 --out-dir <private temporary directory>

The flow takes the one `*_k25d_pex_netlist.spice` it writes, and the substrate is the `.subckt` port that is not a
label. KLayout-PEX reads its capacitance figures from its own package,
`klayout_pex_protobuf/tech/<kit>/capacitance/nominal.pb.json` (what `flow.py files kpex <kit>` names), and the flow
cannot hand it a changed copy (`extract kpex ... replace.json` exits 2).

Why it is not offered: at 0.11.1 the 2.5D engine writes no resistor even with `--mode RC`, so the gate's wire_r
has no R path and (b) cannot be judged; and its catalog is not the kit and not in `env/manifests`, so the gate
holds no hash for the file it names, and the gate's copier refuses a `.json` catalog.

For KLayout-PEX to be judged the lead would have to pin:

1. The catalog as a file the gate holds a hash of: `klayout_pex_protobuf/tech/<kit>/capacitance/nominal.pb.json`
   for each kit (and the `<kit>_tech.pb.json` the package also holds, if the engine reads it), with their sha256
   in `env/manifests` or `authority.json`.
2. A rule in the gate's copier for which figures of that catalog are which of the five kinds, and a way to hand
   KLayout-PEX the copy: `kpex extract --help` lists `--tech-catalog PATH` ("Selects complete R/C tables, physical
   stack and device-capacitance references"), which the flow would then use; the flow does not use it today and
   it has not been tried.
3. Either a KLayout-PEX engine or version that writes resistors, or a result for a pair judged on capacitance only
   (the gate has none today).

## Between the extractor and the netlist, card by card

`to_allowed()` in `flow.py`, and nothing else, stands between the extractor's SPICE and the netlist returned. It
does only what the gate's allow-list forces:

| what the extractor writes | what the flow writes | why |
|---|---|---|
| a dot-card (`.subckt`, `.ends`, `.option`, `.end`, any other) | dropped; one `.subckt <cell> <ports>` and one `.ends` written around the cards | the allow-list takes one `.subckt` whose ports are exactly the structure's labels, and one `.ends` |
| the ports | the texts of the cell's labels in the GDS, in the order first met | the same |
| a `;` comment after a card (Magic's `; **FLOATING`) | cut | ngspice reads `;` as the start of a comment; the allow-list refuses it |
| the substrate node, as the extractor names it (Magic's from its `.ext`; KLayout-PEX's extra port) | `0` | the allow-list's substrate is node `0` |
| a node name the allow-list does not take as plain (KLayout-PEX's `\$2`; anything with `$`, `{`, `=`, quotes, brackets of expressions) | `pxn<k>`, a name not used in the file, and a comment line saying which | the allow-list refuses it |
| letters after a value's scale (`1fF`) | cut (`1f`) | ngspice ignores them; the allow-list refuses them |
| an R or C card of value exactly 0 | dropped | it adds nothing to any figure; the allow-list takes only values above zero |
| an R or C card joining a node to itself (also once the substrate is `0`) | dropped | it adds nothing; the allow-list refuses it |
| every other card: a negative value, a device, a card of other than four fields | written as the extractor wrote it | for the gate to refuse by name |
| a `*` comment line | kept, its unprintable characters taken out | |

Each netlist's first line says which extractor and version ran, on which kit and cell, and every file it read with
its sha256. The log says what was done between, by count (`PX: between the extractor and the netlist: ...`).

## The files each extractor reads, and replace.json

`flow.py files magic <kit>` names the files of Magic's technology that hold an `extract` section: on SG13G2
`ihp-sg13g2-extract.tech` (included by `ihp-sg13g2.tech`), on sky130A `sky130A.tech`. Magic reads every file of
the include chain; `replace.json` (`{"replace": {kit file: copy}}`) may replace any of them, each copy keeping its
file's name. A replacement for a file Magic does not read on that kit is refused (exit 2), never ignored.

## The ring

`calib/ring.py predict <out.json>` writes the period at each of the 14 measured taps. How each was got (the
module's docstring says the same at more length):

1. The circuit: the design's published extraction of the whole tile,
   `third_party/ttgf0p2-vga-ring-osc/sim/spice/tt_um_algofoogle_vgaringosc.from_gds.sim.spice` (its author's Magic
   extraction of the tile's GDS: 8025 transistors, 30159 R and 48866 C cards; sha256 375a0075...e47a909), read as
   it is. This parcel did not extract the ring itself: no gf180mcu extraction is offered by the flow.
2. The reduction: nodes joined by an R card are one net. The cone is every transistor whose drain or source is on
   a net of the cone, from the head inverter's output net, adding the gate net of each such transistor in turn, up
   to the tile's pins and the supplies: the head, the 161-inverter chain, the tap multiplexer and the enable logic.
   A transistor outside the cone whose gate is on the cone is kept as a load, its drain and source tied to its
   body's supply. Every R card of a cone net is kept; every C card with a node on a cone net is kept, its other node
   grounded if outside the cone. The supplies are ideal (their own R and C cards left out). Kept: 878 transistors,
   36 loads, 270 R cards, 3759 C cards (1428 with the far node grounded): `python3 -I -B calib/ring.py reduce`.
3. The simulation: `sim/spice.py` (the project's SPICE runner), kit gf180mcuD, process section `typical`, 3.3 V,
   25 C; ena high, the tap's clksel on `ui_in[3:0]` (clksel = tap index + 2, from the design's source), the other
   inputs low, rst_n low at the operating point and rising at 0.1 ns.
4. The period: the head's output crossing 1.65 V rising the 2nd, 3rd and 4th time; the period is t4 - t3, and
   t3 - t2 is kept beside it to show the ring had settled.

The simulations run for longer than the gate's 600 s for `predict`, so `calib/ring.py simulate` ran them (on
aibox, 2026-12-15) and kept the result in `calib/ring_sim.json` with the netlist's sha256 and, for each tap, the
sha256 of the deck body. `predict` builds every body again from the netlist and writes the periods only if the
netlist and every body are the ones simulated; otherwise it writes nothing and exits 2.

| tap (inverters) | 3 | 5 | 7 | 9 | 13 | 17 | 21 | 25 | 33 | 41 | 49 | 65 | 97 | 161 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| clksel | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
| period, ns | 4.5534 | 5.0834 | 5.7632 | 6.2726 | 7.1202 | 8.1311 | 9.3408 | 10.3501 | 13.1457 | 14.4824 | 16.9121 | 20.1758 | 27.9392 | 42.1170 |

(`python3 -I -B calib/ring.py predict OUT`, which also prints each period with the one before it.) Nothing of
the measurement is read by `ring.py`; the gate sets the prediction beside it and prints the ratios. The tie
(`calib/gate/tie.py`) is the lead's and has not been run.

What the prediction does not hold: the extraction is the design author's (its own Magic and deck), not this
parcel's flow; one corner (typical, 3.3 V, 25 C) where the measurement's temperature was not controlled; the
supplies ideal; a C card's far node outside the cone grounded, so a neighbour's switching is not seen; the
measured chip's process position is unknown.

## The parcel's own structures (calib/compare.py)

`python3 -I -B calib/compare.py <work directory>` draws structures the gate does not draw, runs each extractor on
them through `flow.py extract` (the command the gate calls), and sets each figure beside a reference of its own.
Its module docstring gives every structure and how its reference is got; in short:

- SG13G2 references: FasterCap 6.4.0 in two dimensions on the kit's ITF (`sg13g2_typ.itf`), read by
  `itf_stack()`: the stack's bottom is the bottom of the dielectric that holds the diffusion (fox), and each metal
  sits at the bottom of the dielectric listed just above it in the file (Metal1 1.04-1.46, Metal2 2.00-2.49,
  Metal3 3.03-3.52 um, all in er 4.1). Two meshes (`-m 0.003` and `0.001`); the finer is given; `compare.json`
  holds the coarser beside it, at most 1.06 % apart on any coupling. The solve's own check: its Metal2-over-Metal1
  plate per area is 68.15 aF/um^2 against the hand 67.23 (+1.37 %) (the line `CHECK`). Two-dimensional: wire ends
  are left out, and that is all a 200 um wire's 3D figure may add.
- SG13G2 resistance: RPSQ x squares from the ITF (Metal1 0.110, Metal2 0.088 ohm/sq, Via1 9 ohm), and beside it
  the technology LEF's (Metal1 0.135, Metal2 0.103, Via1 20 ohm). A right-angle corner is counted 0.56 squares.
- sky130A: the kit's files give no permittivity, so the solve assumes one dielectric of er 3.9 at the heights
  the kit's Magic file gives. A ratio to it is not a check; only Magic against KLayout-PEX means anything there.

The figures (aF over 200 um, ohm), from `compare.py`'s ROW lines:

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

**Magic against KLayout-PEX by more than 10 %** (the gate's lines), 11 of the 140 figures both give: on SG13G2,
the Metal3 plane's coupling to the wire under it (Magic/KLayout-PEX 0.848), v to substrate at the two widest
spacings (0.897, 0.895), and the Metal2-over-plane wire's small substrate figure (2942.0 against 1.9 aF); on
sky130A, the lone wire (1.113, its substrate figure and its total) and the substrate figure of a wire under a
Metal2 or Metal3 plane (1.113 each), and the Metal2 wire over a Metal1 plane (substrate 3302.2 against 1.3 aF,
total 1.223, coupling to the plane 1.101). On SG13G2 the two agree within 0.01 % on the lone wire, on every sidewall
coupling and on a plane's own substrate figure; where they differ there, it is in the shielding of fringe.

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
- What this parcel's runs of the gate show follows: the pair's capacitance to everything but its partner moves by more than
  a lone wire's terms give (3.209 against 3.000 at seed 1; 4.243 against 3.263 at seed 1215, where the area
  factor is 6.00), and the gate reports it with no line, as it must.

## The tests (calib/tests/)

    python -I env/run -- python3 -I -B calib/tests/run.py            the tests: 52, none skipped in the image
    python -I env/run -- python3 -I -B calib/tests/breaks.py         the break harness

Outside the image the tests that need Magic, gdstk, the kit or Linux paths skip. Every case is written out member
by member; the expected values are typed from the kits' files (named at each) or the gate's contract, never read
from `calib/gate/authority.json` or a kept run of the gate.

`test_flow.py`:

- `Allowed` (to_allowed, card by card): the head and `.ends`; the ports as the labels in their order (two orders,
  one port); each dot-card dropped (8 cases, upper and lower case); `;` cut (3 cards and a line that is all
  comment); the substrate as `0` and only the substrate (`sub`, `sub!`; `subx`, `su`, `SUB` kept); letters after
  the scale cut (`fF`, `pF`, `MEGohm`, `ohm`) and not where there are none (`1f`, `68.613`, and `1e-15F`, whose
  `F` is the femto suffix as ngspice reads it); value 0 dropped (7 spellings) and the smallest values kept (`1e-30`, `0.001f`, `1e-300`, `5`);
  self-joins dropped (4 cases, case folded) and a plain card kept; refused cards passed on unchanged (8 cases:
  negative C and R, a transistor, a subcircuit, a fifth field, an inductor, a continuation, three fields), a
  negative card never dropped; plain names kept (10, `#`, `.`, `[ ]`, `/`, `:`, `-`, `|`, `< >`, `\`) and others
  renamed (8: `$`, braces, `=`, quotes, parentheses, comma), a rename never taking a name in use; comments kept
  printable.
- `Replace`: no file is no replacement; a good file (Linux paths); six refused shapes (wrong key, extra key, a list,
  a copy that is not a file, a copy that does not keep its file's name, not an object).
- `Offers`: the four pairs, Magic offered on both kits in that order, and the not-offered reasons printable, 300
  characters or fewer, naming the missing resistor and the catalog.
- `InImage` (the flow run as the gate runs it, on structures drawn by the test): `files` names exactly
  `ihp-sg13g2-extract.tech` and `sky130A.tech`, and KLayout-PEX's catalog; `offers` writes the two offers with
  Magic's version; the plate per area from two plates within 2 % of the ITF hand 8.854 x 4.1 / 0.54; a copy of the
  extraction file with every `defaultoverlap` figure times 3 moves the plate 3.00 times (within 1 %); the log names
  the copy, or the kit's file when none is handed; a 100 um wire's R within 1 % of 0.110 x 199 squares; a netlist
  the gate's own reader (`calib/gate/strict.py`) takes; a replacement for a file Magic does not read refused with
  no netlist written; a cell with no label refused; a kit or extractor the flow does not take refused (3 cases),
  and an unknown command; the labels read, and a cell that is not there refused; no link and no private directory left behind.

`test_ring.py`: the 14 taps and their clksel; the reachable inputs; the four clksel bits at every tap (14 cases);
ena and rst_n; the measures and the corner; the reduction's counts, the same at every tap; the netlist's sha256;
every load tied to a supply on drain, source and body; no measured figure in `ring.py`'s source; `predict` from the
kept record gives the 14 keys within (0, 1e-6) and the kept values; `predict` refuses another netlist, another
deck (taps 3 and 161), a missing tap (3, 41, 161) and a missing record, writing nothing; each kept tap settled
(two periods within 0.1 %); `kept()` takes t4 - t3; the periods not a straight line in N (more than 0.3 ns off
the best line: a measured fit written as the prediction would be one).

`test_passed.py`: the file's shape; exactly the two records, with results the gate can print, for offered pairs;
each version the flow's own.

`test_compare.py`: `compare.py`'s effective resistance on five networks (a bridge among them) and on three that do
not join; its value reader (13 cases and 4 refused); its reading of SG13G2's stack (the metals' heights, the first
two interfaces, the gap 0.54).

The break harness copies `calib/` to the system's temporary directory, makes one change at a time, runs the tests,
and counts a break caught only if a test fails by its own assertion. 30 breaks: 18 of `flow.py`, 8 of `ring.py`, 2
of `passed.json`, 2 of `compare.py`. The run of 2026-12-15 on aibox: `PX breaks: 30 caught of 30 tried (0 not
applied)`.

## The gate's lists, item by item

"What the gate cannot see":

1. A flow that reads each kind's factor off the copy and computes the figures itself. Not held by a test: it is
   the verifier's to read. What the tests hold: Magic reads the handed copy (`test_log_names_the_copy`,
   `test_plate_moves_with_the_handed_copy`), the netlist is what `to_allowed()` makes of Magic's output (`Allowed`),
   and a flow that scales its values fails (break F15).
2. The file the extractor actually reads. Held for this flow by `test_log_names_the_copy` and
   `test_plate_moves_with_the_handed_copy` (break F9: the copy ignored and the kit's file read is caught), and
   `test_unread_replacement_refused` (F10). The netlist's first line names every file read with its sha256.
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
- The reader's cases: what this flow writes is held card by card (`Allowed`); its netlists start with a comment
  line, never a title card, and keep the extractor's case (the gate folds it).
- A flow that computes the figures itself, and the file the extractor reads: as 1 and 2 above.
- The numbers in `authority.json`: not read by anything here.
- Overflow: the flow writes values as the extractor wrote them; nothing here holds what the gate does with 1e308.
- The gate's own errors: not this parcel's.
- Magic's typical style only: the flow runs `ngspice()` only (`MAGIC_STYLE`), the typical corner only.
- The Metal1 squares have no hand line: not held here either; the plate per area is held to the ITF hand within
  2 % by `test_plate_per_area_against_the_itf`.
- SG13G2's hand plate and field solve rest on one reading of the ITF: this parcel's references rest on the same
  reading (`test_sg13g2_reading` holds it), so they are not independent of it.
- Some of the gate's tests need Linux: so do 14 of these (they skip elsewhere); run in the image, none skips.

## What nothing holds

- That the flow computes nothing itself is a reading of `flow.py`, not a test.
- No test or the gate runs KLayout-PEX against a reference; its figures here are `compare.py`'s only.
- Nothing holds a wire under a plane, a wire between two neighbours at other spacings than the gate's, a via, a
  jog, or any layer but Metal1 and Metal2: the figures above are reports, with errors of 24 to 35 % and up to
  12.5 % that the gate's lines would fail.
- The sky130A references assume a permittivity the kit does not give.
- The ring's periods rest on the design author's extraction and one corner; the gate prints them beside the
  measurement and nothing holds them.
- `passed.json`'s evidence is the writer's word.
- The break harness shows that the 30 changes it makes are caught; a change of another kind may not be.

## The gate's runs

Gate X on aibox, each `OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B calib/gate/check.py --seed N`,
2026-12-15. The draw line and the last line of each:

| seed | the changed-file control's factors (report draw) | last line |
|---|---|---|
| 1 | area 2.29, overlap 3.82, perimeter 3.05, sideoverlap 5.99, sidewall 4.79 | 30 passed, 0 failed, 53 reported; in 82 s / GATE X: PASSED |
| 7 | area 3.76, overlap 4.80, perimeter 2.96, sideoverlap 6.00, sidewall 2.35 | 30 passed, 0 failed, 53 reported; in 79 s / GATE X: PASSED |
| 42 | area 4.80, overlap 2.45, perimeter 3.84, sideoverlap 6.00, sidewall 3.07 | 30 passed, 0 failed, 53 reported; in 82 s / GATE X: PASSED |
| 1215 | area 6.00, overlap 3.84, perimeter 3.07, sideoverlap 4.80, sidewall 2.39 | 30 passed, 0 failed, 53 reported; in 83 s / GATE X: PASSED |
| 31337 | area 4.77, overlap 5.98, perimeter 2.41, sideoverlap 3.81, sidewall 3.03 | 30 passed, 0 failed, 53 reported; in 82 s / GATE X: PASSED |

Two development runs before these, of an earlier state of the flow: seed 102, `GATE X: PASSED` (30 passed, 0
failed, 53 reported; in 72 s); seed 101, a part run (`--only inputs,solve,extract`, 8 passed, 0 failed, 52
reported, no verdict).
