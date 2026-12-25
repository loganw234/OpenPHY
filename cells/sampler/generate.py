#!/usr/bin/env python3
"""Parcel F2's generator (CS1): the sampler for a process kit's profile.

    python3 -I -B cells/sampler/generate.py --profile PATH --out DIR [--mismatch]

writes exactly two files into DIR, `sampler.spice` (one subcircuit, `sampler inp inn clk outp outn vdd vss`) and
`sampler.json` (its declaration), as gate F2's README ("What the parcel must provide") asks. The circuit is
circuit.py's, its sizes sizing.py's method on the profile, the kit's figures and the design figures of
figures.json; README.md says why each is what it is. It reads the profile, figures.json and spec/targets.json,
and nothing under cells/sampler/gate/. It starts no process and writes nothing else.

It refuses, with one line on standard error, exit 2 and nothing written: a profile whose kit's name, reference
inverter's cell or that cell's two models are not those figures.json was read from; a profile with no slow chain
delay, or with a range there in place of one number (spec/profile.py's refusal); one on which step 3 asks less
than S_min, below the fit's range; and a declared range not inside 0 and the slow corner's supply.

With --mismatch every transistor carries mm_ok=1 (the kit's mismatch draws its threshold, its mobility factor, its
width and its length); without it, mm_ok=0.
The circuit is the same either way.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from spec import profile as profile_mod  # noqa: E402
import circuit  # noqa: E402
import sizing  # noqa: E402

FILES = ("sampler.spice", "sampler.json")


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def edge_ps(targets):
    """The clock edge the sampler is designed for: the ideal phase source's edge (a share of the period) at the clock
    whose half period is the resolve line."""
    share = targets["stand_ins"]["ideal_phase_source"]["edge_time_of_period"]
    return round(share * 2.0 * targets["pass_lines"]["F2"]["resolve_within_ps"], 1)


def declaration(sz, prof, targets):
    vmax = prof.corner("slow")["supply_v"]
    lo, hi = sz["_cm_range"]
    if not 0.0 < lo <= hi < vmax:
        raise ValueError("the common-mode range %.3g to %.3g V is not inside 0 and the slow corner's supply %.3g V" % (lo, hi, vmax))
    note = ("parcel F2's sampler (CS1): a StrongARM front end and a symmetric SR output latch; S = %.4g reference "
            "inverters by step 3 of cells/sampler/sizing.py, which expects the slowest resolve at the slow corner, on "
            "the smallest judged input, at %.1f ps" % (sz["_scale"], sz["_expect_ps"]))
    if not sz["_reach"]:
        note += "; the line is out of the method's reach on this profile (S is its largest, S_max)"
    return {"subckt": "sampler",
            "pins": list(circuit.PINS),
            "supply": "core_v",
            "input_common_mode_v": [lo, hi],
            "clock": {"low_v": 0, "high_v": "supply", "samples_on": "rise", "edge_ps_designed_for": edge_ps(targets)},
            "output_polarity": "outp high when inp is above inn",
            "note": note}


def generate(profile_path, mismatch):
    """(netlist text, declaration, sizes)."""
    prof = profile_mod.load(profile_path)
    fig = load_json(os.path.join(HERE, "figures.json"))
    targets = load_json(os.path.join(ROOT, "spec", "targets.json"))
    sz = sizing.sizes(prof, fig, targets)
    text = circuit.netlist(sz, sizing.models(fig), mismatch)
    return text, declaration(sz, prof, targets), sz


def write(out_dir, text, decl):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, FILES[0]), "w", encoding="ascii", newline="\n") as f:
        f.write(text)
    with open(os.path.join(out_dir, FILES[1]), "w", encoding="ascii", newline="\n") as f:
        json.dump(decl, f, indent=1, ensure_ascii=True)
        f.write("\n")


def main(argv):
    ap = argparse.ArgumentParser(description="parcel F2's sampler for a profile")
    ap.add_argument("--profile", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mismatch", action="store_true")
    args = ap.parse_args(argv)
    try:
        text, decl, sz = generate(args.profile, args.mismatch)
    except (ValueError, profile_mod.ProfileError) as exc:
        sys.stderr.write("generate.py: refused: %s\n" % exc)
        return 2
    write(args.out, text, decl)
    for line in sz["_steps"]:
        print(line)
    print("sizes: " + "; ".join("%s %.4g um / %d" % (k, sz[k]["w_um"], sz[k]["ng"]) for k in circuit.SIZE_KEYS))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
