"""Writes the README's figures (SVG) from the tree's own data.

Run from anywhere:  python3 -I -B docs/figures/make.py            writes the figures and SOURCES.md
                    python3 -I -B docs/figures/make.py --check    writes nothing; compares; exits 0 or 1
                    python3 -I -B docs/figures/make.py --sources  prints every cited pair with its line now

Python 3.12, standard library only.  Deterministic: no time, no random number, nothing of the machine.
It reads only files of the tree, by relative path from the tree's root (found from this file's place).

A number or name that a data file holds (spec/rates.json, gates/parcels.json, spec/targets.json,
spec/interface.json, env/kits.json) is read from that file; so are the counts and the lists in each
figure's title and description.  The words a data file cannot give stand in the WORDS table below, each
with the file of the tree it rests on and the words as they stand there.  The program's own sentences that
say what is not built stand once in the FX table.

What the check holds, and what it does not.
- Each cited pair (file, words) is looked up in the tree whenever the program runs, every run of white
  space made one space on both sides (so a quotation wrapped over a line end is found).  A pair whose words
  are not in the file stops the program with one FAIL line naming the file and the words.  That holds that
  the words STAND in the file; it does not hold that they still mean what the figure says.  No line number
  is kept anywhere: `--sources` prints the line where each pair stands now.
- Facts that a text rests on and no words of the tree say are TESTED on the tree itself (a file or
  directory exists or does not); such a source is shown as "(tested)" with what was tested.
- A text that is the figure's own (a step number) is shown as "(own to the figure)".
- If a registered parcel's work, a reserved parcel's directory, a kit's profile file or a "merged" mark is in
  the tree, the sentences of the figures that say nothing is built are false: the program stops with ONE
  FAIL line that names them (it does not write sentences of its own).
- --check also: compares each figure and docs/figures/SOURCES.md with what the program would write; holds
  every figure to a list of element names and attribute names (the two lists below, which are what the
  program writes) and to the namespace as its only address; refuses a file in docs/figures/ that the program
  neither writes nor names.
"""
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

