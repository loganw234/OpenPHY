"""Every computed number in PLAN.md, from the figures in research/FINDINGS.md and the reports.

Run:  python -I research/plan_numbers.py > research/plan_numbers.txt
No input files. Each block names where its inputs come from.
"""
import math

# ---------------------------------------------------------------- inputs
# Slow-corner fan-out-of-four delays, ps. T6 section 3.1a (unrounded).
# IHP's was recomputed by V6; the others are T6's alone.
FO4_SLOW = {
    "IHP SG13G2 (1.08 V, 125 C)": 96.7,
    "sky130 hs (1.60 V, 150 C)": 115.2,
    "sky130 hd (1.60 V, 100 C)": 137.5,
    "gf180mcu 7t (4.5 V, 125 C)": 436.5,
}
FO4_TYP = {"IHP SG13G2": 61.4, "sky130 hs": 72.1, "sky130 hd": 80.3,
           "gf180mcu 7t 5 V": 248.0, "gf180mcu 9t 5 V": 237.7}
# Slow-corner limit of the fastest library flip-flop, GHz. T6 section 3.1b.
FLOP_SLOW = {
    "IHP SG13G2 (1.08 V, 125 C)": 1.91,
    "sky130 hs (1.60 V, 150 C)": 1.62,
    "sky130 hd (1.60 V, 100 C)": 0.88,
    "gf180mcu 7t (4.5 V, 125 C)": 0.63,   # NOT the 7-track library: the 9-track one at 4.5 V. Printed with that label below.
}
# Line rates of the first range, Gb/s. FINDINGS table 2.2.
RATES = [("1000BASE-X", 1.25), ("SATA", 1.5), ("DisplayPort", 1.62), ("PCI Express", 2.5),
         ("DisplayPort", 2.7), ("SATA", 3.0), ("XAUI", 3.125), ("PCI Express, USB", 5.0),
         ("DisplayPort", 5.4), ("SATA", 6.0)]
NS = (1, 2, 4, 8, 16)


def smallest_n(rate_gbps, fo4_ps, k):
    """Smallest interleave factor whose clock period (N bit times) is at least k gate delays."""
    ui = 1000.0 / rate_gbps
    for n in NS:
        if n * ui >= k * fo4_ps:
            return n
    return None


print("1. The gate-delay screen (PLAN D5). Clock period = N bit times >= k slow-corner FO4, k = 6 and 8.")
print("   cell = N at k=6 / N at k=8 (raw N needed in brackets)")
for kit, fo4 in FO4_SLOW.items():
    cells = []
    for r in (1.25, 2.5, 5.0, 6.0):
        raw6, raw8 = 6 * fo4 * r / 1000, 8 * fo4 * r / 1000
        cells.append(f"{r}G: {smallest_n(r, fo4, 6)}/{smallest_n(r, fo4, 8)} ({raw6:.2f}-{raw8:.2f})")
    print(f"   {kit:28s} " + "   ".join(cells))

print()
print("2. Fastest clock the screen allows, GHz (1/(8 FO4) to 1/(6 FO4)), and the top rate at N=4.")
for kit, fo4 in FO4_SLOW.items():
    lo, hi = 1000 / (8 * fo4), 1000 / (6 * fo4)
    print(f"   {kit:28s} clock {lo:.2f} to {hi:.2f} GHz   N=4 rate {4*lo:.1f} to {4*hi:.1f} Gb/s"
          f"   library flip-flop limit {FLOP_SLOW[kit]:.2f} GHz"
          + ("  (9-track library; the 7-track figure at 4.5 V was not computed)" if kit.startswith("gf180") else ""))

print()
print("3. The frequency plan (PLAN D6): rate = N x f_osc / D with N = 4 and D in 1, 2, 4.")
print("   One oscillator band, per-lane division. The datapath always runs at the line rate.")
LO, HI = 1.25, 1.62
fams = {}
for name, r in RATES:
    opts = [(d, r * d / 4) for d in (1, 2, 4) if LO - 1e-9 <= r * d / 4 <= HI + 1e-9]
    assert len(opts) == 1, (name, r, opts)
    d, f = opts[0]
    fams.setdefault(round(f, 4), []).append(f"{r:g} ({name}, D={d})")
    print(f"   {r:6.3f} Gb/s {name:18s} D={d}  f_osc {f:.4f} GHz  lane clock {f/d*1000:7.2f} MHz, 8 phases")
