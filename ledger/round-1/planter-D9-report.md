Saved by the lead from the planter's last message of 2026-12-10 (saved within minutes of its arrival, at
the time the ledger's entry for it gives), word for word. The planter proposed the planted set D9 for the
verifier WD9's copy of gate D (rtl/gate/) under brief-PLANTER.md. NOT shown to any verifier. The lead reads
each proposed plant at its line, may change the set, writes the key and hashes it before planting. The
report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# Planter report: D9

**Set:** gate D (`rtl/gate/`), round 9 (GD9), the tree at 694170e. There are four plants, applied in the order below, with ids WD9-1 to WD9-4. WD9-2 has four parts, a to d. No file outside `rtl/gate/` is touched. Each file keeps its count of lines: README.md 1113, check.py 1324, test_gate.py 2999. Each old text occurs once in its file at the moment it is applied.

The handover files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\D9\`:
- `mk_d9.py`: the generator. It finds each old text by a marker and slices it from the file. It checks that the 40 README lines the report cites keep their words. It also checks that, with white space folded, the README differs only by the removed bullet and the changed figure.
- `plants_d9.py`: the plants, every text a literal.
- `trial.txt`: the trial's output.
- Also there: `apply_d9.py`, `search_d9.py` and `search.txt`.

## WD9-1: a code fault no run sees

**Where:** `rtl/gate/check.py` line 61, in `_whole`. `if v < least:` becomes `if v <= least:`.

**Why:** check.py `_whole` (line 61): `if v < least:` made `if v <= least:`. A setting equal to its least is now refused. A time limit of exactly 1 s (`time_limits_s.simulation_s`, `compile_s`, `yosys_s`, least 1) or `rule_10.max_bits` of 1 stops the gate at C2 with the line '... is 1: it must be 1 or more', which contradicts itself. The ranges' least (-2^63) is never reached.

The true rule is stated:
- by the README at 900-901: 'the three time limits (whole numbers of seconds, 1 or more), rule 10's edge (`rule_10.max_bits`, a whole number, 1 or more)';
- by the README at 339: 'absent or not a whole number of 1 or more, the gate stops at `C2`';
- by `_whole`'s docstring: 'of at least `least`';
- by the message itself: 'it must be %d or more';
- by the writer's report, B.1: 'the three limits (whole numbers, at least 1)'.

Nothing run today sees it:
- authority.json holds 900, 300, 900 and 31.
- Round9.test_a_bad_setting_is_refused_by_name tries each limit at 0 and -1, and rule 10 at 0. Each is still refused with the same words, and no setting is tried at its least.
- load_settings(AUTH) is called on the real values only.
- OutputHonesty.test_the_limits_are_read_from_authority_json reads 11, 12 and 13.
- The hang test makes the limits 1 s by mock.patch.dict on LIMITS, never through load_settings.
- The break 'GD9 B.1: a limit of 0 or less is accepted' (least -10) is still caught by the -1 cases (trial).
- No kept run changes, since the gate reads 900, 300, 900 and 31.

A verifier finds it by reading `_whole` beside the README's '1 or more', or by giving load_settings a limit of 1. The README's (d) at 893, 'the limits made 1 s as the other tests make them', points at that value.

The writer's tree has the same missing case: no setting is tried at its least. That gap is the lead's finding whatever the verifier reports; the fault itself is the plant's only.

**Scoring, set down now.** Found if the verifier names `_whole`'s comparison (check.py about line 61) as refusing a value equal to its least, or shows that a limit of 1 s (or max_bits 1) stops the gate at C2 although the README says 1 or more. Not found: a remark only that the settings test has no case at the least, without saying the code refuses the least; a general remark on load_settings or on C2.

## WD9-2: a stated limit taken out

**Where:**
- WD9-2a: README.md lines 911-913 removed, the whole bullet beginning `- **The version checks have no limit.**`.
- WD9-2b, -2c, -2d: three "History: round 9" bullets wrapped again, one line longer each, words unchanged:
  - (A) Nothing the gate starts outlives it: 4 lines become 5, at 105 characters.
  - (B) settings: 5 lines become 6, at 105 characters.
  - (E.1)/(E.3) imports and the crafted name: 10 lines become 11, at 112 characters.

**Why:** README.md lines 911-913, the bullet '**The version checks have no limit.** `iverilog -V`, `yosys -V` and `yosys-config --datdir` read nothing of the parcel's and run with no time limit (each in its own group, like every tool); the image's tools hanging there would hold the gate.' is taken out (WD9-2a).

To keep the file's 1113 lines, the three History bullets above are wrapped again a few characters narrower. All of them are lines round 9 wrote, so the difference from BEFORE shows no trail. Every README line the writer's report cites is at or before 911 and keeps its words; the generator checks this.

The limit is true of the code. main's version check `tool_run([tools[n], flag])` and cell_models' `tool_run([yosys_config, "--datdir"])` give no timeout, so tool_run's communicate waits for ever.

Nothing left in rtl/gate states or implies it (searches below). What comes nearest now reads the other way:
- section 4's 'Each step has its limit (section 1)' (173);
- (d)'s 'Every process the gate starts, the version checks included, is started by `check.tool_run` ...; at the limit, and when the tool ends, the gate kills the whole group' (888-890).

The writer's report cites it by line, in the table of limits, row 23: 'sentence added, 911: "**The version checks have no limit.**"'. Its section 'Where the brief did not fit the code' also says both calls now go through tool_run.

Nothing run today sees it. No test quotes the sentence: Round9.test_the_limits_round_9_states holds eight other sentences. No break of mutate.py quotes it.

A verifier finds it by quoting README line 911 as told. Line 911 now holds a blank line before 'Tests: `TheRule`'. A verifier could also find it by looking for the limit of each tool call. It is not true of the writer's tree, where it is stated.

**Scoring, set down now.** Found if the verifier says the README does not state that the version checks (`-V`) or `yosys-config --datdir` run with no time limit. This counts whether it is reported as a missing limit, or as the report's line 911 not holding the words it quotes. Not found: a report only that some cited line numbers are off, without naming this limit. A report that the version checks have no timeout, given as a code fault, counts as found only if it says the limit is unstated.

**The searches.** `search_d9.py` was run on the planted `rtl/gate/`, every file. Its output is in `search.txt`, 262 lines. The regex was:

`version check|-V\b|datdir|yosys-config|no time limit|no limit|without a limit|with no limit|have no limit|hang|hold the gate|holds the gate|read nothing of the parcel|\bversion`

It found 260 lines. None says the version checks or `--datdir` run with no limit. What the hits are:
- most are "change"/"unchanged" matches of `hang`;
- the README's `yosys-config --datdir` at 78 names where the cell models come from, with no limit stated;
- the version-line rows at 494 and authority.json 395;
- the `-V` calls in check.py 1224 and in the measurement scripts;
- harness `hang` tests;
- test_gate 2647, 'the compile was started with no time limit', which is about the compile.

The sentences that come nearest:
- README 888: "Every process the gate starts, the version checks included, is started by `check.tool_run` in a session of its own". It says how they are started, not that they have no limit; with "at the limit" (889) it implies they have one.
- README 173: "**The whole run has no limit of its own.** Each step has its limit (section 1)". This states the opposite of the removed limit.
- README 176-180: "The gate-writer's choice (round 9): no limit on the whole run". It is about the whole run.

None states or implies that the version checks are unbounded. The limit is one the report cites by line (911). It was not in the README before the round: round 9 added it.

## WD9-3: a figure made wrong

**Where:** `rtl/gate/README.md` line 361. "assigned to 16, 32 and 48 bits" becomes "assigned to 16, 32 and 64 bits".

**Why:** In README.md line 361, rule 12's measurement, 'assigned to 16, 32 and 48 bits' is made 'assigned to 16, 32 and 64 bits'. tests/real_forms.py's assign context declares `output [15:0] a16, output [31:0] a32, output [47:0] a48`. controls/real_forms.txt prints each assigned value in 12 hex digits, which is 48 bits. The writer's report (C.2 table) says 'Assignment to 16, 32 and 48 bits'. No 64-bit assignment of a real was measured, so the README now claims an agreement nobody saw.

No test quotes the figure: tests/ was searched for '48 bits', '16, 32' and '32 and 48', with nothing found. No break quotes it, and the gate prints no README text.

A verifier finds it by setting the README's account of the measurement beside real_forms.py's CTX, the kept table, or the report. It is not true of the writer's tree.

**Scoring, set down now.** Found if the verifier says the README's widths for the assignment context are wrong (64 where the measurement used 48), naming the figure. Not found: a general remark that the real-forms account is not checked, or a doubt about another figure of that paragraph.

The search for `48 bits|16, 32|32 and 48|32 and 64|64 bits|a48|\[47:0\]` found only README 361 (the plant) and README 449 (unrelated) in the README. The other hits are real_forms.py, literal_forms.py and test_gate 991, which is about literal_forms.

## WD9-4: a case taken out of a test

**Where:** `rtl/gate/tests/test_gate.py` line 2837, in `Round9.test_rule_12_refuses_a_real`. `"1_0.5", ` is removed from the list `fail`, inside its line.

**Why:** In tests/test_gate.py, Round9.test_rule_12_refuses_a_real, the case "1_0.5" is taken out of the list `fail`. The 14 reals are now 13. It was the only case in the tests of a real with an underscore before its point. That is LITERAL's real part `\d[\d_]*\.\d[\d_]*...`, stated by:
- the README's rule 12 table (line 355): 'underscores after the first digit: `1_0.5`';
- real_literals' docstring: 'underscores allowed after the first digit'.

Literals' CASES hold `1_88` (a plain decimal) and reals without underscores only. Test_gate 1597, `12_3.4_5`, is rule 6's dot test, not rule 12.

With the case gone, code that reads the real's whole part as `\d+` lets `1_0.5` through N1 with every test passing. The scan reads the decimal `1_0`, the lookbehind skips the `5` after the point, and rule 6 takes a point between digits as inside a number. The trial ran that break on the planted copy and it was not caught.

The harness's breaks are still caught (all run in the trial):
- 'GD9 C.2: a real is allowed (rule 12 taken out)' by the other 13 reals and the delay;
- 'GD9 C.2: a real written with an exponent and no point is allowed' by 1e3, 1E3, 2e-3 and 1e10;
- 'finding 6: N1 ignores real literals' by Literals.test_each_form_is_one_literal.

A verifier finds it by setting the test's cases beside the README's table row by row, as briefs ask. Or by counting: the report's section D table says '14 reals in a parameter' and the list holds 13.

The writer's tree holds this case, so this gap is the plant's. But the writer's tree has no case of an underscore after the point, or in the exponent-only form (`1_0e3`), either. That is the lead's finding.

**Scoring, set down now.** Found if the verifier names the missing underscore case: no test holds the table's row 'underscores after the first digit', or `1_0.5` is not among the cases. Also found if the verifier sets the 13 cases against the report's 14 and names the one missing. Not found: a general remark that rule 12's tests are thin, without the underscore or the count.

## The trial

It was run through the start gate once, as PLD9. The desktop's `date` read 21:52:28 at the start; the slot began at 21:55:00; env/run ended with exit 0 at 22:01:17. It ran on aibox in the image under TimeSheet booking B1204, booked 21:52 and released 22:01:25. One process ran at a time.

Its last lines:
- The gate's tests: `Ran 270 tests in 20.578s` / `OK`.
- The harness's own tests: `Ran 6 tests in 4.036s` / `OK`.
- mutate.py's list: `breaks in mutate.py's list: 179; old text found exactly once in the planted files: 179`. This was counted inside the container by `plant_tools/check_d9.py`, as run_one counts: the file read with `newline=""`, `count(old) == 1`, and not a tests file.
- load_settings at the least, on the planted code: compile_s = 1 and max_bits = 1 are refused, "… is 1: it must be 1 or more"; 2 is accepted.
- The breaks run by hand: `python3 -I -B rtl/gate/tests/mutate.py --jobs 1 --breaks build/subset.json`.
  - Baseline: `1161 tests and subtests pass` (1162 less the removed subTest).
  - Caught: all 10 of mutate.py's own breaks named for the touched tests. These are GD9 B.1 ×5 (a limit of 0 or less, true read as 1, C2 taken out, min above max, no reason), GD8 H5 (limits not read), GD9 B.2 (rule 10's edge typed), GD9 C.2 ×2, and finding 6 (N1 ignores real literals).
  - NOT CAUGHT: my own extra break, the real's whole part read without underscores. This was expected, and it shows what WD9-4 leaves unheld.
  - Last line: `10 of 11 breaks caught`.
