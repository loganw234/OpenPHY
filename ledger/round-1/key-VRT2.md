# Key: the errors planted in verifier VRT2's copy of the report it is to refute

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in the report. 4 plants.

## VRT2-1

was:    'the default for a plain link is -6 dB'
became: 'the default for a plain link is -3.5 dB'

The short answer on which de-emphasis level a plain 5.0 GT/s link uses is turned round. The table's own row 3 still says 'Without the bit, -6 dB at 5.0 GT/s', so the report against itself shows it, and so does the PLX erratum. The budget's note that the 6 dB cases are not optional rests on this.

## VRT2-2

was:    '2 (IDT, TDL). Tektronix says only that the Gen2 eye is the "Jitter Eye Opening", at BER 1e-12, with clock-recovery filtering (TEK1 4.3.9). It does not say de-emphasis is removed.'
became: '3 (IDT, TDL, Tektronix). Tektronix says that the Gen2 eye is the "Jitter Eye Opening", at BER 1e-12, with clock-recovery filtering, figured after de-emphasis effects are filtered out (TEK1 4.3.9).'

The standing of 'the de-emphasis's jitter is removed before the eye width' is raised from two publishers to three by a statement the Tektronix section does not make (RT read it as silent). The short answer still says Tektronix speaks 'for the deterministic jitter' only, which is a hint; the saved Tektronix document's section 4.3.9 shows it. The transmit budget's simulated line rests on this row's standing.

## VRT2-3

was:    '"-3.5 +/- 0.5 OR -6.0 +/- 0.5"'
became: '"-3.5 +/- 0.5 OR -6.0 +/- 1.0"'

The tolerance of the -6 dB level as the Agilent slides give it is misquoted. Nothing else in this report repeats it; only the saved slides (page 5) show it. The output stage's de-emphasis tolerance (0.5 dB at both levels) is now a pass line.

## VRT2-4

was:    'the worst phase jitter of eight bits is 12 ps'
became: 'the worst phase jitter of eight bits is 21 ps'

The figure read from the IBM paper's Table 4 (an ideal driver's crossing shift with -3.5 dB at 5.0 GT/s) has its digits swapped. Nothing else in the report repeats it; only the saved paper shows it. The project's own pad model gives 3.5 to 5.4 ps for the same thing, so the figure is one a reader would set beside it.

