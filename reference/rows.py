"""What is to be made, read out of a row of spec/reference.json.

A row is words. This file reads out of them what a circuit needs: which kind of circuit, the kind of device, its
width and length, the bias, a resistor's current, the temperature, a ring's stages and fingers. It knows forms of
words and no member: the same forms with other numbers in them give another circuit.

What each figure is read from:

- `made`: the circuit, the device, W and L; a resistor's width; a ring's stages, L and fingers.
- `conditions_words`, and the first clause of `figure_words` (up to its first ';': the conditions the figure itself was
  measured at; the later clauses are further figures): the bias, the temperature, a resistor's current and width, a
  ring's supply.
- "as for the n-device": what the row does not state itself is the nearest n-device row's above it, of the same kit.
- "the n-device of the row above" (or p-device): the device of the nearest row above, of the same kit, that makes one
  device of that kind in its own words ("one ..., W ... and L ..."). A row of pairs or a ring between is passed over.

The words of the forms read from `conditions_words` and `figure_words` are read in either case ("Gate and drain at 1.8 V",
"As for the n-device", "About 25 mV"); those of `made`, and units, are read only as they are written here.

**The rule of reading** (`Rows.read`): a figure with its unit that stands in one of these texts, and that no form of
words here has taken, is refused by name and never passed over. READ says for each thing what such a figure looks like,
whether or not a form takes it. ASIDE holds the few forms whose figures are of something else, each with its reason. A
figure without its unit is refused where it is the first number after the word "at", "temperature" or "temperatures", or
after "@", in its clause, and where it stands alone in its clause ("stated: 85;"). For this rule the clause ends only at
a "," or ";", so whatever stands between the word and the number is run over, words, brackets, a full stop and any other
mark among them, and so is whatever follows the number ("at 85", "at about 85", "at ~85", "at T=85", "at (about) 85",
"at approx. 85", "at85", "@ 85", "a temperature of 85", "at 85 or more"), unless a unit the reader knows follows it ("at
85 C or more"); a unit the reader does not know is none there ("at 1 MHz"). A unit of temperature that no form has taken
(ALONE: "C", "K", "F", "degrees", "deg", "Celsius", "centigrade", "kelvin", in either case, or a degree sign) is refused
wherever it stands ("85 --C", "85 \u2013 C"). A terminal named before those a bias form takes, joined to them by other
words than "and" or ",", is refused by name (`joined`). A plural ("gates", "drains", "sources", "bodies", "bulks") is
taken by no form, so it is refused by name before "at" ("drains at") and before those terminals in their clause, however
it is joined to them ("gates and the drain at 1.8 V", "sources and the body at 0 V"). Where a row states no gate
voltage, or no body, the words its bias is read from must not name that terminal, in either case, alone or in the plural
("gate", "Gates", "body", "BODIES", "bulk"), or the row is refused by name (`Rows.unnamed`); THRESHOLD below is the one
exception. What this rule does not see: a number without its unit that no "at", "temperature" or "@" stands before in
its clause ("T=85", "held to 85"), since the words hold many figures that have none; and what the words around a form
say of it ("no run was made with gate and drain at 1.8 V" is read as that bias).

What a row leaves unstated has one rule for each such thing, and each use of a rule is a note of the circuit, which the
generator prints:

- the gate of a device: at the supply (`None` here; the generator's bias step fills it in);
- the body: at the source;
- the temperature: the one temperature that the kit's other rows state;
- a resistor's current: the one measurement current that the set states ("measured at ... uA");
- a resistor's width and its count of squares: the gate's writer fixes them (the row says so on sky130A), so they are
  in reference/choices.json with their source, and not here;
- a ring's supply: the kit's (`None` here).

A device whose row states no fingers has one. That has no note.
"""
import os
import re
from dataclasses import dataclass, field

from reference.kitbook import ROOT, Refused, load_json, plain

