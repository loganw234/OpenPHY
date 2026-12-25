"""Writes the README's figures (SVG) from the tree's own data.

Run from anywhere:  python3 -I -B docs/figures/make.py            writes the figures and SOURCES.md
                    python3 -I -B docs/figures/make.py --check    writes nothing; compares; exits 0 or 1
                    python3 -I -B docs/figures/make.py --sources  prints every cited pair with its line now
Any other argument, or more than one, is refused: one FAIL line and exit 2, before anything is read or written.

Python 3.12, standard library only.  Deterministic: no time, no random number, nothing of the machine.
It reads only files of the tree, by relative path from the tree's root (found from this file's place).

A number or name that a data file holds (spec/rates.json, gates/parcels.json, spec/targets.json,
spec/interface.json, env/kits.json) is read from that file; so are the counts and the lists in each
figure's title and description.  The words a data file cannot give stand in the WORDS table below, each
with the file of the tree it rests on and the words as they stand there; the words of a parcel's own README
that name its work stand in the BUILT table, and those at a README's head on which its gate's pass rests (F1's:
devices split six ways) in the LOUD table, drawn as they stand on that parcel's card once it is merged and also
in BUILT.  Each figure's description, and every text that names a row of
the STATES table, is made of the TX table's words, the cited words (WORDS, BUILT), the data and the counts
the program writes in words, and of no words written elsewhere in the program; no other text a figure draws
repeats a sentence of TX's.  The STATES table says which texts depend on the tree and how each is chosen,
and quotes those texts from TX, never writing them again.

What the check holds, and what it does not.
- Each cited pair (file, words) is looked up in the tree whenever the program runs, every run of white
  space made one space on both sides (so a quotation wrapped over a line end is found).  A pair whose words
  are not in the file stops the program with one FAIL line naming the file and the words.  That holds that
  the words STAND in the file; it does not hold that they still mean what the figure says.  No line number
  is kept anywhere: `--sources` prints the line where each pair stands now.  A string of a data file that a
  figure cites by its value (an id, a name, a looser_line, a list of them, a row of the rates) is cited as
  JSON spells it in the file, taken from the file by JS, JL and JO: the pair then holds that a string of that
  value stands there, under its key where it has one, however the file escapes it.
- Facts that a text rests on and no words of the tree say are TESTED on the tree itself (a file or
  directory exists or does not, a parcel is marked merged or not); such a source is shown as "(tested)" with
  what was tested.
- A text that is the figure's own (a step number of the method figure, and the description of the aim figure
  and of the method figure, each among its other sources) is shown as "(own to the figure)".
- The texts that say what is or is not built are CHOSEN from the tree: a registered parcel is "not there yet"
  (its work file absent, no "merged" mark) or "merged" (its work file a file of the tree, the mark set, and
  words for it in BUILT); the kits' profiles are all absent while the parcel they are due with is not merged
  and all present once it is.  The cell parcels are those with every directory under the directory the
  README's words on them give (cells/), each registered or reserved, in any mix: a registered one whose work
  is not there has its gate in its directory and nothing else; one that BUILT names (F1, F2, F3) may be merged,
  and may not be reserved (the registry must register every parcel BUILT names).  The reserved parcels are sorted into the two
  groups the figures name, each parcel by its own entry, never by its place in the list: a reserved cell parcel
  does not enter the second wave, a parcel of the second wave enters it and has no directory under cells/.
  Each group is held to the README's words (four cell parcels, registered and reserved together; the second
  wave named).  Any other state has no sentence, and check_state stops
  the program with ONE FAIL line that names the state and the texts that depend on it (it does not write
  sentences of its own).  Its stops, all of them, in its order: a registered gate's directory, a kit's
  manifest or a file of the interface missing; a registered gate's directory that is a link; a parcel id
  given twice; a parcel BUILT names that the registry does not register; a merged parcel whose README no
  longer holds the words BUILT cites; a reserved parcel's directory, or anything at its name, in the tree; a
  registered cell parcel with no work file whose directory is a link or holds anything beside its gate; a
  work file, a kit profile file or a reserved directory present in another letter case; a reserved parcel in
  neither group; a reserved parcel with other than one directory; cell parcels other in number than the
  README's words; a second wave other than the parcels the README names; a gate with no control that must
  fail or none that must pass; a gate whose every control that must pass is a stand-in, in other words than
  the figures have; a gate whose every control that must pass is judged at a looser line, in other words than
  the figures have; a work file present that is not a regular file, present and not marked, or
  marked and absent; a parcel merged that BUILT has no words for; the kits' profiles due with another parcel;
  some kit profile files present while that parcel is not merged, or one missing once it is; every parcel
  merged.
- The program's other stops, each one FAIL line too.  On the files: a cited file gone, unreadable or not UTF-8;
  cited words that do not stand in their file (a data file's `about` gone is one: the program cites words of it
  and reads no key `about`); a data file gone, unreadable or not valid JSON; a key gone that the program reads,
  or one that holds no list where it reads a list.  On the rates: a protocol added or dropped; a rate that is
  not N x f_osc / divider, or outside the band or the dividers; two rates in one cell; an alternative not below
  the band.  On a count: one it has no word for.  On the program itself: a colour not written #rrggbb; a text
  too long for its place, or under 14 units; its words on the cell parcels or the second wave no longer giving
  what it takes from them; a STATES key given twice, or a fact of STATES that is not in KINDS; a test of the
  tree that fails past check_state, or is given no kind of KINDS; a row its own check refuses (states_hold);
  a written SVG whose texts are not those drawn.  Whatever else it meets ends in one FAIL line as well (main).
- Each such text names its row of the STATES table, and every test of the tree it rests on has a kind (work,
  reserved, profile, groups, gates, exists, controls); on every run the program holds that each text resting
  on a test names a row of its own figure and that the row's facts take in every such kind, so that a FAIL
  line for a state of that kind names the text.  It holds this in the state it draws, and in no other.
- A text given a width (maxw) is held to it by an estimate (its characters times its size times a mean width
  for its kind, CHAR below): a text over it stops the program.  Where a text lies is not checked.
- --check also: compares each figure and docs/figures/SOURCES.md with what the program would write; holds
  every figure to a list of element names and attribute names (the two lists below, which are what the
  program writes) and to the namespace as its only address; refuses a file in docs/figures/ that the program
  neither writes nor names, passing over a directory named __pycache__ (what Python writes when this file is
  imported without -B).
"""
import bisect
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = "docs/figures"

# ---------------------------------------------------------------------------------------------------
# One look for every figure: defined here once.
W = 760  # viewBox width of every figure
SANS = 'system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif'
MONO = "ui-monospace, SFMono-Regular, Consolas, Menlo, monospace"
INK, MUTED, GROUND = "#1b2733", "#4a5866", "#ffffff"
PANEL, LINE = "#f3f5f8", "#7b8794"
BLUE, BLUE_TINT = "#0b5cad", "#e6f0fa"
AMBER, AMBER_TINT = "#8a4b00", "#fdf3e3"
COLOURS = {"INK": INK, "MUTED": MUTED, "GROUND": GROUND, "PANEL": PANEL, "LINE": LINE, "BLUE": BLUE,
           "BLUE_TINT": BLUE_TINT, "AMBER": AMBER, "AMBER_TINT": AMBER_TINT}
SZ_TITLE, SZ_HEAD, SZ_BODY, SZ_BIG = 22, 16, 14, 20  # no text below 14 in a 760 wide figure (12.9 at 700)
RX, SW = 8, 1.5  # corner radius, line weight
DASH = "7 5"
# The three kinds of card of the parcels figure and of its key: gate and work in the tree; a gate that waits for its
# work; reserved, neither.
CARDS = {"built": {"fill": BLUE_TINT, "stroke": BLUE}, "waits": {"fill": GROUND, "stroke": BLUE},
         "reserved": {"fill": GROUND, "stroke": AMBER, "dashed": True}}
MARGIN = 30
MAX_BYTES = 40000
MIN_CONTRAST = 4.5
CHAR = {"sans": 0.55, "bold": 0.64, "mono": 0.62}  # generous mean widths, used only to check that text fits

# What a figure may hold: the element names and attribute names the program itself writes (Fig below).
ELEMENTS = {"svg", "title", "desc", "rect", "line", "polygon", "text"}
ATTRIBUTES = {"xmlns", "viewBox", "width", "height", "role", "aria-labelledby", "font-family", "id", "x", "y", "rx",
              "fill", "stroke", "stroke-width", "stroke-dasharray", "x1", "y1", "x2", "y2", "points", "font-size",
              "text-anchor", "font-weight"}
NAMESPACE = "http://www.w3.org/2000/svg"
FIGURE_FILES = ["fig-aim.svg", "fig-rates.svg", "fig-parcels.svg", "fig-method.svg"]
OTHER_FILES = ["SOURCES.md", "README.md", "make.py"]  # the program writes SOURCES.md; it names the other two
PASSED_OVER = "__pycache__"  # a directory of this name in docs/figures/ is not a stray file (Python writes it)
SECOND = "second wave"       # the registry's `enters` of the parcels the parcels figure draws as the second wave
ARGUMENTS = ["--check", "--sources"]   # the program's arguments, one at a time; any other is refused (main)

# ---------------------------------------------------------------------------------------------------
# The words the figures use that no data file gives: (file, the words as they stand in that file).  Each is
# true of the tree in every state the program draws (none says which parcel's work is in the tree): the words
# that do are a parcel's own README's (BUILT, below), cited only when that parcel is merged.
WORDS = {
    "aim_above": ("README.md", "with adapters for other protocols placed above one shared lane"),
    "aim_gen": ("README.md", "OpenPHY is meant to become an open-source serial PHY, built as a generator: a designer "
                             "gives it a process kit and it gives back a lane"),
    "aim_first": ("README.md", "It aims first at PCI Express Gen2 (5 Gb/s) on open process kits"),
    "aim_lane": ("README.md", "a unified SerDes aiming to allow different adapters"),
    "aim_kit_open": ("README.md", "The first kit for silicon is not decided"),
    "aim_nocircuit": ("PLAN.md", "No circuit exists yet, so no design source is quoted."),
    "aim_kits_in": ("README.md", "the three open kits in it"),
    "aim_one_per": ("docs/interface.md", "one per protocol"),
    "aim_bits": ("docs/interface.md", "The lane does not know what the bits mean."),
    "aim_iface": ("docs/interface.md", "# The lane's interface"),
    "aim_profile": ("PLAN.md", "a profile of numbers"),
    "aim_profile_tool": ("README.md", "layer and device files and writes its process profile"),
    "aim_skeleton": ("PLAN.md", "Round 1's adapter skeleton tests the first coding layer only; the full test is each "
                                "adapter as it is written."),
    "rate_formula": ("spec/rates.json", "Line rate = N x f_osc / divider"),
    "rate_plan": ("spec/rates.json", "The ten line rates of the first range"),
    "rate_alt": ("spec/rates.json", "It is outside the band below and is reported, not adopted."),
    "par_reg": ("README.md", "each written before the work it judges"),
    "par_notrun": ("gates/run", "not run: the parcel's work (%s) does not exist yet"),
    "par_runon": ("gates/run", "before it was run on the parcel's work"),
    "par_mark": ("gates/parcels.json", "when the lead merges its work; from then on its work must exist"),
    "par_cells": ("README.md", "the four cell parcels (`cells/`: the ring oscillator, the sampler, the output stage, "
                               "the phase rotator and dividers)"),
    "no_lane": ("README.md", "No lane of this PHY exists"),
    "no_adapter": ("README.md", "No adapter for a protocol is written"),
    "cell_schem": ("README.md", "The four cell gates judge a schematic, with no layout"),
    "x_not_ours": ("README.md", "which is no oscillator of this PHY"),
    "r_not_ours": ("README.md", "none of them a circuit of this PHY"),
    "ref_sets": ("README.md", "a set of reference circuits, simple circuits and devices with published figures"),
    "par_start": ("README.md", "start when A's SG13G2 profile has passed its seam test"),
    "par_second": ("README.md", "then a second wave, the layout route and the planner"),
    "par_dirs": ("gates/parcels.json", "A parcel is 'registered' once its gate exists; before that its directories "
                                       "are only reserved"),
    "par_x_gate": ("README.md", "reports a gf180mcu ring oscillator predicted from its public extracted netlist"),
    "me_title": ("README.md", "How the work is done"),
    "me_say": ("PLAN.md", "No claim rests on an agent's say-so."),
    "me_sec8": ("PLAN.md", "## 8. How a round is held"),
    "me_gate1": ("README.md", "Each parcel's gate is the lead's"),
    "me_stub": ("README.md", "is run against stubs, one or more that must fail and one or more that must pass, before the "
                             "parcel starts"),
    "stand_run": ("gates/run", "WARNING: STAND-IN, NOT A CIRCUIT"),
    "stand_ideal": ("gates/parcels.json", "An interpolator of ideal elements"),
    "stand_line": ("gates/parcels.json", "judged at a looser line"),
    "looser_run": ("gates/run", "WARNING: LOOSER LINE, NOT THE PASS LINE"),
    "me_writer": ("PLAN.md", "The parcel builds what must pass the gate; it may add tests and may not change the gate"),
    "me_brief": ("PLAN.md", "the briefs list the files"),
    "me_ver_head": ("README.md", "Verifiers told to refute, on copies with planted errors."),
    "me_ver1": ("README.md", "A verifier is given claims and files, not conclusions"),
    "me_ver_plan": ("PLAN.md", "A verifier is given claims and files, not conclusions, and is told to refute"),
    "me_ver_key": ("README.md", "the lead alters lines in what it hands over, writes the key first, and discloses it "
                                "after the verifier reports"),
    "me_merge": ("PLAN.md", "Each merge goes through a staging branch, with the full suite run at the staging commit "
                            "before main moves"),
    "me_seam": ("PLAN.md", "Any later change to a file under `spec/` or to a gate is a seam commit and goes past a "
                           "verifier too."),
    "me_one": ("README.md", "python -I gates/run"),
    "me_one1": ("README.md", "It fails by name if the tree and the registry disagree"),
    "me_one2": ("README.md", "if any file of a gate (code or data) has changed without the registry changing"),
    "me_one3": ("README.md", "if a registered parcel's gate does not pass"),
}

# The words of a merged parcel's own README, at its head, on which its gate's pass rests, which the README says
# loudly and the figures say on its card in the same words: (file, words).  F1's: its pass rests on devices split
# six ways (the owner's ruling of 2026-12-24, "Accept, loudly").  They are also in BUILT, so that a merged parcel
# whose README no longer holds them stops the program.
LOUD = {
    "F1": [("cells/ring/README.md", "Gate F1 passes with check 4 on devices split six ways (each transistor six "
                                    "instances, each resistor two)."),
           ("cells/ring/README.md", "With every device one instance, check 4 is not decided at 1.62 GHz (run a01, a "
                                    "one-instance copy of commit bc31132: upper bound 0.00781 against 0.0075, at 50 "
                                    "seeds).")],
}

