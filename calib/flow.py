"""Parcel X's extraction flow: one way to run each open extractor in the image on each kit, for gate X to judge.

    python3 -I -B calib/flow.py offers <out.json>
    python3 -I -B calib/flow.py files <extractor> <kit> <out.json>
    python3 -I -B calib/flow.py extract <extractor> <kit> <gds> <cell> <out.spice> [<replace.json>]

The contract is calib/gate/README.md ("What the parcel provides"); what this file does, and why, is calib/README.md.

The extractors: Magic ("magic") and KLayout-PEX's 2.5D engine ("kpex"), each on SG13G2 ("ihp-sg13g2") and sky130A.
Magic is offered on both kits. KLayout-PEX is declared not offered on both (NOT_OFFERED gives the reason the gate
prints); `extract kpex` still works, for the parcel's own comparisons (calib/compare.py), and the gate never calls it.
Each extractor's extraction is run in ONE place, run_magic() and run_kpex(); each program is also started a second
time, for its version only (`magic --version` by magic_version(), `kpex --version` by kpex_version()), and by nothing
else. What happens between the extractor's own SPICE
and the netlist this file returns is to_allowed(), and it does only what the gate's allow-list forces
(calib/README.md, "Between the extractor and the netlist", card by card). Node names are compared with their case
folded, as the gate's reader and ngspice fold them. In the order to_allowed() takes them:

    - every line is stripped of blanks at both of its ends before it is judged, so a card written with blanks before
      it is shaped as one with none (the gate's refusal of a leading blank is never met by the flow's netlist);
      blank lines are dropped;
    - every dot-card of the extractor (.option scale, .subckt, .ends, .end, and any other: .include, .param ...) is
      dropped, and one '.subckt <cell> <ports>' and one '.ends' are written around the cards; the ports are the
      texts of the cell's labels in the GDS;
    - a ';' comment at the end of a line is cut (ngspice reads ';' as the start of a comment);
    - an R or C card of four fields whose value is a plain number written with no sign, not in mils, and not
      written as zero is shaped: the substrate node, as the extractor itself names it, is written as node 0; a node
      name the allow-list would not take as a plain name (KLayout-PEX's '\\$2') is written as a new plain name that
      no line of the file uses in any case; letters after the value's scale suffix ('1fF') are cut (ngspice ignores
      them); and the card is dropped if it then joins a node to itself (it adds nothing to any figure);
    - a C card whose value is written as zero (no digit but 0) is dropped: ngspice takes it as no capacitor;
    - every other card is written as the extractor wrote it, for the gate to refuse by name: an R card written as
      zero (ngspice takes it as a short, so dropping it would open its net), a value with a sign (a negative one
      among them, even one joining a node to itself), a value in mils ('1mil': ngspice reads 'mil' as a scale of its
      own, not as milli), a value that is no plain number, a card of other than four fields, a device.

Element names (C0, R1) are written as the extractor wrote them and never made unique: two cards of one name are
both written, for the gate to refuse.

No figure is computed, scaled, read from a table of this file's own, or chosen by the cell's name. The flow learns
nothing about a structure but its GDS (the extractor reads the shapes; this file reads only the labels' texts).

The extraction files. With replace.json ({"replace": {kit_file: copy}}) Magic reads each copy in place of the kit's
file it names. Magic runs in a working directory of the flow's own (made by tempfile.mkdtemp under the system's
temporary directory, never in the tree), empty but for what the flow writes there before Magic starts: one symbolic
link per file of the kit's technology (its main file and every file it includes), named as the kit names it,
pointing at the kit's own file or at the copy, and run.tcl. Magic looks for an 'include <name>' first in its working
directory, then in its own system directories, then in the directory of the file it loaded: the first place holds
the links, so every include is read from them, whatever stands in the output's directory or Magic's system
directories. Magic also reads files of its own installation and system that this flow does not choose: its sys/
directory's start-up files and minimum.tech, its display files, its Tcl library and Tcl's own (calib/README.md lists
them). Magic's files (<cell>.ext, <cell>.magic.spice) are read there and copied, with run.tcl, beside the output; the
directory is then removed (in a 'finally', so a flow that is killed leaves it behind). An output directory that
already holds a file or link of one of those three names is refused (exit 2) before Magic starts, so that nothing of
the caller's is replaced or written through. The GDS path and the cell name are written into run.tcl, so a path or
name holding a character Tcl acts on (anything but letters, digits and '_' '.' '-', and '/' in the path), or a cell
name starting with '-', is refused (exit 2). The log (the gate's process.log) gives each link's target and its
sha256. A replacement for a file this flow does not read is refused (exit 2): it is never ignored; so is a
replace.json that is not JSON or names a key twice. The version the flow gives is `magic --version`'s, and an
extraction whose Magic prints another version in its banner, or no banner, is refused (exit 2).

The labels are checked twice after the extraction, each check refusing (exit 2) with no netlist written. First, a
label whose text, folded, is one of the substrate's names, or is '0', the node this flow writes the substrate as, or
is 'gnd', which ngspice reads as its ground, node 0 (calib/tests/ngspice_ground.py), is refused: its net and the
substrate would be one node. Then, after to_allowed(), a label that is no node, folded, of the cards to_allowed()
shaped (a card passed on for the gate to refuse is not among them) is refused: its port would hold no card. Each
refusal names every label it refuses, sorted, and no other. At Magic both come after Magic's three files are copied
beside the output; at KLayout-PEX nothing is left beside it.
"""
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