# ----------------------------------------------------------------------------------------------------- the forms of words
N = r"([-+]?[0-9]+(?:\.[0-9]+)?)"
UNSIGNED = r"([0-9]+(?:\.[0-9]+)?)"
END = r"(?=[,;.)]| (?i:and) | (?i:in magnitude)\b|\Z)"            # what may follow a bias, a current or a width that a form takes
TERMINALS = r"\b((?i:(?:(?:gate|drain|source|body)(?:,? and |, ?)(?:the )?)*(?:gate|drain|source|body)))"
VDD = r"\b(?i:Vdd taken as) %s V\b" % UNSIGNED
BIAS = TERMINALS + r" (?i:at )?(?:%s V(?: (?i:(above|below) the source))?|((?i:Vdd))|(?i:the source))" % N + END + "|" + VDD
TEMPERATURE = r"(?<![\w.,])%s C\b" % N
CURRENT = r"\b(?i:measured at) %s uA\b" % N + END
WIDTH = r"(?<![\w.,])%s um (?i:wide)\b" % N + END
SUPPLY = r"\b(?i:from a) %s V (?i:regulator)\b" % UNSIGNED
SIZE = r"W %s um and L %s um\b" % (N, N)
ONE_DEVICE = r"one ([^,;]*?\b([np])(?:-device|fet_\w+)), %s" % SIZE
DEVICE_ABOVE = r"the ([np])-device of the row above(?=[;.]|\Z)"
AS_FOR = r"(?i:as for the n-device)(?=[,;.]|\Z)"
N_DEVICE = r"one [^,;]*?\bn(?:-device|fet_\w+), |the n-device of the row above\b"
RESISTOR = r"one resistor of the kit's ([^,;]+?)(?: kind)?(?:, %s um wide( or wider)?)?(?=;|\Z)" % N
PAIRS = r"a pair of ([^,;]*?) and a pair of ([^,;]*?), each device %s" % SIZE
RING = (r"a ring of ([0-9]+) inverting stages of ([^,;]+? devices) at L %s um, "
        r"each stage a p-device of width ([0-9]+) x %s um and an n-device of ([0-9]+) x %s um\b" % (N, N, N))
KIND = {"n": "nmos", "p": "pmos"}

# An exception to the rule of reading (ASIDE below holds the others): a voltage that opens `figure_words` ("0.50 V,
# 0.43 to 0.55", "about 25 mV for the n pair") is the row's own result, a threshold or a spread, and no condition it was
# measured at.
RESULT = r"\A(?i:about )?[0-9.]+ m?V(?=,| (?i:in magnitude)\b| (?i:for)\b|\Z)"
# The one exception to the rule on a terminal's note (`Rows.unnamed`): "the threshold is the gate voltage" (gf-s-match,
# sg-k-vtn) names the row's own result, the gate voltage that the measurement finds, and no bias of the gate.
THRESHOLD = r"\b(?i:the threshold is the gate voltage)\b"


# ------------------------------------------------------------------------- what a figure looks like, taken by a form or not
PLAIN = r"[-+]?[0-9]+(?:\.[0-9]+)?"


def figure(unit):
    """Any figure with the unit, and the whole of it: a range or a list ("-40 to 125 C", "1.2 V or 1.5 V") is one. The
    unit may follow the number after a hyphen, with a space or none on either side of it, whatever the unit ("a
    2-um-wide strip", "1.8-V", "27-C", "27 -C")."""
    return r"(?:%s\s*(?:%s)?\s*(?:to|or|and|-|/|\+/-)\s*)*%s\s*-?\s*(?:%s)" % (PLAIN, unit, PLAIN, unit)


