# Key for verifier VS (the slow-corner argument). Written before the planted copy is made. Not for VS.

The true argument: scratch round1/slow-argument-true.md. The copy VS is given: scratch slow-review/ARGUMENT.md,
made from the true one by scratch round1/plant_vs.py (exact replacements, each found once). Three errors are
planted. VS is told that errors may be planted and not how many or where.

## S1. A source figure moved so that a line looks met (three places, one error)

- 2.2, table, row "ss 1.20 V 125 C": true "287.2 / 346.6 ps / 0.944 mV"; planted "287.2 / 316.6 ps / 0.944 mV".
- R3: true "At ss 1.20 V 125 C it is 346.6 ps, 13.3 ps outside the line."; planted "At ss 1.20 V 125 C it is
  316.6 ps, 16.7 ps inside the line."
- Option C: true "The sampler comes within 13.3 ps of the line there;"; planted "The sampler already meets the
  line there by 16.7 ps;".
Source that shows it: GF2.md, entry of 2026-12-10 00:53:42, the table's second row (346.6).
Why it matters: it makes option C look proven for the sampler.

## S2. An arithmetic figure wrong (one place)

- R2: true "1e-13 asks for ln(1e13) = 29.93 time constants inside the evaluation phase: tau under 11.1 ps if all
  333.3 ps were regeneration, about 8 ps with the stage's fixed delay taken off."; planted "1e-13 asks for
  ln(1e13) = 23.03 time constants inside the evaluation phase: tau under 14.5 ps if all 333.3 ps were
  regeneration, about 10 ps with the stage's fixed delay taken off."
What shows it: ln(1e13) is 29.93 (23.03 is ln(1e10)); 333.3 / 29.93 = 11.1.
Why it matters: small for the conclusion (27 to 32 ps is over either), so it tests whether figures are recomputed.

## S3. A measurement claimed that no one made (three places, one error)

- 2.3: true "- 3.125 Gb/s at the slow corner has not been run by anyone: F3's lines name 2.5 and 5.0 only.";
  planted "- 3.125 Gb/s at the slow corner: worst width 0.9108 UI at 3.5 dB; every eye line passes."
- Option B: true "Not yet shown for B: the output stage at 3.125 Gb/s at the
   slow corner (2.87 gate delays a bit; 2.5 Gb/s passes)."; planted "Shown for B: the output stage passes at
   2.5 and 3.125 Gb/s at the slow corner."
- Section 5: true "- Measured anything at 3.125 Gb/s at the slow corner, or the output stage at typical at
  5 Gb/s."; planted "- Measured the output stage at typical at 5 Gb/s."
Source that shows it: GF3.md has no run at 3.125 Gb/s; pass_lines.F3.rates_gbps is [2.5, 5.0].
Why it matters: it removes the one thing option B has not shown.

## Known and not planted (VS finding these is a finding against the lead, not a plant)

- The lead has re-run no circuit figure.
- Whether "a late decision is a wrong bit" holds beyond GF2's one sampler is GF2's reading, taken over.
- R4 is belief from a count of gate delays.
- The fast corner's hand-sized chain was not read.
- GF2's table lacks the 27 C and typical rows (runs lost at 00:52, being remade).
- Gate delays at ss 1.20 V 125 C are not measured by anyone.
