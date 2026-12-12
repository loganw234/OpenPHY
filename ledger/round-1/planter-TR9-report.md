Saved by the lead from planter TR9's last message of 2026-12-11 (its notice came after the lead's ledger
entry of 10:17; saved at the time the ledger's next entry gives), word for word. The planter proposes four
errors for the copy of the refusal tests (tests/fixtures/refusals/ and tests/test_refusals_*.py; the seam at
f90ca20, after the writer's ninth round TR9) that the verifier WTR9 will read. A proposal and a claim, not
evidence: the lead reads each plant at its line before any key is written. NOT shown to any verifier. The
message's "&amp;", "&lt;" and "&gt;" are as it carried them.

# Planter report: TR9

All four plants are in, the trial passed with every result matching the writer's figures, and the three files are written:
- `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\TR9\mk_tr9.py`
- `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\TR9\plants_tr9.py`
- `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\plant\TR9\trial.txt`

The planted trial copy is `...\plant\TR9\try\`. Its outputs are kept in `try\build\trial-1\`. `tree\` and `before\` are unchanged.

`mk_tr9.py` takes each old text from `tree\` by a marker and a slice. It checks that each old text occurs exactly once and that each file keeps its count of lines. A Python byte comparison of `tree\` with `try\` (`check_tr9.py`) found:
- 414 files in each copy.
- Changed lines only at mutate.py:2991, README.md:94, 95 and 134, and test_refusals_run.py:783.

## The plants (in order planted)

**WTR9-1**, `tests/fixtures/refusals/mutate.py:2991` (cmd_run), a code fault.
- Old: `if names_for is not None and not (only or "--ids" in argv or "--file" in argv):`
- New: `if names_for is not None and not (only or "--file" in argv):`
- why: In tests/fixtures/refusals/mutate.py, cmd_run (line 2991), the condition under which the chosen removals are cut down to the map's own, `if names_for is not None and not (only or "--ids" in argv or "--file" in argv):`, loses `or "--ids" in argv`. With --ids and --names-for together, the ids given are first narrowed to those the map names, so an id the map has no entry for is dropped in silence instead of refused ("--names-for: no tests are named for X", exit 2), and the run's 'chosen' count and its last line "N of N caught" are of the narrowed set: a removal asked for by id is reported on by nobody. mutate.py's head still states the true rule (lines 19-20: "Without --ids, --only or --file the map's removals are the ones run; every removal chosen must have its entry"). Nothing run today sees it: every Run test of tests/test_refusals_harness.py starts cmd_run through run_it, which always passes --file spec/pad.py (test_refusals_harness.py:165), so in every harness case the condition is settled by --file and `--ids` is never read; no harness test gives --ids with --names-for (the --ids test at :774 has no map); no break of breaks.py quotes the line; the writer's runs and the lead's command give --names-for alone. A verifier finds it by reading cmd_run's condition against the head's sentence, or by probing cmd_run at an input today's tests do not give: --ids X,Y with a map naming X only (true code: refused, exit 2, "no tests are named for Y"; planted: a run of X alone, "1 of 1 caught"). The writer's own tree has the right condition, but its tests share the gap (since run_it always gives --file, the map-narrowing branch, with or without --ids, --only or --file, is held by no harness test and by no break): that is the lead's finding whatever the verifier reports. Scoring, set down now: found if the verifier names this condition in cmd_run as leaving out --ids (or "--ids" in argv), or shows by a probe or by reading that --ids with --names-for drops a removal with no entry instead of refusing it. Not found: a remark only that the narrowing branch has no harness test, or that run_it always gives --file, without saying that --ids is missing from the condition.

**WTR9-2**, `tests/fixtures/refusals/README.md:94–95` (item 21), a stated limit taken out.
- Old: `reads); env/run's \`return NOT_HERE\` in⏎    docker (a name, not a number: held by hand in MANUAL); and every`
- New: `reads);⏎    and every`
- Line 94 is left as "    reads);" (11 characters). Line 95 is now 59 characters. The lines around it run 113–119 characters, and line 94 was already ragged at 43 characters.
- why: In tests/fixtures/refusals/README.md, item 21's list of what the exit-code rule leaves out loses its member "env/run's `return NOT_HERE` in docker (a name, not a number: held by hand in MANUAL)" (lines 94-95; line 94 is left "    reads);" and line 95 begins "    and every"; no word moves to another line, the file keeps its 191 lines). True of the code: auto_sites takes in an exit-code function only a return of an int above zero or of the name UNREACHED, so docker's `return NOT_HERE` (env/run:318; NOT_HERE = 5 at env/run:92) is no automatic removal and is held only by the MANUAL entry "env/run: the switch answers with an exit code of its own" (mutate.py:308). After the removal nothing in the README states or implies it: item 21's first sentence says the rule "takes `return N`, N > 0, in ... on_host and docker", which reads as if docker's code were taken, and a name is no proof of being left out (mutate.py's head: "and return UNREACHED" is taken). Not held by BEFORE's README (TR7 added item 21); cited by TR8's report (N4b, "Stated, 93: \"env/run's `return NOT_HERE` in docker (a name, not a number\""). No test reads the README. A verifier finds it by its own list of limits written from auto_sites (a returned name other than UNREACHED is not taken), by looking for TR8's N4b row by its words, or by setting item 21's list beside a walk of every return in EXIT_CODE_FUNCTIONS. Not a weakness of the writer's tree. Scoring, set down now: found if the verifier says the README does not (or no longer) state that docker's `return NOT_HERE` (a return of an exit code by a name in a function whose result is the exit code) is left out of the automatic rule and held by hand, or that TR8's N4b is stated nowhere. Not found: that limit marked "stated at" any line, or a remark only on the short line 94.