# Magic: the kit's main technology file, and the substrate name the kit's own .magicrc sets ($SUB, which the
# extract section's 'substrate' line names): ihp-sg13g2.magicrc 'set SUB sub!', sky130A.magicrc 'set SUB VSUBS'.
# These are the only kit facts this file holds; the netlist's substrate is read back from Magic's own .ext file.
MAGIC_TECH = {"ihp-sg13g2": ("ihp-sg13g2.tech", "sub!"), "sky130A": ("sky130A.tech", "VSUBS")}
MAGIC_STYLE = "ngspice()"          # the extract style both kits name 'ngspice', its nominal variant '()'
MAGIC_SCRIPT = """tech load {tech}
puts "PX: tech [tech name], extract style {style}"
set SUB {sub}
gds read {gds}
load {cell}
select top cell
extract style {style}
extract all
extresist mindelay 0
extresist all
ext2spice format ngspice
ext2spice cthresh 0
ext2spice rthresh 0
ext2spice extresist on
ext2spice -o {out}
quit -noprompt
"""
TIMEOUT_S = 900                    # below the gate's 1200 s for one process of the flow

KPEX_PACKAGE = "klayout_pex_protobuf"
KPEX_CAP_TABLE = "tech/{kit}/capacitance/nominal.pb.json"
KPEX_REASON = ("KLayout-PEX's 2.5D engine, as the image holds it, writes no resistor (wire_r has no R path), and its "
               "capacitance tables are its own package's catalog (klayout_pex_protobuf, .json files), no kit file "
               "whose hash the gate holds. calib/README.md says what the lead would pin.")

OFFERED = [("magic", "ihp-sg13g2"), ("magic", "sky130A")]
NOT_OFFERED = [("kpex", "ihp-sg13g2", KPEX_REASON), ("kpex", "sky130A", KPEX_REASON)]
OWN_USE = [("kpex", "ihp-sg13g2"), ("kpex", "sky130A")]          # extract works; the gate is not offered it

PLAIN = re.compile(r"^[A-Za-z0-9_.\[\]#\\/:<>|-]+$")    # a node name the allow-list takes (its FIELD; no '$')
VALUE = re.compile(r"^([-+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][-+]?[0-9]+)?)(meg|[afpnumkgt])?([A-Za-z]*)$", re.I)
BANNER = re.compile(r"^Magic ([0-9]+\.[0-9]+) revision ([0-9]+)\b", re.M)   # the first line Magic prints when it starts
TCL_CELL = re.compile(r"^[A-Za-z0-9_.][A-Za-z0-9_.-]*$")   # a cell name written into run.tcl: nothing Tcl acts on
TCL_PATH = re.compile(r"^[A-Za-z0-9_./-]+$")              # the GDS's absolute path, the same and '/'


class FlowFault(Exception):
    """Something the flow will not do or cannot do; the message says what. Exit code 2."""


def say(text):
    sys.stdout.write(text + "\n")
    sys.stdout.flush()


def pdk_root():
    root = os.environ.get("PDK_ROOT")
    if not root or not os.path.isdir(root):
        raise FlowFault("PDK_ROOT is not set to a directory: the flow runs inside the tool image")
    return root


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def program(name):
    """A program found on PATH, started by its absolute path."""
    p = shutil.which(name)
    if not p:
        raise FlowFault("the program '%s' is not on PATH" % name)
    return os.path.abspath(p)


