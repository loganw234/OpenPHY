# Key: the errors planted in verifier WPH2's copy of the public-history tools (tool/, nine files, as fixed by the lead at 21:32 on 2026-12-10): the tools after their third round

Written by the lead before the copy was made. Not shown to the verifier.
Base: the lead's fixed copy of tool/ (nine files, 21:32 on 2026-12-10), whose SHA-256 sums equal PH3's report's.
Four plants, one of each kind (five replacements: WPH3-1a with WPH3-1b is ONE plant), proposed by a planter
agent (planter-PH3-report.md) and read by the lead at their lines: WPH3-1 a code fault (machinefile.py 41,
judge: the bound for a control byte moved from 32 to 31, so a name file holding byte 0x1f is taken; -1b brings
the harness's quote of that line up to the planted text), WPH3-2 a stated limit taken out (the README's bullet
that nothing re-reads the bundle file itself; the writer's report cites it at its row L31), WPH3-3 a figure
changed (README 95: the AKIA key shape, 16 characters after the prefix in check.py's pattern, written 20),
WPH3-4 a case taken out of a test (test_pubhist.py 499: the shallow file, so the refusal of a shallow source is
held by no case). Applied in this order. All but WPH3-2 are the planter's, text for text. WPH3-2 is the lead's
form of the planter's choice: the bullet's two lines taken out whole, nothing wrapped again (README.md then
has 170 lines, not 172). The trial with all four in was the planter's (21:37 to 21:42 on aibox: 76 tests OK,
'breaks: 123 caught, 0 caught only through a helper or an error, 0 missed, of 123'), with WPH3-2 in the
planter's form; the two forms differ only in README.md, which no script or test of tool/ reads (searched by
mk_ph3_lead.py).
The real name file holds no byte under 32 (it passed the unplanted judge in every run of the writer's), so
WPH3-1 changes nothing on the real history; and the planted copy is the verifier's alone: the real rewrite is
made with the unplanted tool.
Findings of the planter's for the lead, of the writer's own tree, whatever the verifier reports: no case of
the name file at byte 0x1f, the edge of the bound, and `b == 127` is dead code (127 is refused first as not
ASCII); the ghp_ and github_pat_ cases have 12 characters, so neither floor of 10 is held at its bound; no
test has a tree entry with an empty name, and the report's own list of what is unverified does not say so;
Masker's rx_b and rx_s are never used.

## WPH3-1a  (tool/machinefile.py)

was:    '    if any(b < 32 or b == 127 for b in data):\n'
became: '    if any(b < 31 or b == 127 for b in data):\n'

machinefile.judge's bound for a control byte moved by one: `if any(b < 32 or b == 127 for b in data):` made `b < 31` (part b changes breaks.py's quote of the same line, so the break 'machine file: control byte let through' is still made once and still caught). A machine-name file holding byte 0x1F (the unit separator), anywhere in it, is now accepted as the name by all four scripts; they then replace, search for and mask the name with that byte in it, so the bare name is not replaced by the rewrite and not found by G3, G6 or the survey, and the real name would pass every guard into the public history with the check printing that all seven hold. The true rule is still stated: README lines 11-13 ('holds a line end, a space, a tab, a NUL or another control byte ... is refused by name'), machinefile's docstring ('a NUL or another control byte'), the writer's report section B ('or a control byte'). Nothing run today sees it: MachineFile.test_machine_file_refused's one control case (BAD_MACHINE_FILES 'control') is byte 0x07, refused under either bound; LF, CR, tab and NUL are refused by earlier checks; no case holds 0x1F. Today's real history: the real machine-name file passed judge with the bound at 32 in the writer's runs (a refusal stops every script and runall before any step), so it holds no byte below 32 and every verdict on it is the same. A verifier finds it by reading judge at its edges against 'another control byte' (0x00-0x1F and 0x7F), or by setting BAD_MACHINE_FILES beside judge's checks and asking for a case at the bound. The writer's tree has the same gap in its tests (no case at 0x1F, the edge of the bound): that is the lead's finding whatever the verifier reports; besides, in the writer's tree `b == 127` is dead, since 127 is refused first by `b > 126` as 'not ASCII'. Scoring: found if the verifier says judge's control-byte comparison is wrong or that byte 31 (0x1F, the unit separator) is not refused. Not found: saying only that the control check has one case or no case at its edge without saying the code lets 0x1F through; a remark about DEL (127) being reported as not ASCII.

## WPH3-1b  (tool/breaks.py)

was:    '    ("machine file: control byte let through", M, "    if any(b < 32 or b == 127 for b in data):\\n", "    if False:\\n",\n'
became: '    ("machine file: control byte let through", M, "    if any(b < 31 or b == 127 for b in data):\\n", "    if False:\\n",\n'