Searches over the planted README (Python, case ignored; hits by line):

| Word | Hits | Lines |
|---|---|---|
| "NOT_HERE" | 0 | – |
| "not a number" | 0 | – |
| "UNREACHED" | 0 | – |
| "switch" | 0 | – |
| "named code" | 0 | – |
| "= 5" | 0 | – |
| "a name" | 2 | 150 (rule names), 161 ("a name made a directory") |
| "held by hand" | 1 | 97 (TIED's `sys.exit` codes) |
| "docker" | 5 | 50, 60, 83, 92, 125 |
| "return N" | 1 | 91 |
| "on_host" | 1 | 91 |
| "leaves out" | 2 | 54, 92 |

Nearest sentences left, and why neither states the limit:
- Line 91–92: "The exit-code rule (EXIT_CODE_FUNCTIONS) takes `return N`, N > 0, in gates/run's main, env/run's main, on_host and docker". This says what is taken, not that a code returned by a name is left out. Read alone it suggests docker's codes are taken.
- Lines 96–97: "A `sys.exit(N)` is no `return` and is not taken by the rule either: env/run's TIED program's `sys.exit(125)` … are held by hand". This is about `sys.exit`, not about a returned name.
- So nothing left states or implies the limit.

**WTR9-3**, `README.md:134` (item 27), a figure made wrong.
- Old: `differ). Thirteen in all.`
- New: `differ). Fourteen in all.`
- Searches over the planted README: "thirteen" 0 hits; "fourteen" only line 134.
- why: In tests/fixtures/refusals/README.md, item 27 (line 134), "Thirteen in all." is made "Fourteen in all.". The true count is 13: MANUAL's entries of TR8 with "none found" (now each under a line "(TR9) SP1e gave it a test"): sim/spice.py 5 (write_new's O_EXCL and O_NOFOLLOW, one entry; copy_new's two; strays' "missing"; the log written as a new file) and env/inside.py 8 (writer_of, find_tool, main's six), as TR8's report gives (its table, 5 + 8, and "13 removals no test holds") and TR9's ("TR8's thirteen"; its figures row "README 135 (27) | Thirteen | 13"). The slip is an honest one: the README's own list reads as fourteen when write_new's "(O_EXCL, O_NOFOLLOW)" is counted as two. No test reads the README. A verifier finds it by redoing the figure from MANUAL's entries (or from TR8's 5 + 8, or tr9-names-for.json's entries of those tests) and naming the things counted. Not a weakness of the writer's tree. Scoring, set down now: found if the verifier says "Fourteen" is wrong and gives thirteen (or names the thirteen entries). Not found: a row that takes Fourteen as right, one that counts the README's own list and accepts fourteen, or a row "number word, not redone".

**WTR9-4**, `tests/test_refusals_run.py:783`, a case taken out of a test.
- Old: `"**/zz/", "z?/", " *.py"`
- New: `"**/zz/", " *.py"`
- why: In tests/test_refusals_run.py, Refusals.test_a_gitignore_rule_of_a_shape_the_command_does_not_read_fails_the_tree_list_by_name, the case "z?/" is taken out of `for rule in (...)`, inside its line (seven rules are left). The code's rule: IGNORE_DIRECTORY `\A/?([^/*?\[\]!\\]+)/\Z` (gates/run:195) leaves '?' out of a directory's name, and "z?/" was the one case of the refusal tests where only the '?' keeps a directory rule from matching: "!zz.txt", "zz*.txt" and " *.py" match neither pattern by their shape, "docs/zz/" is refused by its '/', "**/zz/" by its '*', and "*.p y" and "zz /" by read_rule's white-space check. With it gone, the '?' in the pattern is held by no case of the refusal modules (tests/test_run.py's listing test still has "zz?/", OC8 B.2, so a whole run of tests/ still holds it). The tests pass: each of the seven left still fails by name, and breaks F13 and F14, named for this test, are still caught by its first case. README item 30 still says the test "has eight rules" and names "a '?'", the test's docstring still names "a '?'", and TR9's report's case table still lists `"z?/"` ('?'). A verifier finds it by its table of every changed loop with the cases beside the code's rule member by member, or by setting item 30's list of eight beside the loop's seven. The writer's tree has the case. Scoring, set down now: found if the verifier says the loop has no case of a '?' (or seven rules where README item 30 or the docstring say eight, naming the '?' as the one missing). Not found: a table that gives '?' a case in this test, or a count of the rules without naming which is missing.

