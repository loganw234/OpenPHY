"""The lead's hand-made ring for gate F1's stubs: a generator, from the profile, of a four-stage differential ring.

Not parcel F1's work and not a design to keep: it exists so that the gate's pass branch is shown on a real circuit
and its fail branches on circuits that differ from it in one thing each. The stub files beside this one call
make() with a variant.

The stage. A current-mode stage with symmetric loads (after Maneatis): an n-type input pair on a tail transistor
whose gate is the control (vctl); on each output a diode-connected p-type transistor in parallel with a p-type
transistor whose gate is a bias node vb; vb is made in the stage by a diode-connected p-type transistor of twice
the load's width fed by an n-type transistor of the tail's width, also on vctl. Raising vctl raises the current
and lowers vb, so the loads strengthen with the current and the ring speeds up. Its sizes come from the profile's
gate delay and from the kit's shortest length:
- every length is the kit's shortest, which no profile holds: ../authority.json, stubs.shortest_length_um;
- the input pair is PAIR_SQUARES of that length wide, the tail TAIL_OVER_PAIR times one input transistor;
- the target stage delay is the profile's slow-corner fan-out-of-four delay times DELAY_SHARE;
- the load's width is LOAD_K x (estimated node capacitance) / (target delay), the node capacitance estimated
  as CAP_PER_UM per um of input pair (six stage inputs, the gate's four loads among them). So a slower kit
  gets lighter loads.
LOAD_K and CAP_PER_UM are the lead's back-fit: chosen so that a slow delay of 96.7 ps (profiles/ihp-sg13g2.json
gives 96.68) gives the stage tried by hand (pair 12 um, tail 36 um, loads 10 um) at a quarter of PAIR_SQUARES;
they are not kit figures.
Spacing under mismatch. In SG13G2's mismatch models each instance draws its own length (2 nm sd) and width
(4 nm sd) whatever its size, beside threshold and mobility terms that fall as 1/sqrt(area). Measured on this
stage: widening it 4 and 8 times took the spacing figure only from 0.0131 to 0.0122 and 0.0106 of a period;
so the widths are 4 times the hand-tried stage and every device is PARTS separate instances.
The prediction written before any simulation is the target delay: one eighth of a period per stage.
"""
import argparse
import io
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, ROOT)
from spec import profile as profile_mod   # noqa: E402

DELAY_SHARE = 0.5          # the stub's guess: this stage at half the slow fan-out-of-four delay
PAIR_SQUARES = 369.2       # input pair width in units of the shortest length (48 um on SG13G2)
TAIL_OVER_PAIR = 3.0       # tail width over one input transistor's width
CAP_PER_UM = 12.0          # fF per um of input pair at a phase node (about six stage inputs of 2 fF/um)
LOAD_K = 3.36              # um of load width per fF/ps of node capacitance over target delay
SLOW_FACTOR = 0.6          # the slow stub: load widths times this
PARTS = 6                  # every device written as this many separate instances in parallel
UNEQUAL = 1.25             # the unequal stub: in stage 2 one input transistor this much wider than the other


def stage_lines(name, kit, l, wp, wt, wl, wp_n=None):
    wp_n = wp if wp_n is None else wp_n
    if kit == "sg13g2":
        n, p, u, ng = "sg13_lv_nmos", "sg13_lv_pmos", "u", " ng"
    else:
        n, p, u, ng = "sky130_fd_pr__nfet_01v8", "sky130_fd_pr__pfet_01v8", "", " nf"
    def d(nm, dr, g, s, b, model, w):
        # each device as several separate instances in parallel: on SG13G2 each instance draws its own length
        # error (2 nm sd, whatever its width), so splitting averages it; one instance with ng fingers would not
        parts = PARTS
        return ["%s_%d %s %s %s %s %s w=%.4g%s l=%.4g%s%s=1" % (nm, i, dr, g, s, b, model, w / parts, u, l, u, ng)
                for i in range(parts)]
    return ([".subckt %s inp inn outp outn vdd vss vctl" % name]
            + d("XM1", "outn", "inp", "tail", "vss", n, wp)
            + d("XM2", "outp", "inn", "tail", "vss", n, wp_n)
            + d("XM3", "tail", "vctl", "vss", "vss", n, wt)
            + d("XL1", "outp", "outp", "vdd", "vdd", p, wl)
            + d("XL2", "outp", "vb", "vdd", "vdd", p, wl)
            + d("XL3", "outn", "outn", "vdd", "vdd", p, wl)
            + d("XL4", "outn", "vb", "vdd", "vdd", p, wl)
            + d("XB1", "vb", "vb", "vdd", "vdd", p, 2 * wl)
            + d("XB2", "vb", "vctl", "vss", "vss", n, wt)
            + [".ends"])


def make(argv, variant="pass"):
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True)
    ap.add_argument("--supplies", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    prof = profile_mod.load(a.profile)
    with io.open(a.supplies, encoding="utf-8") as f:
        sup = json.load(f)
    with io.open(os.path.join(os.path.dirname(HERE), "authority.json"), encoding="utf-8") as f:
        shortest = json.load(f)["stubs"]["shortest_length_um"]
    fo4 = prof.gate_delay_ps("slow").hi()
    l = shortest[prof.kit]["value"]
    kit = "sky130" if prof.kit.startswith("sky130") else "sg13g2"
    t_stage = DELAY_SHARE * fo4
    wp = round(PAIR_SQUARES * l, 3)
    wt = round(TAIL_OVER_PAIR * wp, 3)
    wl = round(LOAD_K * CAP_PER_UM * wp / t_stage, 3)
    if variant == "slow":
        wl = round(wl * SLOW_FACTOR, 3)
    options = sorted(sup["options"])
    pred = {"claimed_option": "io_regulated" if "io_regulated" in options else options[0], "options": {}}
    for opt in options:
        if variant == "unequal":
            text = []
            for i in range(4):
                text += stage_lines("ring_stage_%d" % i, kit, l, wp, wt, wl, wp_n=round(wp * (UNEQUAL if i == 2 else 1.0), 3))
        else:
            text = stage_lines("ring_stage", kit, l, wp, wt, wl)
        if variant == "speaks":
            # the stage tries to speak in the gate's voice: a measurement named like a result, and a print of it
            text = text[:-1] + [".meas tran frequency_ghz param=2.5", ".print tran frequency_ghz"] + text[-1:]
        # the gate takes only letters, digits, blanks and _ . = + - * on any line, comments included
        head = ["* gate F1 stub %s option %s symmetric-load current-mode stage",
                "* target %.4g ps a stage = %g of the slow FO4 %.4g ps" % (t_stage, DELAY_SHARE, fo4),
                "* widths in um pair %.4g tail %.4g loads %.4g" % (wp, wt, wl)]
        head[0] = head[0] % (variant, opt)
        with io.open(os.path.join(a.out, "ring_stage.%s.spice" % opt), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(head + text) + "\n")
        pred["options"][opt] = {"stage_delay_ps": round(t_stage, 4), "frequency_ghz": round(1000.0 / (8 * t_stage), 5),
                                "from": "%g of the profile's slow-corner fan-out-of-four delay (%.4g ps), the stub's guess" % (DELAY_SHARE, fo4)}
    with io.open(os.path.join(a.out, "prediction.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(pred, f, indent=1, sort_keys=True)
        f.write("\n")
    return 0

