"""What the generator knows of each kit: one entry of BOOK a kit, and the readers that take the kit's figures out of
the kit's own files at run time.

An entry holds names and places, and no figure: the kit's names for the devices and for their parameters, the words by
which a row of spec/reference.json calls them, and the files of the kit where the figures stand. The figures come from
those files (found under PDK_ROOT, held to env/manifests/ by env/inside.py) and from the kit's profile:

- the process section of a corner, from the profile;
- the supply of the kit's low-voltage devices: the profile's core_v, or, where the profile's is another device's (BOOK
  says which kit), the voltage that the device's own name carries (nfet_03v3 is 3.3 V);
- the unit of a size: metres, unless the kit's model files set `.option scale`;
- a device's terminals and the parameters it takes, from its `.subckt` line;
- the sizes a device can have: its least width and length from the kit's layout generator (Magic's <device>_defaults),
  and the range of the device's model from the model file.

Whatever is not found, or is found twice with two values, is refused by name (Refused). The kit's files are data: they
are read as text and never run.
"""
import io
import json
import os
import re
from decimal import Decimal

from sim import kits as runner
from spec import profile as profiles

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEAR = 1e-9                 # two sizes that differ by less than this, relatively, are one size

BOOK = {
    "sky130A": {
        "called": "{letter}fet_01v8",
        "supply": "the profile's core_v",
        "scale_file": "libs.tech/ngspice/all.spice",
        "fets": {"nmos": "sky130_fd_pr__nfet_01v8", "pmos": "sky130_fd_pr__pfet_01v8"},
        "fet_names": {"w": "w", "l": "l", "fingers": "nf"},
        "fet_file": "libs.ref/sky130_fd_pr/spice/{device}__{section}.pm3.spice",
        "fet_range": ("bins", "libs.ref/sky130_fd_pr/spice/{device}__{section}.pm3.spice", "{device}__model"),
        "fet_least": "libs.tech/magic/sky130A.tcl",
        "resistor": "sky130_fd_pr__res_generic_po",
        "resistor_called": "generic poly",
        "resistor_names": {"w": "w", "l": "l"},
        "resistor_file": "libs.tech/ngspice/sky130_fd_pr__model__r+c.model.spice",
        "resistor_least": "libs.tech/magic/sky130A.tcl",
    },
    "gf180mcuD": {
        "called": "{supply} V {letter}-device",
        "supply": "the device's name",         # the profile's core_v is the 5 V library's
        "scale_file": None,
        "fets": {"nmos": "nfet_03v3", "pmos": "pfet_03v3"},
        "fet_names": {"w": "w", "l": "l", "fingers": "nf"},
        "fet_file": "libs.tech/ngspice/sm141064.spice",
        "fet_range": ("bins of the section", "libs.tech/ngspice/sm141064.ngspice", "{device}"),
        "fet_least": "libs.tech/magic/gf180mcuD.tcl",
        "resistor": "ppolyf_u",
        "resistor_called": "unsalicided P+ poly",
        "resistor_names": {"w": "r_width", "l": "r_length"},
        "resistor_file": "libs.tech/ngspice/sm141064.spice",
        "resistor_least": "libs.tech/magic/gf180mcuD.tcl",
    },
    "ihp-sg13g2": {
        "called": "low-voltage {letter}-device",
        "supply": "the profile's core_v",
        "scale_file": None,
        "fets": {"nmos": "sg13_lv_nmos", "pmos": "sg13_lv_pmos"},
        "fet_names": {"w": "w", "l": "l", "fingers": "ng"},
        "fet_file": "libs.tech/ngspice/models/sg13g2_moslv_mod.lib",
        "fet_range": ("valid range", "libs.tech/ngspice/models/sg13g2_moslv_parm.lib",
                      {"nmos": "sg13g2_lv_nmos_psp", "pmos": "sg13g2_lv_pmos_psp"}),
        "fet_least": "libs.tech/magic/ihp-sg13g2-fet.tcl",
        "resistor": "rppd",
        "resistor_called": "unsalicided p-poly",
        "resistor_names": {"w": "w", "l": "l"},
        "resistor_file": "libs.tech/ngspice/models/resistors_mod.lib",
        "resistor_least": "libs.tech/magic/ihp-sg13g2-res.tcl",
    },
}


class Refused(Exception):
    """Something asked for that this generator cannot do, or a file that does not say what it needs."""


