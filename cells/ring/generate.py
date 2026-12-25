"""Gate F1's generator (parcel F1, the ring): a four-stage differential ring's stage, sized from the profile.

    python3 -I -B cells/ring/generate.py --profile PROFILE --supplies SUPPLIES.json --out DIR

Writes, in DIR, ring_stage.<option>.spice for every option the supplies file names, and prediction.json. Reads only
the profile, the supplies file and cells/ring/figures.json (no kit file, no PDK_ROOT, no simulator). The method is
in cells/ring/ring.py and cells/ring/README.md. Anything it cannot do it refuses by name, exit 2, writing nothing.
"""
import argparse
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from spec import profile as profile_mod   # noqa: E402
import ring                               # noqa: E402

FIGURES = os.path.join(HERE, "figures.json")
# the option claimed when it is named: core_regulated first (the one that needs no second kind of transistor in
# the regulator), then io_regulated; a supplies file with one option (sky130A's report) has that one claimed
CLAIM_ORDER = ("core_regulated", "io_regulated")


def no_twice(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ring.RingError("the key '%s' appears twice in one object" % k)
        out[k] = v
    return out


def read_json(path, what):
    try:
        with io.open(path, encoding="utf-8") as f:
            return json.load(f, object_pairs_hook=no_twice)
    except (OSError, ValueError) as exc:
        raise ring.RingError("%s %s cannot be read: %s" % (what, path, exc))


def options_of(supplies, kit):
    if not isinstance(supplies, dict) or not isinstance(supplies.get("options"), dict) or not supplies["options"]:
        raise ring.RingError("the supplies file names no options")
    if supplies.get("kit") not in (None, kit):
        raise ring.RingError("the supplies file is for kit '%s', the profile for '%s'" % (supplies.get("kit"), kit))
    out = {}
    for name, o in supplies["options"].items():
        if not isinstance(name, str) or not name or set(name) - set("abcdefghijklmnopqrstuvwxyz0123456789_"):
            raise ring.RingError("option name %r is not one this generator writes a file for" % (name,))
        out[name] = ring.number(o, "slow_v", "supplies.options.%s" % name)
    return out


def claim(options):
    for name in CLAIM_ORDER:
        if name in options:
            return name
    if len(options) == 1:
        return next(iter(options))
    raise ring.RingError("the supplies file names %s: none is one this generator claims (%s), and there is more than "
                         "one" % (", ".join(sorted(options)), ", ".join(CLAIM_ORDER)))


def build(profile_path, supplies_path):
    """(files, prediction): the text of every file to write, without writing any."""
    try:
        prof = profile_mod.load(profile_path)
    except Exception as exc:          # spec.profile.ProfileError, or what the loader meets
        raise ring.RingError("the profile %s does not load: %s" % (profile_path, exc))
    figures = read_json(FIGURES, "the figures file")
    supplies = read_json(supplies_path, "the supplies file")
    kf = ring.kit_figures(figures, prof.kit)
    options = options_of(supplies, prof.kit)
    claimed = claim(options)
    files, pred = {}, {}
    for name, v in sorted(options.items()):
        sz = ring.size(prof, figures, v)
        files["ring_stage.%s.spice" % name] = ring.netlist(sz, kf)
        t = round(sz["stage_delay_ps"], 4)
        f = round(1000.0 / (8.0 * t), 4)
        pred[name] = {"stage_delay_ps": t, "frequency_ghz": f,
                      "from": "gate_delay_ps (slow corner, %.4f ps) of the profile, by the method of cells/ring/ring.py" % sz["steps"]["tau_g_ps"]}
    prediction = {"claimed_option": claimed, "options": pred}
    files["prediction.json"] = json.dumps(prediction, indent=1, sort_keys=True) + "\n"
    return files, prediction


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--profile", required=True)
    ap.add_argument("--supplies", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        files, _ = build(a.profile, a.supplies)
    except ring.RingError as exc:
        sys.stderr.write("cells/ring/generate.py: refused: %s\n" % exc)
        return 2
    if os.path.exists(a.out) and not os.path.isdir(a.out):
        sys.stderr.write("cells/ring/generate.py: refused: --out %s names a file, not a directory\n" % a.out)
        return 2
    try:
        os.makedirs(a.out, exist_ok=True)
    except OSError as exc:
        sys.stderr.write("cells/ring/generate.py: refused: --out %s cannot be made: %s\n" % (a.out, exc))
        return 2
    # every file's place must be free or a file: refuse before anything is written
    for name in sorted(files):
        place = os.path.join(a.out, name)
        if os.path.lexists(place) and not os.path.isfile(place):
            sys.stderr.write("cells/ring/generate.py: refused: --out %s holds %s, which is not a file, so nothing is "
                             "written\n" % (a.out, name))
            return 2
    for name, text in sorted(files.items()):
        try:
            with io.open(os.path.join(a.out, name), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
        except OSError as exc:
            sys.stderr.write("cells/ring/generate.py: refused: %s cannot be written in --out %s: %s (files written "
                             "before it are left)\n" % (name, a.out, exc))
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
