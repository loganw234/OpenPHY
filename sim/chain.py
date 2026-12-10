"""The SPICE chain of the kit's reference inverter: gate A's chain, and the one a tool calls to write the
profile's chain_delay_ps.

    from sim import chain
    r = chain.chain_delay(kit, corner, gate_delay_ps, "name", "twolevel")
    r["mean_ps"]          # the chain delay of the corner: the mean of stage 5 (output rises) and stage 6 (output falls)

A chain of nine of the kit's reference inverter (sim/kits.py names the cell and its pins), each stage loaded by
four inverter inputs (the next stage of the chain and three copies). What gate A holds is the chain in which each
copy itself drives three more copies that drive nothing ("twolevel"): a fan-out of four whose loads are loaded.
The other variants are experiments (tools/profile/gate/loads.py). One edge goes down the chain; each stage's
delay is taken from the 50 percent point of its input to the 50 percent point of its output, which is Liberty's
own delay threshold in all three kits (input_threshold_pct and output_threshold_pct are 50 in every file used).
Stages 5 and 6 are read. The last stage of the chain has no next stage to load it and is not read; stages 3, 4
and 7 are measured too, and the gate reports how far they differ from 5 and 6.

The stimulus and the time step are set by scale_ps, the corner's gate delay (the profile's gate_delay_ps, which
gate A holds to the Liberty tables within 0.1 percent): the input n0 is held at 0 until 4 x scale and rises
linearly to the supply by 5 x scale; the transient runs to 4 x scale + 27 x scale with a step of scale / 40.

Moved here from tools/profile/gate/spicechain.py on 2026-12-10 (gate A, round 6), unchanged in what it builds, so
that a tool may call the same code the gate does. It goes through sim/spice.py, the one runner, and runs only
inside the tool image.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from sim import kits, spice   # noqa: E402

STAGES = 9
# The harness's own line, never a parcel's: ngspice in the image takes about seven cores a process unless told one
# thread (GF4 measured both). No `run` here: under `ngspice -b` a `run` in the block makes the analysis and every
# .meas happen twice (GF2), and sim/spice.py would keep the last of the two without a word.
CONTROL = [".control", "set num_threads=1", ".endc"]


VARIANTS = ("plain", "loaded", "tapered", "twolevel")


def body(kit, scale_ps, variant="plain", cload_ff=None, prelude=()):
    """The deck body. scale_ps is a rough gate delay; it sets the input edge and the step.

    plain: each stage drives the next and three copies that drive nothing (check 6's first chain, kept as an experiment).
    loaded: as plain, and each copy's output carries a lumped capacitor of cload_ff (experiment).
    tapered: stage k is 4**k of the inverter (the instance's m=), each stage driving only the next (experiment; sky130's
        subcircuit ignores m=).
    twolevel: as plain, and each copy drives three more copies that drive nothing (what gate A holds).
    """
    scale = float(scale_ps)
    lines = list(prelude) + ["Vdd vdd 0 {vdd}", "Vss vss 0 0",
             "Vin n0 0 pwl(0 0 %.4gp 0 %.4gp {vdd})" % (4 * scale, 5 * scale)]
    for i in range(STAGES):
        mult = (" m=%d" % 4 ** i) if variant == "tapered" else ""
        lines.append(kits.inverter(kit, "d%d" % i, "n%d" % i, "n%d" % (i + 1), "vdd", "vss") + mult)
        if variant == "tapered":
            continue
        for j in range(3):
            lines.append(kits.inverter(kit, "l%d_%d" % (i, j), "n%d" % (i + 1), "x%d_%d" % (i, j), "vdd", "vss"))
            if variant == "loaded":
                lines.append("Cx%d_%d x%d_%d 0 %.6gf" % (i, j, i, j, cload_ff))
            elif variant == "twolevel":
                for q in range(3):
                    lines.append(kits.inverter(kit, "m%d_%d_%d" % (i, j, q), "x%d_%d" % (i, j), "y%d_%d_%d" % (i, j, q), "vdd", "vss"))
    lines.append(".tran %.4gp %.4gp" % (scale / 40.0, 4 * scale + 3 * STAGES * scale))
    # n0 rises, so n1 falls, n2 rises, n3 falls, ... : the first falling edge of an odd node is that stage's
    # output falling; the first rising edge of an even node is that stage's output rising.
    for k in range(1, STAGES):
        if k % 2 == 1:    # input n_k falls (its first fall), output n_{k+1} rises
            lines.append(".meas tran t%d trig v(n%d) val='vdd/2' fall=1 targ v(n%d) val='vdd/2' rise=1" % (k, k, k + 1))
        else:             # input n_k rises (its first rise), output n_{k+1} falls
            lines.append(".meas tran t%d trig v(n%d) val='vdd/2' rise=1 targ v(n%d) val='vdd/2' fall=1" % (k, k, k + 1))
    lines += CONTROL
    return "\n".join(lines)


def chain_delay(kit, corner, scale_ps, name, variant="plain", cload_ff=None, prelude=(), cells=True):
    """Stages 5 (output rises) and 6 (output falls) of nine are read; stages 3, 4 and 7 show whether the slews have settled."""
    r = spice.run(kit, corner, body(kit, scale_ps, variant, cload_ff, prelude), name, cells=cells, need=["t%d" % k for k in range(1, STAGES)])
    d = {k: r.measures["t%d" % k] * 1e12 for k in range(1, STAGES)}
    # stage 5: its input falls and its output rises; stage 6: the output falls. 3, 4 and 7 are the same stages earlier and later.
    rise, fall = d[5], d[6]
    rises, falls = [d[3], d[5], d[7]], [d[4], d[6]]
    settled = max(max(abs(x - rise) / rise for x in rises), max(abs(x - fall) / fall for x in falls)) * 100.0
    return {"rise_ps": rise, "fall_ps": fall, "mean_ps": 0.5 * (rise + fall), "settled_pct": settled,
            "stages_ps": [d[k] for k in range(1, STAGES)],
            "workdir": r.workdir}