# The parcels whose merged work the figures can name, each in the words of its own README (or of the plan's
# row for it): (file, words).  These are cited only when the parcel is merged.  A registered parcel that is not
# here (F4) and whose work file is in the tree, or that is marked merged, has no sentence: the program stops.
BUILT = {
    "M": [("model/README.md", "`model/loop.py` is a time-step model of the lane's receive clock recovery"),
          ("model/README.md", "`model/link/` holds the pieces around the loop")],
    "A": [("tools/profile/README.md", "# tools/profile: the process profile tool (parcel A)"),
          ("tools/profile/README.md", "`write_profile.py KIT OUT.json`, the command that writes a kit's profile"),
          ("tools/profile/README.md", "`profiles/<kit>.json` at the root of the tree is what it wrote, byte for byte.")],
    "D": [("rtl/README.md", "# Parcel D: the adapter skeleton (8b/10b, comma aligner, pattern generator and checker)"),
          ("rtl/README.md", "Plain Verilog-2001")],
    "X": [("calib/README.md", "# Parcel X: the extraction flow, and the ring's prediction"),
          ("calib/README.md", "`calib/flow.py`, three commands"),
          ("calib/README.md", "`calib/ring.py predict <out.json>` writes the period at each of the 14 measured taps."),
          ("calib/README.md", "1. The circuit: the design's published extraction of the whole tile,"),
          ("calib/README.md", "(its author's Magic extraction of the tile's GDS"),
          ("calib/README.md", "(the project's SPICE runner), kit gf180mcuD"),
          ("calib/README.md", "This parcel did not extract the ring itself: no gf180mcu extraction is offered by the flow.")],
    "R": [("reference/README.md", "# Parcel R: the generator of the reference circuits"),
          ("reference/README.md", "`reference/generator.py` takes the request of gate R and writes the circuits it asks "
                                  "for: the members of `spec/reference.json` that the file gives to R, and devices of any "
                                  "size of the three kits.")],
    "F1": [("cells/ring/README.md", "# cells/ring: the ring (parcel F1)"),
           ("cells/ring/README.md", "`generate.py` writes the stage of a four-stage differential ring with eight phases, "
                                    "and a prediction of its frequency."),
           ("cells/ring/README.md", "Everything below is on schematic")] + LOUD["F1"],
    "F2": [("cells/sampler/README.md", "# Parcel F2: the sampler"),
           ("cells/sampler/README.md", "The sampler is the clocked comparator of the receiver's data path"),
           ("cells/sampler/README.md", "the generator the gate runs: `sampler.spice` and `sampler.json` for a profile")],
    "F3": [("cells/txstage/README.md", "# cells/txstage: the output stage (parcel F3)"),
           ("cells/txstage/README.md", "The generator writes the transmitter's last stage: the 4-to-1 multiplexer, its "
                                       "predrivers and the driver into 50 ohm, with the de-emphasis, from a process kit's "
                                       "profile.")],
}
STAND_WORDS = (WORDS["stand_ideal"][1], WORDS["stand_line"][1])   # what the figures say of a gate that has only stand-ins
LOOSER_WORDS = (WORDS["stand_line"][1],)   # what each looser_line must say of a gate the figures warn of at a looser line
PROFILE_PARCEL = "A"   # the parcel whose words the aim figure's profile texts use; the registry must agree

# The program's own words of each figure's description and of every text that names a row of STATES: they stand
# here and in no other string of the program's figures, are drawn from here, and are quoted from here by the
# STATES table below.  The descriptions stand here whole.  {name} is filled in when the text is drawn: a count in
# words, cited words, or a list of parcels the program makes from the data files.
TX = {
    "aim_desc": ("Diagram of OpenPHY's aim. A row of {adapters} sits on a written-down interface, which sits on one "
                 "shared lane. A process kit goes into a process profile and then a generator, which gives back the "
                 "lane. {solid}; dashed outlines mark the aim, which is not built."),
    "aim_desc_solid": "Solid outlines mark what exists today ({exists})",
    "aim_desc_exists": "the interface and the {kits}",
    "aim_desc_exists_a": "the interface, the {kits} and a process profile for each",
    "aim_desc_tool": "Parcel {parcel}'s tool that writes a kit's process profile is in the tree.",
    "aim_desc_skeleton": "No adapter is built: parcel D's Verilog is the adapter skeleton.",
    "aim_desc_reference": "No generator of a lane is built: parcel R's makes reference circuits.",
    "aim_legend_today": "exists today",
    "aim_legend_aim": "the aim: not built",
    "aim_adapters": "Adapters, one per protocol (aim)",
    "aim_iface_head": "The lane's interface, written down",
    "aim_profile_head": "Process profile",
    "aim_lane_head": "One shared lane, a unified SerDes (aim)",
    "aim_gen_note": "(aim)",
    "aim_profile_each": "one for each kit",
    "aim_tool": "The tool that writes a kit's process profile is in the tree: tools/profile/ (parcel A).",
    "aim_reference": "No generator of a lane is built: parcel R's (reference/) makes reference circuits.",
    "aim_nocircuit": "No circuit of the PHY exists yet.",
    "aim_noadapter": "No adapter of the PHY is built yet.",
    "aim_skeleton_1": "No adapter is built: parcel D's Verilog (rtl/) is the adapter skeleton,",
    "aim_skeleton_2": "8b/10b coding, comma alignment, a pattern generator and checker.",
    "rates_desc": ("Grid of the {rates} of the plan's first range. Each row is one oscillator frequency and each column "
                   "one divider; a cell shows the line rate and the protocols that use it. {oscs} between {low} and "
                   "{high} gigahertz give all {all}, with N = {n}. It is the plan; {plan}."),
    "rates_desc_plan": "no oscillator or divider of this PHY is built yet",
    "rates_desc_plan_f1": "no divider of this PHY is built yet, and parcel F1's ring is a schematic, with no layout",
    "rates_sub": "{formula}, with N = {n}. {plan}",
    "rates_sub_plan": "The plan: no oscillator of this PHY is built.",
    "rates_sub_plan_f1": "The plan: no divider of this PHY is built.",
    "rates_nocircuit": "No circuit of the PHY exists yet.",
    "rates_nocell": "No oscillator, divider or other cell of the lane is built yet.",
    "rates_cells": "Merged, as schematics with no layout: the work of {cells}.",
    "rates_cells_nodiv": "No divider of this PHY is built yet.",
    "rates_cells_noosc": "No oscillator or divider of this PHY is built yet.",
    "par_desc": ("Cards for the parcels of gates/parcels.json. {registered}, {ids}, {have} a gate written and "
                 "registered; {works}. {reserved} are only reserved: a name and a directory, nothing more."),
    "par_desc_has": "has",
    "par_desc_have": "each have",
    "par_works_none": "the work of each is not there yet",
    "par_works_some": ("the work of {merged} is in the tree and marked merged, and the work of {not yet} is not there "
                       "yet"),
    "par_sub": "Every registered gate is written; no parcel's work is in the tree yet.",
    "par_sub_some": "Work merged: {merged}. Gate written, work not there yet: {not yet}.",
    "par_key_built": "gate and work in the tree",
    "par_key_waits": "gate only, its work awaited",
    "par_key_reserved": "reserved: neither",
    "par_built_head": "Registered: the gate and its parcel's work are in the tree",
    "par_waits_head": "Registered: the gate is written and waits for its parcel's work",
    "par_status_written": "written, registered",
    "par_status_notyet": "not there yet",
    "par_status_merged": "in the tree, merged",
    "par_x_ring_1": "X's ring is another design's ring oscillator, on gf180mcu; no oscillator of this PHY.",
    "par_x_ring_2": "Its periods are predicted from that design's published extraction; X did not extract it.",
    "par_x_desc": ("Parcel X's ring is another design's ring oscillator, on gf180mcu, and no oscillator of this PHY: its "
                   "periods are predicted from that design's published extraction, which X did not extract."),
    "par_reference": "R's circuits are reference circuits with published figures; none is a circuit of this PHY.",
    "par_reference_desc": ("Parcel R's circuits are reference circuits with published figures, and none is a circuit of "
                           "this PHY."),
    "par_cell_F1": "F1's generator writes the stage of a four-stage differential ring with eight phases.",
    "par_cell_F2": "F2's sampler is the clocked comparator of the receiver's data path.",
    "par_cell_F3": ("F3's generator writes the transmitter's last stage: the 4-to-1 multiplexer, its predrivers and the "
                    "driver into 50 ohm."),
    "par_cells_schem": "Each cell is a schematic, with no layout.",
    "stand_warn": "WARNING: STAND-IN, NOT A CIRCUIT",
    "stand_card": "Only an interpolator of ideal elements has passed this gate, at a looser line.",
    "stand_gate": "Only an interpolator of ideal elements has passed gate {id}, at a looser line.",
    "looser_warn": "WARNING: LOOSER LINE, NOT THE PASS LINE",
    "looser_card": "Its gate's control that must pass is {line}.",
    "looser_card_some": "One of its gate's controls that must pass is {line}.",
    "looser_gate": "Gate {id}'s control that must pass is {line}.",
    "looser_gate_some": "One of gate {id}'s controls that must pass is {line}.",
    "par_reserved_head": "Reserved, the cell parcels: a name and a directory only",
    "par_start": "By the plan, the cell parcels start when A's SG13G2 profile has passed its seam test.",
    "par_second_head": "Reserved, the second wave",
    "par_noreserved_gate": "A reserved parcel has no gate yet:",
    "par_noreserved_dirs": "its directories are only reserved.",
    "me_desc": ("{steps}: the lead writes a gate before the work; the parcel builds what must pass it and may not change "
                "it; a verifier told to refute checks copies with planted errors; the work is merged through a staging "
                "branch; the one command, python -I gates/run, checks the tree against its registry and every "
                "registered gate."),
    "me_stubs": "and run against stubs: one or more must fail, one or more must pass.",
    "me_today": "Today every registered gate is reported as not run: no parcel's work exists yet.",
    "me_today_one": "Today reported as not run, the work not there yet: gate {not yet}.",
    "me_today_some": "Today reported as not run, the work not there yet: gates {not yet}.",
    "me_run_one": "Today run on its parcel's work, in the tree: gate {merged}.",
    "me_run_some": "Today run on their parcels' work, in the tree: gates {merged}.",
}

