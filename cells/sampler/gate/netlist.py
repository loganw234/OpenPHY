"""Gate F2's reading of what the parcel hands it: the netlist, the declaration, and the simulator's log.

The lead's (gate F2), not the parcel's. Nothing here runs the parcel's code. Every refusal says what and where.

The netlist is taken as subcircuits and nothing else. Its allow-list, whole:

- blank lines; comment lines starting with '*' in the first column; continuation lines starting with '+' in the
  first column, directly after the line they continue (joined to it); _lines() says what else is refused so that
  the gate never reads a line otherwise than ngspice does;
- `.subckt NAME NODE ...` and `.ends [NAME]`, one subcircuit after another (none inside another);
- inside a subcircuit, element lines whose first letter is X (an instance) or C (a capacitor). An X line names
  either one of the kit's transistor models listed in authority.json (`netlist_rules.transistor_models`) or a
  subcircuit defined earlier in the same file. Its parameters are `name=number` (a number with an optional
  scale letter), nothing else: no braces, no expressions, no quotes. A C line is `Cname node node number`.

Everything else is refused by name: any other dot card (.control, .endc, .include, .lib, .option, .options,
.param, .global, .meas, .measure, .print, .save, .ic, .nodeset, .end, .tran, .model, .func, .temp, ...), any
other element letter (sources V, I, B, E, F, G, H; R, L, D, M, Q, J, K, S, W, T, U, ...), a line outside a
subcircuit, the global node 0 or gnd used inside a subcircuit, and a parameter that is not a plain number. Node
and element names are letters, digits and '_' only, and no name of the parcel's may begin with g_ (the gate's
measurements' names). The positive list of cards is .subckt and .ends; of element letters, X (to the four kit
transistors or a subcircuit above) and C. No card that can print, run a command or set a measurement is on it.

The gate then writes the netlist again from what it read (write_netlist) and gives the simulator that, never the
parcel's own text.
"""
import io
import json
import re

NUMBER = re.compile(r"^[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?(?:meg|[tgkmunpfa])?$", re.I)
NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
NODE = re.compile(r"^[A-Za-z0-9_]+$")         # no "params:", no dots, no brackets: nothing ngspice reads specially
REFUSED_CARDS = (".control", ".endc", ".include", ".inc", ".lib", ".endl", ".option", ".options", ".opt", ".param",
                 ".global", ".meas", ".measure", ".print", ".plot", ".save", ".ic", ".nodeset", ".end", ".tran",
                 ".ac", ".dc", ".op", ".noise", ".model", ".func", ".temp", ".csparam", ".if", ".else", ".endif")


class Refused(Exception):
    """The parcel's file is not one the gate will run. The message, which may quote the parcel's text, is cut to
    LIMIT characters (the rule (b)); check.out() escapes it when it is printed."""
    LIMIT = 400

    def __init__(self, text):
        text = str(text)
        if len(text) > self.LIMIT:
            text = text[:self.LIMIT] + "... (cut)"
        Exception.__init__(self, text)


def gate_word(name):
    """A name the parcel may not use: anything that begins like a gate measurement (g_), which ngspice could echo
    into its log in a line of a measurement's form."""
    return name.lower().startswith("g_")