print(f"   band {LO} to {HI} GHz: ratio {HI/LO:.3f}, +/-{100*(HI-LO)/(HI+LO):.1f} percent about the centre,"
      f" {100*(HI-LO)/((HI+LO)/2):.1f} percent of the centre")
print("   Oscillator frequencies and the rates each gives (one group of lanes shares one of these at a time):")
for f in sorted(fams):
    print(f"     {f:.4f} GHz: " + "; ".join(fams[f]))
print("   Draft 1's plan, for the record: fixed N=4 with bit repetition ran the output stage at")
print("   " + ", ".join(f"{4*r/n:g}" for (_, r), n in zip(RATES, (1, 1, 1, 2, 2, 2, 2, 4, 4, 4))) + " Gb/s raw for the ten rates.")

print()
print("4. Phase drift under a frequency offset (PLAN D9). An offset of p ppm moves the data p x 1e-6 UI per UI.")
print("   UI moved per update, if the rotator is updated once every W UI:")
print("   W (UI)      5000 ppm   5600 ppm   10600 ppm   at 5 Gb/s and 5000 ppm")
for w in (4, 8, 20, 40, 160):
    print(f"   {w:4d}       {5000e-6*w:8.3f}   {5600e-6*w:8.3f}   {10600e-6*w:8.3f}     {5000e-6*w*200:6.0f} ps")
steps_per_s = 5e9 * 5000e-6 * 64
print(f"   At 5 Gb/s and 5000 ppm with a 1/64 UI step: {steps_per_s/1e9:.2f} billion steps a second,"
      f" {steps_per_s/1.25e9:.2f} per cycle of a 1.25 GHz clock.")
print(f"   A loop that moves one 1/64 UI step per 20-UI word tracks at most {1e6/(64*20):.0f} ppm.")
print(f"   Sonntag and Stonick's stated limit, 3.98 steps of 1/512 UI every 8 UI: {3.98/(8*512)*1e6:.0f} ppm.")

print()
print("5. Jitter from a time-to-digital converter's step alone (PLAN D11).")
print("   Formula recalled, not sourced: L = (2 pi)^2/12 x (step x f_osc)^2 / f_ref; one-pole noise bandwidth.")
print("   step     f_ref     loop bandwidth   jitter (f_osc 1.25 GHz)")
for step_ps, fref, bw in ((60, 100e6, 2e6), (60, 100e6, 10e6), (30, 100e6, 10e6), (60, 25e6, 10e6)):
    fosc = 1.25e9
    L = (2 * math.pi) ** 2 / 12 * (step_ps * 1e-12 * fosc) ** 2 / fref
    sigma_phi = math.sqrt(2 * L * (math.pi / 2) * bw)
    print(f"   {step_ps:3d} ps   {fref/1e6:5.0f} MHz   {bw/1e6:5.0f} MHz        {sigma_phi/(2*math.pi*fosc)*1e12:5.1f} ps RMS")

print()
print("6. Oscillator frequency over reference frequency (PLAN D11).")
for ref in (100.0, 125.0, 27.0, 25.0):
    print(f"   {ref:5.0f} MHz: " + "  ".join(f"{f:.4f} GHz -> {f*1000/ref:.4f}" for f in sorted(fams)))

print()
print("7. A four-stage differential ring (eight phases): delay per stage = 1 / (8 f).")
for f in (1.25, 1.62):
    print(f"   {f} GHz: {1000/(8*f):.1f} ps per stage")

print()
print("8. Silicon against simulation, the three rings (FINDINGS 38).")
print(f"   sky130 113.35 / 214 = {113.35/214:.3f}")
print(f"   SG13G2 130.8 / 188.8 (extracted, typical) = {130.8/188.8:.3f};  / 223.9 (schematic) = {130.8/223.9:.3f};"
      f"  / 169.3 (extracted, slow) = {130.8/169.3:.3f}")
print(f"   SG13G2 extracted over schematic 188.8 / 223.9 = {188.8/223.9:.3f}")
print(f"   gf180mcu 116.5 ps library / 120 ps fitted = {116.5/120:.3f}")

print()
print("9. Kit speed ratios, typical corner (FINDINGS 4.1).")
print("   Typical gate delays, ps: " + ", ".join(f"{k} {v}" for k, v in FO4_TYP.items()))
for g in ("gf180mcu 7t 5 V", "gf180mcu 9t 5 V"):
    print(f"   {g}: " + ", ".join(f"{FO4_TYP[g]/FO4_TYP[k]:.2f} x {k}" for k in ("IHP SG13G2", "sky130 hs", "sky130 hd")))

