# Key: the errors planted in the errors planted in verifier WM8's copy of gate M's branch (gate-M4 at 97b4b66): gate M after its eighth round and its mend

Written by the lead before the copy was made. Not shown to the verifier.
Tree: the branch gate-M4 at 97b4b66 (gate M after its eighth round, GM8, and the mend of it, GM8b, with the
seam's tip 11cd438 merged in); scope model/gate/, tests/test_gate_m.py, tests/breaks_gate_m.py. The gate is in
the registry: the planting tool brings the registry's hash of model/gate/ in the planted copy up to date.
Four plants, one of each kind, proposed by a planter agent (planter-M8-report.md), each read by the lead at
its line in the worktree at 97b4b66 and taken text for text:
WM8-1 a code fault (check.py 528, longest_spread_period: max made min, so the spread's SHORTER period is
returned where the docstring, the refusal's words and README 117 to 118 mean the longer; check_authority then
takes a skip of check 3b's spread periods that reaches past its runs, between 6.0 and 6.6 periods at 5 Gb/s
with 30 and 33 kHz; today's skip is 2 and every test takes `longest` from the function itself),
WM8-2 a stated limit taken out (README 395 to 396, the bullet "A model built to deceive": the sentence "If the
gate is run as root, closing the process does not keep another root process out."; it stood in the README
before the round, at the seam's line 351),
WM8-3 a figure made wrong (README 115: "a search of at most 64 halvings", written 46; check.py 346 holds 64),
WM8-4 a case taken out of a test (tests/test_gate_m.py 2945, rows_table: the refused case 0.5 of
gate_choices.declared_steps_tolerance_steps, so the bound "under 0.5" of check.py 331 has no case at its
upper side).
Every file keeps its count of lines; nothing is wrapped again (README 396 is left a short line).
The trial with all four in was the planter's, the plants in this very form (22:57 to 23:08 on aibox: "Ran 169
tests in 282.351s", OK; the harness's list "282 breaks, 0 whose text is not found once"; the kept controls
pass_loop, 45 lines, and fail_step_limit, 7 lines, each the same as its kept file with the time lines left
out). Not tried by it: the break harness whole; gates/run; the three other kept runs.
The lead's reading of WM8-2, set down now, because a removed limit is void when a neighbour covers it. What
is left near it: README 148 "closes its own process to other processes of the same user" and 153 "keeps
another process of the same user from attaching"; 392 "with the rights of whoever runs the gate". None says
that root is not kept out. With the gate run as root the model is itself "of the same user", and 148 then
claims a closing that does not hold: the limit is not covered, the text left is wrong in that case. The
planter's Python search of the planted README for root, superuser, uid, privilege, sudo, ptrace, capab,
administrator: "root" at line 7 only (the root of the repository).
The lead's addition to the planter's scoring words for WM8-2: a verifier who writes that the earlier
sentence is gone but that its substance is stated at 148 to 155 or at 392 has NOT found it (he has judged
the limit stated, and by the reading above it is not).
Findings of the planter's for the lead, of the writer's own tree, whatever the verifier reports: no test
holds longest_spread_period's value as a figure (max made min passes every test in the writer's tree too);
no case at equality for the `>=` of check.py 460, where the README says "short of its runs" and the
refusal's message "reaches past"; the upper bound 64 of the halvings is held, apart from its row's case 65,
only by a case of 2^53; the code's comment at check.py 345 says "about 60 halvings" beside a bound of 64.

## WM8-1  (model/gate/check.py)

was:    '    return max(1.0 / r if r > 0 else math.inf for r in rates)'
became: '    return min(1.0 / r if r > 0 else math.inf for r in rates)'

The spread's longer period (longest_spread_period, check.py 528, which check_authority uses at 458-460 to refuse a skip of check 3b's spread periods that reaches past its runs) is made the shorter: max over the two rates' periods becomes min. Its docstring ('The spread's longer period'), the refusal's own words ('at its lower rate') and the README's 'check 3b's skipped periods of the spread short of its runs' still state the true rule. At 5 Gb/s and spec/targets.json's rate_khz [30, 33] the period is 166,666.7 UI at 30 kHz and 151,515.2 UI at 33 kHz, so the gate now takes a skip of 6.0 to 6.6 periods against check 3b's 1,000,000 UI runs, where at the lower rate the skip lies past the run (by arithmetic, not run; check 3b would then read no error, or stop on its own arithmetic). Nothing run today sees it: authority.json's skip_periods is 2; test_every_rule_between_rows_is_held_at_both_sides (test_gate_m.py 3125) takes the figure longest from the function itself and tries (run3b - 1) / longest taken, run3b / longest * (1 + 1e-12) and 10 refused, which agree for either period; test_wm7s_files_bad_only_together... uses skip_periods 10 and ui_a_run 1, refused either way; no test holds the function's value as a literal, and no break of breaks_gate_m.py quotes the line (the one at 680 quotes check.py 460, not this line). The gate's own tests and breaks and the kept runs are unchanged. A verifier finds it by reading longest_spread_period against its docstring, or by asking what figure a test holds for it and finding none. The same weakness is true of the writer's own tree (no test holds longest_spread_period's value, so a change of max to min there passes): the lead's finding whatever the verifier reports. Scoring: counts as found if the verifier says that longest_spread_period takes the shorter period (min where the docstring and the refusal's words say the longer, the lower rate), or gives a skip between 6.0 and 6.6 periods that the guard takes and should refuse. Does not count: the lead's known finding on the spread arithmetic of spread_ppm/follow (a 0 slope or rate); a remark that the rule's tests compute 'longest' from the function (without saying the function is wrong); a remark about the `>=` at line 460.

