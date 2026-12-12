"""Writes the README's figures (SVG) from the tree's own data.

Run from anywhere:  python3 -I -B docs/figures/make.py          writes the figures
                    python3 -I -B docs/figures/make.py --check  writes nothing; compares

Python 3.12, standard library only.  Deterministic: no time, no random number, nothing of the machine.
It reads only files of the tree, by relative path from the tree's root (found from this file's place).

A number or name that a data file holds (spec/rates.json, gates/parcels.json, spec/targets.json,
spec/interface.json, env/kits.json) is read from that file.  The words a data file cannot give stand in
the WORDS table below, each with the file of the tree it rests on and the words as they stand there.

What the check holds.  Each pair (file, words) is looked up in the tree whenever the program runs, with every
run of white space made one space on both sides (so a quotation wrapped over a line end is found); a pair whose
words are not in the file stops the program, naming the file and the words.  It holds that the words STAND in
the file.  It does not hold that they still mean what the figure says, and it keeps no line number: a line moves
when a file is edited.   prints the line where each pair stands now.

    python3 -I -B docs/figures/make.py --sources   prints every text, its file, the line now, and the words
    --check also compares docs/figures/SOURCES.md (the table of every text and its source, written whole by the
    program from the SVG it writes) with what the program would write.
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
SZ_TITLE, SZ_HEAD, SZ_BODY, SZ_BIG = 22, 16, 14, 20  # no text below 14 in a 760 wide figure (12.9 at 700)
RX, SW = 8, 1.5  # corner radius, line weight
DASH = "7 5"
MARGIN = 30
CHAR = {"sans": 0.55, "bold": 0.64, "mono": 0.62}  # generous mean widths, used only to check that text fits

# ---------------------------------------------------------------------------------------------------
# The words the figures use that no data file gives: (file, the words as they stand in that file).
WORDS = {
    "aim_title": ("README.md", "OpenPHY is meant to become an open-source serial PHY"),
    "aim_lane": ("README.md", "a unified SerDes aiming to allow different adapters"),
    "aim_gen": ("README.md", "a designer gives it a process kit and it gives back a lane"),
    "aim_first": ("README.md", "It aims first at PCI Express Gen2 (5 Gb/s) on open process kits"),
    "aim_above": ("README.md", "with adapters for other protocols placed above one shared lane"),
    "aim_kit_open": ("README.md", "The first kit for silicon is not decided"),
    "aim_exists": ("docs/interface.md", "This is OpenPHY's own description of what a lane offers the logic above it."),
    "aim_nothing": ("README.md", "No circuit of the PHY exists yet."),
    "aim_kits_in": ("README.md", "the three open kits in it"),
    "aim_one_per": ("docs/interface.md", "one per protocol"),
    "aim_bits": ("docs/interface.md", "The lane does not know what the bits mean."),
    "aim_profile": ("PLAN.md", "a profile of numbers"),
    "aim_profile_tool": ("README.md", "which reads a kit's timing, layer and device files"),
    "aim_data": ("docs/interface.md", "A lane carries a raw parallel word with its clock"),
    "aim_services": ("docs/interface.md", "| Service | What the lane does |"),
    "rate_formula": ("spec/rates.json", "Line rate = N x f_osc / divider"),
    "rate_plan": ("spec/rates.json", "The ten line rates of the first range"),
    "rate_not_built": ("README.md", "No circuit of the PHY exists yet."),
    "rate_alt": ("spec/rates.json", "It is outside the band below and is reported, not adopted."),
    "par_title": ("README.md", "State, 2026-12-11"),
    "par_none": ("README.md", "No parcel's work is in the tree"),
    "par_reg": ("README.md", "each written before the work it judges"),
    "par_notrun": ("README.md", "gate as not run because its parcel's work does not exist"),
    "par_reserved": ("README.md", "the four cell parcels (`cells/`) are only reserved"),
    "par_start": ("README.md", "start when A's SG13G2 profile has passed its seam test"),
    "par_second": ("README.md", "then a second wave, the layout route and the"),
    "par_dirs": ("gates/parcels.json", "before that its directories are only reserved"),
    "me_title": ("README.md", "How the work is done"),
    "me_say": ("PLAN.md", "No claim rests on an agent's say-so."),
    "me_gate1": ("README.md", "Each parcel's gate is the lead's"),
    "me_gate2": ("README.md", "is run against a stub that"),
    "me_gate3": ("README.md", "must fail and one that must pass before the parcel starts"),
    "me_writer1": ("PLAN.md", "The parcel builds what must"),
    "me_writer2": ("PLAN.md", "it may add tests and may not change the gate"),
    "me_brief": ("PLAN.md", "the briefs list"),
    "me_ver1": ("README.md", "A verifier is given claims and files, not conclusions"),
    "me_ver2": ("README.md", "the lead alters lines in what it hands over, writes the key first"),
    "me_ver3": ("README.md", "discloses it after the"),
    "me_ver4": ("PLAN.md", "\"Found nothing\" is an"),
    "me_merge1": ("PLAN.md", "Each merge goes through a staging branch"),
    "me_merge2": ("PLAN.md", "with the full suite run at the staging commit before main moves"),
    "me_seam": ("PLAN.md", "Any later change to a file under `spec/` or to a gate"),
    "me_one": ("README.md", "python -I gates/run"),
    "me_one1": ("README.md", "It fails by name if the tree and the registry disagree"),
    "me_one2": ("README.md", "if any file of a gate (code or data) has changed"),
    "me_one3": ("README.md", "if a registered parcel's gate does not pass"),
    "me_today": ("README.md", "the one command reports each registered"),
}

_files = {}


def normed(path):
    """The file's text with every run of white space made one space, and the line each character came from."""
    if path not in _files:
        with open(os.path.join(ROOT, path), "r", encoding="utf-8", newline="") as f:
            raw = f.read()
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
        raise SystemExit("FAIL  the tree does not bear out a word of a figure: %s does not hold %r" % (path, words))
    return (path, words)