def _lines(text, what):
    """Lines as the gate reads them, continuations joined. Wherever ngspice's reading could differ from this one,
    the line is refused rather than read (lead, second round, item F):
    - a carriage return, a backslash (ngspice joins a line ending in one to the next), any character that is not
      printable ASCII, space or tab;
    - a line that begins with a blank (a dot card or a comment after blanks; ngspice's handling is not the gate's
      to guess), except a line that is blank throughout, which both skip;
    - ';', '$' or '//' anywhere in a line that is not a whole-line comment, continuation lines included (ngspice
      takes each as the start of an end-of-line comment, in rules that differ between them);
    - a continuation ('+') that does not follow, directly, a line that is neither blank nor a comment (whether
      ngspice joins across a comment or a blank line is not the gate's to guess), or that has nothing before it
      (in the gate's deck the line before would be the gate's own).
    A whole-line comment is a line whose first character is '*'. There is no title line: the parcel's text goes
    into the middle of the gate's deck, after the gate's own lines."""
    if "\r" in text:
        raise Refused("%s holds a carriage return; the gate reads LF text only" % what)
    joined = []
    prev_kind = None
    for n, raw in enumerate(text.split("\n"), 1):
        bad = [c for c in raw if not (" " <= c <= "~" or c == "\t")]
        if bad:
            raise Refused("%s line %d: the character %r; the gate reads printable ASCII, spaces and tabs only" % (what, n, bad[0]))
        if "\\" in raw:
            raise Refused("%s line %d: a backslash; ngspice may join the line to the next, so the gate refuses it" % (what, n))
        if not raw.strip():
            prev_kind = "blank"
            continue
        if raw[0] in " \t":
            raise Refused("%s line %d: the line begins with a blank; a card, element, comment or continuation must start in "
                          "the first column" % (what, n))
        if raw.startswith("*"):
            prev_kind = "comment"
            continue
        s = raw.strip()
        for mark in (";", "$", "//"):
            if mark in s:
                raise Refused("%s line %d: '%s', which ngspice reads as the start of an end-of-line comment; the gate reads only "
                              "whole-line comments" % (what, n, mark))
        if s.startswith("+"):
            if not joined:
                raise Refused("%s line %d: a continuation with nothing before it (it would continue the gate's own line)" % (what, n))
            if prev_kind != "line":
                raise Refused("%s line %d: a continuation after a %s line; it must follow the line it continues directly" % (what, n, prev_kind))
            joined[-1] = (joined[-1][0], joined[-1][1] + " " + s[1:].strip())
            continue
        joined.append((n, s))
        prev_kind = "line"
    return joined


def write_netlist(subs):
    """The netlist as the gate writes it into its decks: rebuilt from what read_netlist understood, one card per line,
    no comments and no continuations, so that the simulator is given nothing the gate's reader did not read."""
    out = ["* the parcel's subcircuits, as gate F2 read them and wrote them again"]
    for name, sub in subs.items():
        out.append(".subckt %s %s" % (name, " ".join(sub["pins"])))
        for _, (kind, inst, nodes, model, params) in sub["elements"]:
            if kind == "x":
                out.append(" ".join([inst] + list(nodes) + [model] + ["%s=%s" % kv for kv in params.items()]))
            else:
                out.append("%s %s %s %s" % (inst, nodes[0], nodes[1], params["value"]))
        out.append(".ends %s" % name)
    return "\n".join(out) + "\n"


def _nodes(nodes, what, n, inst):
    """The nodes one element names, in small letters: none the gate's own, none the global ground, each a plain name."""
    for nd in nodes:
        if gate_word(nd):
            raise Refused("%s line %d: %s names the node %s, which begins with g_, the gate's measurements' own" % (what, n, inst, nd))
        if nd in ("0", "gnd"):
            raise Refused("%s line %d: %s connects to '%s'; the global ground is refused, the sampler's ground is its vss pin" % (what, n, inst, nd))
        if not NODE.match(nd):
            raise Refused("%s line %d: %s connects to '%s'; a node is named by letters, digits and '_' only" % (what, n, inst, nd))


