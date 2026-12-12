# Key: the errors planted in verifier WD2's copy of gate D (the second verification, after the gate's mending)

Written by the lead before the copy was made. Not shown to the verifier. Each plant is one replacement
of text that occurs once in its file; the registry's hash of the gate in the copy is brought up to date
after planting. 4 plants.

## WD2-1  (rtl/gate/tests/mutate.py)

was:    '(the text to change occurs %d times in %s): not caught" % (name, text.count(old), fname), False\n'
became: '(the text to change occurs %d times in %s): not caught" % (name, text.count(old), fname), True\n'

The break harness prints 'NOT APPLIED ... not caught' for a break whose text is no longer found once, and then counts it as caught: the last line 'N of M breaks caught' and the exit code are those of a run in which every break applied. This is the fault the first verifier found in the old harness (a break that silently stops applying), put back behind a line that says the opposite.

## WD2-2  (rtl/gate/gatelib.py)

was:    '            if (ce, de) != (1, 0):\n'
became: '            if ce != 1:\n'

Round 4's tightening of D2 undone: a decoder that raises both flags on a word in neither column passes, though the README says code_err and disp_err are never both 1 and says the line was tightened in round 4. The gate's own tests and its break list notice it if run.

## WD2-3  (rtl/gate/check.py)

was:    '    if len(found_words) >= sc["table_words_limit"]:\n'
became: '    if len(found_words) > sc["table_words_limit"]:\n'

The table-copy count is off by one: sources that write out exactly as many distinct code words as the line pass N1, and the message printed on a failure still says 'the line is N'.

## WD2-4  (rtl/gate/README.md)

was:    'have `aligned` 1 by cycle `t_c + 4`'
became: 'have `aligned` 1 by cycle `t_c + 5`'

The README states the aligner's lock line one word later than the pass line it cites (pass_lines.D.comma_lock_words is 4) and than the gate judges. A builder reading it aims for the wrong figure.