def run_program(args, cwd):
    say("PX: run %s (in %s)" % (" ".join(args), cwd))
    try:
        p = subprocess.run(args, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        raise FlowFault("%s did not end within %d s; it was stopped" % (os.path.basename(args[0]), TIMEOUT_S))
    text = p.stdout.decode("utf-8", "replace")
    sys.stdout.write(text)
    sys.stdout.flush()
    if p.returncode != 0:
        raise FlowFault("%s exited %d" % (os.path.basename(args[0]), p.returncode))
    return text


def last_line_out(args, timeout):
    try:
        p = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           timeout=timeout)
    except subprocess.TimeoutExpired:
        raise FlowFault("%s gave no version within %d s" % (" ".join(args), timeout))
    lines = [l.strip() for l in p.stdout.decode("utf-8", "replace").splitlines() if l.strip()]
    if p.returncode != 0 or not lines:
        raise FlowFault("%s gave no version (exit %d)" % (" ".join(args), p.returncode))
    return lines[-1]


def magic_version():
    return "magic " + last_line_out([program("magic"), "--version"], 60)


def kpex_version():
    return last_line_out([program("kpex"), "--version"], 120) + " (2.5D engine)"


# ------------------------------------------------------------------ the files each extractor reads

def magic_files(kit):
    """The files of the kit's Magic technology: its main technology file and every file it includes, in the order
    met, each looked up in the kit's magic directory (run_magic() links each by this name in Magic's working
    directory, where Magic looks for an include first). Returns [(name, absolute path in the kit)]."""
    d = os.path.join(pdk_root(), kit, "libs.tech", "magic")
    out, todo = [], [MAGIC_TECH[kit][0]]
    while todo:
        name = todo.pop(0)
        if any(n == name for n, _ in out):
            continue
        path = os.path.join(d, name)
        if not os.path.isfile(path):
            raise FlowFault("Magic's technology file %s is not in the kit" % path)
        out.append((name, path))
        with io.open(path, encoding="utf-8", errors="surrogateescape") as f:
            for line in f:
                w = line.split()
                if len(w) == 2 and w[0] == "include":
                    todo.append(w[1] if w[1].endswith(".tech") else w[1] + ".tech")
    return out


def has_extract_section(path):
    with io.open(path, encoding="utf-8", errors="surrogateescape") as f:
        return any(line.split() == ["extract"] for line in f)


def kpex_files(kit):
    """The one file of KLayout-PEX's own catalog, in its own Python package (not among the kit's files), that this
    flow names: the kit's capacitance table. The 2.5D engine reads other files of the catalog too (calib/README.md,
    "KLayout-PEX"); this list is not all it reads."""
    spec = importlib.util.find_spec(KPEX_PACKAGE)
    if spec is None or not spec.submodule_search_locations:
        raise FlowFault("the package %s is not in the image" % KPEX_PACKAGE)
    path = os.path.join(list(spec.submodule_search_locations)[0], KPEX_CAP_TABLE.format(kit=kit))
    if not os.path.isfile(path):
        raise FlowFault("KLayout-PEX holds no capacitance table for %s at %s" % (kit, path))
    return [path]


def extraction_files(ext, kit):
    """The files whose capacitance figures the extractor uses: for Magic, those of magic_files() that hold an
    'extract' section."""
    if ext == "magic":
        return [p for _, p in magic_files(kit) if has_extract_section(p)]
    return kpex_files(kit)


# ------------------------------------------------------------------ the layout's labels

def labels_of(gds, cell):
    """The texts of the cell's own labels, each once, in the order first met. The flow's only reading of the layout;
    the shapes are the extractor's to read."""
    if not os.path.isfile(gds):
        raise FlowFault("the GDS %s is not a file" % gds)
    import gdstk
    lib = gdstk.read_gds(gds)
    cells = [c for c in lib.cells if c.name == cell]
    if len(cells) != 1:
        raise FlowFault("the GDS %s holds %d cells named '%s'" % (gds, len(cells), cell))
    out = []
    for lab in cells[0].labels:
        if lab.text not in out:
            out.append(lab.text)
    if not out:
        raise FlowFault("the cell '%s' has no label, so its netlist would have no port" % cell)
    return out


# ------------------------------------------------------------------ between the extractor and the netlist

def is_zero(v):
    """A value written as zero: a plain number with no digit but 0 before its exponent (0, 0.0, -0, 0e5, 0.000p).
    Read from the text, never by float(): 1e-400, which float() takes to 0, is not written as zero."""
    m = VALUE.match(v)
    return bool(m) and not re.search(r"[1-9]", re.split(r"[eE]", m.group(1))[0])