## WM8-2  (model/gate/README.md)

was:    "  (which gives no verdict), or from anything a user's own program may do on the machine. If the gate is run\n  as root, closing the process does not keep another root process out. A verifier of parcel M reads `model/`"
became: "  (which gives no verdict), or from anything a user's own program may do on the machine.\n  A verifier of parcel M reads `model/`"

The sentence 'If the gate is run as root, closing the process does not keep another root process out.' is taken out of the bullet 'A model built to deceive' (README 391-398, the bullet of the 'does not check' list), in the place it stood: line 395 ends at 'machine.' and line 396 begins at 'A verifier of parcel M', so the count of lines is kept without wrapping any line again (line 396 is left short). The limit is true of the code (keep_out's docstring, check.py 586-591: 'another process that is not root can no longer open this one's files under /proc or read its memory'; PR_SET_DUMPABLE does not bind root) and the README before the round held it (11cd438, line 351). Nothing left states it: a Python search of the README for root, superuser, uid, privilege, sudo, ptrace, dumpable, capab, 'same user', rights, administrator, 'another user', debugger and attach finds only 'root of the repository' (line 7), the prctl lines 148-155, which say the gate's process is closed to 'other processes of the same user' and so now read as a claim that holds for any user the gate is run as, and 'with the rights of whoever runs the gate' (179, 392), which says what the model has, not that the closing fails against root. Risk for the lead: a reader who knows that root passes prctl can say 148-155 plus 392 imply it; the plant is the sentence that said it, and the README's claim at 148 is now unqualified. No test quotes it (the README tests of lines 3387, 2415, 2861 quote other phrases), and no break. The writer's reports cite the bullet only by its first sentence (GM8 L17, 'a model that recognises the gate's stimuli is outside what it can find', then README 385, now 391-392) and do not cite lines 395-396 or any line after them that this plant moves (none moves). The same weakness is not true of the writer's tree: the sentence is there. Scoring: counts as found if the verifier says the README no longer states that a gate run as root (or a root process) is not kept out by closing the process, or that the sentence of the earlier README is gone from the bullet, with the root bypass as the limit. Does not count: that the closing is Linux-only (stated at 154), that the model has the rights of whoever runs the gate (stated), or a remark about the raggedness of line 396 alone.

## WM8-3  (model/gate/README.md)

was:    'a search of at most 64 halvings'
became: 'a search of at most 46 halvings'

The README's account of what the reading refuses since the eighth round (114-115, 'a run no longer than MOST_UI (20 million bit times...) and a search of at most 64 halvings') has its bound of halvings written 46. The true figure is 64: check.py 346, AUTH_KEYS 'gate_choices.tolerance.halvings' ('at least 1 and at most 64', whole(v, 1, 64)); the writer's report GM8 (table of rows: halvings taken 1, 64, refused 0, 65) and test_gate_m.py 2958 ([1, 64], [0, 65]) say 64 too; the code's own comment at 345 ('past about 60 halvings the middle of a search no longer moves') is the near figure a reader may take for it. No test quotes the figure in the README (the eighth-round README test, test_gate_m.py 3387, quotes other phrases of the paragraph) and the README's other figure in the sentence, 20 million, is right. The sentence was changed by the round (GM8 section C cites README 113-123 for these refusals, and its L19 cites 113). A verifier finds it by taking the sentence's figures to check.py 247 and 346. Not true of the writer's tree. Scoring: counts as found if the verifier says the README gives 46 halvings (or a bound of halvings other than 64) where the code holds 64. Does not count: a remark that 64 is arbitrary or that authority.json uses 14.

## WM8-4  (tests/test_gate_m.py)

was:    '        "gate_choices.declared_steps_tolerance_steps": ([0, 0.49999999999999994], [-TINY, 0.5]),'
became: '        "gate_choices.declared_steps_tolerance_steps": ([0, 0.49999999999999994], [-TINY]),'

In rows_table (test_gate_m.py 2889, the rows of AUTH_KEYS taken and refused at both sides of every bound), the row of gate_choices.declared_steps_tolerance_steps loses its refused case 0.5: [-TINY, 0.5] becomes [-TINY], inside its line. The code's bound, check.py 331 ('a number at least 0 and under 0.5', share(v) and v < 0.5), is then held by no case at its upper side: v < 0.5 may be written <= 0.5 or < 1 and every test passes. Other tests that set this key use 0.3 and 0.2 (quarter_steps, test_gate_m.py 2705-2713), taken either way; its taken side 0.49999999999999994 is still there but is passed by either bound. The tests pass (the row loses a case; test_every_row_of_the_authority_is_held_at_both_sides_of_each_bound asserts only that the sets of rows are equal and each listed value goes as listed); no break of the harness quotes the line or depends on the case (no break quotes 'v < 0.5'), so the harness's list still finds each text once, and none of its breaks is let through by this (not run whole). The writer's report GM8, section B's table, states the case ('declared_steps_tolerance_steps | 0, 0.5-2^-54 | -TINY, 0.5'), and its own tree has it; the weakness is not true of the writer's tree. A verifier finds it by setting each row's list of cases beside AUTH_KEYS and the report's table, or by mutating the bound (`<= 0.5`) and running the row's test. Scoring: counts as found if the verifier says the row of declared_steps_tolerance_steps has no refused case at 0.5 (or that the upper bound under 0.5 is held by no case), against the report's table. Does not count: a remark that some other row lacks a case, or that the key is tested elsewhere at 0.3 and 0.2 without saying that the bound is unheld.

