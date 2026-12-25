"""CT1's own reading of the netlist rules gate F3's README states ("The interface", "The screen's ranges"), written
from that README, not from the gate's code. The tests hold the generator's netlist to it; it is not the gate's
screen and passes nothing on the gate's behalf.

    problems(text) -> a list of sentences, empty when the netlist keeps every rule read here
"""
import re

PINS = "d0 d1 d2 d3 ck0 ck1 ck2 ck3 dem0 dem1 outp outn vdd vss"
DEVICES = {"sg13_lv_nmos": (4, ("w", "l", "ng", "m", "mm_ok")),
           "sg13_lv_pmos": (4, ("w", "l", "ng", "m", "mm_ok")),
           "sg13_hv_nmos": (4, ("w", "l", "ng", "m", "mm_ok")),
           "sg13_hv_pmos": (4, ("w", "l", "ng", "m", "mm_ok")),
           "rsil": (3, ("w", "l", "m", "mm_ok")),
           "rppd": (3, ("w", "l", "b", "m", "mm_ok")),
           "rhigh": (3, ("w", "l", "b", "m", "mm_ok")),
           "cap_cmim": (2, ("w", "l", "m", "mm_ok"))}
R_RANGE = (1.0, 1e6)                 # ohm
C_RANGE = (0.01e-15, 10e-12)         # farad
LV_L_UM = (0.13, 10.0)
LV_FINGER_UM = (0.15, 10.0)
LV_W_UM = (0.15, 1000.0)              # a transistor's whole w: not in the README's text; gate F3's FAIL line on
                                      # commit dc47400 gave it ("outside 1.5e-07 to 0.001")
SCALE = {"t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12, "f": 1e-15}
NUM = re.compile(r"^([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)(meg|[tgkmunpf])?$", re.I)
GROUNDS = {"0", "gnd"}


def number(text, unit=""):
    """A plain number with at most SPICE's scale letter (and, for R and C, its unit) after it; None if not one. The
    unit is taken off only where the text is not a number without it ("0.01f" is 0.01 fF, "10pF" 10 pF)."""
    m = NUM.match(text)
    if not m and unit and text.lower().endswith(unit.lower()):
        m = NUM.match(text[:-len(unit)])
    if not m:
        return None
    v = float(m.group(1))
    if m.group(2):
        v *= SCALE[m.group(2).lower()]
    return v


def problems(text):
    out = []
    lines = text.split("\n")
    if text.endswith("\n"):
        lines = lines[:-1]
    inside = None
    names = set()
    subckts = 0
    for n, line in enumerate(lines, 1):
        if line.strip() == "" or line.startswith("*"):
            continue
        if line != line.rstrip():
            out.append("line %d ends in a blank" % n)
        if "  " in line or "\t" in line or line != line.lstrip():
            out.append("line %d: words not parted by single spaces from the first column" % n)
        if line.startswith("+"):
            out.append("line %d: a continuation line" % n)
            continue
        w = line.split()
        if w[0].lower() == ".subckt":
            subckts += 1
            if " ".join(w[2:]) != PINS or w[1] != "txstage":
                out.append("line %d: the subcircuit is not txstage with the interface's pins" % n)
            inside = w[1]
            continue
        if w[0].lower() == ".ends":
            inside = None
            continue
        if inside is None:
            out.append("line %d: an element outside a subcircuit" % n)
            continue
        kind = w[0][0].upper()
        if w[0].lower() in names:
            out.append("line %d: the element name %s is written twice" % (n, w[0]))
        names.add(w[0].lower())
        for node in w[1:3]:
            if node.lower() in GROUNDS:
                out.append("line %d: the global ground" % n)
        if kind in "RC":
            if len(w) != 4:
                out.append("line %d: an %s line is not name node node value" % (n, kind))
                continue
            v = number(w[3], "ohm" if kind == "R" else "F")
            lo, hi = R_RANGE if kind == "R" else C_RANGE
            if v is None:
                out.append("line %d: the value %s is not a plain number" % (n, w[3]))
            elif not (lo <= v <= hi):
                out.append("line %d: %s %g is outside %g to %g" % (n, kind, v, lo, hi))
        elif kind == "X":
            dev = next((i for i, x in enumerate(w) if x in DEVICES), None)
            if dev is None:
                out.append("line %d: an X line on no kit device" % n)
                continue
            nodes, allowed = DEVICES[w[dev]]
            if dev - 1 != nodes:
                out.append("line %d: %s takes %d nodes" % (n, w[dev], nodes))
            params = {}
            for p in w[dev + 1:]:
                k, _, v = p.partition("=")
                if k in params:
                    out.append("line %d: %s given twice" % (n, k))
                if k not in allowed:
                    out.append("line %d: the parameter %s is not %s's" % (n, k, w[dev]))
                params[k] = v
            for k, v in params.items():
                if k in ("w", "l"):
                    if v.endswith("m") and not v.lower().endswith("meg"):
                        out.append("line %d: %s=%s carries a metre" % (n, k, v))
                    elif number(v) is None:
                        out.append("line %d: %s=%s is not a plain number" % (n, k, v))
                elif k in ("ng", "m", "b", "mm_ok"):
                    if not re.match(r"^\d+$", v):
                        out.append("line %d: %s=%s is not whole" % (n, k, v))
                    elif k == "mm_ok" and v not in ("0", "1"):
                        out.append("line %d: mm_ok=%s" % (n, v))
            if w[dev].startswith("sg13_lv_") and "w" in params and "l" in params:
                wv, lv = number(params["w"]), number(params["l"])
                ng = int(params.get("ng", "1")) if re.match(r"^\d+$", params.get("ng", "1")) else 1
                if wv is not None and lv is not None and ng >= 1:
                    if not (LV_L_UM[0] - 1e-9 <= lv * 1e6 <= LV_L_UM[1] + 1e-9):
                        out.append("line %d: l %g um is outside %g to %g" % (n, lv * 1e6, LV_L_UM[0], LV_L_UM[1]))
                    if not (LV_W_UM[0] - 1e-9 <= wv * 1e6 <= LV_W_UM[1] + 1e-9):
                        out.append("line %d: w %g um is outside %g to %g" % (n, wv * 1e6, LV_W_UM[0], LV_W_UM[1]))
                    f = wv * 1e6 / ng
                    if not (LV_FINGER_UM[0] - 1e-9 <= f <= LV_FINGER_UM[1] + 1e-9):
                        out.append("line %d: a finger of %g um is outside %g to %g" % (n, f, LV_FINGER_UM[0],
                                                                                      LV_FINGER_UM[1]))
        else:
            out.append("line %d: an element %s is not X, R or C" % (n, w[0]))
    if subckts != 1:
        out.append("%d subcircuits, not one" % subckts)
    return out


def widths(text):
    """Every transistor's w= text, in order."""
    return re.findall(r" w=(\S+)", "\n".join(l for l in text.split("\n") if l.startswith("X")))
