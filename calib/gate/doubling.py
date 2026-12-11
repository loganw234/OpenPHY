"""The plan's second control: a copy of an extraction file with every capacitance figure in it changed, each kind of
figure by its own factor, which the gate draws for each run (authority.json 'draw': 2.25 to 6.00, any two in a ratio
of at least 5/4, since round 6; the plan's "doubled", with the factors no longer known in advance and no longer one
number).

The gate makes the copy itself, from a file of the kit's own whose hash it holds; the parcel only says which files
its extractor reads its capacitance figures from (flow.py files). One format is known: a Magic technology file
(*.tech). In its extract section, every line whose first word is one of CAP_WORDS has its first plain number
multiplied by the factor of that word's kind (KIND_OF). That number is the capacitance in every form Magic documents
(areacap, perimc, sidewall, overlap, sideoverlap and their "default" forms); a sidewall's offset and a shield's
types come after it and are left alone. The kinds, and what each is in Magic's model:

    area         areacap, defaultareacap            a layer's area to the substrate (aF/um^2)
    perimeter    perimc, defaultperimeter           a layer's edge to the substrate, its fringe (aF/um)
    overlap      overlap, defaultoverlap            a layer's area to another layer under it (aF/um^2)
    sideoverlap  sideoverlap, defaultsideoverlap    a layer's edge to another layer under or over it (aF/um)
    sidewall     sidewall, defaultsidewall          a layer's edge to the facing edge of the same layer (aF um/um)

The kits' files in the image hold only the five "default" forms (GX4's probe of 2026-12-10: sky130A.tech 27
defaultareacap, 105 defaultoverlap, 21 defaultperimeter, 165 defaultsideoverlap, 21 defaultsidewall;
ihp-sg13g2-extract.tech 25, 174, 25, 258, 24), and one `cscale 1`, a scale on all of them, which is left as it is
so that every figure moves by its kind's factor once. A capacitance line continued onto the next with a backslash
is refused (the kits' files have none): the gate does not guess where its number is.

Any other file is refused by name, a KLayout-PEX catalog (*.json) included: neither kit holds one (authority.json,
extraction_files_note), and the gate has no rule for which of its figures is which kind. Each function returns how
many figures of each word it changed, and the gate prints them.
"""
import collections
import io
import re

KINDS = ("area", "overlap", "perimeter", "sideoverlap", "sidewall")
KIND_OF = {"areacap": "area", "defaultareacap": "area",
           "perimc": "perimeter", "defaultperimeter": "perimeter",
           "overlap": "overlap", "defaultoverlap": "overlap",
           "sideoverlap": "sideoverlap", "defaultsideoverlap": "sideoverlap",
           "sidewall": "sidewall", "defaultsidewall": "sidewall"}
CAP_WORDS = tuple(sorted(KIND_OF))
NUMBER = re.compile(r"^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$")


class CannotDouble(Exception):
    """The file is not in a format the gate knows, or it holds no capacitance the gate can find."""


def _fmt(x):
    return repr(float(x)) if not float(x).is_integer() else "%d" % int(x)


def _factors(factor):
    """One number for every kind, or {kind: factor} with every kind in KINDS."""
    if isinstance(factor, dict):
        missing = [k for k in KINDS if k not in factor]
        if missing:
            raise CannotDouble("no factor for the kind(s) %s" % ", ".join(missing))
        return dict(factor)
    return {k: float(factor) for k in KINDS}


def scale_magic(text, factor):
    """Return (new text, {word: number of figures changed}). factor is one number for every kind, or {kind:
    factor}. Only lines inside 'extract' ... 'end' change."""
    fk = _factors(factor)
    out, counts, inside = [], collections.Counter(), False
    for n, line in enumerate(text.split("\n"), 1):
        words = line.split()
        if words and words[0] == "extract" and len(words) == 1:
            inside = True
        elif inside and words and words[0] == "end" and len(words) == 1:
            inside = False
        if inside and words and words[0] in KIND_OF:
            body, sep, comment = line.partition("#")
            if body.rstrip().endswith("\\"):
                raise CannotDouble("line %d: a '%s' line continued with a backslash" % (n, words[0]))
            toks = re.split(r"(\s+)", body)
            for i, t in enumerate(toks):
                if NUMBER.match(t):
                    toks[i] = _fmt(fk[KIND_OF[words[0]]] * float(t))
                    counts[words[0]] += 1
                    break
            line = "".join(toks) + sep + comment
        out.append(line)
    return "\n".join(out), dict(counts)


def double_magic(text):
    """The factor 2 on every kind (kept for the tests of the format)."""
    new, counts = scale_magic(text, 2.0)
    return new, sum(counts.values())


def scale_file(src, dst, factor):
    """Write the copy of src, each capacitance figure times its kind's factor, to dst. Returns {word: count}; raises
    CannotDouble."""
    if not src.endswith(".tech"):
        raise CannotDouble("%s: the gate knows how to change a Magic .tech file, kind by kind, and nothing else" % src)
    with io.open(src, encoding="utf-8", errors="surrogateescape") as f:
        text = f.read()
    new, counts = scale_magic(text, factor)
    if not sum(counts.values()):
        raise CannotDouble("%s: the gate found no capacitance in it to change" % src)
    with io.open(dst, "w", encoding="utf-8", errors="surrogateescape", newline="\n") as f:
        f.write(new)
    return counts