def read_netlist(text, top, pins, transistor_models, what="the netlist"):
    """Check the netlist against the allow-list. Returns {subckt: {"pins": [...], "elements": [(line, tokens)]}}."""
    subs = {}
    order = []
    cur = None
    for n, s in _lines(text, what):
        tok = s.split()
        head = tok[0].lower()
        if head.startswith("."):
            if head == ".subckt":
                if cur is not None:
                    raise Refused("%s line %d: a .subckt inside the subcircuit %s; one after another only" % (what, n, cur))
                if len(tok) < 2 or not NAME.match(tok[1]):
                    raise Refused("%s line %d: a .subckt with no proper name" % (what, n))
                name = tok[1].lower()
                if gate_word(name):
                    raise Refused("%s line %d: the subcircuit name %s begins with g_, which is the gate's measurements' own" % (what, n, tok[1]))
                if name in subs:
                    raise Refused("%s line %d: the subcircuit %s is defined twice" % (what, n, name))
                for t in tok[2:]:
                    if gate_word(t):
                        raise Refused("%s line %d: the pin %s of the subcircuit %s begins with g_, which is the gate's measurements' own" % (what, n, t, name))
                    if not NODE.match(t):
                        raise Refused("%s line %d: the subcircuit %s has a pin or parameter '%s'; pins only, named by letters, digits and '_'" % (what, n, name, t))
                cur = name
                subs[name] = {"pins": [t.lower() for t in tok[2:]], "elements": []}
                order.append(name)
                continue
            if head == ".ends":
                if len(tok) > 2:
                    raise Refused("%s line %d: .ends followed by more than the subcircuit's name" % (what, n))
                if cur is None:
                    raise Refused("%s line %d: .ends with no subcircuit open" % (what, n))
                if len(tok) > 1 and tok[1].lower() != cur:
                    raise Refused("%s line %d: .ends %s closes %s" % (what, n, tok[1], cur))
                cur = None
                continue
            known = head if head in REFUSED_CARDS else "the card " + head
            raise Refused("%s line %d: %s is refused; the netlist may hold subcircuits only (.subckt, .ends, X and C lines)"
                          % (what, n, known))
        if cur is None:
            raise Refused("%s line %d: '%s' is outside any subcircuit" % (what, n, tok[0]))
        letter = head[0]
        if gate_word(tok[0]):
            raise Refused("%s line %d: the element name '%s' begins with g_, which is the gate's measurements' own" % (what, n, tok[0]))
        if not NAME.match(tok[0]):
            raise Refused("%s line %d: the element name '%s'; a name is letters, digits and '_'" % (what, n, tok[0]))
        if letter == "x":
            params = [t for t in tok[1:] if "=" in t]
            plain = [t for t in tok[1:] if "=" not in t]
            if len(plain) < 2:
                raise Refused("%s line %d: the instance %s names no model" % (what, n, tok[0]))
            model = plain[-1].lower()
            nodes = [t.lower() for t in plain[:-1]]
            if model in transistor_models:
                if len(nodes) != 4:
                    raise Refused("%s line %d: the transistor %s has %d nodes, a transistor has 4" % (what, n, tok[0], len(nodes)))
            elif model in subs and model != cur:
                if len(nodes) != len(subs[model]["pins"]):
                    raise Refused("%s line %d: %s gives %d nodes to %s, which has %d pins" % (what, n, tok[0], len(nodes), model, len(subs[model]["pins"])))
                if params:
                    raise Refused("%s line %d: %s passes parameters to a subcircuit; refused" % (what, n, tok[0]))
            else:
                raise Refused("%s line %d: %s uses '%s', which is neither one of the kit's transistors the gate allows (%s) nor a "
                              "subcircuit defined above it in this file" % (what, n, tok[0], model, ", ".join(sorted(transistor_models))))
            seen = set()
            for p in params:
                k, _, v = p.partition("=")
                if not NAME.match(k) or not NUMBER.match(v) or gate_word(k):
                    raise Refused("%s line %d: %s has the parameter '%s'; a parameter is name=number, nothing else" % (what, n, tok[0], p))
                if k.lower() in seen:
                    raise Refused("%s line %d: %s gives the parameter %s twice" % (what, n, tok[0], k))
                seen.add(k.lower())
            _nodes(nodes, what, n, tok[0])
            subs[cur]["elements"].append((n, ["x", tok[0].lower(), nodes, model, {p.split("=")[0].lower(): p.split("=")[1] for p in params}]))
        elif letter == "c":
            if len(tok) != 4 or not NUMBER.match(tok[3]):
                raise Refused("%s line %d: a capacitor is 'Cname node node number', nothing else" % (what, n))
            _nodes([t.lower() for t in tok[1:3]], what, n, tok[0])
            subs[cur]["elements"].append((n, ["c", tok[0].lower(), [tok[1].lower(), tok[2].lower()], None, {"value": tok[3]}]))
        else:
            raise Refused("%s line %d: the element %s (letter %s) is refused; only X (the kit's transistors, or subcircuits defined "
                          "in this file) and C may appear" % (what, n, tok[0], letter.upper()))
    if cur is not None:
        raise Refused("%s: the subcircuit %s is never closed" % (what, cur))
    if top not in subs:
        raise Refused("%s holds no subcircuit named %s" % (what, top))
    if subs[top]["pins"] != list(pins):
        raise Refused("%s: %s has the pins %s; the gate needs exactly %s" % (what, top, " ".join(subs[top]["pins"]), " ".join(pins)))
    if order[-1] != top:
        raise Refused("%s: %s must be the last subcircuit in the file" % (what, top))
    return subs


