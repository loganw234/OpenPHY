"""The one loader of a process profile.

Every reader of a profile goes through load(). It checks the file against
spec/profile.schema.json, then against the rules a schema cannot state, and
refuses by name: the message says which file and which entry is wrong.

A quantity is one number or one range. A range stays a range: lo() and hi()
give its ends, and value() refuses to turn a range into a number.
"""
import io
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(HERE, "profile.schema.json")


class ProfileError(Exception):
    """A profile, or a question asked of one, that cannot be accepted."""


def _no_constant(name):
    raise ProfileError("'%s' is not a number a profile may hold" % name)


def _no_duplicates(pairs):
    seen = {}
    for key, val in pairs:
        if key in seen:
            raise ProfileError("the entry '%s' appears twice in one object" % key)
        seen[key] = val
    return seen


def _read_json(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f, parse_constant=_no_constant, object_pairs_hook=_no_duplicates)


_TYPES = {
    "object": dict,
    "array": list,
    "string": str,
    "number": (int, float),
    "integer": int,
}

_KNOWN = {"about", "type", "required", "properties", "additionalProperties", "items", "enum",
          "minItems", "maxItems", "minimum", "maximum", "exclusiveMinimum", "minLength", "pattern",
          "$ref", "definitions", "schema_version"}


def _check_schema(schema, defs, where="schema"):
    """Refuse a schema that holds a keyword the loader does not act on, wherever the keyword sits."""
    if not isinstance(schema, dict):
        raise ProfileError("%s: a schema must be an object" % where)
    unknown = set(schema) - _KNOWN
    if unknown:
        raise ProfileError("%s: schema keyword not understood by the loader: %s" % (where, sorted(unknown)))
    if "$ref" in schema and schema["$ref"] not in defs:
        raise ProfileError("%s: schema refers to an unknown definition: %s" % (where, schema["$ref"]))
    if "type" in schema and (not isinstance(schema["type"], str) or schema["type"] not in _TYPES):
        raise ProfileError("%s: schema type not understood by the loader: %r" % (where, schema["type"]))
    for key, sub in schema.get("properties", {}).items():
        _check_schema(sub, defs, "%s.%s" % (where, key))
    for key, sub in schema.get("definitions", {}).items():
        _check_schema(sub, defs, "%s#%s" % (where, key))
    if "items" in schema:
        _check_schema(schema["items"], defs, where + "[]")
    extra = schema.get("additionalProperties", True)
    if isinstance(extra, dict):
        _check_schema(extra, defs, where + ".*")
    elif not isinstance(extra, bool):
        raise ProfileError("%s: additionalProperties must be true, false or a schema" % where)


def _check(node, schema, defs, where, errors):
    """A validator for the keywords profile.schema.json uses, and no others."""
    if "$ref" in schema:
        return _check(node, defs[schema["$ref"]], defs, where, errors)
    t = schema.get("type")
    if t is not None:
        ok = isinstance(node, _TYPES[t]) and not (t in ("number", "integer") and isinstance(node, bool))
        if not ok:
            errors.append("%s: expected %s, found %s" % (where, t, type(node).__name__))
            return
    if isinstance(node, float) and not math.isfinite(node):
        errors.append("%s: %r is not a finite number" % (where, node))
        return
    if "enum" in schema and node not in schema["enum"]:
        errors.append("%s: %r is not one of %s" % (where, node, schema["enum"]))
    if "minimum" in schema and node < schema["minimum"]:
        errors.append("%s: %r is below %r" % (where, node, schema["minimum"]))
    if "maximum" in schema and node > schema["maximum"]:
        errors.append("%s: %r is above %r" % (where, node, schema["maximum"]))
    if "exclusiveMinimum" in schema and not node > schema["exclusiveMinimum"]:
        errors.append("%s: %r is not above %r" % (where, node, schema["exclusiveMinimum"]))
    if isinstance(node, str):
        if "minLength" in schema and len(node.strip()) < schema["minLength"]:
            errors.append("%s: is empty" % where)
        if "pattern" in schema and not re.search(schema["pattern"], node):
            errors.append("%s: %r does not have the form %s" % (where, node, schema["pattern"]))
    if isinstance(node, list):
        if "minItems" in schema and len(node) < schema["minItems"]:
            errors.append("%s: has %d entries, needs at least %d" % (where, len(node), schema["minItems"]))
        if "maxItems" in schema and len(node) > schema["maxItems"]:
            errors.append("%s: has %d entries, allows at most %d" % (where, len(node), schema["maxItems"]))
        if "items" in schema:
            for i, item in enumerate(node):
                _check(item, schema["items"], defs, "%s[%d]" % (where, i), errors)
    if isinstance(node, dict):
        for key in schema.get("required", []):
            if key not in node:
                errors.append("%s: missing '%s'" % (where, key))
        props = schema.get("properties", {})
        extra = schema.get("additionalProperties", True)
        for key, val in node.items():
            if key in props:
                _check(val, props[key], defs, "%s.%s" % (where, key), errors)
            elif extra is False:
                errors.append("%s: '%s' is not an entry the schema knows" % (where, key))
            elif isinstance(extra, dict):
                _check(val, extra, defs, "%s.%s" % (where, key), errors)