print()
print("10. Pad pole with 25 ohm (two 50 ohm terminations in parallel): f = 1 / (2 pi 25 C).")
for name, c in (("IHP input pad 0.234 pF", 0.234), ("IHP analog pad 0.766 pF", 0.766),
                ("sky130 general-purpose pad 1.117 pF", 1.117), ("gf180mcu 2.79 pF", 2.79), ("gf180mcu 3.34 pF", 3.34)):
    print(f"   {name:38s} {1/(2*math.pi*25*c*1e-12)/1e9:5.2f} GHz")

print()
print("11. Prices (FINDINGS section 6).")
print(f"   Europractice SG13G2 minimum charge: 0.8 mm2 x EUR 7,300 = EUR {0.8*7300:,.0f}")

print()
print("12. The linear loop of Sonntag and Stonick (JSSC Aug 2006), the authority for parcel M's gate.")
print("    Table II and equations (8) and (10), read from the page image by PV3 and again by the lead:")
print("    K_DPC = 1 UI / 2^9, K_V = 8 x 0.54 = 4.32, K_PD = 10.6 per UI, phug = 2^-3, frug = 2^-12, 2^-11, 2^-10, N_EL = 18.")
print("    L = K_PD K_V K_DPC / (1 - z^-1) x (phug + frug / (1 - z^-1)) x z^-N_EL;  transfer = L / (1 + L).")
print("    One z step is taken as one loop update of 8 UI at 5 Gb/s (1.6 ns). The paper does not say so in a sentence.")
import cmath
SIG = 7.5 / 200
print(f"    K_PD from 7.5 ps of Gaussian jitter in a 200 ps UI, 1 / (sigma sqrt(2 pi)): {1/(SIG*math.sqrt(2*math.pi)):.2f} per UI (the table prints 10.6)")
TS = 8 * 200e-12
PRINTED = {12: (1.1, 1.6), 11: (2.0, 1.8), 10: (3.6, 2.1)}
for e in (12, 11, 10):
    frug, K = 2.0 ** -e, 10.6 * 4.32 / 512
    peak, bw, f, passed_peak = 0.0, None, 1e4, False
    while f < 30e6:
        zi = cmath.exp(-2j * math.pi * f * TS)
        L = K / (1 - zi) * (0.125 + frug / (1 - zi)) * zi ** 18
        h = 20 * math.log10(abs(L / (1 + L)))
        if h > peak:
            peak = h
        if bw is None and h < -3.0:
            bw = f
        f *= 1.002
    pp, pb = PRINTED[e]
    print(f"    frug 2^-{e}: peaking {peak:.2f} dB (paper's Fig. 12 text: {pp}),  -3 dB at {bw/1e6:.2f} MHz (paper: {pb})"
          f"   off by {abs(peak-pp):.2f} dB and {100*abs(bw/1e6-pb)/pb:.1f} percent")
print("    The negative control: the same loop with its latency doubled (N_EL = 36).")
for e in (12, 11, 10):
    frug, K = 2.0 ** -e, 10.6 * 4.32 / 512
    peak, bw, f = 0.0, None, 1e4
    while f < 30e6:
        zi = cmath.exp(-2j * math.pi * f * TS)
        L = K / (1 - zi) * (0.125 + frug / (1 - zi)) * zi ** 36
        h = 20 * math.log10(abs(L / (1 + L)))
        peak = max(peak, h)
        if bw is None and h < -3.0:
            bw = f
        f *= 1.002
    pp, pb = PRINTED[e]
    print(f"    frug 2^-{e}: peaking {peak:.2f} dB,  -3 dB at {bw/1e6:.2f} MHz   off by {abs(peak-pp):.2f} dB and {100*abs(bw/1e6-pb)/pb:.1f} percent")

print()
print("13. Spread-spectrum stimulus for parcel M.")
for fm in (30e3, 33e3):
    print(f"    A triangle of 5000 ppm at {fm/1e3:.0f} kHz slews {5000/(0.5/fm*1e6):.0f} ppm per microsecond.")