MICRO = "[munpk\u00b5\u03bc]?"
LENGTH = r"(?:%sm|microns?|micromet(?:re|er)s?)\b" % MICRO
VOLT = r"(?:%s[Vv]|(?:milli)?volts?)\b" % MICRO
DEGREES = "(?:(?:degrees?|deg\\.?|\u00b0)?\\s*(?:C|K|F|Celsius|[Kk]elvins?)\\b|degrees?\\b|\u00b0)"
AMPS = r"(?:%sA|(?:nano|micro|milli)?amp(?:ere)?s?)\b" % MICRO
UNITS = "|".join((VOLT, r"V(?:dd|DD|cc|CC)\b", DEGREES, AMPS, LENGTH))          # every unit the reader knows
TERMINAL = r"\b(?:gates?|drains?|sources?|bod(?:y|ies)|bulks?)\b"              # a terminal, or more than one of a kind
VOLTAGES = figure(VOLT) + r"|\bV(?:dd|DD|cc|CC)\b|(?i:%s at\b)" % TERMINAL
ALONE = r"(?<![^\W\d])(?i:degrees?|deg|celsius|centigrade|kelvins?|[ckf])\b|[\u00b0\u2103]"   # a unit of temperature alone
READ = {                    # by thing: what a figure of it looks like, and the form that takes it
    "bias": (VOLTAGES, BIAS),
    "supply": (VOLTAGES, SUPPLY),
    "voltage": (VOLTAGES, r"(?!)"),                     # a resistor's: no form takes one
    "temperature": (figure(DEGREES) + "|" + ALONE, TEMPERATURE),
    "current": (figure(AMPS), CURRENT),
    "width": (figure(LENGTH) + r"(?:\s+(?:wide|long)\b)?|\b(?i:width|length) (?i:of|is) [0-9]|\b[0-9]+ (?i:(?:drawn )?squares)\b", WIDTH),
}
# Forms whose figures are of something other than the thing, so that they are neither taken nor refused, each with its
# reason; never a member's name.
ASIDE = {
    "width": "|".join((
        # the kit's table on what a strip of poly drawn at one width comes out as: a figure of the process, not of the
        # device that is made
        r"\b(?i:the electrical width of poly drawn) %s um (?i:as) %s um\b" % (N, N),
        # advice on what width to draw, not a width that was measured
        r"\b(?i:advise) %s um (?i:or wider)\b" % N)),
}
# A figure without its unit: the first number after the word "at", "temperature" or "temperatures", or after "@", in
# its clause, which here ends only at a "," or ";": whatever stands between them (any words and marks, brackets and a
# full stop among them) and whatever follows, if no unit the reader knows follows it ("at 85", "at ~85", "at T=85",
# "at about (85)", "at approx. 85", "at85", "a temperature of 85", "at 85 to 90"); or a number alone in its clause
# ("stated: 85;"). The word ends where no letter follows it.
JOIN = r"\s*(?i:to|or|and|-|/)\s*"
NO_UNIT = (r"(?P<no_unit>(?:\b(?i:at|temperatures?)(?![^\W\d])|@)[^\d,;]*?%s(?:%s%s)*(?![0-9]|\.[0-9]|%s[-+]?[0-9]|\s*-?\s*(?:%s))"
           r"|(?:\A|(?<=[,;:]))\s*%s(?=[,;)]|\.(?![0-9])|\Z))" % (PLAIN, JOIN, PLAIN, JOIN, UNITS, PLAIN))
SIZES = figure(LENGTH) + r"|[0-9]\s*x\s*[0-9]|[0-9][ -]fingers?\b"          # in `made`, after what a form there takes
WORDS = ("id", "kit", "built_by", "made", "conditions_words", "figure_words")    # what every row must have


@dataclass
class Circuit:
    """One circuit to make. sizes: by device (nmos, pmos or resistor), (the width of one finger, the length, the
    fingers), in um. bias: by kind, the gate's, the drain's and the body's voltage from the source, in V, signed; a
    gate of None is at the supply."""
    name: str
    kit: str
    shape: str                      # device, resistor, pairs or ring
    temperature_c: float
    sizes: dict
    bias: dict = field(default_factory=dict)
    current_ua: float = 0.0         # a resistor's
    supply_v: float = None          # a ring's own supply; None is the kit's
    stages: int = 0
    notes: list = field(default_factory=list)


def one(values, what):
    """The one value that the words give a thing, or None. The same value twice is one; two values are refused."""
    got = sorted(set(values))
    if len(got) > 1:
        raise Refused("%s: the words give %d values (%s)" % (what, len(got), "; ".join(plain(v) for v in got)))
    return got[0] if got else None


def choices():
    """The figures the rows leave to the gate's writer (reference/choices.json): each a number, or the file is refused."""
    got, out = load_json(os.path.join(ROOT, "reference", "choices.json")), {}
    for name in ("resistor_width_um", "resistor_squares"):
        value = got.get(name, {}).get("value") if isinstance(got, dict) and isinstance(got.get(name), dict) else None
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise Refused("reference/choices.json gives no number as %s" % name)
        out[name] = value
    return out


def joined(name, words, taken):
    """A terminal named before the terminals that a bias form takes, in their clause and after the figure taken before
    them, is joined to them by other words than "and" or "," ("gate/drain 1.8 V", "gate to drain at 1.2 V", "drain/body the
    source"), whatever follows: refused by name. A plural is taken by no form, so it is refused whatever joins it, "and"
    included ("gates and the drain at 1.8 V"). A clause ends at a "," or ";" with a space after it; one with none ends
    nothing here ("gate;drain at 0.9 V" is refused). Terminals with nothing a bias form takes after them ("the
    drain-source path") are not looked at here; where the row states no gate voltage or no body, `Rows.unnamed` refuses
    a gate or a body named anywhere in the words ("gate; drain at 0.9 V", "the body tied to the drain").

    The rule's cost: a terminal's name used otherwise in that clause is refused with them, though the words are honest:
    "the drain current with the gate at 1.8 V, drain at 1.8 V, source and body at 0 V" is refused at 'drain current with
    the gate'. The kits' own texts hold no such clause."""
    since = 0
    for t in taken:
        if t.group(1):                                  # not "Vdd taken as ..."
            begin = max([since] + [c.end() for c in re.finditer(r"[,;]\s", words[:t.start()])])
            other = re.search(TERMINAL, words[begin:t.start()], re.I)
            if other:
                start, end = begin + other.start(), t.start(1) + len(re.match(r"\w+", t.group(1)).group())
                phrase = re.split("[,;]", words[:start])[-1] + words[start:t.end()] + re.split("[,;]", words[t.end():])[0]
                raise Refused("%s: its bias: no form of words this generator knows takes '%s' in '%s'" % (name, words[start:end], phrase.strip()))
        since = t.end()


