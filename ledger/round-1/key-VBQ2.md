# Key: the errors planted in verifier VBQ2's copy of the report it is to refute

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in the report. 4 plants.

## VBQ2-1

was:    'late: S; early: \\|d\\| |'
became: 'late: \\|d\\|; early: S |'

In the table of window models, row A (the gate's rule), the costs of one clock moved late and early are swapped. By B_j = max(r_j, f_(j+2)) a late clock costs S and an early one |d|, as the report's own text below the table says ('only for a late clock. An early clock costs 0.02, not 0.05'). Deriving the boundary, or reading the report against itself, shows it.

## VBQ2-2

was:    '| 5 | 6 | 1.016 | 0.0447 |'
became: '| 5 | 6 | 1.016 | 0.0347 |'

The ideal source's loss to the pad alone at 5 Gb/s, 6 dB, top capacitance is misquoted in the table of A.2 (the study's scripts print 0.0447; the row's rooms, -0.0147 and +0.0053, follow from 0.0447 and not from 0.0347; error 1 of the report's own list still says 0.0447). Arithmetic on the row, the verifier's own model, or s3_ideal.py or s4_sweep.py shows it.

## VBQ2-3

was:    'That takes about 3.54 time constants.'
became: 'That takes about 2.54 time constants.'

In B.0, the number of time constants a pure regeneration from 25 mV to 0.8 of 1.08 V takes is misquoted: ln(0.864 / 0.025) = 3.54, and the table's 174 to 227 ps is 3.54 times 49 to 64 ps (2.54 would give 124 to 163 ps). Redoing the logarithm, or multiplying, shows it.

## VBQ2-4

was:    'costs 0.014 UI at 6 dB, even at 0.01 pF'
became: 'costs 0.024 UI at 6 dB, even at 0.01 pF'

The loss the bond wire alone sets is misquoted: s4_sweep.py prints 0.0140 UI at 6 dB at 0.010 pF. Nothing else in the report depends on it, so only a model of the pad, or running the script, shows it.

