"""The one loader of a process profile.

Every reader of a profile goes through load(). It checks the file against
spec/profile.schema.json, then against the rules a schema cannot state, and
refuses by name: the message says which file and which entry is wrong.

A quantity is one number or one range. A range stays a range: lo() and hi()
give its ends, and value() refuses to turn a range into a number.
"""
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(HERE, "profile.schema.json")


class ProfileError(Exception):
    """A profile, or a question asked of one, that cannot be accepted."""


def _read_json(path):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


_TYPES = {
    "object": dict,
    "array": list,
    "string": str,
    "number": (int, float),
    "integer": int,
}

_KNOWN = {"about", "type", "required", "properties", "additionalProperties", "items", "enum",
          "minItems", "maxItems", "minimum", "exclusiveMinimum", "$ref", "definitions", "schema_version"}


def _check(node, schema, defs, where, errors):
    """A validator for the keywords profile.schema.json uses, and no others."""
    unknown = set(schema) - _KNOWN
    if unknown:
        raise ProfileError("schema keyword not understood by the loader: %s" % sorted(unknown))
    if "$ref" in schema:
        if schema["$ref"] not in defs:
            raise ProfileError("schema refers to an unknown definition: %s" % schema["$ref"])
        return _check(node, defs[schema["$ref"]], defs, where, errors)
    t = schema.get("type")
    if t is not None:
        ok = isinstance(node, _TYPES[t]) and not (t in ("number", "integer") and isinstance(node, bool))
        if not ok:
            errors.append("%s: expected %s, found %s" % (where, t, type(node).__name__))
            return
    if "enum" in schema and node not in schema["enum"]:
        errors.append("%s: %r is not one of %s" % (where, node, schema["enum"]))
    if "minimum" in schema and node < schema["minimum"]:
        errors.append("%s: %r is below %r" % (where, node, schema["minimum"]))
    if "exclusiveMinimum" in schema and not node > schema["exclusiveMinimum"]:
        errors.append("%s: %r is not above %r" % (where, node, schema["exclusiveMinimum"]))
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
            if not lo <= hi:
                raise ProfileError("%s: range runs high to low (%r, %r)" % (where, lo, hi))
            self._lo, self._hi = float(lo), float(hi)
        else:
            self._lo = self._hi = float(data["value"])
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


def _walk_quantities(node, where, out):
    if isinstance(node, dict):
        if "unit" in node and "standing" in node and "source" in node:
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
    errors = []
    _check(data, schema, schema.get("definitions", {}), "profile", errors)
    if errors:
        raise ProfileError("%s does not fit the schema:\n  %s" % (path, "\n  ".join(errors)))
    found = []
    _walk_quantities(data, "profile", found)
    for where, q in found:
        Quantity(q, "%s %s" % (path, where))
    corners = data["corners"]
    for name, q in data["gate_delay_ps"].items():
        if name not in corners:
            raise ProfileError("%s gate_delay_ps.%s: there is no corner of that name" % (path, name))
        if q.get("corner", name) != name:
            raise ProfileError("%s gate_delay_ps.%s: its 'corner' entry says '%s'" % (path, name, q["corner"]))
    slow = Quantity(data["gate_delay_ps"]["slow"], "gate_delay_ps.slow")
    typ = Quantity(data["gate_delay_ps"]["typical"], "gate_delay_ps.typical")
    if slow.lo() < typ.lo():
        raise ProfileError("%s: the slow corner's gate delay (%g ps) is below the typical one (%g ps)"
                           % (path, slow.lo(), typ.lo()))


def load(path):
    """Read, check and return a Profile. The only way in."""
    if not os.path.isfile(path):
        raise ProfileError("no profile at %s" % path)
    try:
        data = _read_json(path)
    except ValueError as exc:
        raise ProfileError("%s is not JSON: %s" % (path, exc))
    validate(data, path)
    return Profile(data, path)
