# Key: the errors planted in verifier VRP's copy of the report it is to refute

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in the report. 4 plants.

## VRP-1

was:    '| VTX-AC-CM-PP | 150 max | 100 max | mVpp |'
became: '| VTX-AC-CM-PP | 150 max | 150 max | mVpp |'

Table 8-6's AC common-mode limit over 0.03 to 500 MHz is 150 mVpp at 2.5 GT/s and 100 mVpp at 5.0 GT/s (checked by the lead in the raw extraction of page 1350 before planting). The planted cell makes 5.0 GT/s the same as 2.5 GT/s and the same as the filtered row below it, so it looks regular. Nothing else in the report repeats the figure; only the table shows it. It is a limit the output stage's gate will carry.

## VRP-2

was:    'second-order, damping 0.707 and f3dB 1.5 MHz and 5.0 MHz respectively'
became: 'second-order, damping 0.707 and f3dB 1.5 MHz and 10 MHz respectively'

The separate-clock behavioural clock recovery at 5.0 GT/s has its corner at 5.0 MHz (page 1339; checked by the lead before planting). 10 MHz is the 8.0 GT/s common-clock figure named in the sentence before, so the slip is a likely one. The common-clock bullet above it still says 5.0 MHz. Only the specification's sentence shows it. The corner sets how much low-frequency jitter a separate-clock transmitter is forgiven.

## VRP-3

was:    '7. However, the 3.0 revision did specify Rj at 5.0 GT/s'
became: '7. However, the 2.0 revision did specify Rj at 5.0 GT/s'

The note before Table 8-6 names the 3.0 revision of the specification as the one that gave Rj and the minimum pulse width at 5.0 GT/s (checked by the lead in the raw extraction of page 1347). 2.0 is what a reader who knows that 5.0 GT/s came in with the 2.0 revision would expect, so the planted text reads as right from outside knowledge; only the note itself shows it. It bears on which older revision's figures the new ones were derived from.

## VRP-4

was:    'The tail of interest is RJLH, since it represents pulse compression.'
became: 'The tail of interest is RJRH, since it represents pulse compression.'

Section 8.3.5.10 (page 1346) names RJLH as the tail of interest for pulse-width jitter (checked by the lead in the layout extract before planting). One letter is changed. Only the specification's sentence shows it. It bears on how the pulse-width figure is to be read: the side of the distribution that shortens the pulse.