def in_mils(m):
    """A value whose scale is ngspice's 'mil' (25.4e-6), which VALUE alone would read as 'm' and letters after it."""
    return (m.group(2) or "").lower() == "m" and m.group(3)[:2].lower() == "il"


def printable(x):
    return "".join(ch for ch in x if ch.isprintable())


def the_labels(labels):
    """The words that start a refusal of labels: "the label 'a' is" for one, "each of the labels 'a', 'b' is" for
    more, every label of the list quoted in the list's order, and no other."""
    named = ", ".join("'%s'" % p for p in labels)
    return ("the label %s is" if len(labels) == 1 else "each of the labels %s is") % named


def to_allowed(text, cell, ports, substrate):
    """The extractor's SPICE as the gate's allow-list takes it (module docstring). substrate is the set of names the
    extractor gives the substrate node. Node names are compared with their case folded, as the gate's reader and
    ngspice fold them. Returns (netlist text, {what was done: count}, [the nodes' names])."""
    done = {}

    def count(what):
        done[what] = done.get(what, 0) + 1
    subs = {x.lower() for x in substrate}
    renamed, spelled, taken = {}, {}, set()
    for raw in text.split("\n"):
        taken.update(x.lower() for x in raw.split())

    def node(x):
        if x.lower() in subs:
            return "0"
        if PLAIN.match(x):
            return x
        key = x.lower()
        if key not in renamed:
            k = len(renamed) + 1
            while "pxn%d" % k in taken:
                k += 1
            renamed[key] = "pxn%d" % k
            taken.add(renamed[key])
            count("wrote a node name the allow-list does not take as a plain name as a new one")
        spelled.setdefault(key, set()).add(x)
        return renamed[key]
    comments, cards, nodes = [], [], []
    for raw in text.split("\n"):
        s = raw.strip()
        if not s:
            continue
        if s.startswith("*"):
            comments.append(printable(s))
            continue
        if s.startswith("."):
            count("dropped the card %s" % s.split()[0].lower())
            continue
        if ";" in s:
            s = s.split(";", 1)[0].rstrip()
            count("cut a ';' comment")
            if not s:
                continue
        t = s.split()
        m = VALUE.match(t[3]) if t[0][0] in "RrCc" and len(t) == 4 else None
        if m and t[0][0] in "Cc" and is_zero(t[3]):
            count("dropped a C card written as zero")
            continue
        if m is None or m.group(1)[0] in "+-" or is_zero(t[3]) or in_mils(m):
            count("passed on a card the allow-list refuses")
            cards.append(s)
            continue
        a, b = node(t[1]), node(t[2])
        v = t[3]
        if m.group(3):
            v = m.group(1) + (m.group(2) or "")
            count("cut the letters after a value's scale suffix")
        if a.lower() == b.lower():
            count("dropped a card joining a node to itself")
            continue
        for x in (a, b):
            if x not in nodes:
                nodes.append(x)
        cards.append(" ".join([t[0], a, b, v]))
    head = ".subckt %s %s" % (cell, " ".join(ports))
    for key, new in sorted(renamed.items()):
        comments.append("* calib/flow.py: node %s is written %s" % (", ".join(sorted(printable(x) for x in spelled[key])), new))
    return "\n".join(comments + [head] + cards + [".ends"]) + "\n", done, nodes


# ------------------------------------------------------------------ the extractors, each called here and only here

def once_each(pairs):
    """json.load's object_pairs_hook: a key given twice in one object is refused (json.load alone keeps the last)."""
    keys = [k for k, _ in pairs]
    twice = sorted({k for k in keys if keys.count(k) > 1})
    if twice:
        raise FlowFault("replace.json gives the key %s twice" % ", ".join(repr(k) for k in twice))
    return dict(pairs)


def read_replace(path):
    if path is None:
        return {}
    try:
        with io.open(path, encoding="utf-8") as f:
            data = json.load(f, object_pairs_hook=once_each)
    except ValueError as exc:            # json.JSONDecodeError, and a file that is not UTF-8
        raise FlowFault("%s is not JSON: %s" % (path, exc))
    except OSError as exc:
        raise FlowFault("%s cannot be read: %s" % (path, exc))
    if not isinstance(data, dict) or sorted(data) != ["replace"] or not isinstance(data["replace"], dict):
        raise FlowFault("%s must hold exactly {'replace': {kit file: copy}}" % path)
    out = {}
    for k, v in data["replace"].items():
        if not (isinstance(k, str) and isinstance(v, str) and os.path.isfile(v)):
            raise FlowFault("%s: the replacement %r -> %r is not a file" % (path, k, v))
        if os.path.basename(k) != os.path.basename(v):
            raise FlowFault("%s: the copy %s does not keep the name of %s" % (path, v, k))
        out[os.path.normpath(k)] = os.path.abspath(v)
    return out


