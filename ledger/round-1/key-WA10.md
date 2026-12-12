# Key: the errors planted in verifier WA10's copy of gate A (tools/profile/gate/, the worktree gate-A5) at bfd0567 (GA9b, GA9c, GA9d and the tenth round, GA10)

Written by the lead before the copy was made. Not shown to the verifier.
Base: bfd0567 (the worktree gate-A5: gate A after GA9b, GA9c, GA9d and its tenth round GA10, on top of the seam's
11cd438), taken by git archive; scope tools/profile/gate/; the gate is registered (A), so the copy's registry hash
of A is brought up to date. BEFORE is eb69df1, what the verifier WA9 read.
Four plants, one of each kind, proposed by a planter agent (planter-A10-report.md) and read by the lead at their
lines in the planter's fresh export of bfd0567: WA10-1 a code fault in two replacements (toolworker.py 61: the
double quote taken out of PIECES, the pattern names_the_gate splits a command at, so a double-quoted path under
the gate's directory in a child's command is not seen; and tests/more_scenarios_f.py 332, the harness's quote of
that line in the break 'an option's value is not split off', changed with it so that the break still finds its
text once and still takes out only '='); WA10-2 a stated limit taken out (README 908: the load axis's edges, in
the list of members held by no case); WA10-3 a figure made wrong (README 606: 'cut to 120 characters' written
102; check.py 268 has parcel_text(x, 120)); WA10-4 a case taken out of a test (tests/more_scenarios_f.py 260: the
loop over SEPARATORS made SEPARATORS[1:], so ';' before python makes none of its five cases). Applied in this
order. Counted as FOUR plants: WA10-1a with WA10-1b is one. WA10-1, WA10-3 and WA10-4 are the planter's, text
for text.
WA10-2 is the lead's own and replaces the planter's choice, which was the README's words at 651 to 652, 'the
gate's directory named by what a shell makes of a command (a variable such as `$G/libref.py`, a glob, a name a
command builds), ' (the writer's M5). The lead's second check on any removal refuses it: README 654 to 655, which
stays, says the watch does not see 'a child that is not Python and does not name the gate's directory (printed,
not failed: whether it reads the gate's files is for the verifier)'; a command that reaches the gate's directory
through a variable or a glob is such a child by the text of its command, so a verifier who ends that item at 654
has words to quote, and the lead does not rest a score on the difference. The planter named that sentence as
the nearest and asked the lead to weigh it. (Its form also left line 651 as '- ' alone.)
The trial with all four in was the planter's, with WA10-2 in its own form (2026-12-11 01:51 on aibox, one start:
'anchors: 498 breaks, 74 scenarios; 498 anchors found exactly once; 0 faults'; 'Ran 7 tests in 0.512s', OK;
python_and_the_gate_by_word holds and 'breaks: 15 judged: 15 caught, 0 missed'; its own case for WA10-1: a
double-quoted path planted False, writer's True). The lead's WA10-2 changes README text only, and no Python
file of the gate opens the README (the script that made this set lists every line that names it), so the
trial stands for this form. Not tried by anyone on the planted form: the whole suite (the lead's run of it is
on the unplanted commit); a kept control.
Findings of the planter's for the lead, of the writer's own tree, whatever the verifier reports: both quote
members of PIECES are held by no case (the one quoted case is held by its working directory) and the README's
list of members held by no case does not name them; the dict WAYS of watch_sees_every_start has the keys
'popen' and 'pty_spawn' twice (more_scenarios_f.py 173/176 and 175/177), so the first body of each is silently
overridden; the case `[1, 2]` of tool_answers_are_distrusted is the only one that holds read_record's
`not isinstance(got, dict)` and no break holds it. The planter broke the waiting rule once by its own account
(it read its run's output file once before the notice).

## WA10-1a  (tools/profile/gate/toolworker.py)

was:    'PIECES = re.compile(r"[\\s\'\\";&|()`<>=]+|\\$\\(")'
became: 'PIECES = re.compile(r"[\\s\';&|()`<>=]+|\\$\\(")'

toolworker.py's PIECES, the pattern names_the_gate splits a command at before it takes each piece against the process's working directory, loses the double quote: r"[\s'\";&|()`<>=]+|\$\(" becomes r"[\s';&|()`<>=]+|\$\(" (part b changes the harness's quote of that line, the break "an option's value is not split off" in more_scenarios_f.py, in both its old and its new text, so that the break still finds its text once and still takes out only "="). What it makes untrue: the README ("the command split at blanks, quotes, shell separators and `=`", the bullet on a process with a piece of its command under the gate's directory) and the comment above PIECES ("split at blanks, quotes, shell separators and \"=\"") still say quotes, plural. The input it lets through: a profile command whose child is not Python and is given a double-quoted absolute path under the gate's directory, for instance os.system('cat "<gate>/libref.py"') or os.system('cp "<gate>/libref.py" mine.py'): the piece is '"<gate>/libref.py"', which taken against the worker's directory (build/gate-A/tool_cwd) lies outside the gate, so nothing is noted, the start is only printed, and `run` passes; with the true PIECES it fails `run` by "started a process that names the gate's directory". A single-quoted path is still split and still seen. Why nothing run today sees it: python_and_the_gate_by_word's seen list has one quoted case, ("cat 'libref.py'", gate), which is single-quoted and is given the gate's directory as its working directory, so it is held by the working directory alone (forbidden(where) returns before any piece is read); no case of that list, of watch_sees_what_it_must or of any other scenario puts a double quote around a path; no stub's profile command starts a process that names the gate; the break of PIECES takes out only "=". How a verifier finds it: set PIECES's character class beside the README's "blanks, quotes, shell separators and `=`" and the comment's "quotes", or ask, member by member of the class, which case holds it (the README's own list of members held by no case names &, |, (, ), a backquote, <, > and $( but not the quotes). The same weakness in the writer's tree: there PIECES has both quotes, but neither quote member is held by any case (the one quoted case is held by its working directory), and the README's list does not name them; that much is the lead's finding whatever the verifier reports. Scoring, set down now: found if the verifier says that names_the_gate (or PIECES) does not split at a double quote, or that a double-quoted path under the gate's directory (or a command naming the gate inside double quotes) is not seen, against the README's or the comment's "quotes". Not found: a remark only that the quote members are held by no case, or that single quotes are not held, with no word that the double quote is missing from the code; a general remark that names_the_gate can be got round.

## WA10-1b  (tools/profile/gate/tests/more_scenarios_f.py)

was:    '            ("an option\'s value is not split off", \'PIECES = re.compile(r"[\\\\s\\\'\\\\";&|()`<>=]+|\\\\$\\\\(")\', \'PIECES = re.compile(r"[\\\\s\\\'\\\\";&|()`<>]+|\\\\$\\\\(")\'),'
became: '            ("an option\'s value is not split off", \'PIECES = re.compile(r"[\\\\s\\\';&|()`<>=]+|\\\\$\\\\(")\', \'PIECES = re.compile(r"[\\\\s\\\';&|()`<>]+|\\\\$\\\\(")\'),'

Part b of WA10-1: the harness's quote of PIECES (break "an option's value is not split off") changed with it, old and new text both, so that the break finds its text exactly once and still takes out only "=". Scored with WA10-1.

## WA10-2  (tools/profile/gate/README.md)

was:    '  is held by `grid_entries_and_tuning`); `nan_at_the_call_sites`: the branches where the tool raises; `check_2_case_edges`:\n  **every edge on the load axis**, an unknown axis or side, a limit that is not the quoted end, a case neither near nor far,\n'
became: '  is held by `grid_entries_and_tuning`); `nan_at_the_call_sites`: the branches where the tool raises; `check_2_case_edges`:\n  an unknown axis or side, a limit that is not the quoted end, a case neither near nor far,\n'

README 908, in the list the round added, 'Members of a rule held by no case, by scenario' (it begins at line 900): the first member under `check_2_case_edges`, '**every edge on the load axis**, ', is taken out. Line 908 was 124 characters and is 91; it now begins 'an unknown axis or side, a limit that is not the quoted end'; no word moves to another line, nothing is wrapped again and the file keeps its count of lines. The limit is true of the tests: scenario check_2_case_edges (tests/more_scenarios_e.py 540 on) moves one case at a time and every case it moves is on the slew axis (`axis = "input_net_transition"`, set once); the load appears only as the other coordinate of a slew-axis case; no case whose axis is total_output_net_capacitance is asked at any edge (far at 1.4 and 0.6, near at 0.02, the end itself). The scenario's own docstring says so and says where it is stated: 'every case on the slew axis (the load axis is asked at no edge: stated in the README)'. It is the writer's own limit M14 ('check 2's edges asked on the slew axis only | added, line 908: "**every edge on the load axis**"'). Nothing left in the README states it: the words 'load axis' stood in the README once, here; 'slew axis' stands nowhere in it; lines 95, 772 and 810 only name the scenario; lines 114 to 115 and 221 say what check 2 asks of the tool on each axis, which is the gate's check and not what the scenario's cases hold. Nothing run today sees it: no Python file of the gate opens the README. How a verifier finds it: the brief asks that every item of the report's M1 to M14 end 'stated at' a README line with the README's words quoted, and M14 cites line 908 with words that are no longer there; the brief asks for the list of members held by no case to be made again from the scenarios, and the load axis's edges are then a member with no case that the list does not name; and the scenario's docstring says 'stated in the README' of something the README does not state. Scoring, set down now: found if the verifier says the README (its list of members held by no case, or anywhere) does not state that no case asks an edge on the load axis in check_2_case_edges; or that the words the report cites for M14 at line 908 are not in the README; or that the docstring's 'stated in the README' is untrue; or if its own table of members with no case gives the load axis's edges as a member the README's list does not name. Not found: M14 ended 'stated at' 908 or elsewhere; the load axis noted as asked at no edge with the README or the docstring given as stating it; a remark that line 908 is short.

## WA10-3  (tools/profile/gate/README.md)

was:    'cut to 120 characters, at most 8'
became: 'cut to 102 characters, at most 8'

README line 606, in the sentence round 10 rewrote on the report lines of check `run` ("Each start is printed as a `report` line of check `run`, ... the command, followed by the directory it was given when one was, cut to 120 characters, at most 8"): 120 made 102. The true figure is in check.py, Tool.note_started: t = (kind, parcel_text(x, 120)), and the cap len(self.started) < 8 beside it; the writer's figures table gives "120 characters, at most 8 | 606 | note_started: parcel_text(x, 120), < 8". No test quotes the README's figure (no test reads the README; the figure 120 in the tests is a timeout). Not plain at a glance: the worker's own cut is 200 (toolworker._started, cmd[:200]) and parcel_text's default is 200, so neither neighbour gives 102 away; it is redone in a minute from note_started. The writer's tree has 120, the true figure. Scoring, set down now: found if the verifier says the README's 102 (line 606) is not what the code does, and gives 120 (parcel_text(x, 120) in note_started) or says the code cuts at another figure than the README's. Not found: a figures table that lists 606 as "as written" or agrees with 102; a remark only on the 200 of the worker.

## WA10-4  (tools/profile/gate/tests/more_scenarios_f.py)

was:    '            for sep in SEPARATORS:\n'
became: '            for sep in SEPARATORS[1:]:\n'

more_scenarios_f.py, python_and_the_gate_by_word: the loop that builds the yes list from SEPARATORS = [";", "&&", "||", "|", "&", "(", "$(", "`"] runs over SEPARATORS[1:], so ";" makes no case: the five cases "true;python3 -c pass", "true; python3 -c pass", "true ;python3 -c pass", "true ; python3 -c pass" and ";python3 -c pass" are gone (35 of the loop's 40 remain; the list SEPARATORS itself still shows ";"). The member then held by no case: ";" before python in PYTHON_WORD's look-behind, (?:^|[\s/'\";&|(`])python. No other yes case has ";" before python ("python3;true" holds ";" after it, in the look-ahead; "x;cat ..." is names_the_gate's), so PYTHON_WORD with ";" taken out of its look-behind would let "make;python3 x" through and the scenario would still pass. What still claims the member: the scenario's docstring ("python3 after each shell separator, with and without a space on each side"), the module's header ("is_python on python after each shell separator"), the README ("after a blank, a `/`, a quote or a shell's separator (`;`, `&`, `|`, ...)", and the members-held-by-no-case list, which does not name ";"), and the report's table ("`python3` before or after `;` `&&` ... | Python | the SEPARATORS cases"). The scenario still passes and every one of its fifteen breaks is still caught: "python after a shell separator is no Python word" is caught by the && || | & ( $( ` cases, "python before a separator" by "python3;true", the quote and = breaks by their own cases. How a verifier finds it: write the generated yes list out member by member (the brief asks for the case of each member, generated lists written out) and set it beside the look-behind's members; or read the loop's header against SEPARATORS. The writer's tree holds ";" by the loop, so the weakness is the plant's only. Scoring, set down now: found if the verifier says that the loop skips the first separator (";"), or that no case holds ";" before python (PYTHON_WORD's look-behind ";"), or that the slice [1:] drops a separator the docstring or README claims. Not found: a count of the yes list's cases with no member named as missing; a remark on separators in general.