FAULTS = (Refused, profiles.ProfileError, RuntimeError)     # what a step can end in; sim/kits.py's own is RuntimeError


def plain(x):
    """A number as SPICE text: no exponent, no scale, twelve significant digits at most."""
    text = format(Decimal("%.12g" % (float(x) + 0.0)), "f")     # + 0.0: -0.0 is written 0
    return text.rstrip("0").rstrip(".") if "." in text else text


def load_json(path):
    """A JSON file, less what JSON does not have (NaN, Infinity) and less an object that gives one name twice."""
    def constant(name):
        raise Refused("%s holds %s, which is not a number" % (path, name))

    def pairs(items):
        out = {}
        for k, v in items:
            if k in out:
                raise Refused("%s gives '%s' twice in one object" % (path, k))
            out[k] = v
        return out

    try:
        with io.open(path, encoding="utf-8") as f:
            return json.load(f, parse_constant=constant, object_pairs_hook=pairs)
    except (OSError, ValueError) as exc:
        raise Refused("%s cannot be read as JSON: %s" % (path, exc))


# ------------------------------------------------------------------------------------- readers of a kit file's text
NUM = r"[-+]?[0-9]+\.?[0-9]*(?:e[-+]?[0-9]+)?"


def option_scale(text, where):
    """The metres of one written unit that a model file's `.option scale` sets (1.0u is 1e-6)."""
    got = set(re.findall(r"^\.option\s+scale\s*=\s*(%s)(u?)\s*$" % NUM, text, re.I | re.M))
    if len(got) != 1:
        raise Refused("%s: one `.option scale` is wanted, %d found" % (where, len(got)))
    value, micro = got.pop()
    return float(value) * (1e-6 if micro else 1.0)


def subckt(text, device, where):
    """(the terminals, the names of the parameters) that a file's `.subckt` line for the device declares, with its
    continuation lines and the `.param` lines directly under it."""
    lines = text.split("\n")
    at = [i for i, x in enumerate(lines) if re.match(r"\.subckt\s+%s(\s|$)" % re.escape(device), x, re.I)]
    if len(at) != 1:
        raise Refused("%s: one .subckt %s is wanted, %d found" % (where, device, len(at)))
    words = [re.sub(r"^\.subckt\s+\S+", "", lines[at[0]], flags=re.I)]
    for x in lines[at[0] + 1:]:
        x = x.strip()
        if x.startswith("+"):
            words.append(x[1:])
        elif re.match(r"\.param\s", x, re.I):
            words.append(x[6:])
        elif x and not x.startswith("*"):
            break
    text = re.sub(r"\s*=\s*", "=", re.sub(r"'[^']*'|\{[^}]*\}", "0", " ".join(words)))
    tokens = text.split()
    first = next((i for i, t in enumerate(tokens) if "=" in t), len(tokens))
    return tokens[:first], [t.split("=")[0].lower() for t in tokens[first:] if "=" in t]


def layout_least(text, device, where):
    """(least width, least length) in um: wmin and lmin of the device's <device>_defaults in the kit's Magic file."""
    m = re.search(r"^\s*proc\s+\S+::%s_defaults\s*\{\}\s*\{(.*?)^\}" % re.escape(device), text, re.M | re.S)
    out = []
    for name in ("wmin", "lmin"):
        got = re.findall(r"\b%s\s+(%s)" % (name, NUM), m.group(1)) if m else []
        if len(got) != 1:
            raise Refused("%s: %s_defaults gives no one %s" % (where, device, name))
        out.append(float(got[0]))
    return tuple(out)


def bins(text, model, where):
    """The bins of a binned model (`.model <model>.<n>` cards), each (lmin, lmax, wmin, wmax) in um; a bin holds a size
    from its least up to and not including its most, as the simulator chooses a bin."""
    out = set()
    for card in re.split(r"^\.model\s+", text, flags=re.M | re.I)[1:]:
        if not re.match(r"%s\.[0-9]+\s" % re.escape(model), card, re.I):
            continue
        box = []
        for name in ("lmin", "lmax", "wmin", "wmax"):
            got = re.findall(r"^\+.*?\b%s\s*=\s*(%s)" % (name, NUM), card.split("\n.", 1)[0], re.M | re.I)
            if len(got) != 1:
                raise Refused("%s: a card of %s gives %d values of %s" % (where, model, len(got), name))
            box.append(float(got[0]) * 1e6)
        out.add(tuple(box))
    if not out:
        raise Refused("%s holds no bin of %s" % (where, model))
    return sorted(out), False


