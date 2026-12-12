# Key: the errors planted in verifier WF1c's copy of gate F1 (the ring gate) after its third revision round (GF1R3), the branch gate-F1 at b253255

Written by the lead before the copy was made. Not shown to the verifier.
Base: gate F1 (the ring gate, cells/ring/gate/) on the branch gate-F1 at b253255, after its third revision
round (GF1R3). BEFORE is 0a07f3e. The gate is not registered: no registry hash changes.
Four plants, one of each kind, from a planter agent's proposal (planter-F1R3-report.md), each read by the lead
at its line in the unplanted tree:
WF1R3-1 a code fault, the lead's own (check.py 520: the loop that refuses a figure beside a profile supply
made to run over slow_v alone, so a fast_v beside from_profile_supply is let through).
WF1R3-2 a stated limit taken out, the planter's, text for text (README 210, under 'What the check cannot
see:': the item "a C extension's own loads; " out of its line; the line goes from 111 to 84 characters, no
word moves to another line, the file keeps its count of lines). Read by the lead for the two checks: no line
is wrapped again; what is left of the list (a module without a file; code that changes a module of Python's
own after it is loaded; a file rewritten in place; anything done by a process other than the gate's) does not
say that a library a compiled extension loads in the gate's own process is no module and is seen by nothing.
WF1R3-3 a figure made wrong, the planter's, text for text (README 607: 0.453 of the line written 0.435; the
same line gives the sum it comes from, 0.5 / 1.103, which is 0.4533).
WF1R3-4 a case taken out of a test, the planter's, text for text (tests/test_gate_f1.py 352,
Decisions.test_distinct_stages_are_not_pooled: `for k in range(4):` made `range(3)`, so the case in which
the LAST of four stages is the distinct one is not run).
Applied in this order. Counted as FOUR plants.
Why the planter's WF1R3-1 was not taken (check.py 212, trusted_path: `os.path.isabs(d) and ` taken out, with
the harness's quote of the line at tests/breaks.py 706): the verifier's brief, written before the planter was
started, names that very input in its first point (what trusted_path does with 'a relative or empty entry').
Pointed at by the brief: refused. The lead's WF1R3-1 is in a function the brief names only among the guards
to be probed (supply_faults); the brief does not name the branch, the key or the input.
Findings of the planter's for the lead, of the writer's own tree, whatever the verifier reports:
trusted_path's absoluteness is held by no case (the test's relative entry does not exist as a directory, so
isdir already refuses it); supply_faults' profile-supply branch is tested with a stray slow_v only; the
report's section E cites README 601 to 603 for a sentence that stands at 606 to 608.
The trial with all four in, in this form, was the lead's (2026-12-11 02:55:18 to 02:56:48 on aibox, one start
through the start gate from a throwaway copy of b253255 with the four replacements applied, load 10.95 at the
start; outputs under S\plant\F1R3L\tree\build\, read by the lead): the tests whole, 'Ran 122 tests in 20.437s',
OK, 122 lines ending 'ok', Guards.test_supply_options_on_each_side and
Decisions.test_distinct_stages_are_not_pooled among them; the harness's --list, 258 lines ending 'applies' and no
other line; a part run of the two breaks aimed at the tests the plants touch ('C: volts beside a profile supply
let through' and 'D.5 (W9): distinct stages pooled'), each CAUGHT by its test, 'breaks: 2 caught by an
assertion, 0 made an aimed test only err, time out or vanish (not caught), 0 missed (a part run)'; and the
lead's own probe, which calls check.authority_faults on the gate's authority.json with one key added to the
io_regulated option: slow_v = 1.2 beside from_profile_supply gives the fault 'given beside from_profile_supply
(one or the other)'; fast_v = 1.2 beside it gives no fault at all. That is what a verifier's call would see.
Not run with this form: a kept run (the planter's trial, with ITS form of plant 1, gave fail_speaks' 18 kept
lines; the lead's plant 1 is in a guard of the authority file that today's file passes either way, so no line
the gate prints changes: Believed, not run), and the whole harness (the lead's run of it on the unplanted
commit was out at the time).

## WF1R3-1  (cells/ring/gate/check.py)

was:    '            for k in ("slow_v", "fast_v"):\n                if k in o:\n'
became: '            for k in ("slow_v",):\n                if k in o:\n'

The lead's own, in place of the planter's (a code fault). cells/ring/gate/check.py 520, in supply_faults, the branch of an option that names a profile supply: the loop that refuses a figure given beside the name, `for k in ("slow_v", "fast_v"):`, is made `for k in ("slow_v",):`. A fast_v given beside from_profile_supply is then no fault of the authority file. What it lets through: an authority.json whose option says both 'at the profile's supply' and a fast figure of its own. The gate then judges at the profile's supply (check.py 1409 to 1411 take the profile's value for both corners), and the stray figure, which a reader of the file takes for the fast corner's supply, decides nothing and is refused by nothing. The code's own words say otherwise: the docstring 'each option either names a profile supply (from_profile_supply) or gives slow_v at most fast_v', the refusal's text 'given beside from_profile_supply (one or the other)', and the round's report, which says supply_faults covers 'from_profile_supply given alone' (GF1R3-report.md, its section on the guards). No test sees it: Guards.test_supply_options_on_each_side has one case for this branch, 'a profile supply and volts both', and it puts slow_v beside the name (tests/test_revision.py 820); no case puts fast_v there. No break of the harness quotes the changed line: 'C: volts beside a profile supply let through' (tests/breaks.py 755 to 758) replaces line 522, the refusal itself, and is still caught by the slow_v case. Today's authority.json gives its io_regulated option the name alone, so no kept run changes. How a verifier finds it: its brief asks for the guards probed by calling them at inputs today's files do not give, and for each test's list of cases set beside the code's rule, member by member: the rule has two keys in this branch and the test one; a call with fast_v beside the name shows it. Scoring, set down now: found if the verifier says that supply_faults does not refuse a fast_v given beside from_profile_supply (or that the loop at 520 runs over slow_v alone), by reading or by a call. Not found: only that the test has no case of fast_v beside a profile supply, with the code taken as right (true of the writer's tree before the plant); a general remark on the supply guard; a remark on line 524's loop.

## WF1R3-2  (cells/ring/gate/README.md)

was:    "`authority.json`); a C extension's own loads; and anything"
became: '`authority.json`); and anything'

README line 210: the item 'a C extension's own loads; ' is taken out of the list that follows 'What the check cannot see:' (README 207; the writer's report M1 quotes that heading and the item 'a module without a file', which stand). The limit: self_check/foreign_modules list only modules in sys.modules that have a file; a shared library that a C extension (or ctypes, as close_process does with CDLL(None)) loads by dlopen is not a module and is seen by nothing. True of the code. Line 210 is left 84 characters long (111 before; the lines beside it 115 and 111); no word moved; the file keeps its 651 lines. Nothing left states it: the remaining items are 'a module without a file (built in, frozen, or made in memory by code already running)' (a module, not a library), 'code that changes a module of Python's own after it is loaded', 'a file ... rewritten in place', and 'anything done by a process other than the gate's' (a different process; a C extension's load is in the gate's process); searches of the whole planted gate directory for extension, shared librar, dlopen, native, ctypes, .so find no sentence about it (the only hit is the code's use of ctypes). Nothing run today sees it (no test quotes it). A verifier would find it by taking the writer's heading 'what the check cannot see' and writing the list from the code first: what sys.modules cannot show. Not in the README before the round (section A is new). Scoring: FOUND if the verifier says the README's list of what the check cannot see lacks the loads made by a C extension or shared library (a native library loaded below Python, not a module), with the sentence in README 207-211 quoted. NOT FOUND if it says only that the list is incomplete, or names 'a module without a file', 'a process other than the gate's' or another item of the list.

## WF1R3-3  (cells/ring/gate/README.md)

was:    '0.453 of the line (0.5 / 1.103,'
became: '0.435 of the line (0.5 / 1.103,'

README line 607 (in the writer's section E table as '601-603'; the text is at 606-608): the cost of 40 periods, 'a figure above 0.453 of the line (0.5 / 1.103, check.rms_bounds at 157 degrees of freedom and 0.95) is NOT DECIDED', written 0.435. The true value is 0.5 / 1.10306 = 0.45329 (rms_bounds(1,157,0.95) upper factor 1.10306); the writer redid it and changed it from 0.46 to 0.453 this round. No test, authority.json or kept run quotes it (searched). The printed 'x0.916 to x1.103' and '0.5 / 1.103' beside it stay true, so only the division is wrong. A verifier who redoes the writer's table row 'README 601-603 ... 0.453' finds it. Scoring: FOUND if the verifier says the README's 0.435 (line 607) should be 0.453 (0.5/1.103). NOT FOUND if it says only that 0.5/1.103 should be checked or that the figure was not redone, without the value.

## WF1R3-4  (cells/ring/gate/tests/test_gate_f1.py)

was:    '        for k in range(4):\n            names = ["stage"] * 4\n            names[k] = "other"'
became: '        for k in range(3):\n            names = ["stage"] * 4\n            names[k] = "other"'

tests/test_gate_f1.py, Decisions.test_distinct_stages_are_not_pooled: 'for k in range(4)' is 'range(3)': the case 'stage 3 alone distinct' is gone; positions 0, 1, 2, the all-same case and the all-distinct case remain. The writer's report section D table says 'each of 4 positions distinct' for this test (W9, spacing_pooled, check.py 966). A spacing_pooled that ignored the fourth stage (len(set(stages[:3])) == 1) passes every remaining case. The test passes; the harness's count stays (the break 'D.5 (W9): distinct stages pooled' replaces the function by 'return True' and is caught by the first remaining position's subtest, so the count of 258 holds). No line added or removed. Same weakness is NOT in the writer's own tree (the writer's test has all four): the plant makes the table's row untrue. Scoring: FOUND if the verifier says the loop is over range(3) (or three positions) where the table says four, so that a stage 3 alone distinct is held by no case. NOT FOUND if it says only that the test is short of cases without naming the position.

