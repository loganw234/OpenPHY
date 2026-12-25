"""The sampler's circuit: a sense-amplifier flip-flop, written as a netlist from its sizes.

Parcel F2's (CS1). Nothing here chooses a size: sizing.py does, from the profile and figures.json.

The circuit, node by node (one subcircuit, `sampler inp inn clk outp outn vdd vss`):

  The front end, a StrongARM latch. `mt` (n, gate clk) is the tail; `m1` and `m2` (n, gates inp and inn) the
  input pair, their drains `dp` and `dn`; `m3`/`m4` (n) and `m5`/`m6` (p) the cross-coupled pair whose outputs are
  `sn` and `sp` (`sn` sits above `dp`: when inp is above inn, `dp` and then `sn` fall first). The four reset devices (p,
  gate clk) hold `sn`, `sp`, `dp` and `dn` at the supply while the clock is low.

  The output latch, after the symmetric SR latch of the improved sense-amplifier flip-flop (IEEE JSSC 35(6), 2000):
  each output is pulled up
  by a p transistor whose gate is a node of the front end directly (`pu_p` on `outp`, gate `sn`; `pu_n` on `outn`,
  gate `sp`) and pulled down by an n transistor whose gate is the other node inverted (`pd_p` on `outp`, gate
  `spb`; `pd_n` on `outn`, gate `snb`). `ia` inverts `sn` to `snb`, `ib` inverts `sp` to `spb`. While the clock is
  low both front-end nodes are high: every pull-up and pull-down is off, and the keeper (`k1`, `k2`: a weak
  inverter from each output to the other) holds the decision until the next one is made.

So: inp above inn, `sn` falls, `pu_p` lifts `outp` and `snb` rises to pull `outn` down: outp high when inp is above
inn. The rising output has one stage after the front end, the falling one two.

A device is written with the number of equal fingers (ng) its sizes give (sizing.py's step 7 chooses it), so the
kit's model gives its shared diffusion (sg13g2_moslv_mod.lib computes the drain and source areas from w/ng).
"""

# (name, kind, drain, gate, source, bulk, size key): the circuit, whole. kind "n" or "p".
DEVICES = (
    ("mt", "n", "tail", "clk", "vss", "vss", "tail"),
    ("m1", "n", "dp", "inp", "tail", "vss", "input"),
    ("m2", "n", "dn", "inn", "tail", "vss", "input"),
    ("m3", "n", "sn", "sp", "dp", "vss", "latch_n"),
    ("m4", "n", "sp", "sn", "dn", "vss", "latch_n"),
    ("m5", "p", "sn", "sp", "vdd", "vdd", "latch_p"),
    ("m6", "p", "sp", "sn", "vdd", "vdd", "latch_p"),
    ("r1", "p", "sn", "clk", "vdd", "vdd", "reset_out"),
    ("r2", "p", "sp", "clk", "vdd", "vdd", "reset_out"),
    ("r3", "p", "dp", "clk", "vdd", "vdd", "reset_mid"),
    ("r4", "p", "dn", "clk", "vdd", "vdd", "reset_mid"),
    ("ia_n", "n", "snb", "sn", "vss", "vss", "inv_n"),
    ("ia_p", "p", "snb", "sn", "vdd", "vdd", "inv_p"),
    ("ib_n", "n", "spb", "sp", "vss", "vss", "inv_n"),
    ("ib_p", "p", "spb", "sp", "vdd", "vdd", "inv_p"),
    ("pu_p", "p", "outp", "sn", "vdd", "vdd", "drive_p"),
    ("pd_p", "n", "outp", "spb", "vss", "vss", "drive_n"),
    ("pu_n", "p", "outn", "sp", "vdd", "vdd", "drive_p"),
    ("pd_n", "n", "outn", "snb", "vss", "vss", "drive_n"),
    ("k1_n", "n", "outp", "outn", "vss", "vss", "keep_n"),
    ("k1_p", "p", "outp", "outn", "vdd", "vdd", "keep_p"),
    ("k2_n", "n", "outn", "outp", "vss", "vss", "keep_n"),
    ("k2_p", "p", "outn", "outp", "vdd", "vdd", "keep_p"),
)

SIZE_KEYS = ("tail", "input", "latch_n", "latch_p", "reset_out", "reset_mid", "inv_n", "inv_p",
             "drive_n", "drive_p", "keep_n", "keep_p")

PINS = ("inp", "inn", "clk", "outp", "outn", "vdd", "vss")


def um(x):
    """A width or length in um as the netlist writes it: nanometres, a whole number of them (the kit's grid is
    5 nm; sizing.py rounds every width to it, so this only spells it)."""
    return "%dn" % int(round(x * 1000.0))


def netlist(sizes, models, mismatch, name="sampler"):
    """The netlist text. sizes: {key: {"w_um", "l_um", "ng"}} for every SIZE_KEYS entry; models: {"n": ..., "p": ...};
    mismatch: True writes mm_ok=1 on every transistor, False mm_ok=0."""
    missing = [k for k in SIZE_KEYS if k not in sizes]
    if missing:
        raise ValueError("no size for %s" % ", ".join(missing))
    lines = ["* parcel F2's sampler: a StrongARM front end and a symmetric SR output latch (cells/sampler/circuit.py)",
             ".subckt %s %s" % (name, " ".join(PINS))]
    for dev, kind, d, g, s, b, key in DEVICES:
        z = sizes[key]
        lines.append("X%s %s %s %s %s %s w=%s l=%s ng=%d m=1 mm_ok=%d"
                     % (dev, d, g, s, b, models[kind], um(z["w_um"]), um(z["l_um"]), z["ng"], 1 if mismatch else 0))
    lines.append(".ends %s" % name)
    return "\n".join(lines) + "\n"