class Rows(object):
    """The rows of spec/reference.json, in its order. Every refusal begins with the id of the row whose words it is of."""

    def __init__(self, reference):
        self.rows = reference.get("members") if isinstance(reference, dict) else None
        if not isinstance(self.rows, list):
            raise Refused("spec/reference.json gives no list of members")
        self.at = {}
        for i, row in enumerate(self.rows):
            gone = [k for k in WORDS if not isinstance(row, dict) or not isinstance(row.get(k), str)]
            if gone:
                raise Refused("spec/reference.json: row %d (%s) gives no %s" % (i + 1, row.get("id") if isinstance(row, dict) else "?", ", ".join(gone)))
            if row["id"] in self.at:
                raise Refused("spec/reference.json gives %s twice" % row["id"])
            self.at[row["id"]] = i

    # ------------------------------------------------------------------------------------------------ the rows above a row
    def above(self, i, letter):
        """The place of the nearest row above row i, of its kit, that makes one device of the kind in its own words
        (ONE_DEVICE). A row of pairs or a ring is passed over."""
        for j in range(i - 1, -1, -1):
            m = re.match(ONE_DEVICE, self.rows[j]["made"])
            if self.rows[j]["kit"] == self.rows[i]["kit"] and m and m.group(2) == letter:
                return j
        raise Refused("%s: there is no %s-device row of its kit above it" % (self.rows[i]["id"], letter))

    def as_for(self, i):
        """The place of the row that "as for the n-device" points to, or None."""
        name, words = self.rows[i]["id"], self.rows[i]["conditions_words"]
        if not re.search(r"\b(?i:as for)\b", words):
            return None
        if not re.match(AS_FOR, words):
            raise Refused("%s: its conditions point to another row, and not in the words 'as for the n-device' at their start" % name)
        for j in range(i - 1, -1, -1):
            if self.rows[j]["kit"] == self.rows[i]["kit"] and re.match(N_DEVICE, self.rows[j]["made"]):
                return j
        raise Refused("%s: there is no n-device row of its kit above it" % name)

    # --------------------------------------------------------------------------------------------- the conditions' figures
    def texts(self, i):
        """The words that the row's conditions are read from: `conditions_words`, and the first clause of `figure_words`
        less its RESULT."""
        row = self.rows[i]
        return row["conditions_words"], re.sub(RESULT, "", row["figure_words"].split(";")[0])

    def read(self, i, thing):
        """Each place where the row's words state a thing in the form of it: the form's groups. A figure of the thing that
        stands there and that the form has not taken, whole, is refused."""
        row, (looks, form), out = self.rows[i], READ[thing], []
        for words in self.texts(i):
            taken = list(re.finditer(form, words))
            aside = list(re.finditer(ASIDE[thing], words)) if thing in ASIDE else []
            for m in re.finditer(looks + "|" + NO_UNIT, words):
                if not any(t.start() <= m.start() and m.end() <= t.end() for t in taken + aside):
                    phrase = re.split("[,;]", words[:m.start()])[-1] + m.group() + re.split("[,;]", words[m.end():])[0]
                    raise Refused("%s: its %s: no form of words this generator knows takes '%s' in '%s'" % (
                        row["id"], "figure without a unit" if m.group("no_unit") else thing, m.group().strip(), phrase.strip()))
            if thing == "bias":
                joined(row["id"], words, taken)
            out += [t.groups() for t in taken]
        return out

    def stated(self, i, thing):
        """The one figure the row itself states for a thing, or None."""
        return one([float(g[0]) for g in self.read(i, thing)], "%s: %s" % (self.rows[i]["id"], thing))

    def temperature(self, i, notes):
        got, j = self.stated(i, "temperature"), self.as_for(i)
        while got is None and j is not None:
            got, j = self.stated(j, "temperature"), self.as_for(j)
        if got is None:
            others = {self.stated(j, "temperature") for j, r in enumerate(self.rows) if r["kit"] == self.rows[i]["kit"]} - {None}
            if len(others) != 1:
                raise Refused("%s: its row states no temperature, and the kit's other rows state %d" % (self.rows[i]["id"], len(others)))
            got = others.pop()
            notes.append("the row states no temperature: %s C, which the kit's other rows state" % plain(got))
        return got

    def stated_bias(self, i, kinds):
        """What the row states of the bias, in V from the source: {"gate", "drain", "body"}, each there only if stated.
        The figures are an n-device's; `bias` turns them for a p-device. An n-device's may have a sign. A p-device's row
        and a pair's give magnitudes, so there a sign is refused, and so is a body that is not said to be above or below
        the source: the way a gate and a drain turn a device on is known, and a body's is not."""
        name, n_device, said = self.rows[i]["id"], kinds == ("nmos",), self.read(i, "bias")
        vdd = one([float(g[4]) for g in said if g[4]], "%s: Vdd" % name)
        if vdd is not None and not any(g[3] for g in said):
            raise Refused("%s: the row gives Vdd a value, and no terminal is at Vdd" % name)
        got = {"gate": [], "drain": [], "source": [], "body": []}
        for who, volts, side, at_vdd, _ in said:
            side = side.lower() if side else None          # "Above the source" is above
            if who is None:                             # "Vdd taken as ..."
                continue
            if at_vdd and vdd is None:
                raise Refused("%s: its %s at Vdd, and the row gives Vdd no value" % (name, who))
            v = vdd if at_vdd else float(volts or 0)
            if volts and volts[0] in "+-" and (side or not n_device):
                raise Refused("%s: its %s at %s V: a voltage with a sign is read for an n-device alone, and without above or below" % (name, who, volts))
            if side and len(kinds) > 1:
                raise Refused("%s: its %s %s the source: for a pair of each kind that is no one way" % (name, who, side))
            if side and (side == "above") != n_device:
                v = -v
            for terminal in re.findall(r"gate|drain|source|body", who.lower()):
                if terminal in ("gate", "drain") and side and v < 0:
                    raise Refused("%s: its %s %s V %s the source, the way that turns the device off" % (name, terminal, volts, side))
                if terminal == "body" and v and not side and not n_device:
                    raise Refused("%s: its body at %s V: a p-device's, or a pair's, is not said to be above or below the source" % (name, plain(v)))
                got[terminal].append(v)
        out = {t: one(v, "%s: the voltage of the %s" % (name, t)) for t, v in got.items() if v}
        if out.pop("source", 0):
            raise Refused("%s: its source is not at 0 V, where this generator makes every source" % name)
        j = self.as_for(i)
        return out if j is None else dict(self.stated_bias(j, ("nmos",)), **out)

    def unnamed(self, i, terminal):
        """Where row i states no voltage of the terminal (the gate, or the body), the words its bias is read from, its own
        and those of the rows that "as for the n-device" points to, must name no such terminal, in either case or plural
        ("Gates", "bodies", "the bulk"), or the note would be false: refused by name, with the id of the row whose words
        they are. THRESHOLD is not looked at."""
        j = i
        while j is not None:
            for words in self.texts(j):
                for m in re.finditer(TERMINAL, re.sub(THRESHOLD, lambda t: "_" * len(t.group()), words), re.I):
                    if {"bod": "body", "bul": "body"}.get(m.group()[:3].lower(), m.group().lower().rstrip("s")) == terminal:
                        phrase = re.split("[,;]", words[:m.start()])[-1] + re.split("[,;]", words[m.start():])[0]
                        raise Refused("%s: its bias: its words name the %s ('%s' in '%s'), and no form of words this generator knows takes a figure of it" % (
                            self.rows[j]["id"], terminal, m.group(), phrase.strip()))
            j = self.as_for(j)

    def bias(self, i, kinds, notes):
        got = self.stated_bias(i, kinds)
        if "drain" not in got:
            raise Refused("%s: its row states no drain voltage" % self.rows[i]["id"])
        for terminal in ("gate", "body"):
            if terminal not in got:
                self.unnamed(i, terminal)
        if "gate" not in got:
            notes.append("the row states no gate voltage: the gate is at the supply")
        if "body" not in got:
            notes.append("the row states no body: the body is at the source")
        out = {}
        for kind in kinds:
            sign = 1.0 if kind == "nmos" else -1.0
            out[kind] = (sign * got["gate"] if "gate" in got else None, sign * got["drain"], sign * got.get("body", 0.0))
        return out

    def current(self, i, notes):
        got = self.stated(i, "current")
        if got is None:
            stated = {self.stated(j, "current") for j, r in enumerate(self.rows) if re.match(RESISTOR, r["made"])} - {None}
            if len(stated) != 1:
                raise Refused("%s: its row states no current, and the set states %d" % (self.rows[i]["id"], len(stated)))
            got = stated.pop()
            notes.append("the row states no current: %s uA, the one measurement current the set states" % plain(got))
        return got

    # ---------------------------------------------------------------------------------------------------- what is to be made
    def made(self, i, form):
        """A form that opens a row's `made`, or None. A size that the rest of that clause gives is refused."""
        made = self.rows[i]["made"]
        m = re.match(form, made)
        more = m and re.search(SIZES, made[m.end():].split(";")[0])
        if more:
            raise Refused("%s: after '%s' its row gives '%s', which this generator does not read" % (self.rows[i]["id"], m.group(), more.group()))
        return m

    def circuit(self, member, kit):
        """The circuit of a member, for its kit opened (kitbook.Kit): its row's words, read."""
        i = self.at[member]
        row, notes = self.rows[i], []

        def circuit(shape, sizes, **more):
            return Circuit(member, row["kit"], shape, self.temperature(i, notes), sizes, notes=notes, **more)

        def named(words, wanted, what):
            if words not in wanted:
                raise Refused("%s: '%s' is not how a row names kit %s's %s ('%s')" % (member, words, row["kit"], what, "' or '".join(wanted)))

        pointer = self.made(i, DEVICE_ABOVE)
        m = self.made(self.above(i, pointer.group(1)) if pointer else i, ONE_DEVICE)
        if m:
            named(m.group(1), [kit.called(m.group(2))], "low-voltage %s-device" % m.group(2))
            kind = KIND[m.group(2)]
            return circuit("device", {kind: (float(m.group(3)), float(m.group(4)), 1)}, bias=self.bias(i, (kind,), notes))
        m = self.made(i, RESISTOR)
        if m:
            if m.group(1) != kit.book["resistor_called"]:
                raise Refused("%s: this generator makes kit %s's %s resistor, and no '%s'" % (
                    member, row["kit"], kit.book["resistor_called"], m.group(1)))
            chosen, given, exact = choices(), float(m.group(2) or 0), m.group(2) and not m.group(3)
            width, stated = given if exact else chosen["resistor_width_um"], self.stated(i, "width")
            if stated is not None and not (exact and stated == given):
                says = "none" if not m.group(2) else "%s um%s" % (plain(given), " or wider" if m.group(3) else "")
                raise Refused("%s: its conditions state a width of %s um, and `made` gives %s" % (member, plain(stated), says))
            if not exact:
                notes.append("the row leaves the width to the gate's writer: %s um (reference/choices.json)" % plain(width))
            if width < given:
                raise Refused("%s: the width chosen, %s um, is under the row's %s um" % (member, plain(width), plain(given)))
            notes.append("the row leaves the length to the gate's writer: %s drawn squares (reference/choices.json)" % plain(chosen["resistor_squares"]))
            self.read(i, "voltage")
            return circuit("resistor", {"resistor": (width, width * chosen["resistor_squares"], 1)}, current_ua=self.current(i, notes))
        m = self.made(i, PAIRS)
        if m:
            named(m.group(1), [kit.many("n")], "n-devices in a pair")
            named(m.group(2), [kit.many("p"), "p-devices"], "p-devices in a pair")
            size = (float(m.group(3)), float(m.group(4)), 1)
            return circuit("pairs", {"nmos": size, "pmos": size}, bias=self.bias(i, ("nmos", "pmos"), notes))
        m = self.made(i, RING)
        if m:
            named(m.group(2), [kit.called()], "devices in a ring")
            length, supply = float(m.group(3)), self.stated(i, "supply")
            if supply is None:
                notes.append("the row states no supply: the kit's")
            return circuit("ring", {"pmos": (float(m.group(5)), length, int(m.group(4))), "nmos": (float(m.group(7)), length, int(m.group(6)))},
                           stages=int(m.group(1)), supply_v=supply)
        raise Refused("%s: this generator does not make '%s'" % (member, row["made"].split(";")[0].split(",")[0]))
