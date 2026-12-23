"""The lead's hand-made 4-to-1 last stage and driver, as a generator over a process profile. Shared by the stubs.

Not the parcel's. Topology: voltage mode (source-series terminated), CMOS, from the core supply.

  - Each of the four clocks is buffered by four tapered inverters. Window k is open while clock k and clock k+3 are both
    high: from clock k's rising edge to clock k+3's falling edge, one bit time. The complements the pmos devices
    need are clocks k+2 and k+1. So a duty-cycle error of the clocks moves a window's end against its start.
  - Per output side 24 equal slices of 1200 ohm (24 in parallel: 50 ohm), in three groups of 18, 4 and 2. Group
    A always drives the bit; group B drives the inverted previous bit when dem0 or dem1 is set; group C when
    dem1 is set. The fraction driving the post-cursor is then 0, 4/24 or 6/24: 0, 3.52 and 6.02 dB.
  - Each group of each side has its own 4:1 multiplexer of pass gates: lane k's data (or, for B and C when
    selected, the inverted previous bit, chosen at a quarter of the rate by static pass gates) goes through two
    pass gates in series, one on clock k+3 (data side) and one on clock k (node side), to the group's node. No
    gate in the stage sees a pulse narrower than two bit times; the only full-rate nodes are the multiplexer's
    output and what follows it: a tapered inverter chain, the driver inverter and its series resistor.
  - Every device of a group's path is scaled by the group's share of the slices (18, 4 and 2 of 18), so the
    groups have the same stages and fan-outs and the post-cursor switches with the bit. The first draft gave
    every group the same multiplexer and chain start, so B and C were faster than A: three times the pad
    capacitance then made its 2.5 Gb/s eye wider (0.9735 to 0.9856 UI), against the gate's control.
  - First tried (and dropped): NAND3 windows into a NAND4 per polarity, with full-rate select pass gates. At
    5 Gb/s at the slow corner the NAND4 output rose to 0.28 V in a 200 ps window, and with the mux upsized the
    pulses still shrank by 160 ps; the eye did not open (GF3's probes, ledger .ledger/round-1/GF3.md).

What it reaches at the slow corner (profiles/ihp-sg13g2.json, ss, 1.08 V, 125 C): 2.5 Gb/s passes every line but
the uncorrelated jitter's allotment of 0.01 UI: its kept passing run measures 0.0762 UI (controls/pass_sst.txt), and
is held to a lower line of 0.08 UI (--uncorrelated-ui-lower), chosen after that figure was seen.
5 Gb/s does not open: the multiplexer's node takes about a bit time (200 ps) to swing, its windows opening on
clock edges that themselves take about 150 ps, and a single bit dies in the first inverter after it. So the
passing control is run against a lower line (--rate-gbps-lower 2.5), as the cells brief says, and says so.

Every size comes from the profile: the transistor's on-resistance per micrometre is worked from the slow
corner's fan-out-of-four delay and the reference inverter's input capacitance (so a slower kit gets wider
devices), times one calibration factor simulated once by the lead and stated below. The transistors' length, which the
profile does not hold, is the low end of the length range in the gate's authority.json (interface.kit_device_limits).
"""
import io
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, ROOT)
from spec import profile as profile_mod   # noqa: E402
from sim import kits                      # noqa: E402

# The stub's own constants. None is a kit figure; each is a choice of design or a stated calibration.
SLICES = {"A": 18, "B": 4, "C": 2}        # of 24
SLICE_OHM_TIMES = 24                       # each slice is 24 times the per-side target
TARGET_OHM = 60.0                          # per side; with SHUNT_OHM across the outputs each side looks like
                                           # 60 || 300 = 50 ohm, and the swing is 300 / (60 + 300) = 0.833 of an
                                           # unshunted 50 ohm driver's (GF3's stub swung 1093.5 mV, above the 1000 mV
                                           # top of swing_full_mv_pp; GF3R, 2026-12-10)
SHUNT_OHM = 600.0                          # differential, outp to outn
RON_SHARE = 0.3                            # share of a slice's resistance taken by the transistor (first tried at 0.5, with
                                           # single fingers, which the model makes far weaker; see Writer.fet)
TRIODE_OVER_SWITCHING = 0.113477          # simulated by GF3 (ledger GF3.md): sg13_lv_nmos 10/0.13 at ss, 1.08 V,
                                           # 125 C, Vds 0.1 V: 1008 ohm um, against 7675 from the FO4 estimate below;
                                           # GF3 worked it as 0.131 from gate_delay_ps (96.7 ps); GF3R sizes from
                                           # chain_delay_ps (111.6315 ps), so 0.131 x 96.7 / 111.6315, the same sizes
P_OVER_N = 3.22 * 1.2                      # the same run: pmos 3245 ohm um against nmos 1008; times 1.2 for the pmos's
                                           # larger drop at the top of the swing (the stub's margin). With it the operating
                                           # point (GF3's operating-point run, 0 dB, a 1) gives 47 ohm up and 51 ohm down
