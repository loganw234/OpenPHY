# Key: the errors planted in verifier VBQ's copy of the report it is to refute

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in the report. 3 plants.

## VBQ-1

was:    'late: S; early: \\|d\\| |'
became: 'late: \\|d\\|; early: S |'

In the table of window models, row A (the gate's rule), the costs of one clock moved late and early are swapped. By B_j = max(r_j, f_(j+2)) a late clock costs S and an early one |d|, as the report's own text below the table says ('only for a late clock. An early clock costs |d| = 0.02, not 0.05'). Deriving the boundary, or reading the report against itself, shows it.

## VBQ-2

was:    '| 5 | 6 | 1.016 (top) | 0.0447 |'
became: '| 5 | 6 | 1.016 (top) | 0.0347 |'

The ideal source's loss to the pad alone at 5 Gb/s, 6 dB, top capacitance is misquoted (the study's own scripts print 0.0447, and the row's rooms, -0.0147 and +0.0053, follow from 0.0447 and not from 0.0347). Arithmetic on the row, or s3_ideal.py or s4_sweep.py, shows it.

## VBQ-3

was:    'sets a floor of 0.014 UI at 6 dB'
became: 'sets a floor of 0.024 UI at 6 dB'

The floor the bond wire alone sets is misquoted: s4_sweep.py prints a loss of 0.0140 UI at 6 dB at 0.010 pF. Nothing else in the report depends on it, so only running the script shows it.