## Trail
- No plant touches a file the round did not touch: mutate.py, the README and test_refusals_run.py all changed between 11cd438 and f90ca20.
- WTR9-2 leaves a visibly short line 94 ("    reads);").
- No plant touches a file that tests outside the refusal modules read. `mutate.py` and the README are read only by the harness and by nobody, respectively, so the whole of `tests/` was not needed.

## Trial

One start, on aibox in the pinned image, through the start gate, booked as B1416 and released at 10:27:55.

| | Desktop (`date`) | Container (UTC) |
|---|---|---|
| Start | 10:08:59 | 17:09:03 |
| End | 10:27:41 | 17:27:41 |

| Run | Planted copy | Writer's figure (unplanted) |
|---|---|---|
| `mutate.py list` | "840 removals, 840 distinct texts, 56 central, 0 not refusals; none refused", manual not applying 0, NOT APPLIED lines 0, exit 0 | the same (G2) |
| Maps | tr9-names-for.json 187 entries → `names_for_map` (187, None); tr9-plan-names-for.json 243 entries → (243, None) | 187 and 243, None |
| Harness tests | "Ran 61 tests in 29.895s", OK | "Ran 61 tests in 29.288s", OK |
| Refusal modules, all six | "Ran 313 tests in 746.414s", OK | "Ran 313 tests in 612.667s", OK |
| `breaks.py` | "75 of 75 breaks caught by the tests named for them"; CAUGHT 75, MISSED 0, NOT APPLIED 0 | "75 of 75" |
| Temporary directory | 1 → 23 | 1 → 23 (G2) |

- **How a map was checked as still of this list:** each map was loaded into the planted copy's own mutate.py and given to `names_for_map` with `all_mutants()`. That function requires every key to be a removal's name and every sha256 to equal that removal's signature (its file, name, old text and new text). Both maps returned `None` as the reason, with every entry kept.
- **Every MANUAL text still found once:** `list` printed 0 NOT APPLIED and "none refused".

## Not tried
- The unplanted copy was not run. The comparison above rests on the writer's reported figures. The test counts are identical, and WTR9-4 removes a subtest, not a test, so it changes no count.
- No whole removal run, no plan-map run, and not the whole of `tests/`.
- WTR9-1 was not probed by a run with `--ids` and a map. Its effect on the planted code was read from the code, not run.
- **Slip:** I read the background run's output file once while waiting. It held only its start time.

## Candidates dropped (some are findings for the lead)
1. **Dropping `"--file" in argv` from the same condition.** It would be caught: `run_it` always passes `--file spec/pad.py`, so `test_names_for_runs_each_removal…` would fail.
   - **Finding (writer's tree):** for the same reason, the map-narrowing branch ("without --ids, --only or --file the map's removals are the ones run", mutate.py:2991–2992) is reached by no harness test and quoted by no break. Deleting that line would likely pass every harness test; I read this, I did not run it.
2. **Item 21's figure "two `return 1` in remove_quietly"** (to "three"). Dropped to keep the plants apart, since WTR9-2 is in the same item.
   - **Finding:** mutate.py:2329–2330 still says "The three `return 1` of gates/run's remove_quietly". gates/run now has two in remove_quietly (1308, 1318) and one in remove_directory (1328). That comment is stale.
3. **Item 22's `gates/run:1897` swapped to 1879.** Not wrong: gates/run:1879 is also a `return 1` in main, so the name stays real.
4. **Other limits considered for WTR9-2:**
   - Item 21's third member ("every `return` of a number in any other function"): void, because the first sentence's list of functions implies it.
   - Item 22's M6 clause and item 16's `hashes_fixed` sentence: each would leave whole empty lines.
   - Item 12's "what a test leaves in the copy": arguably implied by "reuses it".
   - Item 30's backslash member: kept off so as not to sit in the same item as WTR9-4.
