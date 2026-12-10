"""The plan's second control: a copy of an extraction file with every capacitance figure in it changed by a factor
the gate draws for each run (1.5 to 3.0; the plan's "doubled" with the factor no longer known in advance).

The gate makes the copy itself, from a file of the kit's own whose hash it holds; the parcel only says which files
its extractor reads its capacitance figures from (flow.py files). Two formats are known:

- a Magic technology file (*.tech): in its extract section, every line whose first word is one of CAP_WORDS has
  its first plain number multiplied. That number is the capacitance in every form Magic documents (areacap,
  perimc, sidewall, overlap, sideoverlap and their "default" forms); a sidewall's offset and a shield's types
  come after it and are left alone. The kits' files in the image hold only the five "default" forms (GX4's probe
  of 2026-12-10: sky130A.tech 27 defaultareacap, 105 defaultoverlap, 21 defaultperimeter, 165
  defaultsideoverlap, 21 defaultsidewall; ihp-sg13g2-extract.tech 25, 174, 25, 258, 24), and one `cscale 1`,
  a scale on all of them, which is left as it is so that every figure moves by the factor once. A capacitance
  line continued onto the next with a backslash is refused (the kits' files have none): the gate does not guess
  where its number is.
- a KLayout-PEX technology catalog (*.json): every value under a key in JSON_KEYS is multiplied, wherever it sits.
  The keys are the cap tables of its 2.5D engine and the permittivities of its stack (which its field-solver
  engines read).

Any other file is refused by name: the gate does not guess at a format. Each function returns how many figures
of each kind it changed, and the gate prints them.
"""
import collections
import io
import json
import re

CAP_WORDS = ("areacap", "perimc", "sidewall", "overlap", "sideoverlap",
             "defaultareacap", "defaultperimeter", "defaultsidewall", "defaultoverlap", "defaultsideoverlap")
JSON_KEYS = ("capacitance", "area_capacitance", "perimeter_capacitance", "dielectric_k")
NUMBER = re.compile(r"^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$")


class CannotDouble(Exception):
    """The file is not in a format the gate knows, or it holds no capacitance the gate can find."""


def _fmt(x):
    return repr(float(x)) if not float(x).is_integer() else "%d" % int(x)


def scale_magic(text, factor):
    """Return (new text, {kind: number of figures changed}). Only lines inside 'extract' ... 'end' change."""
    out, counts, inside = [], collections.Counter(), False
    for n, line in enumerate(text.split("\n"), 1):
        words = line.split()
        if words and words[0] == "extract" and len(words) == 1:
            inside = True
        elif inside and words and words[0] == "end" and len(words) == 1:
            inside = False
        if inside and words and words[0] in CAP_WORDS:
            body, sep, comment = line.partition("#")
            if body.rstrip().endswith("\\"):
                raise CannotDouble("line %d: a '%s' line continued with a backslash" % (n, words[0]))
            toks = re.split(r"(\s+)", body)
            for i, t in enumerate(toks):
                if NUMBER.match(t):
                    toks[i] = _fmt(factor * float(t))
                    counts[words[0]] += 1
                    break
            line = "".join(toks) + sep + comment
        out.append(line)
    return "\n".join(out), dict(counts)


def scale_kpex(text, factor):
    data = json.loads(text)
    counts = collections.Counter()

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in JSON_KEYS and isinstance(v, (int, float)) and not isinstance(v, bool):
                    x[k] = factor * v
                    counts[k] += 1
                else:
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(data)
    return json.dumps(data, indent=1, sort_keys=True), dict(counts)


def double_magic(text):
    """The factor 2 (kept for the tests of the format)."""
    new, counts = scale_magic(text, 2.0)
    return new, sum(counts.values())


def scale_file(src, dst, factor):
    """Write the copy of src with every capacitance figure times factor to dst. Returns {kind: count}; raises
    CannotDouble."""
    with io.open(src, encoding="utf-8", errors="surrogateescape") as f:
        text = f.read()
    if src.endswith(".tech"):
        new, counts = scale_magic(text, factor)
    elif src.endswith(".json"):
        new, counts = scale_kpex(text, factor)
    else:
        raise CannotDouble("%s: the gate knows how to change a Magic .tech file or a KLayout-PEX .json catalog, not this" % src)
    if not sum(counts.values()):
        raise CannotDouble("%s: the gate found no capacitance in it to change" % src)
    with io.open(dst, "w", encoding="utf-8", errors="surrogateescape", newline="\n") as f:
        f.write(new)
    return counts