# Every text whose truth depends on what is in the tree: (key, figure, the text, the sentences it can take and in
# which state, the test that chooses or holds it, the facts it depends on).  Written into SOURCES.md; the facts
# name the texts a FAIL line lists.  {merged} and {not yet} are the registered parcels in that state, in the
# registry's order; {kits} is the count of the kits of env/kits.json in words, filled in when SOURCES.md is
# written.  Every drawn sentence of TX's that a row quotes is quoted from TX, never written here again.  A state
# with no sentence is any state the fourth column does not name: the program stops.
# Each text drawn names its row by the key (Fig.text's `row`), and on every run each text that rests on a test of
# the tree must name a row of its own figure whose facts take in the kind of every such test (states_hold).
# The kinds: work (a registered parcel's work file and mark), reserved (a reserved parcel's directories), profile
# (the kits' profile files), groups (the cell parcels and the second wave), gates (a registered gate's directory),
# exists (the interface's two files and the kits' manifests), controls (each gate's controls in the registry).
STATES = [
    ("aim-desc", "fig-aim.svg", "description: what the solid outlines mark",
     "A not merged: '%s'. A merged: '(%s)', and the sentence '%s'. R merged: the sentence '%s'. D merged: the sentence "
     "'%s'. The states of the other parcels add nothing (the figure draws none of their work)"
     % (TX["aim_desc_solid"].format(exists=TX["aim_desc_exists"]), TX["aim_desc_exists_a"],
        TX["aim_desc_tool"].format(parcel=PROFILE_PARCEL), TX["aim_desc_reference"], TX["aim_desc_skeleton"]),
     "the interface's two files and each kit's manifest exist; A merged, R merged, D merged (as in the rows below)",
     {"work", "profile", "exists"}),
    ("aim-today", "fig-aim.svg", "legend `%s`" % TX["aim_legend_today"], "one sentence in every state",
     "held by: the interface's two files and each kit's manifest exist; A merged: also as for the process profile "
     "box", {"exists", "work", "profile"}),
    ("aim-legend-aim", "fig-aim.svg", "legend `%s`" % TX["aim_legend_aim"], "one sentence in every state",
     "held by: no reserved parcel's directory in the tree, the work file of each registered parcel that is not "
     "merged absent, and nothing but its gate in the directory of a registered cell parcel; none merged: the one test "
     "that no work file, no reserved directory, no kit profile file and no mark is in the tree, and the same of the "
     "cell parcels", {"work", "reserved", "profile"}),
    ("aim-adapters", "fig-aim.svg", "`%s`" % TX["aim_adapters"], "one sentence in every state",
     "D merged: held by PLAN.md D3's words on the adapter skeleton and rtl/README.md's heading, not by a test (no file "
     "of the tree is named for an adapter); D not merged: also by the test that D's work file is absent", {"work"}),
    ("aim-iface", "fig-aim.svg", "`%s`" % TX["aim_iface_head"], "one sentence in every state",
     "spec/interface.json and docs/interface.md exist", {"exists"}),
    ("aim-lane", "fig-aim.svg", "`%s`" % TX["aim_lane_head"], "one sentence in every state",
     "not tested: no file of the tree is named for the lane", set()),
    ("aim-kits", "fig-aim.svg", "each kit's box (solid: it exists today)", "one sentence each in every state",
     "the kit's manifest of env/kits.json exists", {"exists"}),
    ("aim-profile", "fig-aim.svg", "the process profile box: its outline and texts",
     "A not merged: dashed, '%s', '%s'. A merged: solid, the same two and '%s'"
     % (TX["aim_profile_head"], WORDS["aim_profile"][1], TX["aim_profile_each"]),
     "A merged: A's work file is a file of the tree, A is marked merged, and every kit's profile file of env/kits.json "
     "is a file of the tree; A not merged: A's work file absent, no mark, no kit's profile file", {"work", "profile"}),
    ("aim-gen", "fig-aim.svg", "the generator's `%s`" % TX["aim_gen_note"], "one sentence in every state",
     "R merged: held by reference/README.md's words on what parcel R's generator writes (BUILT: the reference circuits "
     "gate R asks for), not by a test (no file of the tree is named for the lane's generator); R not merged: also by "
     "the test that R's work file is absent; each cell parcel merged (F1, F2, F3): also its work file and mark, and its "
     "README's words on what its generator writes, one cell (BUILT)", {"work"}),
    ("aim-reference", "fig-aim.svg", "the note on parcel R's generator", "R merged: '%s'; R not merged: no such text"
     % TX["aim_reference"], "R merged: R's work file is a file of the tree and R is marked merged", {"work"}),
    ("aim-tool", "fig-aim.svg", "the note on the tool", "A merged: '%s'; A not merged: no such text" % TX["aim_tool"],
     "A merged, as above", {"work", "profile"}),
    ("aim-note", "fig-aim.svg", "the note on circuits and adapters",
     "D not merged and no cell parcel merged: '%s'. D not merged and a cell parcel merged (F1, F2 or F3): '%s'. D "
     "merged: '%s' and '%s'"
     % (TX["aim_nocircuit"], TX["aim_noadapter"], TX["aim_skeleton_1"], TX["aim_skeleton_2"]),
     "D merged: D's work file is a file of the tree and D is marked merged (X's state and the cell parcels' add "
     "nothing: the note is on adapters, not on circuits); D not merged and a cell parcel merged: D's work file absent "
     "and no mark, and README.md's words that no adapter for a protocol is written; D not merged and no cell parcel "
     "merged: its work file absent and no mark (with no reserved directory, and no "
     "work file of a parcel that is not merged, and nothing but its gate in the directory of a registered cell parcel; "
     "none merged: and no kit profile file), and, X merged, X's work file "
     "and mark too, and calib/README.md's words that the ring is another design's published extraction, which the "
     "parcel did not extract (BUILT), and, R merged, R's work file and mark, and the words on its circuits (BUILT, and "
     "README.md's on the reference circuits)", {"work", "reserved", "profile"}),
    ("rates-desc", "fig-rates.svg", "the plan in the description and in the subtitle",
     "F1 not merged: the description's '%s', and the subtitle `%s`. F1 merged: '%s', and `%s`"
     % (TX["rates_desc_plan"], TX["rates_sub_plan"], TX["rates_desc_plan_f1"], TX["rates_sub_plan_f1"]),
     "held by: no reserved parcel's directory in the tree, the work file of each registered parcel that is not merged "
     "absent, and nothing but its gate in the directory of a registered cell parcel with no work (cells/rotator/, and "
     "cells/ring/ while F1 is not merged, are held by the one or the other), and README.md's words naming the four "
     "cell parcels, the ring oscillator and the phase rotator and dividers among them, and that no lane of this PHY "
     "exists; X merged: also X's work file and mark, and "
     "calib/README.md's words on the ring (BUILT): another design's published extraction, which the parcel did not "
     "extract; R merged: also R's work file and mark, and the words on its circuits (BUILT, and README.md's on the "
     "reference circuits); each cell parcel merged: also its work file and mark and its README's words on its work "
     "(BUILT), and README.md's that the four cell gates judge a schematic, with no layout", {"work", "reserved"}),
    ("rates-note", "fig-rates.svg", "the note under the grid",
     "no cell parcel merged: D not merged, '%s'; D merged, '%s'. A cell parcel merged (F1, F2 or F3), whatever D: "
     "'%s', the merged cell parcels in place of {cells}, and then, F1 merged, '%s', or, F1 not merged, '%s', each over "
     "as many lines as it takes"
     % (TX["rates_nocircuit"], TX["rates_nocell"], TX["rates_cells"], TX["rates_cells_nodiv"], TX["rates_cells_noosc"]),
     "D merged, as for the aim figure's note; each sentence also held by no reserved directory and nothing but its "
     "gate in the directory of a registered cell parcel with no work; X merged, R merged: also by the words on X's ring "
     "and on R's circuits, as above; a cell parcel merged: as for the plan in the description, above", {"work",
                                                                                                         "reserved"}),
    ("par-desc", "fig-parcels.svg", "description: the parcels, their gates and their work, and the reserved groups",
     "none merged: '%s'. Some merged: '%s'. X merged: and the sentence '%s'. R merged: and the sentence '%s'. Each cell "
     "parcel merged: and its sentence, '%s', '%s' or '%s' as it is F1, F2 or F3, F1's followed by its README's words "
     "'%s' and '%s' (LOUD), and after the last, '%s'. For each "
     "gate whose every control that must pass is a stand-in: and '%s: %s'. For each control that must pass of a gate "
     "whose every such control is judged at a looser line: and '%s: %s' (of a gate with more than one, '%s: %s'), the "
     "registry's looser_line in place of {line}. The counts of the two reserved groups as "
     "the registry sorts them, the cell parcels named only when one or more are reserved"
     % (TX["par_works_none"], TX["par_works_some"], TX["par_x_desc"], TX["par_reference_desc"], TX["par_cell_F1"],
        TX["par_cell_F2"], TX["par_cell_F3"], LOUD["F1"][0][1], LOUD["F1"][1][1], TX["par_cells_schem"],
        TX["stand_warn"], TX["stand_gate"], TX["looser_warn"], TX["looser_gate"], TX["looser_warn"],
        TX["looser_gate_some"]),
     "each registered parcel's state (merged or not there yet); every registered gate's directory present; no "
     "reserved parcel's directory in the tree; the reserved parcels' two groups; X's sentence, R's, the cell parcels', "
     "F1's words, the stand-in's and the looser line's as for their notes, below", {"work", "gates", "reserved",
                                                                                    "groups", "controls"}),
    ("par-x", "fig-parcels.svg", "the note on parcel X's ring, under the cards of the merged parcels",
     "X merged: '%s' and '%s'. X not merged: no such text" % (TX["par_x_ring_1"], TX["par_x_ring_2"]),
     "X merged: X's work file is a file of the tree and X is marked merged; held by calib/README.md's words on the "
     "ring (BUILT: the design's published extraction, its author's, on gf180mcuD, which the parcel did not extract), "
     "README.md's on gate X's ring (a gf180mcu ring oscillator) and that it is no oscillator of this PHY, and the tests "
     "that no reserved parcel's directory is in the tree and no registered cell parcel's with no work holds anything "
     "but its gate", {"work", "reserved"}),
    ("par-reference", "fig-parcels.svg", "the note on parcel R's circuits, under the cards of the merged parcels",
     "R merged: '%s'. R not merged: no such text" % TX["par_reference"],
     "R merged: R's work file is a file of the tree and R is marked merged; held by reference/README.md's words (BUILT), "
     "README.md's on the reference circuits and that none of them is a circuit of this PHY, and the two tests of the "
     "row above", {"work", "reserved"}),
    ("par-cells", "fig-parcels.svg", "the notes on the merged cell parcels' work, under their cards",
     "each cell parcel merged: '%s', '%s' or '%s' as it is F1, F2 or F3, over as many lines as it takes, and after "
     "the last, '%s'. No cell parcel merged: no such text"
     % (TX["par_cell_F1"], TX["par_cell_F2"], TX["par_cell_F3"], TX["par_cells_schem"]),
     "that parcel's work file is a file of the tree and the registry marks it merged; its README's words on its work "
     "(BUILT); the last also README.md's words that the four cell gates judge a schematic, with no layout, and F1's "
     "README's that it is on schematic", {"work"}),
    ("par-loud", "fig-parcels.svg", "on the card of a merged parcel whose README says loudly, at its head, on what its "
     "gate's pass rests (LOUD: F1), above any warning",
     "F1 merged: its README's words, '%s' and '%s', over as many lines as they take. Any other parcel, or F1 not "
     "merged: no such text" % (LOUD["F1"][0][1], LOUD["F1"][1][1]),
     "F1's work file is a file of the tree and the registry marks it merged; the words stand in its README (BUILT)",
     {"work"}),
    ("par-sub", "fig-parcels.svg", "subtitle", "none merged: '%s'. Some merged: '%s'" % (TX["par_sub"], TX["par_sub_some"]),
     "each registered parcel's state, and every registered gate's directory present", {"work", "gates"}),
    ("par-built", "fig-parcels.svg", "key `%s` and the heading `%s`" % (TX["par_key_built"], TX["par_built_head"]),
     "some merged: one sentence each, over the cards of the merged parcels. None merged: no such text",
     "every registered gate's directory present; each merged parcel's work file a file of the tree, and its mark",
     {"gates", "work"}),
    ("par-waits", "fig-parcels.svg", "key `%s` and the heading `%s`" % (TX["par_key_waits"], TX["par_waits_head"]),
     "one sentence each in every state, over the cards of the parcels not merged",
     "every registered gate's directory present; the work file of each registered parcel that is not merged absent",
     {"gates", "work"}),
    ("par-key-reserved", "fig-parcels.svg", "key `%s`" % TX["par_key_reserved"], "one sentence in every state",
     "no reserved parcel's directory in the tree", {"reserved"}),
    ("par-written", "fig-parcels.svg", "each registered parcel's card: `%s`" % TX["par_status_written"],
     "one sentence in every state", "every registered gate's directory present", {"gates"}),
    ("par-card", "fig-parcels.svg", "each registered parcel's card: the square and the words beside its work file",
     "not there yet: dashed square, '%s'. Merged: solid square, '%s'" % (TX["par_status_notyet"],
                                                                         TX["par_status_merged"]),
     "that parcel's state", {"work"}),
    ("par-stand", "fig-parcels.svg", "on the card of a gate whose every control that must pass is a stand-in",
     "such a gate: '%s' and '%s'. Any other gate: no such text" % (TX["stand_warn"], TX["stand_card"]),
     "every control of that gate that must pass has a stand_in in gates/parcels.json, and each says '%s' and '%s'"
     % STAND_WORDS, {"controls"}),
    ("par-looser", "fig-parcels.svg", "on the card of a gate whose every control that must pass is judged at a looser "
     "line, below the stand-in's warning where there is one",
     "such a gate: '%s' and, for each such control, '%s' (of a gate with more than one, '%s'), the registry's "
     "looser_line in place of {line}, over as many lines as it takes. Any other gate: no such text"
     % (TX["looser_warn"], TX["looser_card"], TX["looser_card_some"]),
     "every control of that gate that must pass has a looser_line in gates/parcels.json, and each says '%s'"
     % LOOSER_WORDS, {"controls"}),
    ("par-reserved", "fig-parcels.svg", "`%s`, `%s` `%s`" % (TX["par_reserved_head"], TX["par_noreserved_gate"],
                                                             TX["par_noreserved_dirs"]),
     "the heading: only when one or more cell parcels are reserved; the other two: one sentence in every state",
     "no reserved parcel's directory in the tree; the heading: the reserved parcels' two groups",
     {"reserved", "groups"}),
    ("par-start", "fig-parcels.svg", "`%s`" % TX["par_start"],
     "one sentence in every state: under the heading of the gates that wait when one or more cell parcels are "
     "registered, else under that of the reserved cell parcels",
     "the README's four cell parcels, registered and reserved together", {"groups"}),
    ("par-second", "fig-parcels.svg", "`%s`" % TX["par_second_head"], "one sentence in every state",
     "the reserved parcels' two groups (the second wave the README names)", {"groups"}),
    ("me-stubs", "fig-method.svg", "`%s`" % TX["me_stubs"],
     "one sentence in every state", "each registered gate of gates/parcels.json has one or more controls that must "
     "fail and one or more that must pass", {"controls"}),
    ("me-stand", "fig-method.svg", "the stand-in's warning in the first step's box",
     "one or more gates whose every control that must pass is a stand-in: '%s' and, for each, '%s'. None: no such text"
     % (TX["stand_warn"], TX["stand_gate"]),
     "every control of that gate that must pass has a stand_in in gates/parcels.json, and each says '%s' and '%s'"
     % STAND_WORDS, {"controls"}),
    ("me-looser", "fig-method.svg", "the looser line's warning in the first step's box, below the stand-in's where "
     "there is one",
     "one or more gates whose every control that must pass is judged at a looser line: '%s' and, for each such "
     "control, '%s' (of a gate with more than one, '%s'), the registry's looser_line in place of {line}, over as "
     "many lines as it takes. None: no such text" % (TX["looser_warn"], TX["looser_gate"], TX["looser_gate_some"]),
     "every control of that gate that must pass has a looser_line in gates/parcels.json, and each says '%s'"
     % LOOSER_WORDS, {"controls"}),
    ("me-desc", "fig-method.svg", "description: its warnings",
     "for each gate whose every control that must pass is a stand-in: '%s: %s'; for each control that must pass of a "
     "gate whose every such control is judged at a looser line: '%s: %s' (of a gate with more than one, '%s: %s'), "
     "the registry's looser_line in place of {line}. Neither: no such sentence"
     % (TX["stand_warn"], TX["stand_gate"], TX["looser_warn"], TX["looser_gate"], TX["looser_warn"],
        TX["looser_gate_some"]),
     "as for the two warnings in the first step's box (me-stand, me-looser)", {"controls"}),
    ("me-today", "fig-method.svg", "the line under the steps",
     "none merged: '%s'. Some merged: '%s' (or, for one, '%s'), and '%s' (or, for one, '%s'), each over as many lines "
     "as it takes" % (TX["me_today"], TX["me_today_some"], TX["me_today_one"], TX["me_run_some"], TX["me_run_one"]),
     "each registered parcel's state", {"work"}),
]
KINDS = {"work", "reserved", "profile", "groups", "gates", "exists", "controls"}

_files = {}


def fail(msg):
    raise SystemExit("FAIL  " + msg)


def normed(path):
    """The file's text with every run of white space made one space, and the line each character came from."""
    if path not in _files:
        try:
            with open(os.path.join(ROOT, path), "r", encoding="utf-8", newline="") as f:
                raw = f.read()
        except OSError:
            fail("a file the figures cite is missing or unreadable: %s" % path)
        except UnicodeDecodeError:
            fail("a file the figures cite is not UTF-8: %s" % path)
        text, lines, line, prev_space = [], [], 1, True
        for ch in raw:
            if ch.isspace():
                if not prev_space:
                    text.append(" ")
                    lines.append(line)
                prev_space = True
            else:
                text.append(ch)
                lines.append(line)
                prev_space = False
            if ch == "\n":
                line += 1
        _files[path] = ("".join(text), lines)
    return _files[path]


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def S(path, words):
    """A source: the words (white space made one space on both sides) must stand in the file, or the program stops."""
    words = norm(words)
    if words not in normed(path)[0]:
        fail("the tree does not bear out a word of a figure: %s does not hold %r" % (path, words))
    return (path, words)


TKINDS = {}   # what a test tested -> the kinds of fact it is (STATES' facts); read by states_hold


def T(what, ok, kinds):
    """A source that is a test of the tree itself: what was tested, and the kinds of fact it is (KINDS); the program
    stops if the test fails."""
    if not ok:
        fail("a test of the tree that a figure rests on fails: %s" % what)
    if not kinds or not set(kinds) <= KINDS:
        fail("make.py gives a test of the tree no kind, or one that is not in KINDS: %s %r" % (what, kinds))
    TKINDS.setdefault(what, set()).update(kinds)
    return ("(tested)", what)


def OWN(what):
    """A text that is the figure's own and that no words of the tree say."""
    return ("(own to the figure)", what)


def W_(key):
    return S(*WORDS[key])


def B_(pid):
    """The words of parcel pid's own README that name its work (BUILT); only for a merged parcel."""
    return [S(path, words) for path, words in BUILT[pid]]


def J(path, needle):
    """A source in a data file: the needle must stand in the file."""
    return S(path, needle)


LITERAL = re.compile(r'"(?:[^"\\]|\\.)*"')    # one JSON string, its escapes whole
_literals = {}


def literals(path):
    """The JSON strings of a data file in its order, each as (start, end, value) in the text normed gives: read from
    the start, so that none is taken to begin inside another (outside a string, JSON has no quotation mark)."""
    if path not in _literals:
        out = []
        for m in LITERAL.finditer(normed(path)[0]):
            try:
                value = json.loads(m.group(0))
            except ValueError:
                value = None
            out.append((m.start(), m.end(), value))
        _literals[path] = out
    return _literals[path]


def JS(path, key, value):
    """A source in a data file that is one string value, under the key (or, with key None, anywhere): the needle is
    taken from the file as JSON spells it there, an escaped quotation mark or backslash and a letter written as
    \\uXXXX among them, so the program does not lean on how the file writes the value.  Where no such string stands
    (white space made one space on both sides), the plain spelling is cited, and S stops the program on it."""
    text, lits, want = normed(path)[0], literals(path), norm(str(value))
    for i, (a, b, v) in enumerate(lits):
        if not isinstance(v, str) or norm(v) != want:
            continue
        if key is None:
            return S(path, text[a:b])
        if i and lits[i - 1][2] == key and re.fullmatch(r" ?: ?", text[lits[i - 1][1]:a]):
            return S(path, text[lits[i - 1][0]:b])
    return S(path, '"%s": "%s"' % (key, value) if key is not None else '"%s"' % value)


def JL(path, key, values):
    """A source in a data file that is a list of strings under the key, as JS finds one string: the needle is the
    key and the whole list as JSON spells them in the file; where the file holds no such list, the plain spelling
    is cited, and S stops the program on it."""
    text, lits, want = normed(path)[0], literals(path), [norm(str(v)) for v in values]
    for i, (a, b, v) in enumerate(lits):
        if v != key or not want or i + len(want) >= len(lits):
            continue
        items = lits[i + 1:i + 1 + len(want)]
        gaps = [text[b:items[0][0]]] + [text[items[k][1]:items[k + 1][0]] for k in range(len(items) - 1)]
        close = re.match(r" ?\]", text[items[-1][1]:])
        if (re.fullmatch(r" ?: ?\[ ?", gaps[0]) and all(re.fullmatch(r" ?, ?", g) for g in gaps[1:]) and close
                and all(isinstance(x[2], str) and norm(x[2]) == w for x, w in zip(items, want))):
            return S(path, text[a:items[-1][1] + close.end()])
    return S(path, '"%s": [%s]' % (key, ", ".join('"%s"' % v for v in values)))


def normed_value(v):
    """A value read from JSON with every string's runs of white space made one space, as normed makes the file."""
    if isinstance(v, str):
        return norm(v)
    if isinstance(v, dict):
        return {normed_value(k): normed_value(x) for k, x in v.items()}
    if isinstance(v, list):
        return [normed_value(x) for x in v]
    return v


def JO(path, value):
    """A source in a data file that is one object, as JS finds one string: the needle is the object as JSON spells
    it in the file, its keys in the file's order and its strings and numbers as the file writes them; where the
    file holds no such object, json.dumps's spelling is cited, and S stops the program on it."""
    text, lits, want = normed(path)[0], literals(path), normed_value(value)
    starts = [a for a, _, _ in lits]
    for m in re.finditer(r"\{", text):
        k = bisect.bisect_right(starts, m.start()) - 1
        if k >= 0 and lits[k][1] > m.start():
            continue    # a brace inside a string
        try:
            obj, end = json.JSONDecoder().raw_decode(text, m.start())
        except ValueError:
            continue
        if normed_value(obj) == want:
            return S(path, text[m.start():end])
    return S(path, json.dumps(value))


def srcs(*items):
    """A list of pairs from pairs and lists of pairs."""
    out = []
    for it in items:
        out.extend(it if isinstance(it, list) else [it])
    return out


def where(path, words):
    """The line, now, where the words start in the file (used by --sources only; never stored)."""
    if path.startswith("("):
        return None
    text, lines = normed(path)
    return lines[text.index(words)]