class Quantity(object):
    """One number or one range, with unit, standing and source."""

    def __init__(self, data, where):
        self.where = where
        self.unit = data["unit"]
        self.standing = data["standing"]
        self.source = data["source"]
        self.corner = data.get("corner")
        has_value, has_range = "value" in data, "range" in data
        if has_value == has_range:
            raise ProfileError("%s: needs exactly one of 'value' and 'range'" % where)
        if has_range:
            lo, hi = data["range"]
            self._lo, self._hi = float(lo), float(hi)
        else:
            self._lo = self._hi = float(data["value"])
        # finiteness before order: a NaN compares false with everything, so an order check first would call a
        # range with a NaN in it one that runs high to low, and never reach this
        if not (math.isfinite(self._lo) and math.isfinite(self._hi)):
            raise ProfileError("%s: is not a finite number" % where)
        if has_range and not self._lo <= self._hi:
            raise ProfileError("%s: range runs high to low (%r, %r)" % (where, lo, hi))
        self.is_range = has_range

    def lo(self):
        return self._lo

    def hi(self):
        return self._hi

    def value(self):
        if self.is_range:
            raise ProfileError("%s is a range (%g to %g %s); ask for lo() or hi()"
                               % (self.where, self._lo, self._hi, self.unit))
        return self._lo

    def __repr__(self):
        body = "%g to %g" % (self._lo, self._hi) if self.is_range else "%g" % self._lo
        return "<%s %s, %s>" % (body, self.unit, self.standing)


class Profile(object):
    """A loaded, checked profile. Ask it; do not reach into its data."""

    def __init__(self, data, path):
        self.path = path
        self.data = data
        self.kit = data["kit"]

    def corner(self, name):
        corners = self.data["corners"]
        if name not in corners:
            raise ProfileError("%s: no corner named '%s' (has %s)" % (self.path, name, sorted(corners)))
        return dict(corners[name])

    def gate_delay_ps(self, corner):
        table = self.data["gate_delay_ps"]
        if corner not in table:
            raise ProfileError("%s: no gate delay at corner '%s' (has %s)" % (self.path, corner, sorted(table)))
        return Quantity(table[corner], "%s gate_delay_ps.%s" % (self.path, corner))

    def chain_delay_ps(self, corner):
        """The reference inverter's delay in gate A's SPICE chain at the corner (optional in a profile)."""
        table = self.data.get("chain_delay_ps")
        if table is None:
            raise ProfileError("%s: the profile holds no chain_delay_ps" % self.path)
        if corner not in table:
            raise ProfileError("%s: no chain delay at corner '%s' (has %s)" % (self.path, corner, sorted(table)))
        return Quantity(table[corner], "%s chain_delay_ps.%s" % (self.path, corner))

    def supply(self, name="core_v"):
        table = self.data["supplies"]
        if name not in table:
            raise ProfileError("%s: no supply named '%s' (has %s)" % (self.path, name, sorted(table)))
        return Quantity(table[name], "%s supplies.%s" % (self.path, name))

    def metal(self, name):
        for m in self.data.get("metals", []):
            if m["name"] == name:
                out = {"name": name}
                for key, val in m.items():
                    if key != "name":
                        out[key] = Quantity(val, "%s metals.%s.%s" % (self.path, name, key))
                return out
        raise ProfileError("%s: no metal named '%s'" % (self.path, name))

    def pad(self, name):
        table = self.data.get("pads", {})
        if name not in table:
            raise ProfileError("%s: no pad figure named '%s' (has %s)" % (self.path, name, sorted(table)))
        return Quantity(table[name], "%s pads.%s" % (self.path, name))

    def device(self, name):
        table = self.data.get("devices", {})
        if name not in table:
            raise ProfileError("%s: no device named '%s' (has %s)" % (self.path, name, sorted(table)))
        out = {}
        for key, val in table[name].items():
            out[key] = val if key in ("model", "note") else Quantity(val, "%s devices.%s.%s" % (self.path, name, key))
        return out


def _walk_quantities(node, where, out):
    """Every object that is a quantity: one that holds a value, a range, or all three of unit, standing, source."""
    if isinstance(node, dict):
        if "value" in node or "range" in node or ("unit" in node and "standing" in node and "source" in node):
            out.append((where, node))
            return
        for key, val in node.items():
            _walk_quantities(val, "%s.%s" % (where, key), out)
    elif isinstance(node, list):
        for i, val in enumerate(node):
            _walk_quantities(val, "%s[%d]" % (where, i), out)


