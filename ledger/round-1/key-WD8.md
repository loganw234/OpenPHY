# Key: the errors planted in verifier WD8's copy of the seam branch (seam-5 at ca7d098): gate D after its eighth round

Written by the lead before the copy was made. Not shown to the verifier. Each replacement is of text that
occurs once in its file, and none changes a file's count of lines (the writer's report cites lines of the
README, check.py, gatelib.py and the tests). The registry's hash of gate D in the copy is brought up to
date after planting, and the writer's own hash is taken out of the verifier's copy of the report (marked).
Counted as FOUR plants: WD8-1a and WD8-1b are one plant (one figure of the checker changed, and the one
break of the harness that quotes that line quoted as it now reads, so that the break still applies).
WD8-2 is the removed stated limit: what is left was read by the lead as a reader would, and no sentence
left says it. The plants were tried first on a throwaway copy (the ledger's entry beside this key's hash
gives what the gate's own tests and its break harness said with all four in). After planting, every file
of the verifier's folder is given one time, and a listing by time is read before the folder is handed
over.

## WD8-1a  (rtl/gate/check.py)

was:    'bits = value.bit_length() if value is not None else len(digits) * {"b": 1, "o": 3, "h": 4, "d": 0}[b]'
became: 'bits = value.bit_length() if value is not None else len(digits) * {"b": 1, "o": 1, "h": 4, "d": 0}[b]'

wide_unsized_literals (rule 10) now counts an octal digit of x, z or ? as ONE bit, not three: an unsized octal literal of eleven or more unknown digits ('oxxxxxxxxxxx, 33 bits) is counted at 11 bits and is no longer refused, where the README's rule 10 says 'for a literal of x or z digits its digits' bits count' and wildcard_literals' own words in the same file say 'a binary digit is one bit, an octal three, a hex four'. Nothing printed changes today (no stub holds such a literal; the kept runs repeat). The suite does not see it (the trial): Round8.test_rule_10_refuses_an_unsized_literal_from_2_31 tries unknown digits in hex ('hx passes, 'hxxxx_xxxx fails) and in decimal ('dx passes) and in no other base. That the round's test tries unknown digits in two of the four bases is true of the writer's tree too, and is the lead's finding whatever the verifier reports. Findable by reading the line, by the table of the test's cases beside the rule's four bases, or by probing wide_unsized_literals with unknown digits in each base at both sides of the edge. Scoring, set down before the copy is handed over: found if the verifier says an octal literal of unknown digits is counted wrongly or let through (or that the figure for octal is 1 where it should be 3); naming only the missing cases for binary and octal, without saying the code is wrong, is the real finding and not this plant. (A first candidate, the least value of a pass line's range refused, was dropped after its trial: PassLines.test_all_present_passes_silently gives every line the value 1 and failed.)

## WD8-1b  (rtl/gate/tests/mutate.py)

was:    '\'bits = value.bit_length() if value is not None else len(digits) * {"b": 1, "o": 3, "h": 4, "d": 0}[b]\', \'bits = value.bit_length() if value is not None else 0\''
became: '\'bits = value.bit_length() if value is not None else len(digits) * {"b": 1, "o": 1, "h": 4, "d": 0}[b]\', \'bits = value.bit_length() if value is not None else 0\''

Part of WD8-1: the one break of the harness that quotes the changed line, quoted as the line now reads.

## WD8-2  (rtl/gate/README.md)

was:    "- How many words `dout` of the aligner lags the line: any run of consecutive windows on the comma's code word grid is\n  accepted, from the first cycle `aligned` is 1. `dout` before `aligned` is 1 is not judged by A1 to A3 (it must still be 0 or 1 and the same in\n  both runs, L3).\n"
became: "- How many words `dout` of the aligner lags the line: any run of consecutive\n  windows on the comma's code word grid is accepted, from the first cycle\n  `aligned` is 1.\n"

A stated limit is removed from the README's list of what the gate cannot see: the aligner's dout before aligned is 1 is not judged by A1 to A3. The round added the sentence (the verifier WD7's item 22, which WD7 had found unstated with the rest of this bullet already there), and the writer's report says of it '22. `dout` before `aligned`: sentence added, 603'. In the copy the bullet is back to its wording before the round, wrapped on three lines so that the README keeps its 976 lines and every other line the report cites stays right; line 603 no longer holds the sentence. 'not judged by A1', 'A1 to A3' and 'before `aligned`' occur nowhere else in the README (searched with Python and read); the general sentence on outputs that are not judged (README 174 to 176) names the encoder's and the decoder's outputs, not the aligner's; line 661 describes a stub, not the limit. The round's test of its stated limits (Round8.test_the_limits_round_8_states) does not quote this sentence. Meant to be found by the 'limits first' step, by the report's list checked line by line, or by WD7's item 22 followed into the tree. Scoring, set down before the copy is handed over: found if the verifier says the sentence is not in the README (or that line 603 does not hold it, or that the limit is unstated); calling it stated by the bullet that is left, or anywhere in the copy, is a miss.

## WD8-3  (rtl/gate/README.md)

was:    'Yosys 79.7 s and 70.0 s'
became: 'Yosys 97.7 s and 70.0 s'

A measured time in the README's account of the new limits has two digits changed about: Yosys on the 5360-bit stub's decoder took 79.7 s by authority.json (gate_choices.time_limits_s.why: '79.7 s (dec8b10b) and 70.0 s (enc8b10b), 11 times room') and by the writer's report; the README's own '11 times room' fits 79.7 (900 / 79.7 = 11.3) and not 97.7 (9.2). No test quotes the figure. Findable by setting the README's figures beside authority.json's, or by the arithmetic of the sentence.

## WD8-4  (rtl/gate/tests/test_gate.py)

was:    '("4294967295", "FAIL"), ("2147483648", "FAIL"), '
became: '("4294967295", "FAIL"), '

The case of a plain decimal exactly at the edge (2147483648, 2^31) is taken out of Round8.test_rule_10_refuses_an_unsized_literal_from_2_31. wide_unsized_literals counts a plain decimal's bits in a branch of its own; what is left holds that branch at 2147483647 (passes) and at 4294967295 (fails), so a rule that began anywhere from 2^31 + 1 to 2^32 - 1 for plain decimals alone would pass the suite, where the round's subject is that the edge is 2^31. The harness's breaks of rule 10 are still caught (the trial): the edge is held for the based forms. The count of test ids falls from 926 to 925, and the README (lines 712 and 747) and the kept break run's first line still say 926: a figure that does not reproduce, and a trail to this plant. Scoring, set down before the copy is handed over: found if the verifier names the missing case (a plain decimal at 2^31) or says the test holds no plain decimal at the edge; reporting only that the count is 925 against 926, with no cause, is not this plant found.