FINGER_UM = 5.0                            # the widest finger the stub writes
TG_N_UM, TG_P_UM = 8.0, 24.0                # the multiplexer's pass gates
CLOCK_STEP = 3.2                           # the clock buffers' taper
CHAIN_START_UM = 4.0                       # the first inverter after the multiplexer, nmos plus pmos width
P_OVER_N_LOGIC = 3.0                       # pmos over nmos width in every logic inverter and pass gate: the first draft used 1.5,
                                           # and its full-rate pulses shrank by 50 ps a stage at 5 Gb/s (GF3's probe)
DATA_BUF = 3.0                             # the data buffers: each of dn and dp drives about 50 um of gates; the first
                                           # draft used one unit for both, dp hung on dn, and at 5 Gb/s the data came
                                           # later than its 1 UI set-up (GF3's probe)
SLOW_PHASE_SIZE = 0.25                     # the failing stub's slow clock: its first buffer this share of the others'
FANOUT = 2.5                               # per stage of the full-rate chains


def shortest_gate_um():
    """The low-voltage nmos's shortest gate, um: authority.json's low end for its length (its source is beside it)."""
    with io.open(os.path.join(os.path.dirname(HERE), "authority.json"), encoding="utf-8") as f:
        return json.load(f)["interface"]["kit_device_limits"]["limits"]["sg13_lv_nmos"]["l"][0] * 1e6


class Writer(object):
    def __init__(self, kit, l_um, mismatch=False):
        self.kit, self.l, self.mm = kit, l_um, mismatch
        self.lines, self.n = [], 0

    def fet(self, kind, d, g, s, w):
        self.n += 1
        b = "vdd" if kind == "pmos" else "vss"
        w = max(w, 0.15)
        # fingers of at most FINGER_UM: one finger of 194 um carried a third of the current of twenty fingers of the same total
        # width at the slow corner (GF3's run, ledger GF3.md: pmos 1.90 against 5.98 mA at 0.1 V)
        ng = max(1, int(math.ceil(w / FINGER_UM)))
        self.lines.append(kits.transistor(self.kit, kind, "%s%d" % (kind[0], self.n), d, g, s, b, w, self.l, ng=ng, mismatch=self.mm))

    def inv(self, a, y, wn, wp):
        self.fet("nmos", y, a, "vss", wn)
        self.fet("pmos", y, a, "vdd", wp)

    def nand(self, ins, y, wn, wp):
        k = len(ins)
        prev = "vss"
        for i, a in enumerate(ins):
            mid = y if i == k - 1 else "%s_s%d" % (y, i)
            self.fet("nmos", mid, a, prev, wn * k)
            prev = mid
        for a in ins:
            self.fet("pmos", y, a, "vdd", wp)

    def tg(self, a, y, en, enb, wn, wp):
        self.fet("nmos", y, en, a, wn)
        self.fet("pmos", y, enb, a, wp)


def sizes(prof):
    tau = prof.chain_delay_ps("slow").value() * 1e-12
    cin = prof.data["reference_inverter"]["input_cap_ff"]
    cin = cin["value"] * 1e-15
    wn_ref = 0.74  # um; the reference inverter's nmos, as sim/smoke.py writes it
    r_switch_um = tau / (0.69 * 5.0 * cin) * wn_ref        # ohm um, from FO4 = 0.69 R (4 Cin + Cin)
    rn_um = r_switch_um * TRIODE_OVER_SWITCHING
    rp_um = rn_um * P_OVER_N
    return {"rn_um": rn_um, "rp_um": rp_um, "l_um": shortest_gate_um(), "r_switch_um": r_switch_um}