def validate(data, path="<profile>"):
    """Return nothing, or raise ProfileError naming everything that is wrong."""
    schema = _read_json(SCHEMA_PATH)
    defs = schema.get("definitions", {})
    _check_schema(schema, defs)
    errors = []
    _check(data, schema, defs, "profile", errors)
    if errors:
        raise ProfileError("%s does not fit the schema:\n  %s" % (path, "\n  ".join(errors)))
    corners = data["corners"]
    found = []
    _walk_quantities(data, "profile", found)
    for where, q in found:
        Quantity(q, "%s %s" % (path, where))
        if "corner" in q and q["corner"] not in corners:
            raise ProfileError("%s %s: its 'corner' entry says '%s', and there is no corner of that name"
                               % (path, where, q["corner"]))

    # the corners: "the slow corner" must be a corner, not only a name
    if corners["slow"]["process_section"] == corners["fast"]["process_section"]:
        raise ProfileError("%s corners: slow and fast name the same process section ('%s')"
                           % (path, corners["slow"]["process_section"]))
    s, t, f = (corners[k]["supply_v"] for k in ("slow", "typical", "fast"))
    if not s <= t <= f:
        raise ProfileError("%s corners: the supplies do not run low to high from slow to fast (%g, %g, %g V)"
                           % (path, s, t, f))

    for name, q in data["supplies"].items():
        if q["unit"] != "V":
            raise ProfileError("%s supplies.%s: the unit is '%s', and a supply is in V" % (path, name, q["unit"]))
    for name, q in data["gate_delay_ps"].items():
        if name not in corners:
            raise ProfileError("%s gate_delay_ps.%s: there is no corner of that name" % (path, name))
        if q.get("corner", name) != name:
            raise ProfileError("%s gate_delay_ps.%s: its 'corner' entry says '%s'" % (path, name, q["corner"]))
        if q["unit"] != "ps":
            raise ProfileError("%s gate_delay_ps.%s: the unit is '%s', and a gate delay is in ps" % (path, name, q["unit"]))
        if not Quantity(q, "gate_delay_ps.%s" % name).lo() > 0:
            raise ProfileError("%s gate_delay_ps.%s: a gate delay must be above zero" % (path, name))
    slow = Quantity(data["gate_delay_ps"]["slow"], "gate_delay_ps.slow")
    typ = Quantity(data["gate_delay_ps"]["typical"], "gate_delay_ps.typical")
    if slow.lo() < typ.lo():
        raise ProfileError("%s: the slow corner's gate delay (%g ps) is below the typical one (%g ps)"
                           % (path, slow.lo(), typ.lo()))

    # chain_delay_ps (optional, added 2026-12-10): the same shape and checks as gate_delay_ps, and the fast corner's,
    # where there is one, not above the typical one's
    chain = data.get("chain_delay_ps")
    if chain is not None:
        for name, q in chain.items():
            if name not in corners:
                raise ProfileError("%s chain_delay_ps.%s: there is no corner of that name" % (path, name))
            if q.get("corner", name) != name:
                raise ProfileError("%s chain_delay_ps.%s: its 'corner' entry says '%s'" % (path, name, q["corner"]))
            if q["unit"] != "ps":
                raise ProfileError("%s chain_delay_ps.%s: the unit is '%s', and a chain delay is in ps" % (path, name, q["unit"]))
            if not Quantity(q, "chain_delay_ps.%s" % name).lo() > 0:
                raise ProfileError("%s chain_delay_ps.%s: a chain delay must be above zero" % (path, name))
        cs = Quantity(chain["slow"], "chain_delay_ps.slow")
        ct = Quantity(chain["typical"], "chain_delay_ps.typical")
        if cs.lo() < ct.lo():
            raise ProfileError("%s: the slow corner's chain delay (%g ps) is below the typical one (%g ps)"
                               % (path, cs.lo(), ct.lo()))
        if "fast" in chain:
            cf = Quantity(chain["fast"], "chain_delay_ps.fast")
            if ct.lo() < cf.lo():
                raise ProfileError("%s: the typical corner's chain delay (%g ps) is below the fast one (%g ps)"
                                   % (path, ct.lo(), cf.lo()))

    names = [m["name"] for m in data.get("metals", [])]
    for name in names:
        if names.count(name) > 1:
            raise ProfileError("%s metals: two metals are named '%s'" % (path, name))
    paths = [f["path"] for f in data["files"]]
    for p in paths:
        if paths.count(p) > 1:
            raise ProfileError("%s files: '%s' is listed twice" % (path, p))


def load(path):
    """Read, check and return a Profile. The only way in."""
    if not os.path.isfile(path):
        raise ProfileError("no profile at %s" % path)
    try:
        data = _read_json(path)
    except ProfileError as exc:
        raise ProfileError("%s: %s" % (path, exc))
    except ValueError as exc:
        raise ProfileError("%s is not JSON: %s" % (path, exc))
    validate(data, path)
    return Profile(data, path)
