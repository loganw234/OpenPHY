"""The output stage's generator (CT1, parcel F3): the 4-to-1 last stage and its driver into 50 ohm, from a process
kit's profile.

    python3 -I -B cells/txstage/generate.py --profile PATH --out PATH

Reads the profile (spec/profile.py) and this directory's data file (data.json: every figure the sizes need that
the profile does not hold, each with its source), works the sizes out by the method of sizing.py (README, "The
sizes, step by step"), and writes one netlist, `.subckt txstage d0 d1 d2 d3 ck0 ck1 ck2 ck3 dem0 dem1 outp outn vdd
vss`, at --out. It writes nothing else, starts no other process, and prints one line saying what it wrote. A
profile the method refuses (sizing.SizingError) or an element out of range (txstage.RangeError) is one line on the
standard error and exit 1; no netlist is written, and a file left at --out from before is removed. So is a
profile that spec/profile.py refuses (spec.profile.ProfileError: no file there, a profile that does not fit the
schema or its own rules, a figure it does not hold that the method asks for), its message on one line however many
lines it has, and so is an --out that cannot be written (in a folder that does not exist, or a folder itself). A
data.json that is not JSON is no refusal: it ends in a traceback, and a file at --out stays. Each option is given
once, and its value is the argument after it, which may not begin with "--".
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
from spec import profile as profile_mod   # noqa: E402
from sim import kits                      # noqa: E402
import sizing                             # noqa: E402
import txstage                            # noqa: E402

USAGE = "usage: generate.py --profile PATH --out PATH"


def parse(argv):
    opts = {}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--profile", "--out") and i + 1 < len(argv):
            if a[2:] in opts:
                raise SystemExit("%s (%s given twice)" % (USAGE, a))
            if argv[i + 1].startswith("--"):
                raise SystemExit("%s (%s has no value: %r follows it)" % (USAGE, a, argv[i + 1]))
            opts[a[2:]] = argv[i + 1]
            i += 2
        else:
            raise SystemExit("%s (not understood: %r)" % (USAGE, a))
    if set(opts) != {"profile", "out"}:
        raise SystemExit(USAGE)
    return opts


def one_line(exc):
    """The error's message on one line: its lines, stripped, joined by "; "."""
    return "; ".join(x.strip() for x in str(exc).split("\n") if x.strip())


def main(argv):
    opts = parse(argv)
    try:
        prof = profile_mod.load(opts["profile"])
        data = sizing.load_data()
        sizes = sizing.size(prof, data)
        header = ["* txstage, written by cells/txstage/generate.py from the profile %s (kit %s)"
                  % (os.path.basename(opts["profile"]), prof.kit),
                  "* sizes by the method of cells/txstage/sizing.py: %s" % sizing.summary(sizes)]
        text, counts = txstage.build(sizes, prof.kit, kits.transistor, header=header)
    except (sizing.SizingError, txstage.RangeError, profile_mod.ProfileError) as exc:
        # a refusal: one line, the error's kind and why, exit 1, no file written (and none left from before)
        if os.path.isfile(opts["out"]):
            os.remove(opts["out"])
        sys.stderr.write("generate.py: refused, %s: %s\n" % (type(exc).__name__, one_line(exc)))
        return 1
    try:
        with io.open(opts["out"], "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    except OSError as exc:
        # --out cannot be written (in a folder that does not exist, or a folder itself): one line, exit 1, and no
        # part of a netlist left there
        if os.path.isfile(opts["out"]):     # a part written before the failure
            try:
                os.remove(opts["out"])
            except OSError:
                pass
        sys.stderr.write("generate.py: refused, %s: --out cannot be written: %s\n" % (type(exc).__name__,
                                                                                     one_line(exc)))
        return 1
    print("wrote %s: %d transistors, %d resistors, %d capacitors" % (
        os.path.basename(opts["out"]), counts["nmos"] + counts["pmos"], counts["r"], counts["c"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
