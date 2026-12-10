"""The plan's second control: a copy of an extraction file with its capacitances doubled.

The gate makes the copy itself; the parcel only says which files its extractor reads its capacitance figures from
(flow.extraction_files). Two formats are known:

- a Magic technology file (*.tech): in its extract section, every line whose first word is one of CAP_WORDS has
  its first plain number doubled. That number is the capacitance in every form Magic documents (areacap,
  perimc, sidewall, overlap, sideoverlap and their "default" forms); a sidewall's offset and a shield's types
  come after it and are left alone.
- a KLayout-PEX technology catalog (*.json): every value under a key in JSON_KEYS is doubled, wherever it sits.
  The keys are the cap tables of its 2.5D engine and the permittivities of its stack (which its field-solver
  engines read).

Any other file is refused by name: the gate does not guess at a format.
"""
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


def double_magic(text):
    """Return (new text, number of capacitance figures doubled). Only lines inside 'extract' ... 'end' change."""
    out, n, inside = [], 0, False
    for line in text.split("\n"):
        words = line.split()
        if words and words[0] == "extract" and len(words) == 1:
            inside = True
        elif inside and words and words[0] == "end" and len(words) == 1:
            inside = False
        if inside and words and words[0] in CAP_WORDS:
            body, sep, comment = line.partition("#")
            toks = re.split(r"(\s+)", body)
            for i, t in enumerate(toks):
                if NUMBER.match(t):
                    toks[i] = _fmt(2.0 * float(t))
                    n += 1
                    break
            line = "".join(toks) + sep + comment
        out.append(line)
    return "\n".join(out), n


def double_kpex(text):
    data = json.loads(text)
    count = [0]

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in JSON_KEYS and isinstance(v, (int, float)) and not isinstance(v, bool):
                    x[k] = 2.0 * v
                    count[0] += 1
                else:
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(data)
    return json.dumps(data, indent=1, sort_keys=True), count[0]


def double_file(src, dst):
    """Write the doubled copy of src to dst. Returns how many figures were doubled; raises CannotDouble."""
    with io.open(src, encoding="utf-8", errors="surrogateescape") as f:
        text = f.read()
    if src.endswith(".tech"):
        new, n = double_magic(text)
    elif src.endswith(".json"):
        new, n = double_kpex(text)
    else:
        raise CannotDouble("%s: the gate knows how to double a Magic .tech file or a KLayout-PEX .json catalog, not this" % src)
    if n == 0:
        raise CannotDouble("%s: the gate found no capacitance in it to double" % src)
    with io.open(dst, "w", encoding="utf-8", errors="surrogateescape", newline="\n") as f:
        f.write(new)
    return n
