"""Print the method's steps for one profile and one ring supply: every figure README.md, "The method", quotes.

    python3 -I -B cells/ring/steps.py --profile profiles/ihp-sg13g2.json --supply 0.9

No simulator; the same arithmetic as generate.py (ring.size), printed step by step with the line of ring.py
that computes it.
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
import ring  # noqa: E402

ROWS = (
    ("tau_g_ps", "ps", "the profile's gate_delay_ps at the slow corner", "tau_g = "),
    ("v_g", "V", "the profile's slow-corner supply", "v_g = "),
    ("rho_a_per_pf", "A/pF", "rho = 2 V_g / tau_g", "rho = "),
    ("c_in_ff", "fF", "C_in = c_in W_pair", "c_in = "),
    ("i_t_ma", "mA", "I_t = kappa rho C_in", "i_t = "),
    ("r_top_ohm", "ohm", "R_top = 2 A / (gm_over_i I_t)", "r_top = "),
    ("t_s_ps", "ps", "t_s = (pi/4) (4 + gamma) C_in R_top", "t_s = "),
    ("f_ghz", "GHz", "f = 1000 / (8 t_s)", "f_ghz = "),
    ("r_ohm", "ohm", "R = R_top / (1 - phi)", "r_load = "),
)


def line_of(start):
    """The line of ring.py that computes a step: the one line whose text begins with start."""
    with open(os.path.join(HERE, "ring.py"), encoding="utf-8") as f:
        hits = [k + 1 for k, l in enumerate(f.read().split("\n")) if l.strip().startswith(start)]
    if len(hits) != 1:
        raise SystemExit("steps.py: %d lines of ring.py begin with %r, not one" % (len(hits), start))
    return hits[0]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True)
    ap.add_argument("--supply", type=float, required=True)
    a = ap.parse_args(argv)
    with open(os.path.join(HERE, "figures.json"), encoding="utf-8") as f:
        figures = json.load(f)
    prof = profile_mod.load(a.profile)
    sz = ring.size(prof, figures, a.supply)
    print("kit %s, ring supply %g V" % (sz["kit"], a.supply))
    for key, unit, what, start in ROWS:
        print("  %-38s %12.6g %-5s ring.py line %d" % (what, sz["steps"][key], unit, line_of(start)))
    print("  %-38s %12.6g %-5s ring.py line %d" % ("W_p = phi / (R_top g_p rho)", sz["w_p"], "um", line_of("w_p = ")))
    print("  %-38s %12.6g %-5s ring.py line %d" % ("l_R = (R w_R - r_end) / r_sq", sz["l_r"], "um", line_of("l_r = (")))
    print("  %-38s %12.6g %-5s" % ("w_R", sz["w_r"], "um"))
    print("  the stage delay over the gate delay: %.6f" % (sz["stage_delay_ps"] / sz["steps"]["tau_g_ps"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