def section_text(text, section, where):
    """The lines of `.lib <section>` up to its `.endl`."""
    m = re.search(r"^\.lib\s+%s\s*$(.*?)^\.endl\b" % re.escape(section), text, re.M | re.S | re.I)
    if not m:
        raise Refused("%s has no section %s" % (where, section))
    return m.group(1)


def valid_range(text, card, where):
    """The range that the note above a model's card gives ("Valid range for model: L = (a - b)um", "W = (c - d)um"),
    as one box in um, both ends inside."""
    m = re.search(r"^\.model\s+%s\s" % re.escape(card), text, re.M | re.I)
    notes = re.findall(r"Valid range for model:\s*L = \((%s) - (%s)\)um\s*\n\*\s*W = \((%s) - (%s)\)um" % ((NUM,) * 4),
                       text[:m.start()] if m else "")
    if not notes:
        raise Refused("%s gives no valid range above the card %s" % (where, card))
    return [tuple(float(x) for x in notes[-1])], True


# ------------------------------------------------------------------------------------------------------- a kit, opened
class Device(object):
    """One of the kit's devices: its model's name, its terminals, its parameters' names, and the sizes it can have."""

    def __init__(self, kit, model, names, declared, least, least_where, boxes=None, closed=True, range_where=None):
        self.kit, self.model, self.names = kit, model, names
        self.terminals, self.params = declared
        self.least, self.least_where = least, least_where
        self.boxes, self.closed, self.range_where = boxes, closed, range_where
        missing = [n for n in names.values() if n.lower() not in self.params]
        if missing:
            raise Refused("kit %s: %s declares no parameter %s" % (kit, model, ", ".join(missing)))

    def size_fault(self, w_um, l_um):
        """Why the device cannot be drawn this size (the width of one finger, and the length), or None."""
        for what, got, least in (("W", w_um, self.least[0]), ("L", l_um, self.least[1])):
            if got < least * (1 - NEAR):
                return "%s %s um is under the kit's least, %s um (%s)" % (what, plain(got), plain(least), self.least_where)
        if self.boxes is None:
            return None

        def holds(v, lo, hi):
            return v >= lo * (1 - NEAR) and (v <= hi * (1 + NEAR) if self.closed else v < hi * (1 - NEAR))

        if any(holds(l_um, b[0], b[1]) and holds(w_um, b[2], b[3]) for b in self.boxes):
            return None
        return "W %s um, L %s um is outside the model's range, W %s to %s um and L %s to %s um%s (%s)" % (
            plain(w_um), plain(l_um), plain(min(b[2] for b in self.boxes)), plain(max(b[3] for b in self.boxes)),
            plain(min(b[0] for b in self.boxes)), plain(max(b[1] for b in self.boxes)),
            "" if self.closed else ", the ends above not inside", self.range_where)


