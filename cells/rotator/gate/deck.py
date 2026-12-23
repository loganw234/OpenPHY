"""Gate F4's own deck: what the parcel's netlist may hold, and everything else the simulator is given. The lead's.

The parcel's part runs inside the gate's simulator run, so it is taken as subcircuits only, every card checked
against an allow-list (accept_netlist), and refused by name otherwise. The gate writes the models and the corner
(through sim/spice.py), the options, the supplies, the stimulus, the loads, the analysis, and the one .control
block that writes the raw file the gate reads. Nothing the parcel's netlist holds can print, measure, save,
write a file, set an option or a parameter, or add a source.

Allow-list. A line of the parcel's netlist is one of:
- blank, or a comment (its first character is '*');
- `.subckt NAME NODE ...` with no parameters, not nested; `.ends` or `.ends NAME`;
- `X...` inside a subcircuit: either a kit transistor, `XNAME D G S B MODEL key=value ...` where MODEL is one of
  the kit's transistor models in TRANSISTORS and every key is in TRANSISTOR_KEYS with a plain number for its value
  (a unit letter allowed), or an instance of a subcircuit defined in the same file, with its exact count of
  nodes and no parameters.
The netlist the simulator is given is never the parcel's text: emit() writes it again from the accepted tokens,
comments dropped, every name checked against NAME, every value against NUMBER. So whatever the parcel's text
means to ngspice that it does not mean to this reader (a comment that hides or shows text, a continuation, case,
leading blanks, a title line) never reaches ngspice: either a line is read as a card here and written out
plainly, or it is a comment here and is not written out at all, or it is refused.
Everything else is refused, and these by name: any other card that starts with a dot (.control, .endc, .include,
.lib, .option(s), .param, .global, .meas, .measure, .print, .plot, .save, .ic, .nodeset, .tran, .end, .func,
.model, .temp, .csparam, ...); a continuation line ('+'); any device that is not X (R, C, L, V, I, B, E, F, G, H,
M, D, Q, J, K, S, W, T, A, ...); braces, quotes, ';', '$', '/' and backslash anywhere outside a comment; any character that is not printable
ASCII, space or tab, anywhere, comments included; a node named 0 or gnd
inside a subcircuit (the circuit's ground is its vss pin); a subcircuit that uses itself; two subcircuits of one
name; a subcircuit named like a kit model.
"""
import decimal
import io
import json
import re

