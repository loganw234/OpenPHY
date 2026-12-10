"""The one place that answers whether a layout extractor may be used on a kit.

Parcel X checks each extractor on each kit and writes calib/passed.json. An
extractor that passes is recorded with one of two results (PLAN D13):

  "passed"                       plate, resistance, wire and coupled pair all checked
  "passed, coupling unchecked"   the coupled-pair check could not be done

The second may not carry a claim about a ring, a rotator or clock wiring.
With no calib/passed.json nothing has passed, and everything is refused.

Use:
    from spec import extractors
    extractors.require("magic", "ihp-sg13g2", claim="ring")   # raises ExtractorRefused, or returns the record
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASSED = os.path.join(ROOT, "calib", "passed.json")

RESULTS = ("passed", "passed, coupling unchecked")
CLAIMS = ("ring", "rotator", "clock wiring", "other")
NEEDS_COUPLING = ("ring", "rotator", "clock wiring")


class ExtractorRefused(Exception):
    """The extractor may not be used for this claim on this kit. The message says why."""


def _records(path):
    if not os.path.isfile(path):
        return None
    with io.open(path, encoding="utf-8") as f:
        data = json.load(f)
    records = data.get("results")
    if not isinstance(records, list):
        raise ExtractorRefused("%s has no 'results' list" % path)
    for rec in records:
        for key in ("extractor", "kit", "result", "version", "evidence"):
            if key not in rec:
                raise ExtractorRefused("%s: a record lacks '%s': %r" % (path, key, rec))
        if rec["result"] not in RESULTS:
            raise ExtractorRefused("%s: '%s' is not a result this file knows (%s)"
                                   % (path, rec["result"], " | ".join(RESULTS)))
    return records


def require(extractor, kit, claim, path=PASSED):
    """Return the passing record, or raise ExtractorRefused by name."""
    if claim not in CLAIMS:
        raise ExtractorRefused("'%s' is not a kind of claim this file knows (%s)" % (claim, " | ".join(CLAIMS)))
    records = _records(path)
    if records is None:
        raise ExtractorRefused("extractor '%s' on kit '%s': refused, because %s does not exist; "
                               "no extractor has passed parcel X's check" % (extractor, kit, path))
    for rec in records:
        if rec["extractor"] == extractor and rec["kit"] == kit:
            if rec["result"] == "passed, coupling unchecked" and claim in NEEDS_COUPLING:
                raise ExtractorRefused("extractor '%s' on kit '%s': refused for a claim about %s, because "
                                       "its coupled-pair check was not done (PLAN D13)" % (extractor, kit, claim))
            return dict(rec)
    raise ExtractorRefused("extractor '%s' on kit '%s': refused, because %s has no record of it passing"
                           % (extractor, kit, path))