class Data:
    """A part of a data file; a missing key or index stops the program with one FAIL line naming the file."""

    def __init__(self, v, path):
        self.v, self.path = v, path

    def __getitem__(self, k):
        try:
            x = self.v[k]
        except (KeyError, IndexError, TypeError):
            fail("%s no longer holds %r where a figure reads it" % (self.path, k))
        return Data(x, self.path) if isinstance(x, (dict, list)) else x

    def __iter__(self):
        if not isinstance(self.v, list):
            fail("%s holds a %s where a figure reads a list" % (self.path, type(self.v).__name__))
        return iter(Data(x, self.path) if isinstance(x, (dict, list)) else x for x in self.v)

    def __len__(self):
        return len(self.v)


def load(path):
    try:
        with open(os.path.join(ROOT, path), "r", encoding="utf-8") as f:
            return Data(json.load(f), path)
    except OSError:
        fail("a data file the figures read is missing or unreadable: %s" % path)
    except ValueError:
        fail("a data file the figures read is not valid JSON: %s" % path)


def exists(path):
    return os.path.exists(os.path.join(ROOT, path))


def anything_at(path):
    """Whether anything at all (a file, a directory, a link, even a broken one) stands at the path.  A directory's
    name is written with its slash (cells/ring/); the slash is taken off before the look, since with it the system
    follows a link (a broken one is then nothing) and sees a regular file as nothing."""
    return os.path.lexists(os.path.join(ROOT, path.rstrip("/")))


def other_case(path):
    """The names in the tree that are the path in another letter case (each part compared case-folded), the path
    itself left out: where the file system tells case apart, what the looks above do not see."""
    parts = [p for p in path.rstrip("/").split("/") if p]
    found = [""]
    for part in parts:
        nxt = []
        for base in found:
            try:
                names = sorted(os.listdir(os.path.join(ROOT, *base.split("/")) if base else ROOT))
            except OSError:
                continue
            nxt += [base + "/" + n if base else n for n in names if n.casefold() == part.casefold()]
        found = nxt
    return [f for f in found if f != "/".join(parts)]


def bears(path, words):
    """None if the words stand in the file as S looks for them, else why not; it never stops the program."""
    try:
        return None if norm(words) in normed(path)[0] else "%s does not hold %r" % (path, norm(words))
    except SystemExit as e:
        return str(e.code)[len("FAIL  "):]


def is_file(path):
    full = os.path.join(ROOT, path)
    return os.path.isfile(full) and not os.path.islink(full)


def num(x):
    return "%g" % x


NUMWORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
WORDNUMS = {v: k for k, v in NUMWORDS.items()}


def nw(n, what):
    """The number word for n, a count of `what` (the text it is drawn in, named if the program stops)."""
    if n not in NUMWORDS:
        fail("a count of %d has no number word in the program (1 to 10): %s. A count of none has no sentence; make.py "
             "must be given one for that state before the figures are drawn again" % (n, what))
    return NUMWORDS[n]


def count(n, one, many, what):
    """The count in words with its noun, singular for one: 'one kit', 'three kits'."""
    return "%s %s" % (nw(n, what), one if n == 1 else many)