print("    A USB 3.2 transmitter compliance log (10 Gb/s mode) passes a deviation of -5300 to -3700 ppm, a rate of")
print(f"    30 to 33 kHz and a slope of at most 1250 ppm per microsecond: {1250/(5000/(0.5/33e3*1e6)):.1f} times the 33 kHz triangle's slope.")
print("    A linear second-order loop's steady error under that slope at 5 Gb/s, (d omega/dt) / omega_n^2:")
ramp = 1250e-6 / 1e-6 * 5e9
for fn in (1e6, 2e6, 4e6):
    print(f"      natural frequency {fn/1e6:.0f} MHz: {ramp/(2*math.pi*fn)**2:.3f} UI")
print(f"    With 3.8 ppm per integrator step and one step an update, following 1250 ppm per microsecond needs {1250/3.8:.0f} million updates a second.")

print()
print("14. A rotator at the oscillator's frequency with the divider after it (PLAN D6).")
for d in (1, 2, 4):
    print(f"    D={d}: one oscillator period is {4/d:g} UI; an 8-bit rotator steps 1/{256*d//4} UI; a slip of one period moves the lane {4/d:g} UI")

print("    A rotator that turns steadily under an offset of p ppm repeats its nonlinearity p x 1e-6 x f times a second (f = 1.25 GHz):")
print("    " + ",  ".join(f"{ppm} ppm -> {ppm*1e-6*1.25e9/1e6:.2f} MHz" for ppm in (600, 3000, 5300, 10600)))

print()
print("15. The ring's reach: a regulated supply, and a design margin from the one SG13G2 chip (FINDINGS 38).")
print("    That chip's ring slowed 12 percent per 100 mV (its report, section 7.2; read by PV2 and the lead). Linearly from 1.08 V:")
for v in (1.0, 0.9):
    slow = 0.12 * (1.08 - v) / 0.1
    print(f"      ring supply {v:.1f} V: {100*slow:.1f} percent slower; 1.62 GHz there needs {1.62/(1-slow):.2f} GHz at 1.08 V")
M_SIL, M_EXT = 130.8 / 169.3, 188.8 / 223.9
print(f"    Margin: silicon over slow-corner extraction {M_SIL:.3f}; extraction over schematic {M_EXT:.3f}; product {M_SIL*M_EXT:.3f}.")
print(f"    So a design must show {1/M_SIL:.2f} times its frequency on extracted layout and {1/(M_SIL*M_EXT):.2f} times on schematic.")
print("    Slow-corner frequency a design must show for each oscillator frequency:   on extracted layout   on schematic")
for f in (0.625, 1.25, 1.35, 1.5, 1.5625, 1.62):
    print(f"      {f:6.4f} GHz                                                          {f/M_SIL:5.2f} GHz          {f/(M_SIL*M_EXT):5.2f} GHz")
print("    The other SG13G2 extraction-over-schematic pair (FINDINGS 38, no silicon) is 0.48 to 0.53. With it in place of 0.843,")
print(f"    the schematic line for 1.25 GHz would be {1.25/(M_SIL*0.53):.2f} to {1.25/(M_SIL*0.48):.2f} GHz.")
print(f"    1.92 GHz in a four-stage ring is {1000/(8*1.92):.0f} ps a stage, {1000/(8*1.92)/96.7:.2f} of SG13G2's slow-corner fan-out-of-four delay of 96.7 ps.")

print()
print("16. A plate capacitance worked by hand (parcel X). eps0 x eps_r / gap, in aF per square micron.")
E0 = 8.854   # permittivity of free space in aF per micron (8.854e-12 F/m)
print(f"    SG13G2, Metal2 over Metal1, eps_r 4.1 (the kit's ITF, read by PV3). The ITF line is THICKNESS=0.960 for the layer")
print(f"    that holds Metal1 (0.420 thick). Gap taken as 0.960 - 0.420 = 0.540 um: {E0*4.1/0.54:.2f}.  Gap taken as 0.960: {E0*4.1/0.96:.2f}.")
print(f"    The kit's Magic file gives 67.225 and 73.947 for that overlap; 67.225 x 1.1 = {67.225*1.1:.3f}.")
print(f"    sky130, Metal2 over Metal1, gap 0.565 um (Magic file): the file's 70.519 implies eps_r {70.519*0.565/E0:.2f}; with 3.9 it would be {E0*3.9/0.565:.1f}.")

print()
print("17. Two alternatives for the frequency plan.")
print(f"    2.5 Gb/s with no divider: N x f / D = 4 x 0.625 / 1 = {4*0.625/1:g} Gb/s, from an oscillator at 625 MHz.")
print(f"    1.62 Gb/s with a divide-by-3: 4 x 1.215 / 3 = {4*1.215/3:g} Gb/s.")