# ---------------------------------------------------------------------------------------------------
# The words the figures use that no data file gives: (file, the words as they stand in that file).
WORDS = {
    "aim_above": ("README.md", "with adapters for other protocols placed above one shared lane"),
    "aim_gen": ("README.md", "OpenPHY is meant to become an open-source serial PHY, built as a generator: a designer "
                             "gives it a process kit and it gives back a lane"),
    "aim_first": ("README.md", "It aims first at PCI Express Gen2 (5 Gb/s) on open process kits"),
    "aim_lane": ("README.md", "a unified SerDes aiming to allow different adapters"),
    "aim_kit_open": ("README.md", "The first kit for silicon is not decided"),
    "aim_nothing": ("README.md", "No circuit of the PHY exists yet."),
    "aim_kits_in": ("README.md", "the three open kits in it"),
    "aim_one_per": ("docs/interface.md", "one per protocol"),
    "aim_bits": ("docs/interface.md", "The lane does not know what the bits mean."),
    "aim_iface": ("docs/interface.md", "# The lane's interface"),
    "aim_profile": ("PLAN.md", "a profile of numbers"),
    "aim_profile_tool": ("README.md", "layer and device files and writes its process profile"),
    "rate_formula": ("spec/rates.json", "Line rate = N x f_osc / divider"),
    "rate_plan": ("spec/rates.json", "The ten line rates of the first range"),
    "rate_alt": ("spec/rates.json", "It is outside the band below and is reported, not adopted."),
    "par_reg": ("README.md", "each written before the work it judges"),
    "par_none": ("README.md", "No parcel's work is in the tree"),
    "par_notrun": ("README.md", "the one command reports each registered gate as not run because its parcel's work "
                                "does not exist"),
    "par_reserved": ("README.md", "the four cell parcels (`cells/`) are only reserved"),
    "par_start": ("README.md", "start when A's SG13G2 profile has passed its seam test"),
    "par_second": ("README.md", "then a second wave, the layout route and the"),
    "par_dirs": ("gates/parcels.json", "A parcel is 'registered' once its gate exists; before that its directories "
                                       "are only reserved"),
    "me_title": ("README.md", "How the work is done"),
    "me_say": ("PLAN.md", "No claim rests on an agent's say-so."),
    "me_sec8": ("PLAN.md", "## 8. How a round is held"),
    "me_gate1": ("README.md", "Each parcel's gate is the lead's"),
    "me_stub": ("README.md", "is run against a stub that must fail and one that must pass before the parcel starts"),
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

# The sentences of the figures that say what is not built (so a file's coming into existence would make
# them false).  Each stands once here and is drawn from here.
FX = {
    "aim_legend_aim": "the aim: not built",
    "aim_adapters": "Adapters, one per protocol (aim)",
    "aim_lane_head": "One shared lane, a unified SerDes (aim)",
    "aim_gen_note": "(aim)",
    "aim_nocircuit": "No circuit of the PHY exists yet.",
    "rates_sub_plan": "The plan: no oscillator is built yet.",
    "rates_nocircuit": "No circuit of the PHY exists yet.",
    "par_sub": "Every registered gate is written; no parcel's work is in the tree yet.",
    "par_legend_notyet": "not there yet",
    "par_status_notyet": "not there yet",
    "par_reserved_head": "Reserved, the cell parcels: a name and a directory only",
    "par_noreserved_gate": "A reserved parcel has no gate yet:",
    "par_noreserved_dirs": "its directories are only reserved.",
    "me_today": "Today every registered gate is reported as not run: no parcel's work exists yet.",
}

# What would make each fixed sentence false, and what the program does then.  (key of FX, figure, what, what the
# program does).  Written into SOURCES.md.
FIXED_DOC = [
    ("aim_legend_aim", "fig-aim.svg", "a registered parcel's work file, a reserved parcel's directory, a kit's profile "
     "file, or a registered parcel marked merged, in the tree", "stops, one FAIL line naming the sentences"),
    ("aim_adapters", "fig-aim.svg", "an adapter existing: only the work file of parcel D is tested", "stops (D's work "
     "file); an adapter elsewhere is not tested"),
    ("aim_lane_head", "fig-aim.svg", "a lane existing: no file of the tree is the lane", "not tested; the nearest "
     "tests are the work files and reserved directories"),
    ("aim_gen_note", "fig-aim.svg", "a generator existing: no file of the tree is named for it", "not tested"),
    ("aim_nocircuit", "fig-aim.svg", "any work file, reserved directory, profile file or merged mark (a proxy: a "
     "circuit has no named file)", "stops, one FAIL line"),
    ("rates_sub_plan", "fig-rates.svg", "an oscillator or divider existing: tested through the directories of "
     "parcels F1 and F4 (cells/ring/, cells/rotator/) and every reserved directory", "stops, one FAIL line"),
    ("rates_nocircuit", "fig-rates.svg", "as for aim_nocircuit", "stops, one FAIL line"),
    ("par_sub", "fig-parcels.svg", "a registered parcel's work file present; a registered gate's directory missing",
     "stops, one FAIL line (work present: sentences false; gate directory missing: figure false)"),
    ("par_legend_notyet", "fig-parcels.svg", "as par_sub", "stops, one FAIL line"),
    ("par_status_notyet", "fig-parcels.svg", "the work file of that card present", "stops, one FAIL line"),
    ("par_reserved_head", "fig-parcels.svg", "a reserved parcel's directory present", "stops, one FAIL line"),
    ("par_noreserved_gate", "fig-parcels.svg", "a reserved parcel gaining a gate: it would move to the registry, "
     "which changes the data the figure reads", "the figure then differs from the committed one: --check says DIFF"),
    ("par_noreserved_dirs", "fig-parcels.svg", "a reserved parcel's directory present", "stops, one FAIL line"),
    ("me_today", "fig-method.svg", "any registered parcel's work file present", "stops, one FAIL line"),
]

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


def T(what, ok):
    """A source that is a test of the tree itself: what was tested; the program stops if the test fails."""
    if not ok:
        fail("a test of the tree that a figure rests on fails: %s" % what)
    return ("(tested)", what)


def OWN(what):
    """A text that is the figure's own and that no words of the tree say."""
    return ("(own to the figure)", what)


def W_(key):
    return S(*WORDS[key])


def J(path, needle):
    """A source in a data file: the needle must stand in the file."""
    return S(path, needle)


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


def num(x):
    return "%g" % x


NUMWORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}