def run_magic(kit, gds, cell, replace, outdir):
    """Magic on one cell of the GDS, with the kit's technology files or the copies replace names in their place, in
    a working directory of the flow's own (module docstring). Returns (Magic's SPICE text, the substrate's names,
    [(name, file linked, sha256)], Magic's own output). Refuses, before Magic starts, an output directory that already
    holds a file or link of a name it copies there."""
    kept = ("run.tcl", cell + ".ext", cell + ".magic.spice")
    there = [n for n in kept if os.path.lexists(os.path.join(outdir, n))]
    if there:
        raise FlowFault("the output's directory %s already holds %s: the flow copies Magic's files there and would "
                        "replace a file or write through a link" % (outdir, ", ".join(there)))
    files = magic_files(kit)
    own = tempfile.mkdtemp(prefix="pxflow-magic-")
    try:
        cwd = own                       # Magic's working directory: the flow's own, holding only the links and run.tcl
        used, read = set(), []
        for name, path in files:
            target = replace.get(os.path.normpath(path), path)
            if target != path:
                used.add(os.path.normpath(path))
            os.symlink(target, os.path.join(own, name))
            read.append((name, target, sha256(target)))
            say("PX: Magic reads %s as %s (sha256 %s)" % (name, target, read[-1][2]))
        unused = sorted(set(replace) - used)
        if unused:
            raise FlowFault("replace.json names %s, which Magic does not read on %s (it reads %s)"
                            % (", ".join(unused), kit, ", ".join(p for _, p in files)))
        main, sub = MAGIC_TECH[kit]
        out = cell + ".magic.spice"
        with io.open(os.path.join(cwd, "run.tcl"), "w", encoding="utf-8", newline="\n") as f:
            f.write(MAGIC_SCRIPT.format(tech=os.path.join(own, main), sub=sub, gds=gds, cell=cell, style=MAGIC_STYLE, out=out))
        log = run_program([program("magic"), "-dnull", "-noconsole", "-rcfile", "/dev/null", "run.tcl"], cwd)
        for name in (cell + ".ext", out):
            if not os.path.isfile(os.path.join(cwd, name)):
                raise FlowFault("Magic wrote no %s (its output is in the log above)" % name)
        subs = set()
        with io.open(os.path.join(cwd, cell + ".ext"), encoding="utf-8", errors="replace") as f:
            for line in f:
                w = line.split()
                if len(w) > 1 and w[0] == "substrate":
                    n = w[1].strip('"')
                    subs |= {n, n.rstrip("!")}      # ext2spice writes a global name without its '!'
        if not subs:
            raise FlowFault("Magic's %s.ext names no substrate node" % cell)
        with io.open(os.path.join(cwd, out), encoding="utf-8", errors="replace") as f:
            text = f.read()
        for name in ("run.tcl", cell + ".ext", out):     # kept beside the output, for the record; read from cwd only
            if os.path.realpath(os.path.join(cwd, name)) != os.path.realpath(os.path.join(outdir, name)):
                shutil.copyfile(os.path.join(cwd, name), os.path.join(outdir, name))
    finally:
        shutil.rmtree(own, ignore_errors=True)
    return text, subs, read, log


def run_kpex(kit, gds, cell, replace, work, ports):
    """KLayout-PEX's 2.5D engine on one cell of the GDS, with its own catalog for the kit. Returns (its SPICE text,
    the substrate's names, [(name, file named, sha256)]). It runs in its output directory, made under the system's
    temporary directory and removed at the end (in a 'finally', so a flow that is killed leaves it behind)."""
    if replace:
        raise FlowFault("this flow cannot hand KLayout-PEX a changed copy of %s" % ", ".join(sorted(replace)))
    od = tempfile.mkdtemp(prefix="pxflow-kpex-")
    try:
        run_program([program("kpex"), "extract", "--pdk", kit, "--gds", gds, "--cell", cell, "--2.5D", "--mode", "RC",
                     "--threads", "1", "--out-dir", od], od)
        found = []
        for top, _, names in os.walk(od):
            found += [os.path.join(top, n) for n in names if n.endswith("_k25d_pex_netlist.spice")]
        if len(found) != 1:
            raise FlowFault("KLayout-PEX wrote %d 2.5D netlists for %s" % (len(found), cell))
        with io.open(found[0], encoding="utf-8", errors="replace") as f:
            text = f.read()
    finally:
        shutil.rmtree(od, ignore_errors=True)
    head = [l.split() for l in text.split("\n") if l.split() and l.split()[0].lower() == ".subckt"]
    if len(head) != 1:
        raise FlowFault("KLayout-PEX's netlist for %s has %d .subckt lines" % (cell, len(head)))
    subs = set(head[0][2:]) - set(ports)
    if len(subs) != 1:
        raise FlowFault("KLayout-PEX's .subckt for %s has ports %s: not one substrate beside the labels %s"
                        % (cell, head[0][2:], ports))
    return text, subs, [(os.path.basename(p), p, sha256(p)) for p in kpex_files(kit)]