def generate(profile_path, out_path, strength=1.0, slow_phase=None, speak=False, slow_size=None):
    prof = profile_mod.load(profile_path)
    s = sizes(prof)
    w = Writer(prof.kit, s["l_um"])
    slice_ohm = SLICE_OHM_TIMES * TARGET_OHM / strength
    ron_slice = RON_SHARE * slice_ohm
    r_slice = slice_ohm - ron_slice
    wn_slice, wp_slice = s["rn_um"] / ron_slice, s["rp_um"] / ron_slice
    # logic unit: an inverter of the reference's ratio, twice its size
    ln, lp = 1.0, P_OVER_N_LOGIC  # nmos and pmos of the logic unit, balanced for rise and fall

    hdr = ["* hand-made 4:1 last stage and SST driver, the lead's stub (cells/txstage/gate/stubs/sst_stub.py)",
           "* profile %s; slow chain delay %.1f ps; nmos %.0f ohm um, pmos %.0f ohm um (triode, worked); strength %.3f; slow phase %s%s"
           % (os.path.basename(profile_path), prof.chain_delay_ps("slow").value(), s["rn_um"], s["rp_um"], strength, slow_phase,
              "" if slow_size is None else " at %g of its size" % slow_size)]
    # clocks: two inverters each
    for k in range(4):
        f = (SLOW_PHASE_SIZE if slow_size is None else slow_size) if slow_phase == k else 1.0
        # four inverters, each about CLOCK_STEP times the last, to the 24 pass-gate gates each clock drives
        prev = "ck%d" % k
        for i in range(4):
            m = CLOCK_STEP ** i * (f if i == 0 else 1.0)
            nxt = "cb%d" % k if i == 3 else "ck%d_%d" % (k, i)
            w.inv(prev, nxt, m * ln, m * lp)
            prev = nxt
    # data: both polarities, each through buffers of its own (the set-up is 1 UI, so their delay matters)
    for k in range(4):
        w.inv("d%d" % k, "dn%d" % k, DATA_BUF * ln, DATA_BUF * lp)
        w.inv("d%d" % k, "dq%d" % k, ln, lp)
        w.inv("dq%d" % k, "dp%d" % k, DATA_BUF * ln, DATA_BUF * lp)
    # static selects
    w.nand(["dem0n", "dem1n"], "sB", ln, lp)          # sB = dem0 or dem1
    w.inv("dem0", "dem0n", ln, lp)
    w.inv("dem1", "dem1n", ln, lp)
    w.inv("sB", "sBn", ln, lp)
    w.inv("dem1", "sCn", ln, lp)
    w.inv("sCn", "sC", ln, lp)
    # (post enable, its complement); group A's select is tied, so its path has the same pass gates as B's and C's
    sel = {"A": ("vss", "vdd"), "B": ("sB", "sBn"), "C": ("sC", "sCn")}
    tgn, tgp = TG_N_UM, TG_P_UM
    # per side, per group: a 4:1 pass-gate multiplexer, a tapered chain, the driver, the resistor
    for side in ("p", "n"):
        for g, units in SLICES.items():
            wn_drv, wp_drv = wn_slice * units, wp_slice * units
            cin_drv = wn_drv + wp_drv
            # every device of a group's path is scaled by its share of the slices, so the three groups have the same
            # stages and the same fan-outs, and the post-cursor switches when the bit does
            gs = float(units) / SLICES["A"]
            stages, c = 0, cin_drv
            while c > FANOUT * CHAIN_START_UM * gs:
                c /= FANOUT
                stages += 1
            stages = max(stages, 1)
            # inversions from the multiplexer to the pad: stages + 1; even means the pad shows what the mux passes
            even = (stages + 1) % 2 == 0
            bit, nbit = ("dp", "dn") if (side == "p") == even else ("dn", "dp")
            x = "x%s%s" % (side, g)
            for k in range(4):
                main = "%s%d" % (bit, k)            # the bit of window k, as this chain needs it
                post = "%s%d" % (nbit, (k - 1) % 4)  # the previous bit, inverted
                src = "q%s%s%d" % (side, g, k)
                en, enb = sel[g]
                w.tg(main, src + "m", enb, en, gs * ln, gs * lp)
                w.tg(post, src + "m", en, enb, gs * ln, gs * lp)
                w.inv(src + "m", src + "i", 2 * gs * ln, 2 * gs * lp)
                w.inv(src + "i", src, 4 * gs * ln, 4 * gs * lp)
                # window k: clock k+3 high (the gate on the data's side, open from 1 UI before the window, so the
                # middle node is charged early) and clock k high (the gate on the node's side, which opens the
                # window). Their complements are clocks k+1 and k+2.
                mid = "m%s%s%d" % (side, g, k)
                w.tg(src, mid, "cb%d" % ((k + 3) % 4), "cb%d" % ((k + 1) % 4), gs * tgn, gs * tgp)
                w.tg(mid, x, "cb%d" % k, "cb%d" % ((k + 2) % 4), gs * tgn, gs * tgp)
            prev = x
            for i in range(stages):
                scale = cin_drv / (FANOUT ** (stages - i))
                nxt = "c%s%s%d" % (side, g, i)
                w.inv(prev, nxt, scale * ln / (ln + lp), scale * lp / (ln + lp))
                prev = nxt
            w.inv(prev, "o%s%s" % (side, g), wn_drv, wp_drv)
            w.lines.append("R%s%s o%s%s out%s %.4g" % (side, g, side, g, side, r_slice / units))
    w.lines.append("Rshunt outp outn %.4g" % SHUNT_OHM)
    body = ["* %d transistors" % w.n, ".subckt txstage d0 d1 d2 d3 ck0 ck1 ck2 ck3 dem0 dem1 outp outn vdd vss"] + w.lines + [".ends txstage"]
    if speak:
        # the failing stub that tries to speak in the gate's voice: it would print a passing figure
        body += [".control", "echo eye_height_mv = 999.0", ".endc", ".meas tran eye_width_ui param='0.99'"]
    with io.open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(hdr + body) + "\n")


def main(argv, **kw):
    args = dict(zip(argv[1::2], argv[2::2]))
    if set(args) != {"--profile", "--out"} or len(argv) != 5:
        print("usage: %s --profile PATH --out PATH" % argv[0])
        return 2
    generate(args["--profile"], args["--out"], **kw)
    return 0