def nw(n):
    if n not in NUMWORDS:
        fail("a count of %d has no number word in the program" % n)
    return NUMWORDS[n]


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
    def __init__(self, name, title, title_src, desc, desc_src):
        self.name, self.title, self.desc = name, title, desc
        self.title_src, self.desc_src = srcs(title_src), srcs(desc_src)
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
             maxw=None):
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
        self.texts.append((s, srcs(src)))
        self.pairs.add((fill, bg, size))
        self.sizes.add(size)

    def header(self, title_src, sub, sub_src):
        self.text(MARGIN, 44, self.title, title_src, size=SZ_TITLE, weight="bold", maxw=W - 2 * MARGIN)
        self.text(MARGIN, 70, sub, sub_src, fill=MUTED, maxw=W - 2 * MARGIN)

    def legend(self, y, solid_word, solid_src, dashed_word, dashed_src):
        self.rect(MARGIN, y - 13, 26, 16, fill=BLUE_TINT, stroke=BLUE)
        self.text(MARGIN + 36, y, solid_word, solid_src, fill=INK)
        x2 = MARGIN + 36 + int(len(solid_word) * SZ_BODY * 0.58) + 40
        self.rect(x2, y - 13, 26, 16, fill=GROUND, stroke=AMBER, dashed=True)
        self.text(x2 + 36, y, dashed_word, dashed_src, fill=INK)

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


def state():
    """What the tree holds now that the figures' 'not built' sentences depend on."""
    reg = load("gates/parcels.json")
    kits = load("env/kits.json")["kits"]
    works = [p["work"] for p in reg["registered"]]
    gates = [p["gate"] for p in reg["registered"]]
    dirs = [d for p in reg["reserved"] for d in p["directories"]]
    merged = [p["id"] for p in reg["registered"] if "merged" in p.v and p.v["merged"]]
    profiles = [k["profile"] for k in kits]
    manifests = [k["manifest"] for k in kits]
    st = {
        "works": works, "gates": gates, "dirs": dirs, "profiles": profiles, "manifests": manifests,
        "work_present": [w for w in works if exists(w)],
        "dir_present": [d for d in dirs if exists(d)],
        "profile_present": [p for p in profiles if exists(p)],
        "merged": merged,
        "gate_missing": [g for g in gates if not os.path.isdir(os.path.join(ROOT, g))],
        "manifest_missing": [m for m in manifests if not exists(m)],
        "interface_missing": [p for p in ("spec/interface.json", "docs/interface.md") if not exists(p)],
    }
    return st