TRANSISTORS = {"ihp-sg13g2": ("sg13_lv_nmos", "sg13_lv_pmos")}
TRANSISTOR_KEYS = ("w", "l", "ng", "m", "mm_ok")
# What the kit's model card takes, per key (GF4R2, WF4's F10). Read in the image on 2026-12-10 from
# $PDK_ROOT/ihp-sg13g2/libs.tech/ngspice/models/sg13g2_moslv_mod.lib: the subcircuits sg13_lv_nmos (line 66) and
# sg13_lv_pmos (line 155) take w, l, ng, m, mm_ok, as, ad, pd, ps, trise, z1, z2, wmin, rfmode, pre_layout, with
# wmin=0.15e-6 the least width of one finger (w/ng), and work out as, ad, ps, pd themselves from w and ng (lines
# 81-84, 94-97); neither it nor sg13g2_moslv_parm.lib holds an lmin, lmax or wmax, so the length bounds and the
# largest width are the gate's (LIMITS_SOURCE). as, ad, ps, pd are refused: the card computes
# them, and a value given would stand in for the layout's.
UNIT = {"f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3}
LIMITS = {
    "w_per_finger": (0.15e-6, 100e-6),
    "l": (0.13e-6, 10e-6),
    "ng": (1, 64),
    "m": (1, 64),
}
LIMITS_SOURCE = ("w/ng from 0.15 um (the card's wmin) to 100 um (the gate's bound; the card gives none), l from 0.13 um to 10 um (the gate's bound; the card gives none), "
                 "ng and m whole numbers 1 to 64 (the gate's bound: the device count printed counts m)")


def value_of(v):
    """A NUMBER token as a float: a unit letter scales it (u = 1e-6, m = 1e-3; no 'meg')."""
    v = v.lower()
    if v[-1] in UNIT:
        return float(v[:-1]) * UNIT[v[-1]]
    return float(v)


def exact(v):
    """A NUMBER token as a decimal, worked out from its digits: one value gives one number however it is written, and
    4.05u is 4.05e-6 and not the float nearest to it. Every comparison of sizes is made in it (0b's too: check.grid_steps)."""
    v = v.lower()
    unit = decimal.Decimal(repr(UNIT[v[-1]])) if v[-1] in UNIT else decimal.Decimal(1)
    return decimal.Decimal(v[:-1] if v[-1] in UNIT else v) * unit


def outside(v, bounds, fingers=1):
    """Whether a NUMBER token over a whole number of fingers lies outside the two bounds, each end taken. The float is
    asked first, for a token whose exponent no decimal holds (it is infinite or zero as a float)."""
    lo, hi = (decimal.Decimal(repr(b)) * fingers for b in bounds)
    return not (0.0 < value_of(v) < float("inf") and lo <= exact(v) <= hi)


def transistor_fault(kv):
    """None if a kit transistor's values are within what the model card takes (LIMITS), else why not. w/ng and l are
    compared in decimal, w with the bound times ng (GF4R5: as floats, w=4.05u over 27 fingers fell a last digit short of
    0.15 um and was refused)."""
    x = {k: value_of(v) for k, v in kv.items()}
    for k in ("ng", "m"):
        if k in x and not (LIMITS[k][0] <= x[k] <= LIMITS[k][1] and x[k] == int(x[k])):
            return "%s=%s is not a whole number %d to %d" % (k, kv[k], LIMITS[k][0], LIMITS[k][1])
    if "mm_ok" in x and x["mm_ok"] not in (0.0, 1.0):
        return "mm_ok=%s is not 0 or 1" % kv["mm_ok"]
    ng = int(x.get("ng", 1.0))
    if outside(kv["w"], LIMITS["w_per_finger"], ng):
        lo, hi = LIMITS["w_per_finger"]
        return "w=%s over ng=%d fingers is %.7g um a finger, outside %.4g to %.4g um" % (kv["w"], ng, x["w"] / ng * 1e6, lo * 1e6, hi * 1e6)
    if outside(kv["l"], LIMITS["l"]):
        lo, hi = LIMITS["l"]
        return "l=%s is outside %.4g to %.4g um" % (kv["l"], lo * 1e6, hi * 1e6)
    return None
NAME = re.compile(r"^[a-z_][a-z0-9_]*$")
NODE = re.compile(r"^[a-z_][a-z0-9_.\[\]]*$")       # a node may also hold . [ ] (o1.x, o1[3]); NAME may not
NUMBER = re.compile(r"^[0-9]*\.?[0-9]+(e[-+]?[0-9]+)?(u|n|p|m|f|k)?$", re.I)
NAMED = (".control", ".endc", ".include", ".inc", ".lib", ".endl", ".option", ".options", ".opt", ".param",
         ".global", ".meas", ".measure", ".print", ".plot", ".save", ".ic", ".nodeset", ".tran", ".end", ".func",
         ".model", ".temp", ".csparam", ".four", ".probe", ".width", ".data", ".if", ".dc", ".ac", ".op")
PINS = (["vdd", "vss"] + ["i%d" % k for k in range(8)] + ["c%d" % k for k in range(8)] + ["upd", "rst", "d2", "d4"]
        + ["o%d" % k for k in range(8)] + ["q%d" % k for k in range(8)])
SUBCKT = "f4_rotator"
DECL_KEYS = {
    "subckt": str, "pins": list, "kit": str, "update_every_periods": int, "largest_step_codes": int,
    "settle_periods": (int, float), "load_ff": (int, float), "transistors": int, "about": str,
}


class Refused(Exception):
    """The parcel's files are not what the gate accepts. The message names the line and the rule."""


def _no_dupes(pairs):
    seen = {}
    for k, v in pairs:
        if k in seen:
            raise Refused("the declaration gives '%s' twice" % k)
        seen[k] = v
    return seen


def read_declaration(path):
    """The parcel's declaration (rotator.json). Every key known, each once, of its type; nothing else."""
    try:
        with io.open(path, encoding="utf-8") as f:
            d = json.load(f, object_pairs_hook=_no_dupes)
    except ValueError as exc:
        raise Refused("%s is not JSON: %s" % (path, exc))
    if not isinstance(d, dict):
        raise Refused("%s: the declaration is not an object" % path)
    for k in d:
        if k not in DECL_KEYS:
            raise Refused("%s: '%s' is not an entry the gate knows (it knows %s)" % (path, k, sorted(DECL_KEYS)))
    for k in ("subckt", "pins", "kit", "update_every_periods", "largest_step_codes", "settle_periods", "load_ff"):
        if k not in d:
            raise Refused("%s: no '%s'" % (path, k))
    for k, v in d.items():
        t = DECL_KEYS[k]
        if isinstance(v, bool) or not isinstance(v, t):
            raise Refused("%s: '%s' is %r, which is not of the kind the gate takes" % (path, k, v))
    if d["subckt"] != SUBCKT:
        raise Refused("%s: the subcircuit must be named %s, not %s" % (path, SUBCKT, d["subckt"]))
    if d["pins"] != PINS:
        raise Refused("%s: the pins must be, in order: %s" % (path, " ".join(PINS)))
    if not 1 <= d["update_every_periods"] <= 8:
        raise Refused("%s: update_every_periods must be 1 to 8 oscillator periods" % path)
    if not 1 <= d["largest_step_codes"] <= 32:
        raise Refused("%s: largest_step_codes must be 1 to 32" % path)
    if not 0 <= d["settle_periods"] <= 4:
        raise Refused("%s: settle_periods must be 0 to 4" % path)
    if not d["load_ff"] > 0:
        raise Refused("%s: load_ff must be above zero" % path)
    return d


def accept_netlist(text, kit, external=None):
    """Check the parcel's netlist against the allow-list. Returns (cards, counts): the accepted cards as lists of
    tokens (comments dropped) and {'transistors': n flattened, 'subckts': m}. Raises Refused naming the line."""
    models = TRANSISTORS.get(kit)
    if not models:
        raise Refused("the gate knows no transistor models for kit %s" % kit)
    subckts, order, cards = {}, [], []
    cur = None
    for no, raw in enumerate(text.split("\n"), 1):
        if "\r" in raw:
            raise Refused("line %d: a carriage return; the netlist is LF" % no)
        bad = [c for c in raw if not (" " <= c <= "~" or c == "\t")]
        if bad:
            # comments included: Python and ngspice split and strip such characters differently
            raise Refused("line %d: the character %r; the netlist is printable ASCII, spaces and tabs" % (no, bad[0]))
        line = raw.strip(" \t")
        if not line or line.startswith("*"):
            continue
        where = "line %d (%s)" % (no, line[:60])
        tok = line.split()
        head = tok[0].lower()
        if head.startswith(".") and head not in (".subckt", ".ends"):
            named = head if head in NAMED else "the card %s" % head
            raise Refused("%s: %s is not allowed in the parcel's netlist; the gate writes every control, option, "
                          "parameter, source and measurement itself" % (where, named))
        for ch in "{}'\";$/\\":
            if ch in line:
                raise Refused("%s: the character %r is not allowed (no expressions, quotes or inline comments)" % (where, ch))
        if line.startswith("+"):
            raise Refused("%s: a continuation line; write one card per line" % where)
        if head.startswith("."):
            if head == ".subckt":
                if cur is not None:
                    raise Refused("%s: a .subckt inside .subckt %s" % (where, cur))
                if len(tok) < 2 or any("=" in t for t in tok):
                    raise Refused("%s: a .subckt line holds a name and nodes, and no parameters" % where)
                name = tok[1].lower()
                if not NAME.match(name) or any(not NAME.match(t.lower()) for t in tok[2:]):
                    raise Refused("%s: a subcircuit or pin name the gate does not accept (letters, digits, _, not "
                                  "starting with a digit)" % where)
                if name in subckts:
                    raise Refused("%s: a second subcircuit named %s" % (where, name))
                if name in models or name.startswith("sg13"):
                    raise Refused("%s: a subcircuit may not be named like a kit model (%s)" % (where, name))
                nodes = [t.lower() for t in tok[2:]]
                if len(set(nodes)) != len(nodes):
                    raise Refused("%s: a node appears twice in the subcircuit's own list" % where)
                if any(nd in ("0", "gnd") for nd in nodes):
                    raise Refused("%s: a pin named 0 or gnd" % where)
                subckts[name] = {"pins": nodes, "uses": [], "transistors": 0, "devices": 0, "width": 0.0}
                order.append(name)
                cur = name
                cards.append([".subckt", name] + nodes)
                continue
            if head == ".ends":
                if cur is None:
                    raise Refused("%s: .ends with no .subckt open" % where)
                if len(tok) > 2 or (len(tok) == 2 and tok[1].lower() != cur):
                    raise Refused("%s: .ends does not close %s" % (where, cur))
                cards.append([".ends", cur])
                cur = None
                continue
        if cur is None:
            raise Refused("%s: a card outside any subcircuit; the netlist is subcircuits only" % where)
        if head[0] != "x":
            raise Refused("%s: a device of letter %s; the netlist holds only X instances (kit transistors or its own "
                          "subcircuits), no sources, behavioural devices or ideal parts" % (where, head[0].upper()))
        if not NAME.match(tok[0].lower()):
            raise Refused("%s: an instance name the gate does not accept (letters, digits, _)" % where)
        eq = [i for i, t in enumerate(tok) if "=" in t]
        first = eq[0] if eq else len(tok)
        if first < 2:
            raise Refused("%s: an instance with no model" % where)
        model = tok[first - 1].lower()
        if not NAME.match(model):
            raise Refused("%s: a model or subcircuit name the gate does not accept" % where)
        nodes = [t.lower() for t in tok[1:first - 1]]
        if any(nd in ("0", "gnd") for nd in nodes):
            raise Refused("%s: a node named 0 or gnd; the ground is the vss pin" % where)
        if any(not NODE.match(nd) for nd in nodes):
            raise Refused("%s: a node name the gate does not accept (letters, digits, _ . [ ] only, not starting with a digit)" % where)
        params = tok[first:]
        if model not in models and model.startswith("sg13"):
            raise Refused("%s: %s is a model of the kit the gate does not take; it takes %s (the core transistors)"
                          % (where, model, ", ".join(models)))
        if model in models:
            if len(nodes) != 4:
                raise Refused("%s: a transistor has four nodes (d g s b)" % where)
            keys = []
            for p in params:
                if p.count("=") != 1:
                    raise Refused("%s: the parameter %s is not key=value" % (where, p))
                k, v = p.split("=")
                k = k.lower()
                if k not in TRANSISTOR_KEYS:
                    raise Refused("%s: the transistor parameter %s is not one the gate takes (%s)" % (where, k, ", ".join(TRANSISTOR_KEYS)))
                if k in keys:
                    raise Refused("%s: the parameter %s twice" % (where, k))
                if not NUMBER.match(v):
                    raise Refused("%s: the value of %s is not a plain number" % (where, k))
                keys.append(k)
            for need in ("w", "l"):
                if need not in keys:
                    raise Refused("%s: a transistor with no %s" % (where, need))
            kv = dict((k.lower(), v) for k, v in (p.split("=") for p in params))
            why = transistor_fault(kv)
            if why:
                raise Refused("%s: %s (what the gate takes, from the kit's model card and its own bounds: %s)" % (where, why, LIMITS_SOURCE))
            m_ = value_of(kv.get("m", "1"))
            subckts[cur]["transistors"] += 1
            subckts[cur]["devices"] += m_
            subckts[cur]["width"] += value_of(kv["w"]) * m_ * 1e6
            cards.append(["X", tok[0], nodes, model, [p.split("=") for p in params]])
        else:
            if params:
                raise Refused("%s: parameters on a subcircuit instance" % where)
            subckts[cur]["uses"].append((model, len(nodes), where))
            cards.append(["X", tok[0], nodes, model, None])
    if cur is not None:
        raise Refused("the netlist ends inside .subckt %s" % cur)
    for name in order:
        for model, n, where in subckts[name]["uses"]:
            if external and model in external and model not in subckts:
                # the gate's own ideal elements, offered only under --ideal-standin (check.py); not a parcel's
                if external[model] != n:
                    raise Refused("%s: %s has %d pins and is given %d nodes" % (where, model, external[model], n))
                continue
            if model not in subckts:
                raise Refused("%s: %s is neither a kit transistor (%s) nor a subcircuit of this file" % (where, model, ", ".join(models)))
            if len(subckts[model]["pins"]) != n:
                raise Refused("%s: %s has %d pins and is given %d nodes" % (where, model, len(subckts[model]["pins"]), n))
    if SUBCKT not in subckts:
        raise Refused("the netlist has no subcircuit %s" % SUBCKT)
    if subckts[SUBCKT]["pins"] != PINS:
        raise Refused("%s's pins must be, in order: %s" % (SUBCKT, " ".join(PINS)))

    total = {}

    def flat(name, stack):
        """(transistor cards, devices counting m, drawn gate width in um) of name, flattened."""
        if name in stack:
            raise Refused("subcircuit %s uses itself (through %s)" % (name, " > ".join(stack)))
        if name not in total:
            got = [flat(m, stack + [name]) for m, _, _ in subckts[name]["uses"] if m in subckts]
            s = subckts[name]
            total[name] = (s["transistors"] + sum(g[0] for g in got), s["devices"] + sum(g[1] for g in got),
                           s["width"] + sum(g[2] for g in got))
        return total[name]

    for name in order:
        flat(name, [])
    n, dev, width = flat(SUBCKT, [])
    return cards, {"transistors": n, "subckts": len(order), "devices": int(dev), "width_um": width}


def emit(cards, mismatch):
    """The accepted netlist written back by the gate, every transistor's mm_ok set by the gate: 1 for a mismatch
    run (every transistor varies), 0 otherwise."""
    out = []
    for c in cards:
        if c[0] in (".subckt", ".ends"):
            out.append(" ".join(c))
            continue
        _, name, nodes, model, params = c
        if params is None:
            out.append(" ".join([name] + nodes + [model]))
            continue
        kv = [(k.lower(), v) for k, v in params if k.lower() != "mm_ok"] + [("mm_ok", "1" if mismatch else "0")]
        out.append(" ".join([name] + nodes + [model] + ["%s=%s" % (k, v) for k, v in kv]))
    return out


def pwl(name, node, points):
    """A piecewise-linear source from (time_ps, volts_expression) pairs; volts are 0 or {vdd}."""
    body = " ".join("%.4fp %s" % (t, v) for t, v in points)
    return "V%s %s 0 pwl(%s)" % (name, node, body)


# The code bus's timing, set from authority.json (gate_choices) by configure() before any deck is written; the
# values below are those of the file when this was written and are replaced by it, never used instead of it.
ORDER = (3, 7, 0, 5, 1, 6, 2, 4)      # the order in which the gate changes the code's bits inside an update
STROBE_HIGH = 0.25      # of a period: how long the strobe is high
SETUP = 0.25            # of a period: the code is steady this long before the strobe rises ...
HOLD = 0.5              # ... and this long after it rises (a quarter period after it falls)
FIRST = 1.5             # periods: the first update comes no sooner than this after time zero
CONFIGURED = []


def configure(ch):
    """Take the bus's timing from authority.json's gate_choices (check.py calls this once)."""
    global ORDER, STROBE_HIGH, SETUP, HOLD, FIRST
    ORDER = tuple(int(b) for b in ch["bit_change_order"])
    if sorted(ORDER) != list(range(8)):
        raise ValueError("gate_choices.bit_change_order must name each of the bits 0 to 7 once")
    STROBE_HIGH, SETUP, HOLD = (float(ch[k]) for k in ("strobe_high_share", "code_setup_share", "code_hold_share"))
    FIRST = float(ch["first_update_periods"])
    CONFIGURED[:] = [True]


def code_sources(updates, period_ps, edge_ps, first_code, node="c", strobe="upd"):
    """The code bus and its strobe, as the gate drives them.

    updates: [(t_ps, code)], the instants at which the strobe rises with each new code. The strobe is high for
    STROBE_HIGH of a period. The code is held steady from SETUP of a period before the strobe rises to HOLD after
    it; outside that window the gate changes the bits one at a time, in ORDER, spread evenly over what is left of
    the interval before the next update, so the bus passes through intermediate codes. A rotator that does not
    register the code on the strobe sees them.

    (An eighth of a period, the first choice, is 77 ps at 1.62 GHz: less than one fanout-of-four delay at the
    slow corner (111.6 ps by gate A's loaded chain; 121 ps with the loads unloaded). The stub's latch could not close on it; no fair register could be asked to.)"""
    bits = [[(0.0, first_code >> b & 1)] for b in range(8)]
    # the strobe is high from time zero for a quarter period, with the first code on the bus: the parcel's
    # registers start from a known code (the first update below may repeat it)
    up = [(0.0, 1), (period_ps / 4.0, 1), (period_ps / 4.0 + edge_ps, 0)]
    cur = first_code
    prev_t = None
    for i, (t, code) in enumerate(updates):
        if prev_t is None:
            if t < FIRST * period_ps:
                raise ValueError("the first update must come at least %g periods after time zero" % FIRST)
            start = t - 0.75 * period_ps        # the first change happens in the period before the first strobe
            stop = t - SETUP * period_ps
        else:
            start, stop = prev_t + HOLD * period_ps, t - SETUP * period_ps
        if stop - start < 8 * edge_ps:
            raise ValueError("updates %.1f ps apart leave no room to change the bits" % (t - (prev_t or 0)))
        changed = [b for b in ORDER if (code ^ cur) >> b & 1]
        for n, b in enumerate(changed):
            tc = start + (n + 0.5) * (stop - start) / max(1, len(changed))
            bits[b].append((tc, cur >> b & 1))
            bits[b].append((tc + edge_ps, code >> b & 1))
        up += [(t, 0), (t + edge_ps, 1), (t + STROBE_HIGH * period_ps, 1), (t + STROBE_HIGH * period_ps + edge_ps, 0)]
        cur, prev_t = code, t
    lines = []
    lv = lambda x: "{vdd}" if x else "0"
    for b in range(8):
        lines.append(pwl("%s%d" % (node, b), "%s%d" % (node, b), [(t, lv(x)) for t, x in bits[b]]))
    lines.append(pwl(strobe, strobe, [(t, lv(x)) for t, x in up]))
    return lines


def level_source(name, node, points, edge_ps):
    """A logic level that changes at given instants: points [(t_ps, 0 or 1)], the first at time 0."""
    pts = [(0.0, points[0][1])]
    cur = points[0][1]
    for t, x in points[1:]:
        if x != cur:
            pts += [(t, cur), (t + edge_ps, x)]
            cur = x
    return pwl(name, node, [(t, "{vdd}" if x else "0") for t, x in pts])