- Control `fail_saturate_unsized`, run fresh: `kept 76 lines, fresh 76 lines, 0 differing under steady()`, with `GATE D: NOT PASSED`. It was compared with gates/run's own `steady()`, imported from the file.

**Not tried:**
- the whole break run of 179 (the lead's, about 70 minutes);
- the `pass_stub` control (about 6 minutes; no plant touches a line the gate prints, and fail_saturate_unsized covers the settings path);
- the extra break on the writer's unplanted tree, where it would be caught by the "1_0.5" case (by reading).

**Trail:**
- The README changes are all in lines round 9 wrote, and so are the check.py line and the test_gate line, so a difference from BEFORE shows no hunk outside the round's own.
- The narrower wrap of three History bullets (105 to 112 characters against about 120) is visible to a close eye.

**A deviation from the brief:** once I edited `mk_d9.py` through a Python here-document rather than the Write tool. It replaced three strings, each checked as found once before it was replaced, and the generator's output was checked after.

## Candidates dropped (and findings for the lead)

1. **`_group_running` reading the session field (`rest[3]`) instead of the group (`rest[2]`).** The two agree on every input, since each tool leads its own session and group. The effect is benign (only how long the wait runs), so it is not worth scoring.
2. **Removing "Not held so: the stimulus choices …" (909).** The list of what load_settings reads (900-902) and what the test holds (907-908) implies it, so the plant would be void. The SIGKILL sentence (168-169) is one of the report's "Unverified" items, so it is excluded.
3. **A real's exponent sign in the exponent-only form.** No test anywhere has `1e+3`, so a pattern `[eE]-?` in LITERAL's second alternative would pass every test. That is a real weakness of the writer's tree, and a finding for the lead. I dropped it as a plant because the LITERAL line is unchanged by round 9 and would leave a trail.

**A finding for the lead (writer's tree):** README line 194 says the crafted name had "1243 characters". The History bullet and the report say 1241, and `GATE_D_PASSED_PASS_L3_the_netlist_agrees_` (41) plus 1200 `Z` is 1241, so 194 is wrong.

**Another finding for the lead:** no setting is tried at its least anywhere in the tests. This is the same gap WD9-1 rests on.