def check_state(st):
    for key, what in (("gate_missing", "a registered gate's directory is missing"),
                      ("manifest_missing", "a kit's manifest file is missing"),
                      ("interface_missing", "a file of the lane's interface is missing")):
        if st[key]:
            fail("%s: %s; a figure shows it as existing" % (what, ", ".join(st[key])))
    now = []
    for key, what in (("work_present", "work file"), ("dir_present", "reserved directory"),
                      ("profile_present", "kit profile file"), ("merged", "parcel marked merged")):
        now += ["%s %s" % (what, x) for x in st[key]]
    if now:
        names = "; ".join("%s: '%s'" % (fig, FX[k]) for k, fig, _, _ in FIXED_DOC)
        fail("the tree now holds %s; these sentences of the figures say nothing is built and are to be rewritten "
             "(in make.py) before the figures are drawn again: %s" % (", ".join(now), names))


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
        fail("spec/rates.json no longer names the six protocols the aim figure draws (%s): it names %s"
             % (", ".join(order), ", ".join(protos)))
    protos = order
    bits = iface["word_widths_bits"]
    bits_s = ", ".join(str(b) for b in list(bits)[:-1]) + " or " + str(list(bits)[-1])
    services = [s["id"] for s in iface["services"]]
    owns_list = list(iface["adapter_owns"])
    owns = ", ".join(owns_list)
    kit_ids = [k["id"] for k in kits]
    no_built = T("no registered parcel's work file, no reserved parcel's directory, no kit profile file and no merged "
                 "mark is in the tree", not (ST["work_present"] or ST["dir_present"] or ST["profile_present"]
                                             or ST["merged"]))
    exist = srcs(T("spec/interface.json and docs/interface.md exist, and the manifest of each kit of env/kits.json "
                   "exists", not (ST["interface_missing"] or ST["manifest_missing"])),
                 J("env/kits.json", '"manifest": "%s"' % ST["manifests"][0]))
    f = Fig("aim", "The aim: one lane under many protocols", W_("aim_above"),
            "Diagram of OpenPHY's aim. A row of %s protocol adapters sits on a written-down interface, which sits on "
            "one shared lane. A process kit goes into a process profile and then a generator, which gives back the "
            "lane. Solid outlines mark what exists today (the interface and the %s kits); dashed outlines mark the "
            "aim, which is not built." % (nw(len(protos)), nw(len(kit_ids))),
            [W_("aim_above"), W_("aim_gen"), OWN("the figure's own description of its drawing"), exist[0]])
    f.header(W_("aim_above"), "A designer gives it a process kit; it gives back a lane.", W_("aim_gen"))
    f.legend(100, "exists today", exist[:1], FX["aim_legend_aim"], [W_("aim_nothing"), no_built])
    # Row A: adapters
    f.text(MARGIN, 144, FX["aim_adapters"], W_("aim_one_per"), size=SZ_HEAD, weight="bold", fill=AMBER)
    f.text(MARGIN, 166, "An adapter owns: " + owns + ".",
           J("spec/interface.json", '"adapter_owns": [%s]' % ", ".join('"%s"' % o for o in owns_list)), fill=MUTED,
           maxw=W - 2 * MARGIN)
    bw, gap = 108, 10.4
    ay, ah = 180, 58
    for i, p in enumerate(protos):
        x = MARGIN + i * (bw + gap)
        f.rect(x, ay, bw, ah, fill=GROUND, stroke=AMBER, dashed=True)
        ny = ay + 26 if i == 0 else ay + 34
        f.text(x + bw / 2, ny, p, J("spec/rates.json", '"%s"' % p), weight="bold", anchor="middle", maxw=bw - 8)
        if i == 0:
            f.text(x + bw / 2, ay + 46, "first aim", W_("aim_first"), fill=AMBER, anchor="middle")
        f.line(x + bw / 2, ay + ah, x + bw / 2, ay + ah + 22)
    # Row B: interface
    by, bh = 260, 106
    f.rect(MARGIN, by, W - 2 * MARGIN, bh, fill=BLUE_TINT, stroke=BLUE)
    cx = W / 2
    f.text(cx, by + 28, "The lane's interface, written down", [W_("aim_iface"), exist[0]], size=SZ_HEAD, weight="bold",
           fill=BLUE, anchor="middle", bg=BLUE_TINT)
    f.text(cx, by + 52, "a raw parallel word of %s bits, transmit and receive" % bits_s,
           S("docs/interface.md", "A lane carries a raw parallel word with its clock, in each direction: transmit and "
                                  "receive. The word is %s bits wide." % bits_s), anchor="middle", bg=BLUE_TINT, maxw=640)
    sv1 = services[:3]
    sv2 = services[3:]
    svc_key = J("spec/interface.json", '"services": [')
    f.text(cx, by + 72, "and %s services: %s," % (nw(len(services)), ", ".join(sv1)),
           [svc_key] + [J("spec/interface.json", '"id": "%s"' % s) for s in sv1], anchor="middle", bg=BLUE_TINT, maxw=640)
    f.text(cx, by + 90, ", ".join(sv2), [J("spec/interface.json", '"id": "%s"' % s) for s in sv2], anchor="middle",
           bg=BLUE_TINT, maxw=640)
    f.line(cx, by + bh, cx, by + bh + 22)
    # Row C: the lane
    ly, lh = 388, 64
    f.rect(MARGIN, ly, W - 2 * MARGIN, lh, fill=GROUND, stroke=AMBER, dashed=True)
    f.text(cx, ly + 28, FX["aim_lane_head"], W_("aim_lane"), size=SZ_HEAD, weight="bold", fill=AMBER, anchor="middle")
    f.text(cx, ly + 50, "The lane does not know what the bits mean.", W_("aim_bits"), anchor="middle", fill=INK)
    # Row D: kit -> profile -> generator
    f.text(MARGIN, 496, "The %s open kits" % nw(len(kit_ids)), [W_("aim_kits_in"), J("env/kits.json", '"kits": [')],
           size=SZ_HEAD, weight="bold", fill=BLUE)
    ky = 510
    for i, k in enumerate(kits):
        y = ky + i * 42
        f.rect(MARGIN, y, 170, 34, fill=BLUE_TINT, stroke=BLUE)
        f.text(MARGIN + 85, y + 22, k["id"], J("env/kits.json", '"id": "%s"' % k["id"]), anchor="middle", bg=BLUE_TINT,
               maxw=160)
    my = ky + 17 + 42  # mid of the stack
    f.arrow(210, my, 262, my)
    f.rect(262, my - 38, 190, 76, fill=GROUND, stroke=AMBER, dashed=True)
    f.text(357, my - 6, "Process profile", [W_("aim_profile_tool"), no_built], weight="bold", anchor="middle", maxw=180)
    f.text(357, my + 16, "a profile of numbers", W_("aim_profile"), anchor="middle", fill=MUTED, maxw=180)
    f.arrow(452, my, 504, my)
    f.rect(504, my - 38, 150, 76, fill=GROUND, stroke=AMBER, dashed=True)
    f.text(579, my - 6, "Generator", W_("aim_gen"), weight="bold", anchor="middle", maxw=140)
    f.text(579, my + 16, FX["aim_gen_note"], W_("aim_gen"), anchor="middle", fill=MUTED, maxw=140)
    f.arrow(579, my - 38, 579, ly + lh + 2)
    f.text(591, 480, "gives back a lane", W_("aim_gen"), fill=MUTED, maxw=150)
    # notes
    ny = ky + 3 * 42 + 22
    f.text(MARGIN, ny, "First aim: PCI Express Gen2 (5 Gb/s) on open process kits.", W_("aim_first"), maxw=W - 2 * MARGIN)
    f.text(MARGIN, ny + 22, "The first kit for silicon is not decided.", W_("aim_kit_open"), maxw=W - 2 * MARGIN)
    f.text(MARGIN, ny + 44, FX["aim_nocircuit"], [W_("aim_nothing"), no_built], fill=MUTED, maxw=W - 2 * MARGIN)
    f.text(MARGIN, ny + 66, "The protocols are those of spec/rates.json.", J("spec/rates.json", '"protocols"'),
           fill=MUTED, maxw=W - 2 * MARGIN)
    f.H = ny + 88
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
    alt = d["committed_alternative"]
    plan_t = T("no reserved parcel's directory and no registered parcel's work file is in the tree",
               not (ST["dir_present"] or ST["work_present"]))
    row_of = lambda r: J("spec/rates.json", json.dumps(r.v))
    ids = [r["id"] for r in rates]
    f = Fig("rates", "%s line rates from %s oscillator frequencies" % (nw(len(rates)).capitalize(), nw(len(freqs))),
            [W_("rate_plan")] + [J("spec/rates.json", '"f_osc_ghz": %s,' % num(fr)) for fr in freqs],
            "Grid of the %s line rates of the plan's first range. Each row is one oscillator frequency and each column "
            "one divider; a cell shows the line rate and the protocols that use it. %s oscillators between %s and %s "
            "gigahertz give all %s rates, with N = %s. It is the plan; no oscillator or divider is built yet."
            % (nw(len(rates)), nw(len(freqs)).capitalize(), num(band[0]), num(band[1]), nw(len(rates)), num(n)),
            [W_("rate_plan"), J("spec/targets.json", '"band_ghz": [ %s, %s ]' % (num(band[0]), num(band[1]))),
             J("spec/targets.json", '"n_interleave": %s' % num(n)), W_("aim_nothing"), plan_t])
    f.header(W_("rate_plan"), "Line rate = N x f_osc / divider, with N = %s. %s" % (num(n), FX["rates_sub_plan"]),
             [W_("rate_formula"), J("spec/targets.json", '"n_interleave": %s' % num(n)), W_("aim_nothing"), plan_t])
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
    f.text(MARGIN, ny + 44, FX["rates_nocircuit"], [W_("aim_nothing"), plan_t], fill=MUTED, maxw=W - 2 * MARGIN)
    f.H = ny + 66
    return f