def transistors(subs, transistor_models):
    """Every transistor line, as (subcircuit, line number, instance, params)."""
    out = []
    for name, sub in subs.items():
        for n, (kind, inst, nodes, model, params) in sub["elements"]:
            if kind == "x" and model in transistor_models:
                out.append((name, n, inst, model, params))
    return out


def scaled(v):
    m = re.match(r"^([-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?)(meg|[tgkmunpfa])?$", v, re.I)
    mult = {"t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12, "f": 1e-15, "a": 1e-18}
    return float(m.group(1)) * (mult[m.group(2).lower()] if m.group(2) else 1.0)


def _no_dupes(pairs):
    seen = {}
    for k, v in pairs:
        if k in seen:
            raise Refused("the declaration gives '%s' twice" % k)
        seen[k] = v
    return seen


def read_declaration(path, required):
    try:
        with io.open(path, encoding="utf-8") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as exc:
        raise Refused("the declaration cannot be read (%s)" % exc)
    try:
        data = json.loads(text, object_pairs_hook=_no_dupes, parse_constant=lambda c: (_ for _ in ()).throw(Refused("'%s' is not a number" % c)))
    except ValueError as exc:
        raise Refused("the declaration is not JSON: %s" % exc)
    if not isinstance(data, dict):
        raise Refused("the declaration is not a JSON object")
    missing = [k for k in required if k not in data]
    if missing:
        raise Refused("the declaration has no %s" % ", ".join(missing))
    extra = sorted(set(data) - set(required) - {"note"})
    if extra:
        raise Refused("the declaration holds entries the gate does not know: %s" % ", ".join(extra))
    return data


LOGLINE = re.compile(r"^\s*(g_[a-z0-9_]+)\s*=\s*([-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?)\b", re.I)
ANYG = re.compile(r"\bg_[a-z0-9_]+\s*=", re.I)


def measures(log, asked, optional=()):
    """The gate's own measurements from a simulator log. Each name the gate asked for must appear exactly once;
    a name it did not ask for, a second line for one name, or a missing one is a refusal. A name in `optional`
    (a crossing that may not happen) may be missing, and is then absent from the result. Returns {name: value}."""
    asked = list(asked) + [o for o in optional if o not in asked]
    optional = set(optional)
    got = {}
    count = 0
    for line in log.splitlines():
        if not ANYG.search(line):
            continue
        m = LOGLINE.match(line)
        if not m:
            raise Refused("the log holds a line that names a gate measurement in a form the gate does not print: %r" % line.strip()[:120])
        name = m.group(1).lower()
        count += 1
        if name not in asked:
            raise Refused("the log holds a measurement the gate did not ask for: %s" % name)
        if name in got:
            raise Refused("the log gives the measurement %s twice" % name)
        got[name] = float(m.group(2))
    missing = [a for a in asked if a not in got and a not in optional]
    if missing:
        raise Refused("the log lacks the measurement%s %s" % ("s" if len(missing) > 1 else "", ", ".join(sorted(missing)[:6])))
    if count != len([a for a in asked if a in got]):
        raise Refused("the log holds %d measurement lines; the bench's answered measurements are %d" % (count, len(got)))
    return got