def join_and(items):
    items = list(items)
    return ", ".join(items[:-1]) + " and " + items[-1] if len(items) > 1 else "".join(items)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fmt(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


# ---------------------------------------------------------------------------------------------------
def lum(h):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", h):
        fail("a colour of the program is not written #rrggbb: %r" % h)
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = lum(a), lum(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


class Fig:
    def __init__(self, name, title, title_src, desc, desc_src, desc_row=None):
        self.name, self.title, self.desc = name, title, desc
        self.title_src, self.desc_src = srcs(title_src), srcs(desc_src)
        self.desc_row = desc_row
        self.parts, self.texts, self.pairs, self.sizes = [], [], set(), set()
        self.H = 0

    # shapes -------------------------------------------------------------------------------------
    def rect(self, x, y, w, h, fill=PANEL, stroke=LINE, dashed=False, rx=RX):
        d = ' stroke-dasharray="%s"' % DASH if dashed else ""
        self.parts.append('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>'
                          % (fmt(x), fmt(y), fmt(w), fmt(h), rx, fill, stroke, SW, d))

    def line(self, x1, y1, x2, y2, stroke=LINE, dashed=False):
        d = ' stroke-dasharray="%s"' % DASH if dashed else ""
        self.parts.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s/>'
                          % (fmt(x1), fmt(y1), fmt(x2), fmt(y2), stroke, SW, d))

    def arrow(self, x1, y1, x2, y2, stroke=MUTED):
        """A line with a filled head at its end; only axis-parallel arrows are drawn."""
        hl, hw = 10, 5
        if x1 == x2:
            s = 1 if y2 > y1 else -1
            self.line(x1, y1, x2, y2 - s * hl, stroke)
            pts = "%s,%s %s,%s %s,%s" % (fmt(x2), fmt(y2), fmt(x2 - hw), fmt(y2 - s * hl), fmt(x2 + hw), fmt(y2 - s * hl))
        else:
            s = 1 if x2 > x1 else -1
            self.line(x1, y1, x2 - s * hl, y2, stroke)
            pts = "%s,%s %s,%s %s,%s" % (fmt(x2), fmt(y2), fmt(x2 - s * hl), fmt(y2 - hw), fmt(x2 - s * hl), fmt(y2 + hw))
        self.parts.append('<polygon points="%s" fill="%s"/>' % (pts, stroke))

    def text(self, x, y, s, src, size=SZ_BODY, weight="normal", fill=INK, anchor="start", bg=GROUND, font="sans",
             maxw=None, row=None):
        kind = "mono" if font == "mono" else ("bold" if weight == "bold" else "sans")
        est = len(s) * size * CHAR[kind]
        if maxw is not None and est > maxw:
            fail("a text is too long for its place (%d > %d): %r" % (est, maxw, s))
        if size < 14:
            fail("a text of the program is under 14 units: %r" % s)
        fam = ' font-family="%s"' % MONO if font == "mono" else ""
        wt = ' font-weight="bold"' if weight == "bold" else ""
        an = "" if anchor == "start" else ' text-anchor="%s"' % anchor
        self.parts.append('<text x="%s" y="%s" font-size="%s" fill="%s"%s%s%s>%s</text>'
                          % (fmt(x), fmt(y), size, fill, an, wt, fam, esc(s)))
        self.texts.append((s, srcs(src), row))
        self.pairs.add((fill, bg, size))
        self.sizes.add(size)

    def header(self, title_src, sub, sub_src, sub_row=None):
        self.text(MARGIN, 44, self.title, title_src, size=SZ_TITLE, weight="bold", maxw=W - 2 * MARGIN)
        self.text(MARGIN, 70, sub, sub_src, fill=MUTED, maxw=W - 2 * MARGIN, row=sub_row)

    def legend(self, y, solid_word, solid_src, dashed_word, dashed_src, solid_row=None, dashed_row=None):
        self.rect(MARGIN, y - 13, 26, 16, fill=BLUE_TINT, stroke=BLUE)
        self.text(MARGIN + 36, y, solid_word, solid_src, fill=INK, row=solid_row)
        x2 = MARGIN + 36 + int(len(solid_word) * SZ_BODY * 0.58) + 40
        self.rect(x2, y - 13, 26, 16, fill=GROUND, stroke=AMBER, dashed=True)
        self.text(x2 + 36, y, dashed_word, dashed_src, fill=INK, row=dashed_row)

    def key(self, y, items):
        """A key of the kinds of card a figure draws: (words, kind, source, row), each a small card of its kind."""
        x = MARGIN
        for words, kind, src, row in items:
            self.rect(x, y - 13, 26, 16, **CARDS[kind])
            self.text(x + 36, y, words, src, row=row, maxw=W - MARGIN - x - 36)
            x += 36 + int(len(words) * SZ_BODY * CHAR["sans"]) + 30

    def heading(self, y, words, src, fill, row):
        """The heading of a group of cards."""
        self.text(MARGIN, y, words, src, size=SZ_HEAD, weight="bold", fill=fill, maxw=W - 2 * MARGIN, row=row)

    def warning(self, x, y, w, words, lines, src, row):
        """A box of its own colour with a warning's words, large, and the lines under them, each (text, source); its
        height is warning_h of their count."""
        self.rect(x, y, w, self.warning_h(len(lines)), fill=AMBER_TINT, stroke=AMBER)
        self.text(x + 12, y + 21, words, src, size=SZ_HEAD, weight="bold", fill=AMBER, bg=AMBER_TINT, maxw=w - 20, row=row)
        for k, (ln, ln_src) in enumerate(lines):
            self.text(x + 12, y + 41 + 20 * k, ln, ln_src, bg=AMBER_TINT, maxw=w - 20, row=row)

    @staticmethod
    def warning_h(n):
        return 30 + 20 * n

    def loud(self, x, y, w, lines, row):
        """A box of the warnings' colour with a parcel's own words on which its gate's pass rests, each line (text,
        source, bold): the bold ones in the warnings' colour; its height is loud_h of their count."""
        self.rect(x, y, w, self.loud_h(len(lines)), fill=AMBER_TINT, stroke=AMBER)
        for k, (ln, ln_src, bold) in enumerate(lines):
            self.text(x + 12, y + 22 + 20 * k, ln, ln_src, weight="bold" if bold else "normal",
                      fill=AMBER if bold else INK, bg=AMBER_TINT, maxw=w - 20, row=row)

    @staticmethod
    def loud_h(n):
        return 12 + 20 * n

    def svg(self):
        h = self.H
        head = ('<svg xmlns="%s" viewBox="0 0 %d %d" width="%d" height="%d" role="img" '
                'aria-labelledby="t d" font-family=\'%s\'>\n' % (NAMESPACE, W, h, W, h, SANS))
        body = ['<title id="t">%s</title>' % esc(self.title), '<desc id="d">%s</desc>' % esc(self.desc),
                '<rect x="0" y="0" width="%d" height="%d" fill="%s"/>' % (W, h, GROUND)]
        return head + "\n".join(body + self.parts) + "\n</svg>\n"


def wrap(s, size, maxw, kind="sans"):
    words, out, cur = s.split(" "), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if len(t) * size * CHAR[kind] <= maxw or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    out.append(cur)
    return out


# ---------------------------------------------------------------------------------------------------
ST = {}


def cell_words():
    """What the README's words on the cell parcels (WORDS par_cells) give: their count and their directory."""
    m = re.match(r"the (\w+) cell parcels \(`([^`]+/)`:", WORDS["par_cells"][1])
    if not m or m.group(1) not in WORDNUMS:
        fail("make.py's words on the cell parcels (WORDS par_cells) no longer give their count and directory: %r"
             % WORDS["par_cells"][1])
    return WORDNUMS[m.group(1)], m.group(2)


def second_names():
    """The parcels the README's words on the second wave (WORDS par_second) name, in lower case, sorted."""
    m = re.match(r"then a %s, (.+)\Z" % SECOND, WORDS["par_second"][1])
    if not m:
        fail("make.py's words on the second wave (WORDS par_second) no longer name its parcels: %r" % WORDS["par_second"][1])
    return sorted(re.sub(r"\Athe ", "", n) for n in re.split(r", | and ", m.group(1)))


def second_words(second):
    """Whether the registry's second wave is the parcels the README names, by their names, in any order."""
    return sorted(r["name"].lower() for r in second) == second_names()


def groups(reserved, cell_dir):
    """The reserved parcels in the two groups the parcels figure draws, each parcel sorted by its own entry and never
    by its place in the list: a cell parcel has every directory under cell_dir and does not enter the second wave;
    a parcel of the second wave enters it and has no directory under cell_dir.  Returns (cells, second, neither)."""
    cells, second, neither = [], [], []
    for r in reserved:
        under = [d.startswith(cell_dir) for d in r["directories"]]
        if under and all(under) and r["enters"] != SECOND:
            cells.append(r)
        elif r["enters"] == SECOND and not any(under):
            second.append(r)
        else:
            neither.append(r)
    return cells, second, neither


def beside_gate(p):
    """What stands in a registered parcel's directories beside its gate's own directory, by path; a directory of the
    parcel's that is itself a link is named as one and not looked into."""
    found = []
    for d in p["directories"]:
        d = d.rstrip("/")
        if os.path.islink(os.path.join(ROOT, d)):
            found.append(d + " (a link)")
            continue
        try:
            names = sorted(os.listdir(os.path.join(ROOT, d)))
        except OSError:
            continue          # no such directory: its gate is missing too, which has a stop of its own
        found += [d + "/" + n for n in names if d + "/" + n != p["gate"].rstrip("/")]
    return found


def stand_in_words(p):
    """The registry's stand_in sentences of a registered parcel's controls that must pass, if every one of them has
    one; else an empty list."""
    words = [c.v.get("stand_in") for c in p["controls"] if c["must"] == "pass"]
    return [str(w) for w in words] if words and all(words) else []


def looser_words(p):
    """The registry's looser_line sentences of a registered parcel's controls that must pass, if every one of them
    has one; else an empty list."""
    words = [c.v.get("looser_line") for c in p["controls"] if c["must"] == "pass"]
    return [str(w) for w in words] if words and all(words) else []


def controls_of(p):
    """A registered parcel's controls that must fail and that must pass, by name."""
    cs = list(p["controls"])
    return [c["name"] for c in cs if c["must"] == "fail"], [c["name"] for c in cs if c["must"] == "pass"]


def state():
    """What the tree holds now that the figures' texts of what is or is not built depend on."""
    reg = load("gates/parcels.json")
    kits = load("env/kits.json")["kits"]
    registered = list(reg["registered"])
    reserved = list(reg["reserved"])
    parcels = []          # (id, work file, what stands there: "file", "other" or None, marked merged)
    for p in registered:
        w = p["work"]
        kind = "file" if is_file(w) else ("other" if anything_at(w) else None)
        parcels.append((p["id"], w, kind, bool(p.v.get("merged"))))
    dirs = [d for p in reserved for d in p["directories"]]
    profiles = [k["profile"] for k in kits]
    manifests = [k["manifest"] for k in kits]
    gates = [p["gate"] for p in registered]
    n_cells, cell_dir = cell_words()
    cells, second, neither = groups(reserved, cell_dir)
    reg_cells = [p for p in registered if len(p["directories"]) and all(d.startswith(cell_dir) for d in p["directories"])]
    no_work = [i for i, _, k, _ in parcels if k is None]
    reg_ids, res_ids = [p[0] for p in parcels], [p["id"] for p in reserved]
    all_ids = reg_ids + res_ids
    linked = [g for g in gates if os.path.islink(os.path.join(ROOT, g.rstrip("/")))]   # with its slash: followed
    st = {
        "parcels": parcels, "ids": [i for i, _, _, _ in parcels],
        "works": [w for _, w, _, _ in parcels], "gates": gates, "dirs": dirs, "profiles": profiles,
        "manifests": manifests, "kit_ids": [k["id"] for k in kits],
        "merged": [i for i, w, k, m in parcels if k == "file" and m and i in BUILT],
        "notyet": [i for i, w, k, m in parcels if k is None and not m],
        "work_of": {i: w for i, w, _, _ in parcels},
        "due_with": reg["kit_profiles"]["due_with"],
        "dir_present": [d for d in dirs if anything_at(d)],
        "profile_file": [p for p in profiles if is_file(p)],
        "profile_any": [p for p in profiles if anything_at(p)],
        "gate_missing": [g for g in gates if g not in linked and not os.path.isdir(os.path.join(ROOT, g))],
        "gate_link": linked,
        "ids_twice": [(i, reg_ids.count(i), res_ids.count(i)) for k, i in enumerate(all_ids)
                      if all_ids.count(i) > 1 and all_ids.index(i) == k],
        "manifest_missing": [m for m in manifests if not exists(m)],
        "interface_missing": [p for p in ("spec/interface.json", "docs/interface.md") if not exists(p)],
        "cells": cells, "second": second, "neither": neither, "n_cells": n_cells, "cell_dir": cell_dir,
        "reg_cells": [p["id"] for p in reg_cells],
        "cells_wait": [(p["id"], list(p["directories"]), beside_gate(p)) for p in reg_cells if p["id"] in no_work],
        "stand_ins": [(p["id"], stand_in_words(p)) for p in registered if stand_in_words(p)],
        "loosers": [(p["id"], looser_words(p)) for p in registered if looser_words(p)],
        "reserved_dirs": [(p["id"], list(p["directories"])) for p in reserved],
        "controls": [(p["id"],) + tuple(controls_of(p)) for p in registered],
    }
    st["cells_merged"] = [i for i in st["merged"] if i in st["reg_cells"]]   # the cell parcels merged, in the registry's order
    # what the looks above do not see where the file system tells case apart (checked only where they see nothing)
    st["case"] = ([(d, other_case(d), "reserved") for d in dirs if not anything_at(d)]
                  + [(w, other_case(w), "work") for _, w, k, _ in parcels if k is None]
                  + [(p, other_case(p), "profile") for p in profiles if not anything_at(p)])
    st["case"] = [c for c in st["case"] if c[1]]
    return st


def check_state(st):
    """Stops, with one FAIL line, on a state of the tree that no sentence of the figures is written for."""
    found = []            # (what, the kinds of fact it is)
    for key, what, kind in (("gate_missing", "a registered gate's directory is missing", "gates"),
                            ("manifest_missing", "a kit's manifest file is missing", "exists"),
                            ("interface_missing", "a file of the lane's interface is missing", "exists")):
        for x in st[key]:
            found.append(("%s: %s, which a figure shows as existing" % (what, x), {kind}))
    for g in st["gate_link"]:
        found.append(("a registered gate's directory is a link: %s, which a figure shows as a directory of the tree"
                      % g, {"gates"}))
    for pid, n_reg, n_res in st["ids_twice"]:
        found.append(("parcel id %s is given %d times in gates/parcels.json (%d registered, %d reserved), and the "
                      "figures tell the parcels apart by their ids" % (pid, n_reg + n_res, n_reg, n_res),
                      ({"work"} if n_reg else set()) | ({"groups"} if n_res else set())))
    for pid in BUILT:
        if pid not in st["ids"]:
            found.append(("the program names parcel %s's work (BUILT), and gates/parcels.json registers no parcel %s"
                          % (pid, pid), {"work"}))
    for pid in st["merged"]:
        whys = []
        for path, words in BUILT[pid]:
            why = bears(path, words)
            if why and why not in whys:
                whys.append(why)
        if whys:
            found.append(("parcel %s is merged, and the words of its README that the figures cite for its work "
                          "(BUILT) do not stand: %s" % (pid, "; ".join(whys)), {"work"}))
    for d in st["dir_present"]:
        found.append(("reserved directory %s is in the tree (something stands at its name)" % d, {"reserved"}))
    for pid, _, beside in st["cells_wait"]:
        if beside:
            found.append(("cell parcel %s has no work file, and its directory holds more than its gate, or is a link: %s"
                          % (pid, ", ".join(beside)), {"work"}))
    for path, others, kind in st["case"]:
        found.append(("%s stands in the tree in another letter case (%s), which the figures' tests do not see as "
                      "it" % (path, ", ".join(others)), {kind}))
    for r in st["neither"]:
        found.append(("reserved parcel %s (directories %s; enters %r) is neither a cell parcel (every directory under "
                      "%s, not of the %s) nor of the %s (enters %r, no directory under %s)"
                      % (r["id"], ", ".join(r["directories"]), r["enters"], st["cell_dir"], SECOND, SECOND, SECOND,
                         st["cell_dir"]), {"groups"}))
    for rid, rdirs in st["reserved_dirs"]:
        if len(rdirs) != 1:
            found.append(("reserved parcel %s has %d directories in gates/parcels.json (%s), and the parcels figure "
                          "draws one directory on each reserved parcel's card, under a heading that says a name and a "
                          "directory only" % (rid, len(rdirs), ", ".join(rdirs) or "none"), {"reserved"}))
    if len(st["reg_cells"]) + len(st["cells"]) != st["n_cells"]:
        found.append(("gates/parcels.json registers %d cell parcels (%s) and reserves %d (%s), and the README's words that "
                      "the figure cites say %s in all (%s)"
                      % (len(st["reg_cells"]), ", ".join(st["reg_cells"]) or "none", len(st["cells"]),
                         ", ".join(r["id"] for r in st["cells"]) or "none", NUMWORDS[st["n_cells"]],
                         WORDS["par_cells"][1]), {"groups"}))
    if not second_words(st["second"]):
        found.append(("the %s of gates/parcels.json is %s, and the README's words that the figure cites are %r"
                      % (SECOND, ", ".join("%s (%s)" % (r["id"], r["name"]) for r in st["second"]) or "no parcel",
                         WORDS["par_second"][1]), {"groups"}))
    for pid, must_fail, must_pass in st["controls"]:
        if not must_fail or not must_pass:
            found.append(("gate %s has %d controls that must fail and %d that must pass in gates/parcels.json"
                          % (pid, len(must_fail), len(must_pass)), {"controls"}))
    for pid, said in st["stand_ins"]:
        lacks = [w for w in STAND_WORDS if any(w not in norm(x) for x in said)]
        if lacks:
            found.append(("every control that must pass of gate %s is a stand-in, and its stand_in in gates/parcels.json "
                          "does not say %s, as the figures' words on such a gate do"
                          % (pid, " and ".join(repr(w) for w in lacks)), {"controls"}))
    for pid, said in st["loosers"]:
        lacks = [w for w in LOOSER_WORDS if any(w not in norm(x) for x in said)]
        if lacks:
            found.append(("every control that must pass of gate %s is judged at a looser line, and its looser_line in "
                          "gates/parcels.json does not say %s, as the figures' words on such a gate do"
                          % (pid, " and ".join(repr(w) for w in lacks)), {"controls"}))
    for pid, work, kind, marked in st["parcels"]:
        if kind == "other":
            found.append(("parcel %s's work (%s) is in the tree and is not a regular file" % (pid, work), {"work"}))
        elif kind == "file" and not marked:
            found.append(("work file %s is in the tree and parcel %s is not marked merged" % (work, pid), {"work"}))
        elif kind is None and marked:
            found.append(("parcel %s is marked merged and its work file %s is not in the tree" % (pid, work), {"work"}))
        elif kind == "file" and marked and pid not in BUILT:
            found.append(("parcel %s is merged (%s) and the program has no words for its work (BUILT)" % (pid, work),
                          {"work"}))
    due = st["due_with"]
    if due != PROFILE_PARCEL:
        found.append(("the kits' profiles are due with parcel %s, and the figures' profile texts are parcel %s's"
                      % (due, PROFILE_PARCEL), {"profile"}))
    elif due in st["merged"]:
        for p in st["profiles"]:
            if p not in st["profile_file"]:
                found.append(("parcel %s is merged and kit profile file %s is not a file of the tree" % (due, p),
                              {"profile"}))
    else:
        for p in st["profile_any"]:
            found.append(("kit profile file %s is in the tree and parcel %s is not merged" % (p, due), {"profile"}))
    if st["parcels"] and all(kind == "file" and marked for _, _, kind, marked in st["parcels"]):
        found.append(("every registered parcel is merged, and the figures have sentences only for some not there yet",
                      {"work"}))
    if found:
        kinds = set().union(*[k for _, k in found])
        names = "; ".join("%s: %s" % (fig, what) for _, fig, what, _, _, facts in STATES if facts & kinds)
        fail("the tree holds a state the figures have no sentence for: %s. These texts of the figures depend on it, "
             "and make.py must be given a sentence for that state before the figures are drawn again: %s"
             % ("; ".join(w for w, _ in found), names))


def merged_t(pid):
    """The test that parcel pid is merged (the state check has made sure it is)."""
    return T("parcel %s's work file %s is a file of the tree and gates/parcels.json marks %s merged"
             % (pid, ST["work_of"][pid], pid), pid in ST["merged"], {"work"})


def notyet_t(pid):
    return T("parcel %s's work file %s is absent and gates/parcels.json does not mark %s merged"
             % (pid, ST["work_of"][pid], pid), pid in ST["notyet"], {"work"})


def nothing_reserved_t():
    return T("no reserved parcel's directory is in the tree (%s)" % ", ".join(ST["dirs"]), not ST["dir_present"],
             {"reserved"})


def notyet_all_t():
    return T("the work file of every registered parcel not merged is absent (%s)"
             % ", ".join(ST["work_of"][i] for i in ST["notyet"]),
             all(i in ST["notyet"] for i in ST["ids"] if i not in ST["merged"]), {"work"})


def exist_t():
    return T("spec/interface.json and docs/interface.md exist, and the manifest of each kit of env/kits.json exists",
             not (ST["interface_missing"] or ST["manifest_missing"]), {"exists"})


def gate_t():
    return T("the gate directory of every registered parcel exists (%s)" % ", ".join(ST["gates"]),
             not (ST["gate_missing"] or ST["gate_link"]), {"gates"})


def cells_t():
    """The test that a registered cell parcel with no work has its gate in the tree and nothing else; empty where no
    cell parcel is registered."""
    if not ST["cells_wait"]:
        return []
    return [T("nothing but its gate is in the directory of a registered cell parcel (%s)"
              % ", ".join(d for _, ds, _ in ST["cells_wait"] for d in ds),
              not any(beside for _, _, beside in ST["cells_wait"]), {"work"})]


def groups_t():
    return T("gates/parcels.json's cell parcels are the %s the README names, every directory under %s (registered: %s; "
             "reserved: %s), and its other reserved parcels are the %s it names, entering '%s' (%s)"
             % (nw(ST["n_cells"], "the cell parcels"), ST["cell_dir"], ", ".join(ST["reg_cells"]) or "none",
                ", ".join(r["id"] for r in ST["cells"]) or "none", SECOND, SECOND,
                ", ".join(r["id"] for r in ST["second"])),
             not ST["neither"] and len(ST["reg_cells"]) + len(ST["cells"]) == ST["n_cells"]
             and second_words(ST["second"]), {"groups"})


def stand_t(pid):
    """What holds the words on a gate whose every control that must pass is a stand-in."""
    said = dict(ST["stand_ins"]).get(pid, [])
    return [T("every control of gate %s that must pass has a stand_in in gates/parcels.json, and each says '%s' and '%s'"
              % ((pid,) + STAND_WORDS), bool(said) and all(w in norm(x) for w in STAND_WORDS for x in said),
              {"controls"}), W_("stand_run"), W_("stand_ideal"), W_("stand_line")]


def looser_t(pid):
    """What holds the warning on a gate whose every control that must pass is judged at a looser line: the test, the
    one command's words, the words the test looks for, and each looser_line drawn, as the registry has it."""
    said = dict(ST["loosers"]).get(pid, [])
    return ([T("every control of gate %s that must pass has a looser_line in gates/parcels.json, and each says '%s'"
               % ((pid,) + LOOSER_WORDS), bool(said) and all(w in norm(x) for w in LOOSER_WORDS for x in said),
               {"controls"}), W_("looser_run"), W_("stand_line")]
            + [JS("gates/parcels.json", "looser_line", x) for x in said])


def looser_said(pid, one, some, **ids):
    """The sentences said of a gate whose every control that must pass is judged at a looser line: for each such
    control, TX's sentence (one, or some for a gate with more than one) with the control's looser_line in it."""
    said = dict(ST["loosers"])[pid]
    return [TX[one if len(said) == 1 else some].format(line=x, **ids) for x in said]


def looser_lines(pid, one, some, maxw, **ids):
    """The lines of a warning of a looser line, each sentence wrapped to maxw, each line with what holds it."""
    return [(ln, looser_t(pid)) for s in looser_said(pid, one, some, **ids) for ln in wrap(s, SZ_BODY, maxw)]


def controls_t():
    return T("each registered gate has one or more controls that must fail and one or more that must pass in "
             "gates/parcels.json (%s)" % ", ".join("%s %d and %d" % (i, len(f), len(p)) for i, f, p in ST["controls"]),
             all(f and p for _, f, p in ST["controls"]), {"controls"})


def x_ring():
    """What holds a text that X's ring, once X is merged, could be taken to contradict (no oscillator, no circuit of
    the PHY): X's state and its README's words on the ring (BUILT).  Empty while X is not merged."""
    return [merged_t("X")] + B_("X") if "X" in ST["merged"] else []


def r_circuits():
    """The same for R's circuits, a ring among them, once R is merged: R's state, its README's words on what it writes
    (BUILT) and the top README's on the reference circuits.  Empty while R is not merged."""
    return [merged_t("R")] + B_("R") + [W_("ref_sets")] if "R" in ST["merged"] else []


def cells_built():
    """What holds a text that says which cell parcels' work is merged, and what it is: each merged cell parcel's state
    and its README's words on its work (BUILT), and the top README's words that the cell gates judge a schematic, with
    no layout.  Empty while no cell parcel is merged."""
    out = [p for pid in ST["cells_merged"] for p in [merged_t(pid)] + B_(pid)]
    return out + [W_("cell_schem")] if out else []


def cell_note(pid):
    """The program's sentence on a merged cell parcel's work (TX par_cell_<id>), made in its README's words."""
    key = "par_cell_" + pid
    if key not in TX:
        fail("make.py has words for parcel %s's work (BUILT) and no sentence on it (TX %s)" % (pid, key))
    return TX[key]


def fig_aim():
    rates = load("spec/rates.json")["rates"]
    iface = load("spec/interface.json")
    kits = load("env/kits.json")["kits"]
    protos = []
    for r in rates:
        for p in r["protocols"]:
            if p not in protos:
                protos.append(p)
    order = ["PCI Express", "USB", "SATA", "DisplayPort", "1000BASE-X", "XAUI"]
    if sorted(order) != sorted(protos):
        fail("spec/rates.json no longer names the six protocols the aim figure draws (%s): it names %s. The aim "
             "figure's row of adapters, its description's count and the rates figure's cells are drawn for those six, "
             "in an order of the figure's own and a row with room for six; make.py must be given the new list before "
             "the figures are drawn again" % (", ".join(order), ", ".join(protos)))
    protos = order
    bits = iface["word_widths_bits"]
    bits_s = ", ".join(str(b) for b in list(bits)[:-1]) + " or " + str(list(bits)[-1])
    services = [s["id"] for s in iface["services"]]
    owns_list = list(iface["adapter_owns"])
    owns = ", ".join(owns_list)
    kit_ids = [k["id"] for k in kits]
    a_built = PROFILE_PARCEL in ST["merged"]
    d_built = "D" in ST["merged"]
    r_built = "R" in ST["merged"]
    if not ST["merged"]:
        no_built = T("no registered parcel's work file, no reserved parcel's directory, no kit profile file and no "
                     "merged mark is in the tree", not (ST["dir_present"] or ST["profile_any"] or ST["merged"]
                                                        or len(ST["notyet"]) != len(ST["ids"])),
                     {"work", "reserved", "profile"})
        aim_held = [W_("aim_nocircuit"), no_built] + cells_t()
    else:
        aim_held = [W_("aim_lane"), W_("aim_skeleton"), W_("no_lane"), nothing_reserved_t(), notyet_all_t()] + cells_t()
    exist = srcs(exist_t(), JS("env/kits.json", "manifest", ST["manifests"][0]))
    if a_built:
        prof_t = T("each kit's profile file of env/kits.json is a file of the tree (%s), and parcel %s is merged"
                   % (", ".join(ST["profiles"]), PROFILE_PARCEL),
                   len(ST["profile_file"]) == len(ST["profiles"]) and a_built, {"profile", "work"})
        prof_src = [prof_t, merged_t(PROFILE_PARCEL)] + B_(PROFILE_PARCEL) + [
            JS("env/kits.json", "profile", p) for p in ST["profiles"]]
    kits_said = count(len(kit_ids), "kit", "kits", "the aim figure's description: the kits")
    exists_said = TX["aim_desc_exists_a" if a_built else "aim_desc_exists"].format(kits=kits_said)
    desc = TX["aim_desc"].format(
        adapters=count(len(protos), "protocol adapter", "protocol adapters", "the aim figure's description: the adapters"),
        solid=TX["aim_desc_solid"].format(exists=exists_said))
    desc_src = [W_("aim_above"), W_("aim_gen"), OWN("the figure's own description of its drawing"), exist[0]]
    if a_built:
        desc += " " + TX["aim_desc_tool"].format(parcel=PROFILE_PARCEL)
        desc_src += prof_src
    if r_built:
        desc += " " + TX["aim_desc_reference"]
        desc_src += [W_("no_lane")] + r_circuits()
    if d_built:
        desc += " " + TX["aim_desc_skeleton"]
        desc_src += [merged_t("D"), W_("aim_skeleton")] + B_("D")
    f = Fig("aim", "The aim: one lane under many protocols", W_("aim_above"), desc, desc_src, desc_row="aim-desc")
    f.header(W_("aim_above"), "A designer gives it a process kit; it gives back a lane.", W_("aim_gen"))
    f.legend(100, TX["aim_legend_today"], exist[:1] + (prof_src[:1] if a_built else []), TX["aim_legend_aim"], aim_held,
             solid_row="aim-today", dashed_row="aim-legend-aim")
    # Row A: adapters
    adapters_src = [W_("aim_one_per"), W_("aim_skeleton")] + ([merged_t("D")] + B_("D") if d_built else [notyet_t("D")])
    f.text(MARGIN, 144, TX["aim_adapters"], adapters_src, size=SZ_HEAD, weight="bold", fill=AMBER, row="aim-adapters")
    f.text(MARGIN, 166, "An adapter owns: " + owns + ".",
           JL("spec/interface.json", "adapter_owns", owns_list), fill=MUTED,
           maxw=W - 2 * MARGIN)
    bw, gap = 108, 10.4
    ay, ah = 180, 58
    for i, p in enumerate(protos):
        x = MARGIN + i * (bw + gap)
        f.rect(x, ay, bw, ah, fill=GROUND, stroke=AMBER, dashed=True)
        ny = ay + 26 if i == 0 else ay + 34
        f.text(x + bw / 2, ny, p, JS("spec/rates.json", None, p), weight="bold", anchor="middle", maxw=bw - 8)
        if i == 0:
            f.text(x + bw / 2, ay + 46, "first aim", W_("aim_first"), fill=AMBER, anchor="middle")
        f.line(x + bw / 2, ay + ah, x + bw / 2, ay + ah + 22)
    # Row B: interface
    by, bh = 260, 106
    f.rect(MARGIN, by, W - 2 * MARGIN, bh, fill=BLUE_TINT, stroke=BLUE)
    cx = W / 2
    f.text(cx, by + 28, TX["aim_iface_head"], [W_("aim_iface"), exist[0]], size=SZ_HEAD, weight="bold",
           fill=BLUE, anchor="middle", bg=BLUE_TINT, row="aim-iface")
    f.text(cx, by + 52, "a raw parallel word of %s bits, transmit and receive" % bits_s,
           S("docs/interface.md", "A lane carries a raw parallel word with its clock, in each direction: transmit and "
                                  "receive. The word is %s bits wide." % bits_s), anchor="middle", bg=BLUE_TINT, maxw=640)
    sv1 = services[:3]
    sv2 = services[3:]
    svc_key = J("spec/interface.json", '"services": [')
    f.text(cx, by + 72, "and %s: %s," % (count(len(services), "service", "services", "the aim figure's line of the "
                                               "interface's services"), ", ".join(sv1)),
           [svc_key] + [JS("spec/interface.json", "id", s) for s in sv1], anchor="middle", bg=BLUE_TINT, maxw=640)
    f.text(cx, by + 90, ", ".join(sv2), [JS("spec/interface.json", "id", s) for s in sv2], anchor="middle",
           bg=BLUE_TINT, maxw=640)
    f.line(cx, by + bh, cx, by + bh + 22)
    # Row C: the lane
    ly, lh = 388, 64
    f.rect(MARGIN, ly, W - 2 * MARGIN, lh, fill=GROUND, stroke=AMBER, dashed=True)
    f.text(cx, ly + 28, TX["aim_lane_head"], W_("aim_lane"), size=SZ_HEAD, weight="bold", fill=AMBER, anchor="middle",
           row="aim-lane")
    f.text(cx, ly + 50, "The lane does not know what the bits mean.", W_("aim_bits"), anchor="middle", fill=INK)
    # Row D: kit -> profile -> generator
    f.text(MARGIN, 496, "The %s" % count(len(kit_ids), "open kit", "open kits", "the aim figure's heading of the kits"),
           [W_("aim_kits_in"), J("env/kits.json", '"kits": [')], size=SZ_HEAD, weight="bold", fill=BLUE)
    ky = 510
    for i, k in enumerate(kits):
        y = ky + i * 42
        f.rect(MARGIN, y, 170, 34, fill=BLUE_TINT, stroke=BLUE)
        f.text(MARGIN + 85, y + 22, k["id"], [JS("env/kits.json", "id", k["id"]), exist[0]], anchor="middle",
               bg=BLUE_TINT, maxw=160, row="aim-kits")
    my = ky + 17 + 42  # mid of the stack
    f.arrow(210, my, 262, my)
    if a_built:
        f.rect(262, my - 38, 190, 76, fill=BLUE_TINT, stroke=BLUE)
        f.text(357, my - 12, TX["aim_profile_head"], [W_("aim_profile_tool")] + prof_src, weight="bold", fill=BLUE,
               anchor="middle", bg=BLUE_TINT, maxw=180, row="aim-profile")
        f.text(357, my + 8, WORDS["aim_profile"][1], W_("aim_profile"), anchor="middle", fill=MUTED, bg=BLUE_TINT,
               maxw=180, row="aim-profile")
        f.text(357, my + 28, TX["aim_profile_each"], prof_src, anchor="middle", fill=INK, bg=BLUE_TINT, maxw=180,
               row="aim-profile")
    else:
        f.rect(262, my - 38, 190, 76, fill=GROUND, stroke=AMBER, dashed=True)
        f.text(357, my - 6, TX["aim_profile_head"], [W_("aim_profile_tool"), notyet_t(PROFILE_PARCEL),
                                                T("no kit's profile file of env/kits.json is in the tree (%s)"
                                                  % ", ".join(ST["profiles"]), not ST["profile_any"], {"profile"})],
               weight="bold", anchor="middle", maxw=180, row="aim-profile")
        f.text(357, my + 16, WORDS["aim_profile"][1], W_("aim_profile"), anchor="middle", fill=MUTED, maxw=180,
               row="aim-profile")
    f.arrow(452, my, 504, my)
    f.rect(504, my - 38, 150, 76, fill=GROUND, stroke=AMBER, dashed=True)
    f.text(579, my - 6, "Generator", W_("aim_gen"), weight="bold", anchor="middle", maxw=140)
    f.text(579, my + 16, TX["aim_gen_note"], [W_("aim_gen")] + ([W_("no_lane")] + r_circuits() if r_built
                                                                else [notyet_t("R")]) + cells_built(),
           anchor="middle", fill=MUTED, maxw=140, row="aim-gen")
    f.arrow(579, my - 38, 579, ly + lh + 2)
    f.text(591, 480, "gives back a lane", W_("aim_gen"), fill=MUTED, maxw=150)
    # notes
    y = ky + 3 * 42 + 22
    f.text(MARGIN, y, "First aim: PCI Express Gen2 (5 Gb/s) on open process kits.", W_("aim_first"), maxw=W - 2 * MARGIN)
    y += 22
    f.text(MARGIN, y, "The first kit for silicon is not decided.", W_("aim_kit_open"), maxw=W - 2 * MARGIN)
    y += 22
    if a_built:
        f.text(MARGIN, y, TX["aim_tool"], prof_src, maxw=W - 2 * MARGIN, row="aim-tool")
        y += 22
    if r_built:
        f.text(MARGIN, y, TX["aim_reference"], [W_("no_lane")] + r_circuits(), fill=MUTED, maxw=W - 2 * MARGIN,
               row="aim-reference")
        y += 22
    if d_built:
        sk = [merged_t("D"), W_("aim_skeleton")] + B_("D")
        f.text(MARGIN, y, TX["aim_skeleton_1"], sk, fill=MUTED, maxw=W - 2 * MARGIN, row="aim-note")
        y += 22
        f.text(MARGIN, y, TX["aim_skeleton_2"], sk, fill=MUTED, maxw=W - 2 * MARGIN, row="aim-note")
        y += 22
    elif ST["cells_merged"]:      # a cell of the PHY is in the tree: the note is on adapters, not on circuits
        f.text(MARGIN, y, TX["aim_noadapter"], [notyet_t("D"), W_("no_adapter")], fill=MUTED, maxw=W - 2 * MARGIN,
               row="aim-note")
        y += 22
    else:
        nc = ([W_("aim_nocircuit"), notyet_t("D"), nothing_reserved_t(), notyet_all_t()] + cells_t() + x_ring()
              + r_circuits() if ST["merged"] else aim_held)
        f.text(MARGIN, y, TX["aim_nocircuit"], nc, fill=MUTED, maxw=W - 2 * MARGIN, row="aim-note")
        y += 22
    f.text(MARGIN, y, "The protocols are those of spec/rates.json.", J("spec/rates.json", '"protocols"'),
           fill=MUTED, maxw=W - 2 * MARGIN)
    y += 22
    f.H = y
    return f


def fig_rates():
    d = load("spec/rates.json")
    rates = d["rates"]
    tg = load("spec/targets.json")["frame"]
    n = tg["n_interleave"]
    band = list(tg["band_ghz"])
    divs_file = list(tg["dividers"])
    divs = sorted(divs_file, reverse=True)
    freqs = sorted({r["f_osc_ghz"] for r in rates})
    for r in rates:  # the data's own arithmetic, checked every time
        if abs(n * r["f_osc_ghz"] / r["divider"] - r["line_rate_gbps"]) > 1e-9:
            fail("spec/rates.json: rate %s is not N x f_osc / divider" % r["id"])
        if not (r["divider"] in divs and band[0] <= r["f_osc_ghz"] <= band[1]):
            fail("spec/rates.json: rate %s lies outside the band or the dividers of spec/targets.json" % r["id"])
        same = [o["id"] for o in rates if o["f_osc_ghz"] == r["f_osc_ghz"] and o["divider"] == r["divider"]]
        if len(same) > 1:
            fail("spec/rates.json: rates %s have one oscillator frequency (%s GHz) and one divider (%s): the rates "
                 "figure's grid has one cell for them and draws one rate in a cell" % (", ".join(same),
                                                                                       num(r["f_osc_ghz"]), r["divider"]))
    alt = d["committed_alternative"]
    if not alt["f_osc_ghz"] < band[0]:
        fail("spec/rates.json: the committed alternative's oscillator frequency, %s GHz, is not below the band of "
             "spec/targets.json (%s to %s GHz), and the rates figure says it is below the band"
             % (num(alt["f_osc_ghz"]), num(band[0]), num(band[1])))
    d_built = "D" in ST["merged"]
    if not ST["merged"]:
        plan_t = [W_("aim_nocircuit"), T("no reserved parcel's directory and no registered parcel's work file is in "
                                         "the tree", not (ST["dir_present"] or len(ST["notyet"]) != len(ST["ids"])),
                                         {"reserved", "work"})] + cells_t()
    else:
        plan_t = ([W_("no_lane"), W_("par_cells"), nothing_reserved_t(), notyet_all_t()] + cells_t() + x_ring()
                  + r_circuits() + cells_built())
    f1_built = "F1" in ST["cells_merged"]     # parcel F1's ring: an oscillator of this PHY, on schematic
    row_of = lambda r: JO("spec/rates.json", r.v)
    rates_said = count(len(rates), "line rate", "line rates", "the rates figure's title and description: the rates")
    oscs_said = count(len(freqs), "oscillator", "oscillators", "the rates figure's description: the oscillators")
    f = Fig("rates", "%s from %s" % (rates_said.capitalize(), count(len(freqs), "oscillator frequency",
                                                                    "oscillator frequencies",
                                                                    "the rates figure's title: the frequencies")),
            [W_("rate_plan")] + [J("spec/rates.json", '"f_osc_ghz": %s,' % num(fr)) for fr in freqs],
            TX["rates_desc"].format(rates=rates_said, oscs=oscs_said.capitalize(), low=num(band[0]), high=num(band[1]),
                                    all=count(len(rates), "rate", "rates", "the rates figure's description: the rates"),
                                    n=num(n), plan=TX["rates_desc_plan_f1" if f1_built else "rates_desc_plan"]),
            [W_("rate_plan"), J("spec/targets.json", '"band_ghz": [ %s, %s ]' % (num(band[0]), num(band[1]))),
             J("spec/targets.json", '"n_interleave": %s' % num(n))] + plan_t, desc_row="rates-desc")
    f.header(W_("rate_plan"), TX["rates_sub"].format(formula=WORDS["rate_formula"][1], n=num(n),
                                                     plan=TX["rates_sub_plan_f1" if f1_built else "rates_sub_plan"]),
             [W_("rate_formula"), J("spec/targets.json", '"n_interleave": %s' % num(n))] + plan_t, sub_row="rates-desc")
    x0, cw, cg = 200, 160, 10
    hy = 118
    f.text(MARGIN, hy + 4, "oscillator", J("spec/rates.json", '"f_osc_ghz"'), fill=MUTED, maxw=150)
    div_src = J("spec/targets.json", '"dividers": [ %s ]' % ", ".join(num(v) for v in divs_file))
    for j, dv in enumerate(divs):
        cx = x0 + j * (cw + cg) + cw / 2
        f.text(cx, hy + 4, "divider %d" % dv, div_src, weight="bold", anchor="middle", maxw=cw)
    ry0, rh, rg = 136, 62, 10
    for i, fr in enumerate(freqs):
        y = ry0 + i * (rh + rg)
        rows = [r for r in rates if r["f_osc_ghz"] == fr]
        cnt = len(rows)
        fsrc = [J("spec/rates.json", '"f_osc_ghz": %s,' % num(fr))]
        f.rect(MARGIN - 6, y - 4, W - 2 * MARGIN + 12, rh + 8, fill=PANEL, stroke=PANEL)
        f.text(MARGIN + 6, y + 26, "%s GHz" % num(fr), fsrc, size=SZ_BIG, weight="bold", maxw=150)
        f.text(MARGIN + 6, y + 48, "serves %d rate%s" % (cnt, "" if cnt == 1 else "s"), [row_of(r) for r in rows],
               fill=MUTED, maxw=150)
        for j, dv in enumerate(divs):
            match = [r for r in rows if r["divider"] == dv]
            if not match:
                continue
            r = match[0]
            x = x0 + j * (cw + cg)
            src = row_of(r)
            f.rect(x, y, cw, rh, fill=BLUE_TINT, stroke=BLUE)
            f.text(x + cw / 2, y + 26, "%s Gb/s" % num(r["line_rate_gbps"]), src, size=SZ_BIG, weight="bold",
                   anchor="middle", bg=BLUE_TINT, maxw=cw - 10)
            f.text(x + cw / 2, y + 47, ", ".join(r["protocols"]), src, anchor="middle", bg=BLUE_TINT, maxw=cw - 10)
    ny = ry0 + len(freqs) * (rh + rg) + 18
    f.text(MARGIN, ny, "Oscillator band %s to %s GHz; dividers %s (spec/targets.json)."
           % (num(band[0]), num(band[1]), ", ".join(str(v) for v in sorted(divs_file))),
           [J("spec/targets.json", '"band_ghz": [ %s, %s ]' % (num(band[0]), num(band[1]))), div_src], fill=INK,
           maxw=W - 2 * MARGIN)
    f.text(MARGIN, ny + 22, "Reported, not adopted: %s Gb/s from %s GHz with divider %s, below the band."
           % (num(alt["line_rate_gbps"]), num(alt["f_osc_ghz"]), num(alt["divider"])),
           [W_("rate_alt"), J("spec/rates.json", '"line_rate_gbps": %s, "f_osc_ghz": %s, "divider": %s'
                              % (repr(alt["line_rate_gbps"]), repr(alt["f_osc_ghz"]), repr(alt["divider"])))],
           fill=INK, maxw=W - 2 * MARGIN)
    y = ny + 44
    if ST["cells_merged"]:          # a cell of the PHY is in the tree, whatever D: the note names the merged ones
        for said in (TX["rates_cells"].format(cells=join_and(ST["cells_merged"])),
                     TX["rates_cells_nodiv" if f1_built else "rates_cells_noosc"]):
            for ln in wrap(said, SZ_BODY, W - 2 * MARGIN):
                f.text(MARGIN, y, ln, plan_t, fill=MUTED, maxw=W - 2 * MARGIN, row="rates-note")
                y += 22
    elif d_built:
        f.text(MARGIN, y, TX["rates_nocell"], [W_("no_lane"), W_("par_cells"), nothing_reserved_t(), merged_t("D")]
               + cells_t() + x_ring() + r_circuits(), fill=MUTED, maxw=W - 2 * MARGIN, row="rates-note")
        y += 22
    else:
        f.text(MARGIN, y, TX["rates_nocircuit"],
               plan_t if not ST["merged"] else [W_("aim_nocircuit"), notyet_t("D"), nothing_reserved_t(),
                                                 notyet_all_t()] + cells_t() + x_ring() + r_circuits(),
               fill=MUTED, maxw=W - 2 * MARGIN, row="rates-note")
        y += 22
    f.H = y
    return f


def fig_parcels():
    reg = load("gates/parcels.json")
    registered = reg["registered"]
    reg_ids = [p["id"] for p in registered]
    res_cells, later = ST["cells"], ST["second"]   # each reserved parcel sorted by its own entry (groups)
    grp_t = groups_t()
    merged, notyet = ST["merged"], ST["notyet"]
    stands = [pid for pid, _ in ST["stand_ins"]]
    loosers = [pid for pid, _ in ST["loosers"]]
    gate_src = gate_t()
    if not merged:
        work_t = T("the work file of every registered parcel is absent (%s)" % ", ".join(ST["works"]),
                   len(notyet) == len(reg_ids), {"work"})
        notyet_src = [W_("par_notrun"), work_t]
        state_src = notyet_src
        works_said = TX["par_works_none"]
        sub = TX["par_sub"]
    else:
        notyet_src = [W_("par_notrun"), notyet_all_t()]
        state_src = [W_("par_notrun"), W_("par_mark")] + [merged_t(i) for i in merged] + [notyet_t(i) for i in notyet]
        works_said = TX["par_works_some"].format(**{"merged": join_and(merged), "not yet": join_and(notyet)})
        sub = TX["par_sub_some"].format(**{"merged": join_and(merged), "not yet": join_and(notyet)})
    notyet_src = notyet_src + cells_t()
    dirs_t = T("no reserved parcel's directory exists (%s)" % ", ".join(ST["dirs"]), not ST["dir_present"], {"reserved"})
    x_merged, r_merged = "X" in merged, "R" in merged
    cells_m = ST["cells_merged"]
    x_src = x_ring() + [W_("par_x_gate"), W_("x_not_ours"), dirs_t] + cells_t() if x_merged else []
    r_src = r_circuits() + [W_("r_not_ours"), dirs_t] + cells_t() if r_merged else []
    cell_src = lambda pid: [merged_t(pid)] + B_(pid)
    cells_said = [s for pid in cells_m for s in [cell_note(pid)] + [w for _, w in LOUD.get(pid, [])]]
    cells_said += [TX["par_cells_schem"]] if cells_m else []
    n_reg = len(registered)
    reserved_said = ([count(len(res_cells), "cell parcel", "cell parcels", "the parcels figure's description: the "
                            "reserved cell parcels")] if res_cells else [])
    reserved_said += [count(len(later), "second-wave parcel", "second-wave parcels", "the parcels figure's description: "
                            "the second wave")]
    f = Fig("parcels", "Parcels and their gates", J("gates/parcels.json", '"registered"'),
            " ".join([TX["par_desc"].format(
                registered=count(n_reg, "registered parcel", "registered parcels", "the parcels figure's description: "
                                 "the registered parcels").capitalize(), ids=join_and(reg_ids),
                have=TX["par_desc_has" if n_reg == 1 else "par_desc_have"], works=works_said,
                reserved=join_and(reserved_said).capitalize())]
                + ([TX["par_x_desc"]] if x_merged else []) + ([TX["par_reference_desc"]] if r_merged else [])
                + cells_said
                + [TX["stand_warn"] + ": " + TX["stand_gate"].format(id=pid) for pid in stands]
                + [TX["looser_warn"] + ": " + s for pid in loosers
                   for s in looser_said(pid, "looser_gate", "looser_gate_some", id=pid)]),
            [J("gates/parcels.json", '"registered"'), J("gates/parcels.json", '"reserved"'), W_("par_reg")]
            + state_src + [W_("par_cells"), gate_src, dirs_t, grp_t] + x_src + r_src + cells_built()
            + [p for pid in stands for p in stand_t(pid)] + [p for pid in loosers for p in looser_t(pid)],
            desc_row="par-desc")
    f.header(J("gates/parcels.json", '"registered"'), sub, [W_("par_reg"), gate_src] + state_src, sub_row="par-sub")
    built_src = [W_("par_reg"), W_("par_mark"), gate_src] + [merged_t(i) for i in merged]
    waits_src = [W_("par_reg"), gate_src] + notyet_src
    f.key(100, ([(TX["par_key_built"], "built", built_src, "par-built")] if merged else [])
          + [(TX["par_key_waits"], "waits", waits_src, "par-waits"),
             (TX["par_key_reserved"], "reserved", [W_("par_dirs"), dirs_t], "par-key-reserved")])

    def registered_card(y, p):
        """One registered parcel's card, the width of the figure; its height is returned."""
        built, stand, looser = p["id"] in merged, p["id"] in stands, p["id"] in loosers
        look = CARDS["built" if built else "waits"]
        wx, ww = MARGIN + 10, W - 2 * MARGIN - 20
        warned = looser_lines(p["id"], "looser_card", "looser_card_some", ww - 20) if looser else []
        loud = ([(ln, cell_src(p["id"]), k == 0) for k, (_, words) in enumerate(LOUD.get(p["id"], []))
                 for ln in wrap(words, SZ_BODY, ww - 20, "bold" if k == 0 else "sans")] if built else [])
        bg = look["fill"]
        h = (58 + (f.loud_h(len(loud)) + 10 if loud else 0) + (f.warning_h(1) + 10 if stand else 0)
             + (f.warning_h(len(warned)) + 10 if looser else 0))
        f.rect(MARGIN, y, W - 2 * MARGIN, h, **look)
        f.text(MARGIN + 18, y + 37, p["id"], JS("gates/parcels.json", "id", p["id"]), size=SZ_TITLE,
               weight="bold", fill=BLUE, bg=bg)
        nm = JS("gates/parcels.json", "name", p["name"])
        lines = wrap(p["name"], SZ_BODY, 185, "bold")
        for k, ln in enumerate(lines):
            f.text(MARGIN + 58, y + 34 - 9 * (len(lines) - 1) + 18 * k, ln, nm, weight="bold", bg=bg, maxw=185)
        gl = JS("gates/parcels.json", "gate", p["gate"])
        wl = JS("gates/parcels.json", "work", p["work"])
        mx, px, sx = MARGIN + 252, MARGIN + 274, MARGIN + 510
        f.rect(mx, y + 12, 14, 14, fill=BLUE, stroke=BLUE, rx=2)
        f.text(px, y + 24, p["gate"], gl, font="mono", bg=bg, maxw=sx - px - 8)
        f.text(sx, y + 24, TX["par_status_written"], [W_("par_reg"), gl, gate_src], bg=bg, maxw=W - MARGIN - sx - 8,
               row="par-written")
        f.text(px, y + 46, p["work"], wl, font="mono", bg=bg, maxw=sx - px - 8)
        if built:
            f.rect(mx, y + 34, 14, 14, fill=BLUE, stroke=BLUE, rx=2)
            f.text(sx, y + 46, TX["par_status_merged"], [W_("par_mark"), wl, merged_t(p["id"])] + B_(p["id"]), bg=bg,
                   maxw=W - MARGIN - sx - 8, row="par-card")
        else:
            f.rect(mx, y + 34, 14, 14, fill=GROUND, stroke=AMBER, dashed=True, rx=2)
            f.text(sx, y + 46, TX["par_status_notyet"],
                   [W_("par_notrun"), wl, work_t if not merged else notyet_t(p["id"])], bg=bg, fill=AMBER,
                   maxw=W - MARGIN - sx - 8, row="par-card")
        wy = y + 58
        if loud:        # the words on which its gate's pass rests, first and loud, as its README puts them at its head
            f.loud(wx, wy, ww, loud, "par-loud")
            wy += f.loud_h(len(loud)) + 10
        if stand:
            f.warning(wx, wy, ww, TX["stand_warn"], [(TX["stand_card"], stand_t(p["id"]))], stand_t(p["id"]), "par-stand")
            wy += f.warning_h(1) + 10
        if looser:      # the stand-in's first, as the one command says them
            f.warning(wx, wy, ww, TX["looser_warn"], warned, looser_t(p["id"]), "par-looser")
        return h

    y = 144
    if merged:
        f.heading(y, TX["par_built_head"], [J("gates/parcels.json", '"registered"')] + built_src, BLUE, "par-built")
        y += 14
        for p in registered:          # the merged parcels that are not cell parcels, then the notes on X and R
            if p["id"] in merged and p["id"] not in cells_m:
                y += registered_card(y, p) + 8
        if x_merged:
            y += 16
            f.text(MARGIN, y, TX["par_x_ring_1"], x_src, fill=MUTED, maxw=W - 2 * MARGIN, row="par-x")
            f.text(MARGIN, y + 20, TX["par_x_ring_2"], x_src, fill=MUTED, maxw=W - 2 * MARGIN, row="par-x")
            y += 24
        if r_merged:
            y += 16
            f.text(MARGIN, y, TX["par_reference"], r_src, fill=MUTED, maxw=W - 2 * MARGIN, row="par-reference")
            y += 4
        if cells_m:                   # the merged cell parcels, then a note on the work of each
            y += 14 if (x_merged or r_merged) else 0
            for p in registered:
                if p["id"] in cells_m:
                    y += registered_card(y, p) + 8
            y -= 4
            for pid in cells_m:
                for ln in wrap(cell_note(pid), SZ_BODY, W - 2 * MARGIN):
                    y += 20
                    f.text(MARGIN, y, ln, cell_src(pid), fill=MUTED, maxw=W - 2 * MARGIN, row="par-cells")
            y += 20
            f.text(MARGIN, y, TX["par_cells_schem"], cells_built(), fill=MUTED, maxw=W - 2 * MARGIN, row="par-cells")
            y += 4
        y += 34
    start_said = False
    f.heading(y, TX["par_waits_head"], [J("gates/parcels.json", '"registered"')] + waits_src, BLUE, "par-waits")
    if ST["reg_cells"]:
        f.text(MARGIN, y + 22, TX["par_start"], [W_("par_start"), W_("par_cells"), grp_t], fill=MUTED,
               maxw=W - 2 * MARGIN, row="par-start")
        start_said = True
        y += 22
    y += 14
    for p in registered:
        if p["id"] not in merged:
            y += registered_card(y, p) + 8
    y += 26

    def reserved_card(x, y, w, h, p):
        id_src = JS("gates/parcels.json", "id", p["id"])
        nm = JS("gates/parcels.json", "name", p["name"])
        f.rect(x, y, w, h, **CARDS["reserved"])
        f.text(x + 14, y + 30, p["id"], id_src, size=SZ_TITLE, weight="bold", fill=AMBER)
        for k, ln in enumerate(wrap(p["name"], SZ_BODY, w - 62, "bold")):
            f.text(x + 52, y + 24 + 18 * k, ln, nm, weight="bold", maxw=w - 58)
        f.text(x + 14, y + h - 12, p["directories"][0], JS("gates/parcels.json", None, p["directories"][0]),
               font="mono", maxw=w - 20)

    cw4, g4, ch4 = 165, 13.33, 88
    if res_cells:
        f.heading(y, TX["par_reserved_head"], [W_("par_cells"), W_("par_dirs"), dirs_t, grp_t], AMBER, "par-reserved")
        if not start_said:
            f.text(MARGIN, y + 22, TX["par_start"], [W_("par_start"), W_("par_cells"), grp_t], fill=MUTED,
                   maxw=W - 2 * MARGIN, row="par-start")
            y += 22
        y += 14
        for i, p in enumerate(res_cells):
            reserved_card(MARGIN + i * (cw4 + g4), y, cw4, ch4, p)
        y += ch4 + 34
    f.heading(y, TX["par_second_head"], [W_("par_second"), JS("gates/parcels.json", "enters", SECOND), grp_t],
              AMBER, "par-second")
    y += 14
    for i, p in enumerate(later):
        reserved_card(MARGIN + i * (cw4 + g4), y, cw4, ch4, p)
    nx = MARGIN + len(later) * (cw4 + g4) + 6
    f.text(nx, y + 38, TX["par_noreserved_gate"], [W_("par_dirs"), dirs_t], fill=MUTED, maxw=W - MARGIN - nx,
           row="par-reserved")
    f.text(nx, y + 60, TX["par_noreserved_dirs"], [W_("par_dirs"), dirs_t], fill=MUTED, maxw=W - MARGIN - nx,
           row="par-reserved")
    f.H = y + ch4 + 28
    return f


def fig_method():
    own = OWN("the figure's own numbering of its boxes; the tree gives only that a gate is written before the work "
              "it judges and that a merge goes past a verifier")
    merged, notyet = ST["merged"], ST["notyet"]
    stands = [pid for pid, _ in ST["stand_ins"]]
    stand_src = [p for pid in stands for p in stand_t(pid)]
    loosers = [pid for pid, _ in ST["loosers"]]
    looser_src = [p for pid in loosers for p in looser_t(pid)]
    wx, ww = MARGIN + 62, W - 2 * MARGIN - 72          # the warnings in the first step's box
    lines = [ln for pid in loosers for ln in looser_lines(pid, "looser_gate", "looser_gate_some", ww - 20, id=pid)]
    steps = [
        ("1", "The lead writes the gate first", [W_("me_gate1"), W_("par_reg")],
         [("Each parcel's gate is the lead's, written before the work it judges,", [W_("me_gate1"), W_("par_reg")]),
          (TX["me_stubs"], [W_("me_stub"), controls_t()], "me-stubs")]),
        ("2", "The parcel builds what must pass the gate", W_("me_writer"),
         [("A brief lists the parcel's files.", W_("me_brief")),
          ("It may add tests and may not change the gate.", W_("me_writer"))]),
        ("3", "A verifier is told to refute", W_("me_ver_plan"),
         [("It is given claims and files, not conclusions, on copies with planted errors.",
           [W_("me_ver1"), W_("me_ver_head")]),
          ("The lead writes the key first and discloses it after the verifier reports.", W_("me_ver_key"))]),
        ("4", "The work is merged", W_("me_merge"),
         [("Through a staging branch, with the full suite run before main moves.", W_("me_merge")),
          ("A later change to spec/ or a gate is a seam commit and goes past a verifier.", W_("me_seam"))]),
    ]
    f = Fig("method", "How the work is done", W_("me_title"),
            " ".join([TX["me_desc"].format(steps=count(len(steps) + 1, "step", "steps", "the method figure's "
                                                       "description").capitalize())]
                     + [TX["stand_warn"] + ": " + TX["stand_gate"].format(id=pid) for pid in stands]
                     + [TX["looser_warn"] + ": " + s for pid in loosers
                        for s in looser_said(pid, "looser_gate", "looser_gate_some", id=pid)]),
            [W_("me_gate1"), W_("me_writer"), W_("me_ver_plan"), W_("me_merge"), W_("me_one"), W_("me_one1"),
             W_("me_one3"), OWN("the figure's own description of its drawing")] + stand_src + looser_src,
            desc_row="me-desc" if stands or loosers else None)
    f.header(W_("me_title"), "\"No claim rests on an agent's say-so.\" (PLAN.md section 8)", [W_("me_say"), W_("me_sec8")])
    y, gap = 100, 26
    for k, (no, head, hsrc, body) in enumerate(steps):
        bh = 82 + ((f.warning_h(len(stands)) + 10 if stands else 0)            # the first step's box takes the warnings
                   + (f.warning_h(len(lines)) + 10 if loosers else 0) if k == 0 else 0)
        f.rect(MARGIN, y, W - 2 * MARGIN, bh, fill=PANEL, stroke=LINE)
        f.rect(MARGIN + 16, y + 20, 38, 38, fill=BLUE, stroke=BLUE, rx=19)
        f.text(MARGIN + 35, y + 46, no, own, size=SZ_HEAD, weight="bold", fill=GROUND, anchor="middle", bg=BLUE)
        f.text(MARGIN + 74, y + 28, head, hsrc, size=SZ_HEAD, weight="bold", bg=PANEL, maxw=W - 2 * MARGIN - 80)
        for q, (ln, src, *row) in enumerate(body):
            f.text(MARGIN + 74, y + 50 + 20 * q, ln, src, fill=INK, bg=PANEL, maxw=W - 2 * MARGIN - 80,
                   row=row[0] if row else None)
        wy = y + 82
        if k == 0 and stands:
            f.warning(wx, wy, ww, TX["stand_warn"],
                      [(TX["stand_gate"].format(id=pid), stand_t(pid)) for pid in stands], stand_src, "me-stand")
            wy += f.warning_h(len(stands)) + 10
        if k == 0 and loosers:     # the stand-in's first, as the one command says them
            f.warning(wx, wy, ww, TX["looser_warn"], lines, looser_src, "me-looser")
        f.arrow(W / 2, y + bh, W / 2, y + bh + gap - 2)
        y += bh + gap
    f.rect(MARGIN, y, W - 2 * MARGIN, 102, fill=BLUE_TINT, stroke=BLUE)
    f.rect(MARGIN + 16, y + 20, 38, 38, fill=BLUE, stroke=BLUE, rx=19)
    f.text(MARGIN + 35, y + 46, str(len(steps) + 1), own, size=SZ_HEAD, weight="bold", fill=GROUND, anchor="middle",
           bg=BLUE)
    f.text(MARGIN + 74, y + 28, "The one command:", W_("me_one"), size=SZ_HEAD, weight="bold", bg=BLUE_TINT)
    f.text(MARGIN + 74 + 190, y + 28, "python -I gates/run", W_("me_one"), size=SZ_HEAD, weight="bold", font="mono",
           fill=BLUE, bg=BLUE_TINT)
    f.text(MARGIN + 74, y + 52, "It fails by name if the tree and the registry disagree,", W_("me_one1"), bg=BLUE_TINT,
           maxw=W - 2 * MARGIN - 80)
    f.text(MARGIN + 74, y + 72, "if a gate's file has changed without the registry changing,", W_("me_one2"),
           bg=BLUE_TINT, maxw=W - 2 * MARGIN - 80)
    f.text(MARGIN + 74, y + 92, "or if a registered parcel's gate does not pass.", W_("me_one3"), bg=BLUE_TINT,
           maxw=W - 2 * MARGIN - 80)
    y += 102 + 24
    if not merged:
        f.text(MARGIN, y, TX["me_today"], [W_("par_notrun"), T("the work file of every registered parcel is absent",
                                                               len(notyet) == len(ST["ids"]), {"work"})],
               fill=MUTED, maxw=W - 2 * MARGIN, row="me-today")
        f.H = y + 26
    else:
        ids = {"merged": join_and(merged), "not yet": join_and(notyet)}
        today = TX["me_today_one" if len(notyet) == 1 else "me_today_some"].format(**ids)
        run = TX["me_run_one" if len(merged) == 1 else "me_run_some"].format(**ids)
        for said, src in ((today, [W_("par_notrun")] + [notyet_t(i) for i in notyet]),
                          (run, [W_("par_runon"), W_("me_one3")] + [merged_t(i) for i in merged])):
            for ln in wrap(said, SZ_BODY, W - 2 * MARGIN):
                f.text(MARGIN, y, ln, src, fill=MUTED, maxw=W - 2 * MARGIN, row="me-today")
                y += 22
        f.H = y + 4
    return f


FIGURES = [("fig-aim.svg", fig_aim), ("fig-rates.svg", fig_rates), ("fig-parcels.svg", fig_parcels),
           ("fig-method.svg", fig_method)]


def build():
    for name, c in COLOURS.items():
        lum(c)
    keys = [row[0] for row in STATES]
    if len(set(keys)) != len(keys) or any(not row[5] <= KINDS for row in STATES):
        fail("make.py's STATES table has a key twice, or a fact that is not in KINDS")
    ST.clear()
    TKINDS.clear()
    ST.update(state())
    check_state(ST)
    out = []
    for name, fn in FIGURES:
        fg = fn()
        out.append((name, fg, fg.svg()))
    states_hold(out)
    return out


def states_hold(figs):
    """Each text that rests on a test of the tree names a row of STATES of its own figure, and that row's facts take
    in the kind of every test the text rests on, so that the one FAIL line of a state of that kind names the text.
    Held in the state drawn, and in no other: a text rests on other tests in another state."""
    rows = {row[0]: row for row in STATES}
    for name, texts, _ in rows_of(figs):
        for i, (what, t, pairs, row) in enumerate(texts, 1):
            kinds = set()
            for p, w in pairs:
                if p == "(tested)":
                    kinds |= TKINDS[w]
            where_ = "%s #%d (%s %r)" % (name, i, what, t[:50])
            if row is None:
                if kinds:
                    fail("%s rests on a test of the tree (%s) and names no row of make.py's STATES table, so no FAIL line "
                         "would name it" % (where_, ", ".join(sorted(kinds))))
                continue
            if row not in rows or rows[row][1] != name:
                fail("%s names the row %r, which make.py's STATES table does not have for %s" % (where_, row, name))
            if kinds - rows[row][5]:
                fail("%s rests on a test of the tree of kind %s, and its row %r of make.py's STATES table lacks it, so a "
                     "FAIL line for a state of that kind would not name it"
                     % (where_, ", ".join(sorted(kinds - rows[row][5])), row))


# ---------------------------------------------------------------------------------------------------
TAG = re.compile(r"<(/?)([A-Za-z][^\s>/]*)([^>]*)>")
ATTR = re.compile(r'\s+([A-Za-z_:][\w:.-]*)\s*=\s*("[^"]*"|\'[^\']*\')')


def holds_only_the_list(s):
    """What an SVG may hold: only the program's own element names and attribute names (case as written), the
    namespace as its only address, no markup but elements, no attribute value that reaches out."""
    probs = []
    if re.search(r"<[!?]", s):
        probs.append("a comment, declaration or instruction")
    if re.search(r"&(?!amp;|lt;|gt;)", s):
        probs.append("an entity other than amp, lt and gt")
    for m in TAG.finditer(s):
        closing, name, rest = m.group(1), m.group(2), m.group(3)
        if name not in ELEMENTS:
            probs.append("element <%s>" % name)
            continue
        if closing:
            continue
        left = rest
        for a in ATTR.finditer(rest):
            an, av = a.group(1), a.group(2)[1:-1]
            if an not in ATTRIBUTES:
                probs.append("attribute %s on <%s>" % (an, name))
            if an == "xmlns":
                if av != NAMESPACE:
                    probs.append("an address other than the namespace: %s" % av)
            elif re.search(r"//|:\s*/|data:|javascript:|url\(", av, re.I):
                probs.append("attribute %s of <%s> reaches out: %s" % (an, name, av[:40]))
            left = left.replace(a.group(0), "", 1)
        if left.strip() not in ("", "/"):
            probs.append("unparsed markup in <%s>" % name)
    return sorted(set(probs))


def checks(figs):
    bad = 0
    worst = 99.0
    for name, fg, s in figs:
        b = s.encode("utf-8")
        probs = []
        if b"\r" in b or not b.endswith(b"\n") or b.startswith(b"\xef\xbb\xbf"):
            probs.append("line endings")
        if len(b) > MAX_BYTES:
            probs.append("over %d bytes" % MAX_BYTES)
        probs += ["holds " + p for p in holds_only_the_list(s)]
        if not fg.sizes:
            probs.append("no text")
        elif min(fg.sizes) < 14:
            probs.append("text under 14")
        for fill, bg, size in fg.pairs:
            c = contrast(fill, bg)
            worst = min(worst, c)
            if c < MIN_CONTRAST:
                probs.append("contrast %.2f %s on %s" % (c, fill, bg))
        if probs:
            bad += 1
            print("FAIL  %s: %s" % (name, "; ".join(probs)))
    pairs = sorted({(a, b) for _, fg, _ in figs for a, b, _ in fg.pairs})
    print("note  lowest text contrast over %d colour pairs: %.2f to 1 (needs %s)" % (len(pairs), worst, MIN_CONTRAST))
    return bad


def stray_files():
    allowed = set(FIGURE_FILES + OTHER_FILES)
    try:
        names = sorted(os.listdir(os.path.join(ROOT, OUT)))
    except OSError:
        return []
    full = lambda n: os.path.join(ROOT, OUT, n)
    return [n for n in names if n not in allowed
            and not (n == PASSED_OVER and os.path.isdir(full(n)) and not os.path.islink(full(n)))]


def parse_found(svg):
    """The texts the written SVG holds: its title, its description and every <text>, found by parsing it."""
    found = []
    for tag in ("title", "desc", "text"):
        found += [(m.start(), html.unescape(m.group(1))) for m in re.finditer(r"<%s[^>]*>(.*?)</%s>" % (tag, tag), svg)]
    return [t for _, t in sorted(found)]


def rows_of(figs):
    """For every figure, its title, description and texts, each with the pairs it was drawn with and its row of
    STATES (None if it names none)."""
    out = []
    for name, fg, s in figs:
        rows = [("title", fg.title, fg.title_src, None), ("description", fg.desc, fg.desc_src, fg.desc_row)]
        rows += [("text", t, p, r) for t, p, r in fg.texts]
        found = parse_found(s)
        if found != [t for _, t, _, _ in rows]:
            fail("the texts of %s found in its written SVG are not the texts the program drew" % name)
        out.append((name, rows, len(found)))
    return out


def sources_md(figs):
    o = ["# Sources of the texts in the figures", "",
         "Written whole by `python3 -I -B docs/figures/make.py`; `--check` compares it with what the program would write.",
         "Every title, description and text of every figure has a row, with the file of the tree and the words there.",
         "Each pair is looked up in the tree whenever the program runs (white space made one space on both sides) and",
         "the program stops if the words are not there. The check holds that the words stand in the file, not that",
         "they still mean what the figure says. A source shown as (tested) is a test of the tree itself; a source",
         "shown as (own to the figure) is a text that no words of the tree say. No line number is kept here, since a",
         "line moves when a file is edited: `python3 -I -B docs/figures/make.py --sources` prints the line where each",
         "pair stands now.", "",
         "Drawn for this state of the tree: merged, %s; not there yet, %s (gates/parcels.json and the work files)."
         % (join_and(ST["merged"]) if ST["merged"] else "none", join_and(ST["notyet"]) if ST["notyet"] else "none"),
         ""]
    for name, rows, found in rows_of(figs):
        o += ["## %s" % name, "", "Rows written by the program: %d. Titles, descriptions and texts found by parsing the "
              "written SVG: %d." % (len(rows), found), "",
              "| # | What | Text in the figure | Source: file, and the words there |", "|---|---|---|---|"]
        for i, (kind, t, pairs, row) in enumerate(rows, 1):
            cell = "<br>".join('%s: "%s"' % (p, w.replace("|", "&#124;")) for p, w in pairs)
            o.append("| %d | %s | `%s` | %s |" % (i, kind if row is None else "%s; row %s" % (kind, row),
                                                  t.replace("|", "&#124;"), cell))
        o.append("")
    o += ["## Texts that depend on the tree", "",
          "The program's own words in each text below are drawn from the program's TX table and quoted from it here; "
          "this table is the program's STATES table. A registered parcel is "
          "merged when its work file is a file of the tree, gates/parcels.json marks it merged and the program has "
          "words for its work (BUILT: %s); it is not there yet when its work file is absent and it is not marked. The "
          "%s cell parcels are those with every directory under %s, each registered or reserved: a registered one whose "
          "work is not there has its gate in its directory and nothing else. The other reserved parcels are the %s "
          "(entering it, no directory under %s). Any other state has no sentence: the "
          "program draws nothing and stops with one FAIL line naming the state and the texts of this table whose "
          "facts are of its kind. These are all such states, in the program's order: a registered gate's directory, "
          "a kit's manifest or a file of the interface missing; a registered gate's directory that is a link; a "
          "parcel id given twice; a parcel BUILT names that the registry does not "
          "register; a merged parcel whose README no longer holds the words BUILT cites; a reserved parcel's "
          "directory, or anything at its name, in the tree; a registered cell parcel with no work file whose directory "
          "is a link or holds anything beside its gate; a work file, a kit profile file or a reserved directory "
          "present in another letter case; a reserved parcel in neither group; a reserved parcel with other than one "
          "directory; cell parcels other in number than the README's words; a second wave other than the parcels the "
          "README names; a gate with no control that must fail or none that must pass; a gate whose every control that "
          "must pass is a stand-in, in other words than the figures have; a gate whose every control that must pass is "
          "judged at a looser line, in other words than the figures have; a work file present that is "
          "not a regular file, present and not marked, or marked and absent; a parcel merged that BUILT has no words "
          "for; the kits' profiles due with another parcel than %s; some kit profile files present while parcel %s is "
          "not merged, or one missing once it is; every parcel merged. Each text of the figures above that rests on a "
          "test of the tree names its row here (\"row\" in its What), and the program holds, in the state drawn, that "
          "the row's facts take in the kind of every such test."
          % (join_and(sorted(BUILT, key=lambda i: ST["ids"].index(i))), NUMWORDS[ST["n_cells"]], ST["cell_dir"],
             SECOND, ST["cell_dir"], PROFILE_PARCEL, PROFILE_PARCEL), "",
          "| Row | Figure | Text | The sentences it can take, and when | The test that chooses or holds it | Facts |",
          "|---|---|---|---|---|---|"]
    kits_said = count(len(ST["kit_ids"]), "kit", "kits", "SOURCES.md's table of texts that depend on the tree: the kits")
    for key, fig, what, says, test, facts in STATES:
        says = says.replace("{kits}", kits_said)
        o.append("| %s | %s | %s | %s | %s | %s |" % (key, fig, what.replace("|", "&#124;"), says.replace("|", "&#124;"),
                                                      test.replace("|", "&#124;"), ", ".join(sorted(facts)) or "none"))
    o.append("")
    return "\n".join(o)


def print_sources(figs):
    n = pairs_n = 0
    for name, rows, _ in rows_of(figs):
        for i, (kind, t, pairs, _) in enumerate(rows, 1):
            n += 1
            for path, words in pairs:
                pairs_n += 1
                ln = where(path, words)
                print("%s #%d %s  %s%s  %s  (text: %s)" % (name, i, kind, path, "" if ln is None else ":%d" % ln,
                                                         words, t[:60]))
    print("rows: %d  pairs: %d" % (n, pairs_n))


def _main(argv):
    figs = build()
    if "--sources" in argv:
        print_sources(figs)
        return 0
    bad = checks(figs)
    smd = sources_md(figs) + chr(10)
    for n in stray_files():
        print("FAIL  %s/%s: a file the program neither writes nor names" % (OUT, n))
        bad += 1
    if "--check" in argv:
        for name, fg, s in figs:
            path = os.path.join(ROOT, OUT, name)
            try:
                with open(path, "rb") as fh:
                    same = fh.read() == s.encode("utf-8")
            except OSError:
                same = False
            print("%s  %s/%s" % ("ok  " if same else "DIFF", OUT, name))
            bad += 0 if same else 1
        try:
            with open(os.path.join(ROOT, OUT, "SOURCES.md"), "rb") as fh:
                same = fh.read() == smd.encode("utf-8")
        except OSError:
            same = False
        print("%s  %s/SOURCES.md" % ("ok  " if same else "DIFF", OUT))
        bad += 0 if same else 1
        return 1 if bad else 0
    os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
    for name, fg, s in figs:
        with open(os.path.join(ROOT, OUT, name), "wb") as fh:
            fh.write(s.encode("utf-8"))
        print("wrote %s/%s (%d bytes)" % (OUT, name, len(s.encode("utf-8"))))
    with open(os.path.join(ROOT, OUT, "SOURCES.md"), "wb") as fh:
        fh.write(smd.encode("utf-8"))
    print("wrote %s/SOURCES.md" % OUT)
    return 1 if bad else 0


def main(argv):
    if len(argv) > 1 or any(a not in ARGUMENTS for a in argv):   # before anything is read or written
        print("FAIL  make.py takes no argument or one of %s, and was given %s: nothing was read or written"
              % (" and ".join(ARGUMENTS), " ".join(ascii(a) for a in argv)))
        return 2
    try:
        return _main(argv)
    except SystemExit as e:
        msg = str(e.code) if e.code is not None else ""
        print(msg if msg.startswith("FAIL") else "FAIL  " + msg)
        return 1
    except Exception as e:  # nothing ends in a traceback: one FAIL line, exit 1
        print("FAIL  the program met something it did not expect (%s: %s)" % (type(e).__name__, e))
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