def fig_parcels():
    reg = load("gates/parcels.json")
    registered, reserved = reg["registered"], reg["reserved"]
    reg_ids = [p["id"] for p in registered]
    res_cells = [r for r in reserved if r["enters"] == reserved[0]["enters"]]
    later = [r for r in reserved if r["enters"] != reserved[0]["enters"]]
    gate_t = T("the gate directory of every registered parcel exists (%s)" % ", ".join(ST["gates"]),
               not ST["gate_missing"])
    work_t = T("the work file of every registered parcel is absent (%s)" % ", ".join(ST["works"]),
               not ST["work_present"])
    dirs_t = T("no reserved parcel's directory exists (%s)" % ", ".join(ST["dirs"]), not ST["dir_present"])
    f = Fig("parcels", "Parcels and their gates", J("gates/parcels.json", '"registered"'),
            "Cards for the parcels of gates/parcels.json. %s registered parcels, %s, each have a gate written and "
            "registered; the work of each is not there yet. %s cell parcels and %s second-wave parcels are only "
            "reserved: a name and a directory, nothing more."
            % (nw(len(registered)).capitalize(), join_and(reg_ids), nw(len(res_cells)).capitalize(), nw(len(later))),
            [J("gates/parcels.json", '"registered"'), J("gates/parcels.json", '"reserved"'), W_("par_reg"),
             W_("par_notrun"), W_("par_reserved"), gate_t, work_t, dirs_t])
    f.header(J("gates/parcels.json", '"registered"'), FX["par_sub"], [W_("par_reg"), W_("par_none"), gate_t, work_t])
    f.legend(100, "written, in the tree", [W_("par_reg"), gate_t], FX["par_legend_notyet"], [W_("par_notrun"), work_t])
    f.text(MARGIN, 144, "Registered: the gate is written and registered", [J("gates/parcels.json", '"registered"'),
                                                                           W_("par_reg"), gate_t],
           size=SZ_HEAD, weight="bold", fill=BLUE)
    y = 158
    ch, cg = 74, 10
    for p in registered:
        pid = J("gates/parcels.json", '"id": "%s"' % p["id"])
        f.rect(MARGIN, y, W - 2 * MARGIN, ch, fill=BLUE_TINT, stroke=BLUE)
        f.text(MARGIN + 18, y + 47, p["id"], pid, size=SZ_TITLE, weight="bold", fill=BLUE, bg=BLUE_TINT)
        nm = J("gates/parcels.json", '"name": "%s"' % p["name"])
        lines = wrap(p["name"], SZ_BODY, 190, "bold")
        for k, ln in enumerate(lines):
            f.text(MARGIN + 54, y + (40 if len(lines) == 1 else 30 + 18 * k) + (4 if len(lines) == 1 else 0), ln, nm,
                   weight="bold", bg=BLUE_TINT, maxw=200)
        gate_dir = p["gate"]
        work = p["work"]
        gl = J("gates/parcels.json", '"gate": "%s"' % gate_dir)
        wl = J("gates/parcels.json", '"work": "%s"' % work)
        mx, px, sx = MARGIN + 270, MARGIN + 292, MARGIN + 505
        f.rect(mx, y + 17, 14, 14, fill=BLUE, stroke=BLUE, rx=2)
        f.text(px, y + 30, gate_dir, gl, font="mono", bg=BLUE_TINT, maxw=210)
        f.text(sx, y + 30, "written, registered", [W_("par_reg"), gl, gate_t], bg=BLUE_TINT, maxw=190)
        f.rect(mx, y + 46, 14, 14, fill=GROUND, stroke=AMBER, dashed=True, rx=2)
        f.text(px, y + 59, work, wl, font="mono", bg=BLUE_TINT, maxw=210)
        f.text(sx, y + 59, FX["par_status_notyet"], [W_("par_notrun"), wl, work_t], bg=BLUE_TINT, maxw=190)
        y += ch + cg
    y += 26
    f.text(MARGIN, y, FX["par_reserved_head"], [W_("par_reserved"), dirs_t], size=SZ_HEAD, weight="bold", fill=AMBER)
    f.text(MARGIN, y + 22, "They start when A's SG13G2 profile has passed its seam test.", W_("par_start"), fill=MUTED,
           maxw=W - 2 * MARGIN)
    y += 36

    def reserved_card(x, y, w, h, p):
        pid = J("gates/parcels.json", '"id": "%s"' % p["id"])
        nm = J("gates/parcels.json", '"name": "%s"' % p["name"])
        f.rect(x, y, w, h, fill=GROUND, stroke=AMBER, dashed=True)
        f.text(x + 14, y + 30, p["id"], pid, size=SZ_TITLE, weight="bold", fill=AMBER)
        for k, ln in enumerate(wrap(p["name"], SZ_BODY, w - 70, "bold")):
            f.text(x + 52, y + 24 + 18 * k, ln, nm, weight="bold", maxw=w - 58)
        f.text(x + 14, y + h - 12, p["directories"][0], J("gates/parcels.json", '"%s"' % p["directories"][0]),
               font="mono", maxw=w - 20)

    cw4, g4 = 165, 13.33
    for i, p in enumerate(res_cells):
        reserved_card(MARGIN + i * (cw4 + g4), y, cw4, 96, p)
    y += 96 + 26
    f.text(MARGIN, y, "Reserved, the second wave", [W_("par_second"), J("gates/parcels.json", '"enters": "second wave"')],
           size=SZ_HEAD, weight="bold", fill=AMBER)
    y += 14
    for i, p in enumerate(later):
        reserved_card(MARGIN + i * (cw4 + g4), y, cw4, 96, p)
    f.text(MARGIN + 2 * (cw4 + g4) + 6, y + 40, FX["par_noreserved_gate"], [W_("par_dirs"), dirs_t], fill=MUTED,
           maxw=330)
    f.text(MARGIN + 2 * (cw4 + g4) + 6, y + 62, FX["par_noreserved_dirs"], [W_("par_dirs"), dirs_t], fill=MUTED,
           maxw=330)
    f.H = y + 96 + 28
    return f


