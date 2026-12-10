"""The smoke test of the environment: one inverter per kit, and one use of SG13G2's mismatch library.

    python -I env/run -- python3 sim/smoke.py

It shows that the pinned image, each kit's models and the runner work together. It is not a measurement of
any kit: the corners here are written in this file, at each kit's nominal supply, because no profile exists
before parcel A. The Liberty figures beside the results are the plan's (research/plan_numbers.txt, block 9),
and the line is loose on purpose: within a factor of two.
"""
import sys

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from sim import kits, spice   # noqa: E402

CASES = [
    ("ihp-sg13g2", {"process_section": "tt", "supply_v": 1.2, "temperature_c": 25.0}, 61.4),
    ("sky130A", {"process_section": "tt", "supply_v": 1.8, "temperature_c": 25.0}, 80.3),
    ("gf180mcuD", {"process_section": "typical", "supply_v": 5.0, "temperature_c": 25.0}, 248.0),
]


def fo4_body(kit, period_ps):
    """Five inverters in a chain, each loaded by four; the delay of the third is measured."""
    out = ["Vdd vdd 0 {vdd}", "Vss vss 0 0",
           "Vin n0 0 pulse(0 {vdd} %dp %dp %dp %dp %dp)" % (period_ps // 4, period_ps // 50, period_ps // 50, period_ps // 2, period_ps)]
    for i in range(5):
        out.append(kits.inverter(kit, "d%d" % i, "n%d" % i, "n%d" % (i + 1), "vdd", "vss"))
        for j in range(3):
            out.append(kits.inverter(kit, "l%d_%d" % (i, j), "n%d" % (i + 1), "x%d_%d" % (i, j), "vdd", "vss"))
    out += [".tran %dp %dp" % (max(1, period_ps // 2000), 2 * period_ps),
            ".meas tran t_fall trig v(n2) val='vdd/2' rise=1 targ v(n3) val='vdd/2' fall=1",
            ".meas tran t_rise trig v(n2) val='vdd/2' fall=1 targ v(n3) val='vdd/2' rise=1"]
    return "\n".join(out)


def threshold_body(kit, mismatch, from_cell=False):
    """The switching point of one inverter: the standard cell, or the same two transistors written out."""
    if from_cell:
        inv = [kits.inverter(kit, "u", "a", "y", "vdd", "vss")]
    else:
        inv = [kits.transistor(kit, "nmos", "n", "y", "a", "vss", "vss", 0.74, 0.13, mismatch=mismatch),
               kits.transistor(kit, "pmos", "p", "y", "a", "vdd", "vdd", 1.12, 0.13, mismatch=mismatch)]
    return "\n".join(["Vdd vdd 0 {vdd}", "Vss vss 0 0", "Vin a 0 0"] + inv +
                      [".dc Vin 0 {vdd} 0.0005", ".meas dc vm find v(a) when v(y)='vdd/2' cross=1"])


def phase_source():
    """The ideal eight-phase source, as the simulator sees it: exact spacing, and an error when one is asked for."""
    import io
    import json
    import os
    from sim import phases
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with io.open(os.path.join(root, "spec", "targets.json"), encoding="utf-8") as f:
        targets = json.load(f)
    corner = {"process_section": "tt", "supply_v": 1.2, "temperature_c": 25.0}
    n = phases.spec(targets)["phases"]
    bad = 0
    for freq in phases.spec(targets)["frequencies_ghz"]:
        period = 1000.0 / freq
        for label, late in (("as specified", None), ("with phase 3 made 5 ps late on purpose", {3: 5.0})):
            body = ["Vdd vdd 0 {vdd}"] + phases.netlist(targets, freq, late_ps=late)
            body += ["R%d ph%d 0 1meg" % (k, k) for k in range(n)]
            body += [".tran %.4fp %.4fp" % (period / 4000.0, 3.0 * period)]
            body += [".meas tran t%d when v(ph%d)='vdd/2' rise=2" % (k, k) for k in range(n)]
            r = spice.run("ihp-sg13g2", corner, "\n".join(body), "smoke_phases", cells=False, need=["t%d" % k for k in range(n)])
            got = [r.measures["t%d" % k] * 1e12 for k in range(n)]
            want = [phases.crossing_ps(targets, freq, k, cycle=1) + ((late or {}).get(k, 0.0)) for k in range(n)]
            worst = max(abs(g - w) for g, w in zip(got, want))
            steps = [got[k + 1] - got[k] for k in range(n - 1)]
            ok = worst < period * 1e-4
            bad += 0 if ok else 1
            print("%s  phase source  %g GHz, %s: %d rising edges at half the supply, each within %.4f ps of where it should be "
                  "(line: 1 part in 10 000 of the period, %.4f ps); steps between neighbours %.3f to %.3f ps (an eighth of the period is %.3f)"
                  % ("ok  " if ok else "FAIL", freq, label, n, worst, period * 1e-4, min(steps), max(steps), period / n))
    return bad


def main():
    bad = 0
    for kit, corner, liberty in CASES:
        r = spice.run(kit, corner, fo4_body(kit, 4000 if kit != "gf180mcuD" else 16000), "smoke_fo4_%s" % kit, need=("t_fall", "t_rise"))
        tpd = 0.5 * (r.measures["t_fall"] + r.measures["t_rise"]) * 1e12
        ratio = tpd / liberty
        ok = 0.5 <= ratio <= 2.0
        bad += 0 if ok else 1
        print("%s  %-11s section %-8s %.2f V %3.0f C: inverter driving four, delay %.1f ps (fall %.1f, rise %.1f); Liberty figure in the plan %.1f ps; ratio %.2f (line: 0.5 to 2)"
              % ("ok  " if ok else "FAIL", kit, corner["process_section"], corner["supply_v"], corner["temperature_c"], tpd,
                 r.measures["t_fall"] * 1e12, r.measures["t_rise"] * 1e12, liberty, ratio))

    # SG13G2's mismatch library. Three things must hold: seeds differ, a seed repeats, and the size is the kit's.
    kit = "ihp-sg13g2"
    mm = {"process_section": "tt_mismatch", "supply_v": 1.2, "temperature_c": 25.0}
    plain = spice.run(kit, dict(mm, process_section="tt"), threshold_body(kit, False), "smoke_vm_plain", need=("vm",)).measures["vm"]
    cell = spice.run(kit, dict(mm, process_section="tt"), threshold_body(kit, False, from_cell=True), "smoke_vm_cell", need=("vm",)).measures["vm"]
    ok = abs(plain - cell) < 1e-4
    bad += 0 if ok else 1
    print("%s  %-11s the inverter written as two transistors switches at %.4f V, the standard cell at %.4f V (line: the same within 0.1 mV)"
          % ("ok  " if ok else "FAIL", kit, plain, cell))
    seeds = range(1, 41)
    vms = [spice.run(kit, mm, threshold_body(kit, True), "smoke_vm_mm", seed=s, need=("vm",)).measures["vm"] for s in seeds]
    again = spice.run(kit, mm, threshold_body(kit, True), "smoke_vm_mm", seed=7, need=("vm",)).measures["vm"]
    off = [spice.run(kit, mm, threshold_body(kit, False), "smoke_vm_mm_off", seed=s, need=("vm",)).measures["vm"] for s in (1, 2, 3)]
    mean = sum(vms) / len(vms)
    sd = (sum((v - mean) ** 2 for v in vms) / (len(vms) - 1)) ** 0.5
    # the kit's own figures: threshold sigma = delvto_mm / sqrt(W L in square micrometres)
    sn, sp = 0.0039 / (0.74 * 0.13) ** 0.5, 0.0022 / (1.12 * 0.13) ** 0.5
    rough = 0.5 * (sn ** 2 + sp ** 2) ** 0.5
    checks = [
        ("forty seeds give a spread", sd > 0, "standard deviation %.2f mV about %.4f V" % (sd * 1e3, mean)),
        ("the spread is the size the kit's figures give", 0.4 * rough <= sd <= 2.5 * rough,
         "threshold sigma from the kit %.1f mV (n) and %.1f mV (p); half their root sum of squares is %.1f mV; line: 0.4 to 2.5 times that" % (sn * 1e3, sp * 1e3, rough * 1e3)),
        ("the same seed gives the same result", again == vms[6], "seed 7 twice: %.6f and %.6f V" % (vms[6], again)),
        ("with mm_ok=0 the mismatch section gives no spread", max(off) - min(off) == 0.0, "three seeds: %s" % ", ".join("%.6f" % v for v in off)),
    ]
    for what, ok, detail in checks:
        bad += 0 if ok else 1
        print("%s  %-11s mismatch library: %s (%s)" % ("ok  " if ok else "FAIL", kit, what, detail))
    bad += phase_source()
    print("SMOKE: %s" % ("passed" if not bad else "NOT PASSED (%d)" % bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