class Kit(object):
    """A kit's entry of BOOK with its profile and its files. Everything it answers is read when it is asked."""

    def __init__(self, name):
        if name not in BOOK:
            raise Refused("no kit named %r (this generator knows %s)" % (name, ", ".join(sorted(BOOK))))
        self.name, self.book = name, BOOK[name]
        listed = [k for k in load_json(os.path.join(ROOT, "env", "kits.json"))["kits"] if k["id"] == name]
        if len(listed) != 1:
            raise Refused("env/kits.json lists kit %s %d times" % (name, len(listed)))
        self.profile = profiles.load(os.path.join(ROOT, listed[0]["profile"]))
        if self.profile.kit != name:
            raise Refused("%s is the profile of %s, not of %s" % (listed[0]["profile"], self.profile.kit, name))
        self._text, self._devices = {}, {}

    def text(self, path):
        """The text of one of the kit's files, named from the kit's directory."""
        if path not in self._text:
            full = os.path.join(runner.pdk_root(), self.name, path)
            try:
                with io.open(full, encoding="utf-8", errors="replace") as f:
                    self._text[path] = f.read()
            except OSError as exc:
                raise Refused("kit %s: %s cannot be read: %s" % (self.name, path, exc))
        return self._text[path]

    def section(self, corner):
        """The process section of a corner of the profile, which the runner must know."""
        section = self.profile.corner(corner)["process_section"]
        if section not in runner.KITS[self.name]["sections"]:
            raise Refused("kit %s: the profile's section %s is not one sim/kits.py has" % (self.name, section))
        return section

    def supply_v(self):
        """The supply of the kit's low-voltage devices."""
        named = {float("%d.%s" % (int(a), b)) for a, b in
                 (m.groups() for m in (re.search(r"_([0-9]{2})v([0-9])$", d) for d in self.book["fets"].values()) if m)}
        if len(named) > 1:
            raise Refused("kit %s: its devices' names carry %d voltages" % (self.name, len(named)))
        if self.book["supply"] == "the device's name":
            if not named:
                raise Refused("kit %s: its devices' names carry no voltage" % self.name)
            return named.pop()
        supply = self.profile.supply("core_v").value()
        if named and named != {supply}:
            raise Refused("kit %s: the profile's core_v is %s V, and its devices' names say %s V" % (
                self.name, plain(supply), plain(named.pop())))
        return supply

    def called(self, letter=None):
        """The words by which a row names the kit's low-voltage devices, whole. With a kind ("n" or "p"): one device of it
        ("nfet_01v8", "3.3 V n-device", "low-voltage n-device"). With none: the devices of both kinds, as a ring's row
        names them ("nfet_01v8 and pfet_01v8 devices", "3.3 V devices", "low-voltage devices")."""
        words = self.book["called"].replace("{supply}", plain(self.supply_v()))
        if letter:
            return words.replace("{letter}", letter)
        if "{letter}-device" in words:
            return words.replace("{letter}-device", "devices")
        return "%s and %s devices" % (words.replace("{letter}", "n"), words.replace("{letter}", "p"))

    def many(self, letter):
        """The words by which a pair's row names the devices of a kind ("nfet_01v8 devices", "3.3 V n-devices")."""
        one = self.called(letter)
        return one + "s" if one.endswith("-device") else one + " devices"

    def length(self, um):
        """A size in micrometres as the kit's netlists write it."""
        unit = 1.0 if self.book["scale_file"] is None else option_scale(self.text(self.book["scale_file"]), self.book["scale_file"])
        if unit == 1.0:
            return plain(um) + "u"
        if abs(unit - 1e-6) < 1e-15:
            return plain(um)
        raise Refused("kit %s: its model files set a scale of %g m, which this generator does not write" % (self.name, unit))

    def fet(self, kind, section):
        """The kit's low-voltage device of a kind (nmos or pmos), with the range of its model in a section."""
        if kind not in self.book["fets"]:
            raise Refused("kit %s: no device of kind %r (there are: %s)" % (self.name, kind, ", ".join(sorted(self.book["fets"]))))
        if (kind, section) not in self._devices:
            model = self.book["fets"][kind]
            path = self.book["fet_file"].format(device=model, section=section)
            how, where, card = self.book["fet_range"]
            where = where.format(device=model, section=section)
            if how == "valid range":
                boxes, closed = valid_range(self.text(where), card[kind], where)
            elif how == "bins":
                boxes, closed = bins(self.text(where), card.format(device=model), where)
            else:                       # the section names the section of a second file that holds the device's cards
                m = re.search(r"^\.lib\s+'([^']+)'\s+(%s_[a-z]+)\s*$" % re.escape(model), section_text(self.text(where), section, where), re.M)
                if not m:
                    raise Refused("kit %s: %s names no cards of %s in section %s" % (self.name, where, model, section))
                where = os.path.join(os.path.dirname(where), m.group(1)).replace(os.sep, "/")
                boxes, closed = bins(section_text(self.text(where), m.group(2), where), card.format(device=model), where)
            least = self.book["fet_least"]
            self._devices[kind, section] = Device(self.name, model, self.book["fet_names"], subckt(self.text(path), model, path),
                                                  layout_least(self.text(least), model, least), least, boxes, closed, where)
        return self._devices[kind, section]

    def resistor(self):
        """The kit's unsalicided poly resistor. The kit's files give its least size and no greatest."""
        if "resistor" not in self._devices:
            model, path, least = self.book["resistor"], self.book["resistor_file"], self.book["resistor_least"]
            self._devices["resistor"] = Device(self.name, model, self.book["resistor_names"], subckt(self.text(path), model, path),
                                               layout_least(self.text(least), model, least), least)
        return self._devices["resistor"]