def fig_method():
    own = OWN("the figure's own numbering of its boxes; the tree gives only that a gate is written before the work "
              "it judges and that a merge goes past a verifier")
    work_t = T("the work file of every registered parcel is absent", not ST["work_present"])
    steps = [
        ("1", "The lead writes the gate first", [W_("me_gate1"), W_("par_reg")],
         [("Each parcel's gate is the lead's, written before the work it judges,", [W_("me_gate1"), W_("par_reg")]),
          ("and run against a stub that must fail and one that must pass.", W_("me_stub"))]),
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
            "%s steps: the lead writes a gate before the work; the parcel builds what must pass it and may not "
            "change it; a verifier told to refute checks copies with planted errors; the work is merged through a "
            "staging branch; the one command, python -I gates/run, checks the tree against its registry and every "
            "registered gate." % nw(len(steps) + 1).capitalize(),
            [W_("me_gate1"), W_("me_writer"), W_("me_ver_plan"), W_("me_merge"), W_("me_one"), W_("me_one1"),
             W_("me_one3"), OWN("the figure's own description of its drawing")])
    f.header(W_("me_title"), "\"No claim rests on an agent's say-so.\" (PLAN.md section 8)", [W_("me_say"), W_("me_sec8")])
    y, bh, gap = 100, 82, 26
    for k, (no, head, hsrc, body) in enumerate(steps):
        f.rect(MARGIN, y, W - 2 * MARGIN, bh, fill=PANEL, stroke=LINE)
        f.rect(MARGIN + 16, y + 20, 38, 38, fill=BLUE, stroke=BLUE, rx=19)
        f.text(MARGIN + 35, y + 46, no, own, size=SZ_HEAD, weight="bold", fill=GROUND, anchor="middle", bg=BLUE)
        f.text(MARGIN + 74, y + 28, head, hsrc, size=SZ_HEAD, weight="bold", bg=PANEL, maxw=W - 2 * MARGIN - 80)
        for q, (ln, src) in enumerate(body):
            f.text(MARGIN + 74, y + 50 + 20 * q, ln, src, fill=INK, bg=PANEL, maxw=W - 2 * MARGIN - 80)
        f.arrow(W / 2, y + bh, W / 2, y + bh + gap - 2)
        y += bh + gap
    f.rect(MARGIN, y, W - 2 * MARGIN, 102, fill=BLUE_TINT, stroke=BLUE)
    f.rect(MARGIN + 16, y + 20, 38, 38, fill=BLUE, stroke=BLUE, rx=19)
    f.text(MARGIN + 35, y + 46, nw(len(steps) + 1) and str(len(steps) + 1), own, size=SZ_HEAD, weight="bold", fill=GROUND,
           anchor="middle", bg=BLUE)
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
    f.text(MARGIN, y, FX["me_today"], [W_("par_notrun"), work_t], fill=MUTED, maxw=W - 2 * MARGIN)
    f.H = y + 26
    return f