def where(path, words):
    """The line, now, where the words start in the file (used by --sources only; never stored)."""
    text, lines = normed(path)
    return lines[text.index(words)]


def W_(key):
    return S(*WORDS[key])


def J(path, needle):
    """A source in a data file: the needle must stand in the file."""
    return S(path, needle)


def load(path):
    with open(os.path.join(ROOT, path), "r", encoding="utf-8") as f:
        return json.load(f)


def exists(path):
    return os.path.exists(os.path.join(ROOT, path))


def num(x):
    return "%g" % x


NUMWORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fmt(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


# ---------------------------------------------------------------------------------------------------
def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = lum(a), lum(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


class Fig:
    def __init__(self, name, title, desc):
        self.name, self.title, self.desc = name, title, desc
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
            raise SystemExit("text too long for its place (%d > %d): %r" % (est, maxw, s))
        assert size >= 14, s
        fam = ' font-family="%s"' % MONO if font == "mono" else ""
        wt = ' font-weight="bold"' if weight == "bold" else ""
        an = "" if anchor == "start" else ' text-anchor="%s"' % anchor
        self.parts.append('<text x="%s" y="%s" font-size="%s" fill="%s"%s%s%s>%s</text>'
                          % (fmt(x), fmt(y), size, fill, an, wt, fam, esc(s)))
        self.texts.append((s, src))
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
        head = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" '
                'aria-labelledby="t d" font-family=\'%s\'>\n' % (W, h, W, h, SANS))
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
    assert sorted(order) == sorted(protos), "protocol list of spec/rates.json changed"
    protos = order
    bits = iface["word_widths_bits"]
    bits_s = ", ".join(str(b) for b in bits[:-1]) + " or " + str(bits[-1])
    services = [s["id"] for s in iface["services"]]
    owns = ", ".join(iface["adapter_owns"])
    f = Fig("aim", "The aim: one lane under many protocols",
            "Diagram of OpenPHY's aim. A row of protocol adapters sits on a written-down interface, which sits on one "
            "shared lane. A process kit goes into a process profile and then a generator, which gives back the lane. "
            "Solid outlines mark what exists today (the interface and the three kits); dashed outlines mark the aim, "
            "which is not built.")
    f.header(W_("aim_title"), "A designer gives it a process kit; it gives back a lane. Dashed: not built.",
             W_("aim_gen"))
    f.legend(100, "exists today", W_("aim_exists"), "the aim: not built", W_("aim_nothing"))
    # Row A: adapters
    f.text(MARGIN, 144, "Adapters, one per protocol (aim)", W_("aim_one_per"), size=SZ_HEAD, weight="bold", fill=AMBER)
    f.text(MARGIN, 166, "An adapter owns: " + owns + ".", J("spec/interface.json", "adapter_owns"), fill=MUTED,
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
    f.text(cx, by + 28, "The lane's interface, written down", W_("aim_data"), size=SZ_HEAD, weight="bold", fill=BLUE,
           anchor="middle", bg=BLUE_TINT)
    f.text(cx, by + 52, "a raw parallel word of %s bits, transmit and receive" % bits_s,
           J("spec/interface.json", "word_widths_bits"), anchor="middle", bg=BLUE_TINT, maxw=640)
    sv1 = ", ".join(services[:3]) + ","
    sv2 = ", ".join(services[3:])
    f.text(cx, by + 72, "and %s services: %s" % (NUMWORDS[len(services)], sv1),
           J("spec/interface.json", '"id": "%s"' % services[0]), anchor="middle", bg=BLUE_TINT, maxw=640)
    f.text(cx, by + 90, sv2, J("spec/interface.json", '"id": "%s"' % services[-1]), anchor="middle", bg=BLUE_TINT,
           maxw=640)
    f.line(cx, by + bh, cx, by + bh + 22)
    # Row C: the lane
    ly, lh = 388, 64
    f.rect(MARGIN, ly, W - 2 * MARGIN, lh, fill=GROUND, stroke=AMBER, dashed=True)
    f.text(cx, ly + 28, "One shared lane, a unified SerDes (aim)", W_("aim_lane"), size=SZ_HEAD, weight="bold",
           fill=AMBER, anchor="middle")
    f.text(cx, ly + 50, "The lane does not know what the bits mean.", W_("aim_bits"), anchor="middle", fill=INK)
    # Row D: kit -> profile -> generator
    f.text(MARGIN, 496, "Open process kits, in the pinned image", W_("aim_kits_in"), size=SZ_HEAD, weight="bold",
           fill=BLUE)
    ky = 510
    for i, k in enumerate(kits):
        y = ky + i * 42
        f.rect(MARGIN, y, 170, 34, fill=BLUE_TINT, stroke=BLUE)
        f.text(MARGIN + 85, y + 22, k["id"], J("env/kits.json", '"id": "%s"' % k["id"]), anchor="middle", bg=BLUE_TINT,
               maxw=160)
    my = ky + 17 + 42  # mid of the stack
    f.arrow(210, my, 262, my)
    f.rect(262, my - 38, 190, 76, fill=GROUND, stroke=AMBER, dashed=True)
    f.text(357, my - 6, "Process profile", W_("aim_profile"), weight="bold", anchor="middle", maxw=180)
    f.text(357, my + 16, "a profile of numbers", W_("aim_profile"), anchor="middle", fill=MUTED, maxw=180)
    f.arrow(452, my, 504, my)
    f.rect(504, my - 38, 150, 76, fill=GROUND, stroke=AMBER, dashed=True)
    f.text(579, my - 6, "Generator", W_("aim_gen"), weight="bold", anchor="middle", maxw=140)
    f.text(579, my + 16, "(aim)", W_("aim_gen"), anchor="middle", fill=MUTED, maxw=140)
    f.arrow(579, my - 38, 579, ly + lh + 2)
    f.text(591, 480, "gives back a lane", W_("aim_gen"), fill=MUTED, maxw=150)
    # notes
    ny = ky + 3 * 42 + 22
    f.text(MARGIN, ny, "First aim: PCI Express Gen2 (5 Gb/s) on open process kits.", W_("aim_first"), maxw=W - 2 * MARGIN)
    f.text(MARGIN, ny + 22, "The first kit for silicon is not decided.", W_("aim_kit_open"), maxw=W - 2 * MARGIN)
    f.text(MARGIN, ny + 44, "No circuit of the PHY exists yet. The protocols are those of spec/rates.json.",
           W_("aim_nothing"), fill=MUTED, maxw=W - 2 * MARGIN)
    f.H = ny + 66
    return f


def fig_rates():
    d = load("spec/rates.json")
    rates = d["rates"]
    tg = load("spec/targets.json")["frame"]
    n = tg["n_interleave"]
    band = tg["band_ghz"]
    divs = sorted(tg["dividers"], reverse=True)
    freqs = sorted({r["f_osc_ghz"] for r in rates})
    for r in rates:  # the data's own arithmetic, checked every time
        if abs(n * r["f_osc_ghz"] / r["divider"] - r["line_rate_gbps"]) > 1e-9:
            raise SystemExit("FAIL  spec/rates.json: rate %s is not N x f_osc / divider" % r["id"])
        if not (r["divider"] in divs and band[0] <= r["f_osc_ghz"] <= band[1]):
            raise SystemExit("FAIL  spec/rates.json: rate %s lies outside the band or the dividers of spec/targets.json" % r["id"])
    alt = d["committed_alternative"]
    f = Fig("rates", "%s line rates from %s oscillator frequencies" % (NUMWORDS[len(rates)].capitalize(), NUMWORDS[len(freqs)]),
            "Grid of the %s line rates of the plan's first range. Each row is one oscillator frequency and each column "
            "one divider; a cell shows the line rate and the protocols that use it. Five oscillators between 1.25 and "
            "1.62 gigahertz give all ten rates, with N = 4. It is the plan; no oscillator or divider is built yet." % NUMWORDS[len(rates)])
    f.header(W_("rate_plan"), "Line rate = N x f_osc / divider, with N = %d. The plan: no oscillator is built yet." % n,
             W_("rate_formula"))
    x0, cw, cg = 200, 160, 10
    hy = 118
    f.text(MARGIN, hy + 4, "oscillator", J("spec/rates.json", '"f_osc_ghz"'), fill=MUTED, maxw=150)
    for j, dv in enumerate(divs):
        cx = x0 + j * (cw + cg) + cw / 2
        f.text(cx, hy + 4, "divider %d" % dv, J("spec/targets.json", '"dividers"'), weight="bold", anchor="middle",
               maxw=cw)
    ry0, rh, rg = 136, 62, 10
    for i, fr in enumerate(freqs):
        y = ry0 + i * (rh + rg)
        cnt = sum(1 for r in rates if r["f_osc_ghz"] == fr)
        fsrc = J("spec/rates.json", '"f_osc_ghz": %s,' % num(fr))
        f.rect(MARGIN - 6, y - 4, W - 2 * MARGIN + 12, rh + 8, fill=PANEL, stroke=PANEL)
        f.text(MARGIN + 6, y + 26, "%s GHz" % num(fr), fsrc, size=SZ_BIG, weight="bold", maxw=150)
        f.text(MARGIN + 6, y + 48, "serves %d rate%s" % (cnt, "" if cnt == 1 else "s"), fsrc, fill=MUTED, maxw=150)
        for j, dv in enumerate(divs):
            match = [r for r in rates if r["f_osc_ghz"] == fr and r["divider"] == dv]
            if not match:
                continue
            r = match[0]
            x = x0 + j * (cw + cg)
            src = J("spec/rates.json", '{"id": "%s"' % r["id"])
            f.rect(x, y, cw, rh, fill=BLUE_TINT, stroke=BLUE)
            f.text(x + cw / 2, y + 26, "%s Gb/s" % num(r["line_rate_gbps"]), src, size=SZ_BIG, weight="bold",
                   anchor="middle", bg=BLUE_TINT, maxw=cw - 10)
            f.text(x + cw / 2, y + 47, ", ".join(r["protocols"]), src, anchor="middle", bg=BLUE_TINT, maxw=cw - 10)
    ny = ry0 + len(freqs) * (rh + rg) + 18
    f.text(MARGIN, ny, "Oscillator band %s to %s GHz; dividers %s (spec/targets.json)."
           % (num(band[0]), num(band[1]), ", ".join(str(v) for v in sorted(tg["dividers"]))),
           J("spec/targets.json", '"band_ghz"'), fill=INK, maxw=W - 2 * MARGIN)
    f.text(MARGIN, ny + 22, "Reported, not adopted: %s Gb/s from %s GHz with divider %d, below the band."
           % (num(alt["line_rate_gbps"]), num(alt["f_osc_ghz"]), alt["divider"]),
           W_("rate_alt"), fill=INK, maxw=W - 2 * MARGIN)
    f.text(MARGIN, ny + 44, "No circuit of the PHY exists yet.", W_("rate_not_built"), fill=MUTED, maxw=W - 2 * MARGIN)
    f.H = ny + 66
    return f


def fig_parcels():
    reg = load("gates/parcels.json")
    registered, reserved = reg["registered"], reg["reserved"]
    f = Fig("parcels", "Parcels and their gates",
            "Cards for the parcels of gates/parcels.json. Four registered parcels, M, A, X and D, each have a gate "
            "written and registered; the work of each is not there yet. Four cell parcels and two second-wave parcels "
            "are only reserved: a name and a directory, nothing more.")
    f.header(W_("par_title"), "Every registered gate is written; no parcel's work is in the tree yet.", W_("par_none"))
    f.legend(100, "written, in the tree", W_("par_reg"), "not there yet", W_("par_notrun"))
    f.text(MARGIN, 144, "Registered: the gate is written and registered", J("gates/parcels.json", '"registered"'),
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
        have = exists(work)
        gl = J("gates/parcels.json", '"gate": "%s"' % gate_dir)
        wl = J("gates/parcels.json", '"work": "%s"' % work)
        # gate row: a filled square, the path, the state in words
        mx, px, sx = MARGIN + 270, MARGIN + 292, MARGIN + 505
        f.rect(mx, y + 17, 14, 14, fill=BLUE, stroke=BLUE, rx=2)
        f.text(px, y + 30, gate_dir, gl, font="mono", bg=BLUE_TINT, maxw=210)
        f.text(sx, y + 30, "written, registered", W_("par_reg"), bg=BLUE_TINT, maxw=190)
        f.rect(mx, y + 46, 14, 14, fill=BLUE_TINT if have else GROUND, stroke=AMBER, dashed=not have, rx=2)
        f.text(px, y + 59, work, wl, font="mono", bg=BLUE_TINT, maxw=210)
        f.text(sx, y + 59, "present" if have else "not there yet", W_("par_notrun"),
               bg=BLUE_TINT, maxw=190)
        y += ch + cg
    # reserved cells
    cells = [r for r in reserved if r["enters"] == reserved[0]["enters"]]
    later = [r for r in reserved if r["enters"] != reserved[0]["enters"]]
    y += 26
    f.text(MARGIN, y, "Reserved, the cell parcels: a name and a directory only", W_("par_reserved"), size=SZ_HEAD,
           weight="bold", fill=AMBER)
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
    for i, p in enumerate(cells):
        reserved_card(MARGIN + i * (cw4 + g4), y, cw4, 96, p)
    y += 96 + 26
    f.text(MARGIN, y, "Reserved, the second wave", W_("par_second"), size=SZ_HEAD, weight="bold", fill=AMBER)
    y += 14
    for i, p in enumerate(later):
        reserved_card(MARGIN + i * (cw4 + g4), y, cw4, 96, p)
    f.text(MARGIN + 2 * (cw4 + g4) + 6, y + 40, "A reserved parcel has no gate yet:", W_("par_dirs"), fill=MUTED, maxw=330)
    f.text(MARGIN + 2 * (cw4 + g4) + 6, y + 62, "its directories are only reserved.", W_("par_dirs"), fill=MUTED, maxw=330)
    f.H = y + 96 + 28
    return f


def fig_method():
    f = Fig("method", "How the work is done",
            "Five steps as the README tells them: the lead writes a gate before the work; a writer builds what must "
            "pass it and may not change it; a verifier told to refute checks copies with planted errors; the work is "
            "merged through a staging branch; the one command, python -I gates/run, checks the tree against its "
            "registry and every registered gate.")
    f.header(W_("me_title"), "\"No claim rests on an agent's say-so.\" (PLAN.md section 8)", W_("me_say"))
    steps = [
        ("1", "The lead writes the gate first",
         [("Each parcel's gate is the lead's, written before the work it judges,", W_("me_gate1")),
          ("and run against a stub that must fail and one that must pass.", W_("me_gate3"))]),
        ("2", "A writer builds the parcel",
         [("A writer works to a brief that lists the files. It builds what must pass", W_("me_writer1")),
          ("the gate; it may add tests and may not change the gate.", W_("me_writer2"))]),
        ("3", "A verifier is told to refute",
         [("It is given claims and files, not conclusions, on copies with planted errors.", W_("me_ver1")),
          ("The lead writes the key first and discloses it after the verifier reports.", W_("me_ver2"))]),
        ("4", "The work is merged",
         [("Through a staging branch, with the full suite run before main moves.", W_("me_merge2")),
          ("A later change to spec/ or to a gate is a seam commit and is verified too.", W_("me_seam"))]),
    ]
    y, bh, gap = 100, 82, 26
    for k, (no, head, body) in enumerate(steps):
        f.rect(MARGIN, y, W - 2 * MARGIN, bh, fill=PANEL, stroke=LINE)
        f.rect(MARGIN + 16, y + 20, 38, 38, fill=BLUE, stroke=BLUE, rx=19)
        f.text(MARGIN + 35, y + 46, no, body[0][1], size=SZ_HEAD, weight="bold", fill=GROUND, anchor="middle", bg=BLUE)
        f.text(MARGIN + 74, y + 28, head, body[0][1], size=SZ_HEAD, weight="bold", bg=PANEL)
        for q, (ln, src) in enumerate(body):
            f.text(MARGIN + 74, y + 50 + 20 * q, ln, src, fill=INK, bg=PANEL, maxw=W - 2 * MARGIN - 80)
        f.arrow(W / 2, y + bh, W / 2, y + bh + gap - 2)
        y += bh + gap
    f.rect(MARGIN, y, W - 2 * MARGIN, 102, fill=BLUE_TINT, stroke=BLUE)
    f.rect(MARGIN + 16, y + 20, 38, 38, fill=BLUE, stroke=BLUE, rx=19)
    f.text(MARGIN + 35, y + 46, "5", W_("me_one"), size=SZ_HEAD, weight="bold", fill=GROUND, anchor="middle", bg=BLUE)
    f.text(MARGIN + 74, y + 28, "The one command:", W_("me_one"), size=SZ_HEAD, weight="bold", bg=BLUE_TINT)
    f.text(MARGIN + 74 + 190, y + 28, "python -I gates/run", W_("me_one"), size=SZ_HEAD, weight="bold", font="mono",
           fill=BLUE, bg=BLUE_TINT)
    f.text(MARGIN + 74, y + 52, "It fails by name if the tree and the registry disagree,", W_("me_one1"), bg=BLUE_TINT,
           maxw=W - 2 * MARGIN - 80)
    f.text(MARGIN + 74, y + 72, "if a gate's file has changed without the registry changing,", W_("me_one2"), bg=BLUE_TINT,
           maxw=W - 2 * MARGIN - 80)
    f.text(MARGIN + 74, y + 92, "or if a registered parcel's gate does not pass.", W_("me_one3"), bg=BLUE_TINT,
           maxw=W - 2 * MARGIN - 80)
    y += 102 + 24
    f.text(MARGIN, y, "Today every registered gate is reported as not run: no parcel's work exists yet.",
           W_("me_today"), fill=MUTED, maxw=W - 2 * MARGIN)
    f.H = y + 26
    return f


FIGURES = [("fig-aim.svg", fig_aim), ("fig-rates.svg", fig_rates), ("fig-parcels.svg", fig_parcels),
           ("fig-method.svg", fig_method)]


def build():
    out = []
    for name, fn in FIGURES:
        fg = fn()
        out.append((name, fg, fg.svg()))
    return out


def checks(figs):
    bad = 0
    worst = 99.0
    for name, fg, s in figs:
        b = s.encode("utf-8")
        probs = []
        if b"\r" in b or not b.endswith(b"\n") or b.startswith(b"\xef\xbb\xbf"):
            probs.append("line endings")
        if len(b) > 40000:
            probs.append("over 40 KB")
        if re.search(r"https?://", s.replace("http://www.w3.org/2000/svg", "")):
            probs.append("web address")
        if re.search(r"<(script|foreignObject|image|style)\b", s):
            probs.append("forbidden element")
        if min(fg.sizes) < 14:
            probs.append("text under 14")
        for fill, bg, size in fg.pairs:
            c = contrast(fill, bg)
            worst = min(worst, c)
            if c < 4.5:
                probs.append("contrast %.2f %s on %s" % (c, fill, bg))
        if probs:
            bad += 1
            print("FAIL  %s: %s" % (name, "; ".join(probs)))
    pairs = sorted({(a, b) for _, fg, _ in figs for a, b, _ in fg.pairs})
    print("note  lowest text contrast over %d colour pairs: %.2f to 1 (needs 4.5)" % (len(pairs), worst))
    return bad


def texts_of(svg):
    return [html.unescape(t) for t in re.findall(r"<text [^>]*>(.*?)</text>", svg)]


def rows_of(figs):
    """For every figure, its texts (read from its SVG) beside the source each was drawn with."""
    out = []
    for name, fg, s in figs:
        texts = texts_of(s)
        if texts != [t for t, _ in fg.texts]:
            raise SystemExit("FAIL  the texts of %s are not the texts the program drew" % name)
        out.append((name, [(t, src[0], src[1]) for t, src in fg.texts]))
    return out


def sources_md(figs):
    o = ["# Sources of the texts in the figures", "",
         "Written whole by `python3 -I -B docs/figures/make.py`; `--check` compares it with what the program would write.",
         "Every text of every figure stands in a row, found by script from the figure's SVG, with the file of the tree",
         "and the words there. Each pair is looked up in the tree whenever the program runs (white space made one space",
         "on both sides) and the program stops if the words are not there. The check holds that the words stand in the",
         "file, not that they still mean what the figure says. No line number is kept here, since a line moves when a",
         "file is edited: `python3 -I -B docs/figures/make.py --sources` prints the line where each stands now.", ""]
    for name, rows in rows_of(figs):
        o += ["## %s" % name, "", "Texts found in the SVG by script: %d. Rows of the table: %d." % (len(rows), len(rows)), "",
              "| # | Text in the figure | File | The words there |", "|---|---|---|---|"]
        for i, (t, path, words) in enumerate(rows, 1):
            o.append('| %d | `%s` | %s | "%s" |' % (i, t.replace("|", "&#124;"), path, words.replace("|", "&#124;")))
        o.append("")
    return "\n".join(o)


def print_sources(figs):
    n = 0
    for name, rows in rows_of(figs):
        for i, (t, path, words) in enumerate(rows, 1):
            n += 1
            print("%s #%d  %s:%d  %s  (text: %s)" % (name, i, path, where(path, words), words, t))
    print("rows: %d" % n)


def main(argv):
    figs = build()
    if "--sources" in argv:
        print_sources(figs)
        return 0
    bad = checks(figs)
    smd = sources_md(figs) + chr(10)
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


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
