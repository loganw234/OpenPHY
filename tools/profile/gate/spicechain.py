"""The gate chain of parcel A's gate, in SPICE: what check 5 simulates.

A chain of nine of the kit's reference inverter, each stage loaded by four inverter inputs (the next stage of
the chain and three copies that drive nothing). One edge goes down the chain; each stage's delay is taken from
the 50 percent point of its input to the 50 percent point of its output, which is Liberty's own delay
threshold in all three kits (input_threshold_pct and output_threshold_pct are 50 in every file used).
Stages 5 and 6 are read. The last stage of the chain has no next stage to load it and is not read; stages 3, 4
and 7 are measured too, and the gate reports how far they differ from 5 and 6.

It goes through sim/spice.py, the one runner, with the kit's own cell netlist (sim/kits.py names the cell and
its pins). It runs only inside the tool image.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from sim import kits, spice   # noqa: E402

STAGES = 9
# The harness's own line, never a parcel's: ngspice in the image takes about seven cores a process unless told one
# thread, and the figures are the same (GF4 measured both). `run` makes the .tran and the .meas cards above.
CONTROL = [".control", "set num_threads=1", "run", ".endc"]


def body(kit, scale_ps):
    """The deck body. scale_ps is a rough gate delay; it sets the input edge and the step."""
    scale = float(scale_ps)
    lines = ["Vdd vdd 0 {vdd}", "Vss vss 0 0",
             "Vin n0 0 pwl(0 0 %.4gp 0 %.4gp {vdd})" % (4 * scale, 5 * scale)]
    for i in range(STAGES):
        lines.append(kits.inverter(kit, "d%d" % i, "n%d" % i, "n%d" % (i + 1), "vdd", "vss"))
        for j in range(3):
            lines.append(kits.inverter(kit, "l%d_%d" % (i, j), "n%d" % (i + 1), "x%d_%d" % (i, j), "vdd", "vss"))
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


def chain_delay(kit, corner, scale_ps, name):
    """Stages 5 (output rises) and 6 (output falls) of nine are read; stages 3, 4 and 7 show whether the slews have settled."""
    r = spice.run(kit, corner, body(kit, scale_ps), name, need=["t%d" % k for k in range(1, STAGES)])
    d = {k: r.measures["t%d" % k] * 1e12 for k in range(1, STAGES)}
    # stage 5: its input falls and its output rises; stage 6: the output falls. 3, 4 and 7 are the same stages earlier and later.
    rise, fall = d[5], d[6]
    rises, falls = [d[3], d[5], d[7]], [d[4], d[6]]
    settled = max(max(abs(x - rise) / rise for x in rises), max(abs(x - fall) / fall for x in falls)) * 100.0
    return {"rise_ps": rise, "fall_ps": fall, "mean_ps": 0.5 * (rise + fall), "settled_pct": settled,
            "stages_ps": [d[k] for k in range(1, STAGES)],
            "workdir": r.workdir}