FIGURES = [("fig-aim.svg", fig_aim), ("fig-rates.svg", fig_rates), ("fig-parcels.svg", fig_parcels),
           ("fig-method.svg", fig_method)]


def build():
    for name, c in COLOURS.items():
        lum(c)
    ST.clear()
    ST.update(state())
    check_state(ST)
    out = []
    for name, fn in FIGURES:
        fg = fn()
        out.append((name, fg, fg.svg()))
    return out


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
    return [n for n in names if n not in allowed]


def parse_found(svg):
    """The texts the written SVG holds: its title, its description and every <text>, found by parsing it."""
    found = []
    for tag in ("title", "desc", "text"):
        found += [(m.start(), html.unescape(m.group(1))) for m in re.finditer(r"<%s[^>]*>(.*?)</%s>" % (tag, tag), svg)]
    return [t for _, t in sorted(found)]


def rows_of(figs):
    """For every figure, its title, description and texts, each with the pairs it was drawn with."""
    out = []
    for name, fg, s in figs:
        rows = [("title", fg.title, fg.title_src), ("description", fg.desc, fg.desc_src)]
        rows += [("text", t, p) for t, p in fg.texts]
        found = parse_found(s)
        if found != [t for _, t, _ in rows]:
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
         "pair stands now.", ""]
    for name, rows, found in rows_of(figs):
        o += ["## %s" % name, "", "Rows written by the program: %d. Titles, descriptions and texts found by parsing the "
              "written SVG: %d." % (len(rows), found), "",
              "| # | What | Text in the figure | Source: file, and the words there |", "|---|---|---|---|"]
        for i, (kind, t, pairs) in enumerate(rows, 1):
            cell = "<br>".join('%s: "%s"' % (p, w.replace("|", "&#124;")) for p, w in pairs)
            o.append("| %d | %s | `%s` | %s |" % (i, kind, t.replace("|", "&#124;"), cell))
        o.append("")
    o += ["## Sentences that say what is not built", "",
          "Each stands once in the program (the FX table) and is drawn from there. What in the tree would make it "
          "false, and what the program does then:", "",
          "| Figure | Sentence | What would make it false | What the program does |", "|---|---|---|---|"]
    for key, fig, what, does in FIXED_DOC:
        o.append("| %s | `%s` | %s | %s |" % (fig, FX[key], what, does))
    o.append("")
    return "\n".join(o)


def print_sources(figs):
    n = pairs_n = 0
    for name, rows, _ in rows_of(figs):
        for i, (kind, t, pairs) in enumerate(rows, 1):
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
