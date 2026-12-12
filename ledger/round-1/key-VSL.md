# Key: the errors planted in verifier VSL's copy of the report it is to refute

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in the report. 3 plants.

## VSL-1

was:    'first load interval (1 to 23.4 fF)'
became: 'first load interval (1 to 39 fF)'

The report's opening names the wrong table interval: the load axis of the kit's tables is 1, 23.4, 39, 64.8, 108, 180, 300 fF (index_2), so the first interval ends at 23.4 fF. The Liberty file and the investigator's own kept output (inspect_kit.txt) show it.

## VSL-2

was:    '| slow | 15.5 | +10.1 | +6.7 | −1.3 | 0 |'
became: '| slow | 15.5 | +10.1 | +5.7 | −1.3 | 0 |'

The slow corner's row of the split no longer adds up (10.1 + 5.7 - 1.3 is 14.5, not 15.5, with 0 left over); the investigator's summary2.txt has +6.7. Arithmetic on the row shows it.

## VSL-3

was:    "'buf_1' active driver setting"
became: "'inv_1' active driver setting"

A misquotation of the kit's doc/ReleaseNotes.txt, which says 'buf_1'. It bears on the argument: the report's account of why a driven input matches the tables rests on what the characteriser drove the inputs with. Only reading the kit's file (or the investigator's notes.txt) shows it.

