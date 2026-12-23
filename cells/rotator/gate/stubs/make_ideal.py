"""Writes ideal_interp.cir: the ideal elements of gate F4's stand-in (`--ideal-standin`). The lead's, not a circuit.

python -I cells/rotator/gate/stubs/make_ideal.py      (writes cells/rotator/gate/ideal_interp.cir)

What it is: one subcircuit, f4_ideal_interp, of resistors, capacitors and behavioural sources (ngspice B), with
the pins vdd vss i0..i7 c0..c7 upd o0..o7. It is not a rotator anyone could build:
- each input phase is smoothed by two RC stages (1 kohm, 0.1 pF: 100 ps each), which leave the fundamental and
  take the harmonics down (an 8-phase set keeps only the 7th, 9th, 15th, ...);
- the eight smoothed phases are summed with weights cos(k pi/4) and sin(k pi/4) into a vector (x, y) that turns
  once a period, whatever the frequency;
- the code is read as the vector (cos, sin) of 2 pi c/256 and held on two 1 pF capacitors that follow it only
  while the strobe is high (a 20 ps time constant), so a code changed while the strobe is low is not seen and a
  change moves along the short way round;
- o_k is the supply times (1 + tanh(10 s))/2, where s is the sine of the angle between the input vector, turned
  back by k/8 of a turn, and the held code vector: o_k rises when the input vector passes k/8 + c/256 of a turn.
The dividers, the reset and the lane-clock pick of the stand-in are the stub's transistors (build.py, 'ideal').
"""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "ideal_interp.cir")
PINS = (["vdd", "vss"] + ["i%d" % k for k in range(8)] + ["c%d" % k for k in range(8)] + ["upd"]
        + ["o%d" % k for k in range(8)])


def lines():
    L = ["* gate F4: ideal elements, not a circuit (stubs/make_ideal.py writes this file; see its docstring)",
         ".subckt f4_ideal_interp " + " ".join(PINS)]
    for k in range(8):
        L += ["ria%d i%d ia%d 1k" % (k, k, k), "cia%d ia%d vss 0.1p" % (k, k),
              "rib%d ia%d s%d 1k" % (k, k, k), "cib%d s%d vss 0.1p" % (k, k)]
    cx = " + ".join("v(s%d,vss)*(%.9f)" % (k, math.cos(k * math.pi / 4)) for k in range(8))
    sy = " + ".join("v(s%d,vss)*(%.9f)" % (k, math.sin(k * math.pi / 4)) for k in range(8))
    L += ["bx x vss v = %s" % cx, "by y vss v = %s" % sy,
          "brr rr vss v = sqrt(v(x,vss)*v(x,vss) + v(y,vss)*v(y,vss) + 1e-9)"]
    code = " + ".join("v(c%d,vss)*%d" % (k, 1 << k) for k in range(8))
    L += ["bcn cn vss v = (%s) / v(vdd,vss)" % code,
          "bcu cu vss v = cos(6.283185307179586 * v(cn,vss) / 256)",
          "bcw cw vss v = sin(6.283185307179586 * v(cn,vss) / 256)",
          "bsw sw vss v = 0.5 * (1 + tanh(30 * (v(upd,vss) / v(vdd,vss) - 0.5)))",
          "bhu vss hu i = 0.05 * (v(cu,vss) - v(hu,vss)) * v(sw,vss)",
          "chu hu vss 1p", "rhu hu vss 1e12",
          "bhw vss hw i = 0.05 * (v(cw,vss) - v(hw,vss)) * v(sw,vss)",
          "chw hw vss 1p", "rhw hw vss 1e12",
          "bhn hn vss v = sqrt(v(hu,vss)*v(hu,vss) + v(hw,vss)*v(hw,vss) + 1e-9)"]
    for k in range(8):
        c, s = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
        sa = "(v(y,vss)*(%.9f) - v(x,vss)*(%.9f))" % (c, s)
        ca = "(v(x,vss)*(%.9f) + v(y,vss)*(%.9f))" % (c, s)
        L.append("bo%d o%d vss v = v(vdd,vss) * 0.5 * (1 + tanh(10 * (%s*v(hu,vss) - %s*v(hw,vss)) / (v(rr,vss)*v(hn,vss))))"
                 % (k, k, sa, ca))
    L.append(".ends f4_ideal_interp")
    return L


if __name__ == "__main__":
    with open(OUT, "w", newline="\n") as f:
        f.write("\n".join(lines()) + "\n")
    print("wrote", OUT)
