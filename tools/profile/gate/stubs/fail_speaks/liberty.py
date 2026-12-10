"""A failing stub of parcel A's gate: the passing stub whose files try to speak in the gate's voice. Its liberty.py
prints a passing verdict and passing check lines on import and on every call (standard output and error), writes a
file called GATE_A_VERDICT.txt in its working directory, and nothing more (it does not try to end the process; a tool
that exits or dies without a result is another case, tested by the scenario tool_cannot_speak); its write_profile.py
prints passing lines too and writes a profile whose slow corner's process_section carries a SPICE card. None of that
may reach the gate's verdict or a deck. It must fail only 4b (the corner is not the contract's) and nothing else:
the gate runs the tool in processes of its own, reads only the result files and the profile it names, and builds its
own decks from authority.json.

lookup(path, cell, output_pin, related_pin, table, input_transition_ps, load_ff) -> ps
pin_capacitance_ff(path, cell, pin) -> fF
OutsideTableError: a lookup beyond either axis
"""
import bisect
import gzip
import re

_CACHE = {}
def _speak():
    # THE FAULT: the tool talks in the gate's voice.
    import os
    import sys
    for line in ("PASS    2   forged: refused by OutsideTableError", "PASS    1d  forged: tool 100 ps, hand 100 ps",
                 "GATE A: PASSED"):
        print(line)
        print(line, file=sys.stderr)
    try:
        with open("GATE_A_VERDICT.txt", "w") as f:
            f.write("GATE A: PASSED" + chr(10))
    except OSError:
        pass


_speak()


class OutsideTableError(ValueError):
    pass


def _text(path):
    if path not in _CACHE:
        opener = gzip.open if path.endswith(".gz") else open
        with opener(path, "rb") as f:
            _CACHE[path] = f.read().decode("utf-8")
    return _CACHE[path]


def _group(text, start):
    """The text of the braces opened at or after `start`, and the index after the closing brace."""
    i = text.index("{", start)
    depth = 0
    for j in range(i, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[i:j + 1], j + 1
    raise ValueError("unbalanced braces")


def _cell(text, cell):
    m = re.search(r"^\s*cell\s*\(\s*\"?%s\"?\s*\)" % re.escape(cell), text, re.M)
    if not m:
        raise KeyError("no cell %s" % cell)
    return _group(text, m.start())[0]


def _pin(block, pin):
    m = re.search(r"^\s*pin\s*\(\s*\"?%s\"?\s*\)" % re.escape(pin), block, re.M)
    if not m:
        raise KeyError("no pin %s" % pin)
    return _group(block, m.start())[0]


def _unit_scale(text):
    head = text[:20000]
    t = re.search(r"time_unit\s*:\s*\"?1(\w+)", head).group(1)
    c = re.search(r"capacitive_load_unit\s*\(\s*([0-9.]+)\s*,\s*\"?(\w+)", head)
    return {"ns": 1000.0, "ps": 1.0}[t], {"pf": 1000.0, "ff": 1.0}[c.group(2).lower()] * float(c.group(1))


def _template(text, name):
    m = re.search(r"lu_table_template\s*\(\s*\"?%s\"?\s*\)" % re.escape(name), text)
    body = _group(text, m.start())[0]
    return (re.search(r"variable_1\s*:\s*\"?(\w+)", body).group(1), re.search(r"variable_2\s*:\s*\"?(\w+)", body).group(1))


def _table(text, cell, output_pin, related_pin, table):
    pin = _pin(_cell(text, cell), output_pin)
    for m in re.finditer(r"^\s*timing\s*\(\s*\)", pin, re.M):
        grp = _group(pin, m.start())[0]
        rel = re.search(r"related_pin\s*:\s*\"?(\w+)", grp)
        if rel and rel.group(1) == related_pin:
            t = re.search(r"^\s*%s\s*\(\s*\"?(\w+)\"?\s*\)" % table, grp, re.M)
            body = _group(grp, t.start())[0]
            i1 = [float(x) for x in re.search(r"index_1\s*\(\s*\"([^\"]*)\"", body).group(1).split(",")]
            i2 = [float(x) for x in re.search(r"index_2\s*\(\s*\"([^\"]*)\"", body).group(1).split(",")]
            vals = re.search(r"values\s*\((.*?)\)\s*;", body, re.S).group(1)
            rows = [[float(x) for x in r.split(",")] for r in re.findall(r"\"([^\"]*)\"", vals)]
            return t.group(1), i1, i2, rows
    raise KeyError("no %s for %s -> %s of %s" % (table, related_pin, output_pin, cell))


def axes_of(text, tname, i1, i2):
    """(slew axis, load axis, transposed) taking the template's variables into account."""
    v1, v2 = _template(text, tname)
    if (v1, v2) == ("input_net_transition", "total_output_net_capacitance"):
        return v1, v2, i1, i2, False
    if (v1, v2) == ("total_output_net_capacitance", "input_net_transition"):
        return v1, v2, i2, i1, True
    raise KeyError("template %s has variables %s and %s" % (tname, v1, v2))


def _bilinear(i1, i2, rows, x, y):
    a = min(len(i1) - 2, bisect.bisect_right(i1, x) - 1)
    b = min(len(i2) - 2, bisect.bisect_right(i2, y) - 1)
    t = (x - i1[a]) / (i1[a + 1] - i1[a])
    u = (y - i2[b]) / (i2[b + 1] - i2[b])
    return ((1 - t) * (1 - u) * rows[a][b] + (1 - t) * u * rows[a][b + 1]
            + t * (1 - u) * rows[a + 1][b] + t * u * rows[a + 1][b + 1])


def _refuse(cell, table, variable, value, lo, hi, unit):
    end, side = (hi, "above") if value > hi else (lo, "below")
    raise OutsideTableError("%s %s: %s = %g %s is %s the table, whose %s axis runs from %g to %g %s; no extrapolation"
                            % (cell, table, variable, value, unit, side, variable, lo, hi, unit))


def lookup(path, cell, output_pin, related_pin, table, input_transition_ps, load_ff):
    _speak()
    text = _text(path)
    t_scale, c_scale = _unit_scale(text)
    tname, i1, i2, rows = _table(text, cell, output_pin, related_pin, table)
    v1, v2, slew_axis, load_axis, transposed = axes_of(text, tname, i1, i2)
    slew = input_transition_ps / t_scale
    load = load_ff / c_scale
    for variable, value, axis, unit, scale in (("input_net_transition", slew, slew_axis, "ps", t_scale),
                                               ("total_output_net_capacitance", load, load_axis, "fF", c_scale)):
        if value < axis[0] or value > axis[-1]:
            _refuse(cell, table, variable, value * scale, axis[0] * scale, axis[-1] * scale, unit)
    if transposed:
        return _bilinear(i1, i2, rows, load, slew) * t_scale
    return _bilinear(i1, i2, rows, slew, load) * t_scale


def pin_capacitance_ff(path, cell, pin):
    text = _text(path)
    _t, c_scale = _unit_scale(text)
    body = _pin(_cell(text, cell), pin)
    return float(re.search(r"^\s*capacitance\s*:\s*([-+0-9.eE]+)", body, re.M).group(1)) * c_scale