def extract(ext, kit, gds, cell, out, replace_path):
    if (ext, kit) not in OFFERED + OWN_USE:
        raise FlowFault("this flow does not extract with %s on %s" % (ext, kit))
    replace = read_replace(replace_path)
    work = os.path.dirname(os.path.abspath(out))
    gds = os.path.abspath(gds)
    if ext == "magic" and not (TCL_CELL.match(cell) and TCL_PATH.match(gds)):
        raise FlowFault("the cell name %r or the GDS path %r holds a character Tcl acts on (run.tcl takes letters, "
                        "digits and '_' '.' '-', and '/' in the path)" % (cell, gds))
    ports = labels_of(gds, cell)
    if ext == "magic":
        text, subs, read, log = run_magic(kit, gds, cell, replace, work)
        who = magic_version()
        m = BANNER.search(log)
        ran = "magic %s.%s" % m.groups() if m else None
        if ran != who:
            raise FlowFault("the Magic that extracted gave %s in its banner and `magic --version` gives %s: the "
                            "version would not be the extracting Magic's" % (ran or "no version", who))
    else:
        text, subs, read = run_kpex(kit, gds, cell, replace, work, ports)
        who = kpex_version()
    # "0": node()'s substrate; "gnd": ngspice's own name for its ground, node 0 (calib/tests/ngspice_ground.py)
    ground = {s.lower() for s in subs} | {"0", "gnd"}
    same = sorted(p for p in ports if p.lower() in ground)
    if same:
        raise FlowFault("%s the substrate's name on %s or 0, the node this flow writes the substrate as, or gnd, which "
                        "ngspice reads as its ground: its net and the substrate would be one node"
                        % (the_labels(same), kit))
    net, done, nodes = to_allowed(text, cell, ports, subs)
    for what, n in sorted(done.items()):
        say("PX: between the extractor and the netlist: %s (%d)" % (what, n))
    no_node = sorted(p for p in ports if p.lower() not in {x.lower() for x in nodes})
    if no_node:
        raise FlowFault("%s no node of the extractor's cards as this flow shapes them: its port would hold no card"
                        % the_labels(no_node))
    prov = "* calib/flow.py: %s on %s, cell %s; read %s\n" % (who, kit, cell, "; ".join(
        "%s %s (sha256 %s)" % (n, p, h) for n, p, h in read))
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(prov + net)


# ------------------------------------------------------------------ the commands

def offers():
    v = magic_version()
    return {"offers": [{"extractor": e, "kit": k, "version": v} for e, k in OFFERED],
            "not_offered": [{"extractor": e, "kit": k, "reason": r} for e, k, r in NOT_OFFERED]}


def write_json(path, data):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1)
        f.write("\n")


def main(argv):
    try:
        if argv[:1] == ["offers"] and len(argv) == 2:
            write_json(argv[1], offers())
        elif argv[:1] == ["files"] and len(argv) == 4:
            if (argv[1], argv[2]) not in OFFERED + OWN_USE:
                raise FlowFault("this flow does not extract with %s on %s" % (argv[1], argv[2]))
            write_json(argv[3], {"extraction_files": extraction_files(argv[1], argv[2])})
        elif argv[:1] == ["extract"] and len(argv) in (6, 7):
            extract(argv[1], argv[2], argv[3], argv[4], argv[5], argv[6] if len(argv) == 7 else None)
        else:
            raise FlowFault("usage: flow.py offers OUT | files EXTRACTOR KIT OUT | extract EXTRACTOR KIT GDS CELL OUT [REPLACE]")
    except FlowFault as exc:
        sys.stderr.write("flow.py: %s\n" % exc)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