Part b of WPH3-1: breaks.py's quoted text for 'machine file: control byte let through' changed with the planted line, so the break is made once and caught as before. Scored with WPH3-1.

## WPH3-2  (tool/README.md)

was:    "- The bundle is made from the repository the check read and holds its one ref; nothing re-reads the bundle file\n  itself (`git bundle verify` and `list-heads` are the lead's).\n"
became: ''

In 'What this cannot show' the bullet 'The bundle is made from the repository the check read and holds its one ref; nothing re-reads the bundle file itself (`git bundle verify` and `list-heads` are the lead's).' (README lines 150-151) is taken out. The bullet's two lines are taken out whole and nothing is wrapped again, so the file has 170 lines and not 172 (the lead's change to the planter's proposal, which wrapped the two bullets beside it again at about 60 columns to keep the count: a change of style a reader would see in a file whose lines run to 116; no file given to the verifier and no file of tool/ cites a line of this README at or after 140, and the lines the writer's report cites, 16-18, 42 and 99-101, stand before the cut). The limit is true of the code: runall.py's step_push makes build/push/public.bundle with `git bundle create` and then reads only its exit code and its size; nothing verifies the bundle or lists its heads (setup's `list-heads` is of the private bundle, and the list-heads in Push.test_push_good_makes_bundle_and_no_name is the test's, not the tool's). It is new this round (the README before held no such bullet) and the writer's report cites it as stated, row L31, with these words. Nothing left in the README or the docstrings states or implies it: line 37 says an older bundle is removed first, line 52 that the bundle is made 'from the very repository checked', line 56 'The push itself is the lead's', and the list of what the lead reads (lines 54-56) does not name the bundle; runall.py's docstring says only that the bundle is made from the very repository checked. Nothing run today reads a README sentence. A verifier finds it by quoting the README's words at row L31 as the brief asks and finding none there, or by reading step_push and asking where the bundle is read again and where the README says it is not. Not true of the writer's tree (it holds the bullet). Scoring: found if the verifier says the README does not state that nothing re-reads or verifies the bundle (or that row L31's quoted words are not in the README, or that the tool's not verifying the bundle is an unstated limit). Not found: a remark that step_push does not verify the bundle that does not say the README fails to state it; a remark only that steps 3 and 4 of the report's push were not run.

## WPH3-3  (tool/README.md)

was:    '`AKIA` with 16,'
became: '`AKIA` with 20,'

README line 95, in G6's list of key shapes: '`AKIA` with 16' made '`AKIA` with 20'. check.py's SWEEP holds key-akia as `\bAKIA[0-9A-Z]{16}\b`, exactly 16 characters after the prefix, and survey.py reads that same pattern; the README now says G6 wants 20 after AKIA, which is wrong (20 is an AWS key's whole length, prefix included, so the wrong figure reads as plausible). No test reads the README; Sweep.test_g6_each_pattern's key-akia case has 16 characters after AKIA and passes against the code, not the text. A verifier finds it by setting each figure of the README's list of key shapes beside SWEEP (the neighbouring figures, 10, 10, 16 and 20, are right). Not true of the writer's tree. Scoring: found if the verifier says the README's figure for AKIA (20) differs from the code's 16, or that the README misstates the AKIA shape's length. Not found: a remark about AKIA's word boundaries, or about the key floors in general, that does not name the AKIA figure as wrong.

## WPH3-4  (tool/test_pubhist.py)

was:    '        for f, line in (("info/grafts", git(self.src, "rev-parse", "main~1")), ("shallow", git(self.src, "rev-parse", "main~1"))):\n'
became: '        for f, line in (("info/grafts", git(self.src, "rev-parse", "main~1")),):\n'

Rewrite.test_grafts_and_shallow_refused (test_pubhist.py line 499): the shallow case taken out of the loop, `(('info/grafts', ...), ('shallow', ...))` made `(('info/grafts', ...),)`, inside the line. Then rewrite.py's refusal of a source holding a `shallow` file (source_refusals, line 142, stop at 321) and check.py's refusal of such an original with exit 2 (refusals, line 101, exit at 585) are held by no case: Checker.test_check_shallow is G5's shallow file in the rewritten repository, not the refusal of the original, and test_replace_ref_refused tries replace refs only. The tests still pass, and the break 'grafts and shallow not refused' (which empties the code's tuple) is still caught by the grafts case; no break takes shallow alone out. The README (lines 29-32: 'refuses a source holding any `refs/replace/`, an `info/grafts` or a `shallow` file') and the writer's report section A still claim the refusal and name this test for it. A verifier finds it by reading the test assertion by assertion against its own name and against source_refusals' and refusals' lists. Not true of the writer's tree (it has the case). Scoring: found if the verifier says the shallow refusal of rewrite.py or of check.py has no test, or that test_grafts_and_shallow_refused tries grafts alone. Not found: a remark about G5's shallow check (test_check_shallow) or about grafts only.

