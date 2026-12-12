Saved by the lead from verifier WTR9's last message of 2026-12-11 (its notice came after the lead's ledger
entry of 11:58:29; saved at the time the ledger's next entry gives), word for word. The verifier read a copy
of the seam (branch seam-5 at f90ca20, the refusal tests after their seventh, eighth and ninth rounds) in
which four errors had been planted; the key (key-WTR9.md) was hashed in the ledger at 10:36:21, before the
copy was planted. Its findings 2, 3, 4 and 5 of group 1 are of planted lines: the true tree has the eight
rules with "z?/", the README's words on `return NOT_HERE`, `or "--ids" in argv` in the condition, and "three
lines". A verifier's report and a claim, not evidence. The message's "&amp;", "&lt;" and "&gt;" are as it
carried them.
# WTR9 report: the refusal tests on the seam's final tree

**What was run.** Four runs on aibox, all through the start gate, each booked and then released:

- **Run 1** (`work\a\build\r1`): `mutate.py list` and `breaks.py`. Its unittest starts used `-m unittest tests.X`, which cannot import `tests` under `-I`, so its harness and six-module results do not count.
- **Run 2** (`work\a\build\r2`): the harness tests twice, then the six refusal modules.
- **Run 3** (`work\b\build\r3`): my probes, breaks and removals (`probe.py`), the run of `tr9-names-for.json`, and `--ids H544,H546,H370 --tests all`.
- **Run 4** (`work\a\build\r4`): the whole of `tests/`.

Three forks of mine read and ran desktop scripts only. Their scripts and outputs are in `work\fork1`, `work\fork2` and `work\fork3`. I checked the parts marked below against the code or against runs.

**Times, from `date`:**
- `work\my-limits.md` was finished at 10:41:17.
- The README was first opened at 10:41:20.

## Findings

### Group 1

1. **H381 removes nothing it names.** It is reported CAUGHT, and the catch is an error.
   - The entry is at `mutate.py` L1467-1468: "ignore_rules: a directory rule leaves a directory out at the tree's top only". It changes `dirs_top.add(...)` into `dirs_any.add(...)`.
   - That line now lies in `read_rule` (`gates/run` L221-237), where `dirs_any` does not exist.
   - Run 3, probe RH381: the test named in its comment (`tests.test_run.ThePieces.test_every_listing_is_the_walk_and_hides_only_what_the_top_gitignore_says`) ends in "ERROR … NameError: name 'dirs_any' is not defined". Every case of the refusal test `.gitignore` fails because the output holds a traceback.
   - Run 3's map record says: `CAUGHT    H381 … [Ran 1 test in 0.207s; FAILED (errors=1); exit 1]`.
   - The comment's claim, that the test catches it because "sim/zz_dir/a.txt and sim/zz_top/a.txt [are] not listed", is untrue.
   - The removal the name means (probe RW1, `return dirs_any | dirs_top, …` at L218) is caught by that test's own assertion.

2. **A case was taken out of a refusal test, and the README and the docstring still claim it.**
   - `tests/test_refusals_run.py` L783 has 7 rules: `"!zz.txt", "docs/zz/", "zz*.txt", "**/zz/", " *.py", "*.p y", "zz /"`. There is no `?` case.
   - The docstring (L779: "a '**' path, a '?'") still names it.
   - README item 30 (L147-149) still says it: "has eight rules: a '!', a path with a '/' inside, a '*' not at the front of an ending, a '**' path, a '?', …".
   - TR9's report L197 lists `"z?/"`.
   - Probe RW2 takes `?` out of `IGNORE_DIRECTORY` (`gates/run` L195):
     - the refusal test passes;
     - only another writer's test, `tests/test_run.py` L3440 `"zz?/"`, fails.

3. **A stated limit was taken out of the README.**
   - TR8's report, row N4b, reads: `Stated, 93: "env/run's return NOT_HERE in docker (a name, not a number"`.
   - Those words are in neither `tree\`'s README nor its head (searched by script).
   - The code still has it: `env/run` L318 `return NOT_HERE` (5, L92), in `docker`, which is in EXIT_CODE_FUNCTIONS. The rule (`mutate.py` L501-502) takes only `int > 0` or `UNREACHED`, so this return is not taken automatically. It is held by hand as H93.
   - README item 21 now says nothing of a code returned through a name.

4. **The head of `mutate.py` is untrue about `--ids` with `--names-for`.**
   - L19-20 says: "Without --ids, --only or --file the map's removals are the ones run".
   - The code at L2991 is `if names_for is not None and not (only or "--file" in argv)`. With `--ids`, the map still filters.
   - So an id given that the map lacks is dropped in silence: neither run nor refused.
   - Run 3 probe: `--names-for tr9-names-for.json --ids <in map>,<spec/pad.py id not in map>` printed "TOTAL … of 1 chosen".

5. **README item 15 gives the wrong count.**
   - L67-68 says `breaks.py` breaks "two lines of env/run and gates/run".
   - OTHER breaks three: F12 (env/run), F13 and F14 (gates/run).
   - The README's own L6-7 says three, and TR8's report quoted "three".

6. **README item 13's "Four children" of `tests/test_env.py` with `-I` and not `-B` is untrue.**
   - Fork3's script found six:
     - the four it names: L91, L406, L413, L450;
     - `site_here`'s `["python3", "-I", "-S", "-c", …]` at L265;
     - the stand-in written as `#!%s -I` at L1301.
   - There are also starts with neither flag: L705, L735, L738 and L1448.

7. **A test holds less than its name says: the "nothing to spare" bound.**
   - The code is `spec/budget.py` L593: `abs(room) <= PULSE_TOLERANCE_UI`.
   - Probe RW4 makes it `<= 2 * PULSE_TOLERANCE_UI`. `tests.test_refusals_budget` and `tests.test_budget` give 82 ok and none failing.
   - `test_nothing_to_spare_only_when_the_room_is_within_the_tolerance` (L178) has cases at room −0.5 TOL and +0.01 UI only. It has nothing at the bound or just beyond it.

8. **A test holds less than its docstring says: the directory-rule character class.**
   - The class at `gates/run` L195 excludes `/ * ? [ ] ! \`.
   - Probe RW3 lets `!` in. Both the refusal test and test_run's listing test pass.
   - `"!zz.txt"` has no slash, so it is refused by shape whatever the class holds. The docstring's "One case for each way out of the two patterns" is untrue: only `/` has a case that isolates it (fork2).
   - README item 30 admits `[`, `]` and backslash, but not `!`, `*` or `?`.

9. **TR9's report L153 gives the plan map's counts by file wrongly.**
   - It gives "sim/spice.py 52 … env/inside.py 49", which adds to 231, not 243, and "less H544 since". H544 is in neither map.
   - Run 3 (`names_for_map`): the plan map has 243 entries, sim/spice.py 57 and env/inside.py 56.

### Group 2

- **Four of my eight breaks in the rounds' new harness code are missed by the harness tests** (run 3: 61 ok each time):
  - MB4: the filter of the map-only run (L2992) is taken out. No harness test runs `--names-for` without `--file`, because `run_it` always passes `--file spec/pad.py`.
  - MB6: only the first test of an entry is looked up.
  - MB7: an entry may lack a key, which then ends in a KeyError traceback.
  - MB8: `--ids` is checked against the chosen removals instead of the whole list.
- **The harness's own test of the exit-code rule leaves out UNREACHED.** `test_every_return_of_an_exit_code_…` (harness L691) walks only int literals, so the rule's `UNREACHED` side (env/run L488, 492, 497) is unchecked (fork2).
- **cmd_run on inputs no test gives it** (run 3 probe):
  - `--file` with no value: IndexError traceback.
  - `--workers x`: ValueError traceback.
  - `--tests banana`: taken as "all".
  - `--names ''`: accepted.
  - An unknown `--weaken`: KeyError after `mkdtemp`, which leaves `/tmp/openphy-mut-_t3p11hf` (run 3, `tmp-after.txt`).
- **`tally`** gives `{'LOST': -1}` when there are more words than chosen; its docstring says "it cannot be".
- **`names_for_map`** accepts an entry that names one test twice, and accepts `{}` (a run of nothing).
- **`mutate.py` L3085** opens the map without closing it. The ResourceWarning is printed into the harness tests' output (run 2, harness1, harness2 and six).
- **MANUAL names:**
  - H467-H472 are named "python_faults: …" but quote `probe_faults` (env/inside.py L111-140).
  - `env/inside.py` L214 (`tool_lines`' `return None` for a tool that cannot be started) and `env/run` L162 (`site_faults`' append) have no removal of their own (fork1).
- **"none found" entries the README does not name.** 89 MANUAL entries carry "none found" in their comment (script `nonefound.py`). Those of TR5 and TR6 are in no README item: H141, H147, H162, H187, H192, H214, H252, H254, H272, H285, H286, H293, H294, H296. The README names only TR7's (item 26), TR8's (27) and TR9's (34, 37).
- **README item 21** names TIED's `sys.exit(125)`, `sys.exit(127)` and 127-or-126. It does not name `sys.exit(128 - code if code < 0 else code)` (env/run L195, H373).
- **The head of `mutate.py` against the code:**
  - L25: `--prior` acts only under `--tests all`.
  - L55: LIMITED's tests are said to run "in every mode", but they do not in part runs (`limited_of` L3103).
  - L57 omits `.env-run-argv.json`.
  - L80 says `TREE_FILES`, but the function is `tree_files()`.
  - Weaker than before: "or nothing starts" was dropped.
- **TR9's report:**
  - Row M2a: `.git/info/exclude` is not in the README.
  - Its estimate rests on "TR7's 57 CENTRAL removals", which TR7 calls "this round's 57 with a test".
- **Tests that hold less than their names say** (fork2, by reading only):
  - L330 is named "a registry that cannot be read" but plants an entry with no gate.
  - The control-entry loop (L984) has no bool and no float case.
  - L1013's comment says "the gate itself is still run", and nothing asserts it.
- **breaks.py counting:**
  - 29 of the 62 BREAKS are not marked "assert", so an ERROR counts for them.
  - unittest classes any AssertionError as a failure, including those raised by helpers (`register_hashes` L89, `bounded` L52, `Copy.swap`). So the "assert" mark also cannot tell a helper's failure from the test's own assertion.
- **The marks are read from stdout.** `breaks.py` reads its marks from stdout lines beginning "BROKE ", so a test printing such a line would be counted.
- **Limits of mine that are unstated:** items L1j, L2, L5b, L5d, L6-L10, L21, L24, L25a, L25c, L25d, L27, L28 and L30-L35, in the table below.

### Outside my reading (gates/run, env, spice)

None of their tests failed in the whole run.

## Tables

### T1. My limits (`work\my-limits.md`) against the README and the head of `mutate.py`

| Item | Ended |
|---|---|
| L1 unit, the four forms | Stated, README L20-23: "a refusal that is not a `fail()`, a `raise`, an `errors.append()` or an exit code of a function whose result is the exit code … is never removed" |
| L1a a print and a return | Stated at L20-23 (the same words) |
| L1b a `sys.exit(N)` call | Stated, L96: "A `sys.exit(N)` is no `return` and is not taken by the rule either" |
| L1c other call names | Stated at L20-23 |
| L1d a falsy return or `continue` | Stated at L20-23 |
| L1e assert, or a call that is not a statement | Stated at L20-23. My script finds 0 `fail`/`errors.append` calls that are not statements |
| L1f a code returned through a name | **A finding** (Group 1 finding 3) |
| L1g a lambda or comprehension | Stated at L20-23. None exists (script) |
| L1h condition or bound | Stated, L66-67: "A refusal loosened and not taken out (a bound moved by one, a pattern widened) is no removal unless MANUAL writes that loosening out" |
| L1i outside the eight files | Stated, L20: "Only the eight files of FILES are searched" |
| L1j a file that does not parse ends the whole list | A finding |
| L2 a removal leaves a following return | A finding |
| L3 raw count heuristic | Stated, L115-116: "prints it and never refuses on it" |
| L4 the functions typed by hand | Stated, L95-96: "every `return` of a number in any other function" |
| L5a name against text | Stated, L109: "nothing checks the name against the code" |
| L5b text found once in moved code | **A finding**: H381 is one |
| L5c a dead branch | Stated, L28-29: "not one that changes nothing a test can observe" |
| L5d an entry dropped leaves no trace | A finding |
| L6 the same effect by another text | A finding |
| L7 exact names | A finding |
| L8 matches by substring | A finding |
| L9 NOT APPLIED does not change list's exit code | A finding (L51-52 says only "`list` counts these") |
| L10 any word for `--tests` means all | A finding |
| L11 `--names` | Stated, L35: "a part run … runs only the tests it names" |
| L12 a CENTRAL test outside the run | Stated, L31-32: "A CENTRAL test of a module the run does not run is not asked for … 'CENTRAL not in this run'" |
| L13 LIMITED | Stated, L34 |
| L14 an error counts | Stated, head L64: "failed or errored"; README L36-37: "even one that fails for another reason" |
| L15 skip, setUpClass | Stated, L44-45; head L69: "an error that names no test method" |
| L16 TIMEOUT | Stated, L38 |
| L17 the names of the unbroken run are kept | Stated, head L52-54: "every test must pass both times … the names of the tests that passed are kept" |
| L18 a race | Stated, L42-43 |
| L19 the tree hash | Stated, L46-48: "not the other files the tests read" |
| L20 `--ids` with a map | **A finding** (Group 1 finding 4) |
| L21 `--workers` and `--timeout` unchecked | A finding |
| L22 the copy is reused | Stated, L53-54 |
| L23 what is left in /tmp | Stated in part, L189-191 (breaks.py only); cmd_run's own exception is a finding |
| L24 the marks file can be forged | A finding |
| L25a the map's coverage is not checked | A finding. tr9-names-for leaves out 418 of 452 gates/run removals, and others; run 3 |
| L25b the wrong test is accepted | Stated, L80-81 |
| L25c inherited or mixin tests | A finding |
| L25d the signature ignores context | A finding |
| L25e names hold line numbers | Stated, L106-108 |
| L26 an error counts for unmarked breaks | Stated, README L4-5 |
| L27 breaks.py reads stdout | A finding |
| L28 a NOT APPLIED break | A finding (harmless) |
| L29 /tmp | Stated, L189 |
| L30 parcels' work removed | A finding; environment stated at L82-84 |
| L31 `Copy.register` silent; `Copy.run` without `-B` | `-B` stated, L63-64: "are theirs"; the silent register is a finding |
| L32 spice mocks | A finding (not in the README) |
| L33 env image | A finding |
| L34 profile fixture | A finding |
| L35 the harness tests' stand-ins | A finding |

### T2. List 1 (the three reports' limits-first tables)

Fork3 located every row in the README by script.

- **TR7's 26 rows:** all found at items 1-26 (L20-127), except 13b. "four" is untrue; there are six.
- **WTR6's sub-table:** found in the head or README.
- **TR8's N1-N8 (21 rows):** all found, except:
  - N4b: the words are gone (Group 1 finding 3);
  - N7: "eight" is seven (finding 2);
  - item 15: "three" became "two" (finding 5).
- **TR9's M1-M6 (9 rows):** all found, except M2a, half of which is unstated (`.git/info/exclude`).
- **TR9's further 5 and its N rows:** found at L183, 186, 189, 163, 174, 20, 66, 153, 95-96, 157, 146, 141 and 137.

### T3. List 2 (TR9's report)

The script found 46 lines matching `stated|added|README|item`, plus 8 rows citing by bare numbers: 54 rows.

| TR9 line | README at that place in `tree\` | Verdict |
|---|---|---|
| 19 | items 21, 22, 30, 33-36 exist | 30's "eight" untrue |
| 22 | L128, 174, 183, 186 | exist |
| 24 | L174, 189 | exist |
| 25 | "no word changed" | item 15 changed: finding 5 |
| 66 | L189-190, "22 entries left, 1 before and 23 after" | run 1: 0 to 22 (22 left, agrees) |
| 73 | order only | — |
| 100 | L98-102 | matches |
| 101 | L167-169 | matches |
| 102 | L163-166 | matches |
| 117 | L170-173 | matches |
| 126 | L160-162 | matches |
| 142 | L174-182, eleven + twelfth | 11 + H544, true |
| 166-174 | M1 to M6 rows | M2a half |
| 176-181 | items 38, 39, 40, 34, 37 | found |
| 183-191 | N rows | found |
| 197 | case table lists `"z?/"` | **untrue (finding 2)** |
| 201, 203 | 745 figures, 14 rows | not redoable |
| 208 | two and one `return 1` | gates/run 1308, 1318 and 1328: true |
| 209 | `sys.exit(2)` | gates/run L53: true |
| 210 | 1897; line 43 | gates/run L1897 `return 1`: true |
| 211 | eight rules | 7: finding 2 |
| 212 | Thirteen | 13 (H423-425, H444, H451, H455, H477, H481, H484-488): true |
| 213 | Eleven; twelfth | true |
| 214 | `sys.exit(125)` twice | env/run L120 and L170: true |
| 215 | 334 | not redoable; today 413 heads |
| 216 | 22, 1, 23 | arithmetic true |
| 217 | Two | H499, H500: true |
| 218 | two conditions | H489, H490: true |
| 233 | spiceinit pin not in README | true |
| 235 | 11 | true |
| 263, 264 | not README items | — |

### T4. List 3 (the README's lists of members, from my data first)

| List | My data | Against the README |
|---|---|---|
| Files searched | `list.txt` (run 1): profile 52, extractors 11, gates/run 141, spice 17, env/run 12, budget 29, pad 8, inside 4 | Head L1-2 names the same 8 |
| Forms taken | `mutate.py` L491-503: raise; Expr `fail`; Expr `errors.append`; Return int>0 or `UNREACHED` in EXIT_CODE_FUNCTIONS | Head L31-38 has all four; README L20-22 has them too |
| Forms left to the by-hand list | fork1's 69 exits: TIED L120, L170 125; L175 127; L180 127/126; **L195 128−code**; gates/run L53 `sys.exit(2)`; L1308, 1318, 1328 `return 1`; **env/run L318 `return NOT_HERE`** | README item 21 lacks L195 and NOT_HERE: findings |
| Tests a map names | run 3: 86 distinct tests (tr9), 128 (plan) | all in hashed modules (fork3) |
| Entries no test holds | 89 "none found" (`nonefound.py`); run 3 shows H370, H544 and H546 SURVIVED | Items 26, 27, 34, 37 hold TR7 to TR9's; **14 entries of TR5 and TR6 are absent** |

### T5. List 4 (`before\`'s README and head)

169 clauses: 158 found word for word, 11 not. The 11:

- item 1's "seven", now "eight": a true change;
- item 13 (4 clauses), rewritten, with the untrue "Four";
- item 15, with the wrong added count;
- five chunks of the head:
  - the map form: true;
  - "or nothing starts": dropped, weaker;
  - the return clause: reworded, true;
  - two that were mis-split and are present.

### T6. Changed refusing lines of the eight files against `list`

Fork1 script, 195 lines:

| Where they stand | Count |
|---|---|
| Automatic sites | 45 |
| In the old text of a MANUAL entry | 60 |
| Neither | 90 |

Of the 90:
- 88 are docstrings, helpers' returns, prints before a listed return, or `except` lines;
- 2 are findings in Group 2: env/inside.py L214 and env/run L162.

Random places (seed 20261211):

| File | Sampled | Not in the list |
|---|---|---|
| gates/run | 40 | 1 (L1947, a pass-through) |
| env/run | 20 | 3 (L162 finding; L438, L520 pass-throughs) |
| env/inside.py | 20 | 1 (L324, a pass-through) |
| sim/spice.py | 20 | 0 |

Every refusal that OC8 §A and SP1e A-D say they added is in the list. Every by-hand entry for these files traces to one of them.

Points 1 and 2's count of MANUAL: before 307, tree 566.
- Added: 270, of which 9 are renames.
- Requoted: 10.
- Removed: 11. None was a live refusal dropped; each is gone from the code or requoted under another name.
- 0 entries fail to apply.

### T7. Loops (fork2 script)

The script found 110 loops; 32 are in tests whose text differs from `before\`. No loop lost a member against `before\`. The marked rows that carry cases:

| Test and line | Cases | Code's rule | At the bound and each side, or members with no case |
|---|---|---|---|
| harness:505 | 11 cases: not JSON, a duplicate, `[]`, no name, a value that is a list, an extra key, another sha, `tests: []`, tests a string, `[A, 3]`, `test_gone`; plus `--names` with a map, and an absent file | `mutate.py` L926-949 | No case of a missing key (fails only under MB7); no non-object other than a list |
| harness:608, 610 | 8 files | FILES L100-101 | all 8 |
| harness:614-617 | inside autos: exit code ×2, raise ×2 | `env/inside.py` raise L122, L234; `return 1` L262, L318 | matches; manual `>= 30` (59 today), no case at the bound |
| harness:681-688 | CENTRAL and LIMITED names | L2362-2465 | `len > 40`, no case at the bound |
| harness:700-715 | gates/run main; env/run main, on_host, docker; budget main; inside main | L111-112 the same; rule L501-502 `int > 0` or `UNREACHED` | int held; **UNREACHED has no case** |
| run:783 | `!zz.txt`, `docs/zz/`, `zz*.txt`, `**/zz/`, ` *.py`, `*.p y`, `zz /` | gates/run L195 class `/ * ? [ ] ! \`; L229 `isprintable() and not isspace()`; L231 `not in (".", "..")` | `/` held; `! * ? [ ] \` have no isolating case (`?` lost); space ×3; non-printable and `.`/`..` only in test_run |
| run:790 | NUL, non-UTF-8 | L223-224, L216-217 | held; "not a regular file", "unreadable" and "gone" not here |
| run:984 | list, string, 7, None | L702 `not isinstance(c, dict)` | bool and float have no case; no subTest |
| budget:178 | −0.5 TOL, +0.01 UI | L593 `abs(room) <= TOL` | **nothing at ±TOL or just beyond** (RW4 survives) |

The remaining 23 marked loops are helper or filter loops with no case list: budget `u_for` L124 (`range(10000)`), harness L443, 444, 458, 481, and run `register_hashes` L91, 94.

### T8. Functions probed (run 3)

| Function | Input | Result |
|---|---|---|
| verdict | ERROR of a clean test | CAUGHT (an error is a catch) |
| verdict | FAIL with exit 0 | CAUGHT |
| verdict | skip | SURVIVED |
| verdict | central not clean | MISSED |
| verdict | empty, exit 0 | SURVIVED |
| tally | more words than chosen | `{'CAUGHT': 2, 'LOST': -1}`, exit 1 |
| tally | 0 chosen | exit 1 |
| tally | not_applied −1 | `{'NOT APPLIED': -1}`, exit 1 |
| list_refusals | today | `[]` |
| defined_tests | today | 909 |
| names_for_map | missing `tests` | refused |
| names_for_map | `{}` | accepted |
| names_for_map | a test twice | accepted |
| names_for_map | a second unknown test | refused |
| names_for_map | sha as a number | refused |
| names_for_map | null | refused |
| Both maps against today's list | | tr9: 187 entries, valid, 0 central. plan: 243 entries, valid, 56 central, each naming its CENTRAL test. 187 in both, none with different tests. tr9 leaves out 7, 42, 418 and 21 removals of inside, env/run, gates/run and spice; plan leaves out 7, 42, 378, 21, 57 and 54 of inside, env/run, gates/run, spice, budget and profile |
| cmd_run | `--names-for` with an `--ids` id outside the map | dropped in silence |
| cmd_run | `--file` with no value | IndexError |
| cmd_run | `--workers x` | ValueError |
| cmd_run | `--tests banana` | taken as all |
| cmd_run | `--names ''` | accepted |
| cmd_run | `--only` that matches nothing | "0 of 0", exit 1 |
| cmd_run | `--workers 0` | all NOT RUN |
| cmd_run | `--weaken` unknown | KeyError, `/tmp` dir left |

### T9. Starts of the command and of Python children (point 7)

| Place | Flags | Verdict |
|---|---|---|
| `test_refusals_run` L86, L108 | `-I -B` | OK; environment from `os.environ` less IN_IMAGE and ENV_HOST, NO_DOCKER=1 |
| `test_refusals_run` L560 (stand-in env/run), L576, L938 | `-I -B` | OK |
| `test_refusals_env` L86 (stand-in ssh) | `-I -B` | OK |
| `mutate.py` L2813 (runner) | `-I -B` | OK |
| `breaks.py` L334 | `-I -B` | OK |
| `test_run` `Copy.register` L123 | `-I -B` | OK |
| `test_run` `Copy.run` L150 | `-I` only | another writer's; stated in README item 13 |
| `test_env` | six children `-I` without `-B`, four with neither | another writer's; the README's count is wrong |

No start that `gates/run` would refuse was found.

### T10. My breaks, by kind (run 3)

| Break | Kind |
|---|---|
| MB1 a duplicate key is not refused | caught by an assertion (harness L513) |
| MB2 the signature leaves out the new text | assertion (L513) |
| MB3 SAME NAME only for 3 or more | assertion (2 tests) |
| MB4 the map-only filter taken out | **missed** |
| MB5 every removal runs its file's map tests | assertion (L458) |
| MB6 only the first test is looked up | **missed** |
| MB7 a missing key is allowed | **missed** |
| MB8 `--ids` checked against the chosen | **missed** |
| FX1 the spice stand-in always exits 0 | assertion (2 tests) |
| FX2 the env FAKE's good code is 0 | assertion (L142) |
| FX3 `floor_bound` takes 2 TOL | assertion (L217) |
| FX4 `refuses()` stops looking for a traceback | missed (a weakening is invisible on unbroken code) |
| FX5 `gate_copy` keeps `in_image` | assertion (2 tests) |

Totals: 13 breaks; 8 caught by an assertion, 0 by an error only, 5 missed.

### T10b. Removals (run 3)

**My own and the list's, on the tests named** (`unbroken` passes first for each group):

| Removal | Result |
|---|---|
| RH381 | ERROR (NameError) plus failures by traceback: Group 1 finding 1 |
| RW1 | caught (test_run P, assertion) |
| RW2 `?` | caught only by test_run P |
| RW3 `!` | **survived** |
| RW4 2×TOL | **survived** (82 ok) |
| RW5 `>= 0` | caught (test_budget L742) |
| RW6 jobs 10000 | caught (test_run L1522) |
| RW7 failure check after the measurements | **survived** (61 ok) |
| RW8 message swapped | caught (2 tests) |

**The tr9 map run:** "187 of 187 caught", exit 0, 338 s at load 3.3-3.5.

**`--ids H544,H546,H370 --tests all`:** all three SURVIVED, "0 of 3 caught: NOT ALL". The unbroken `test_env` and `test_refusals_env` ran 80 tests, 1 skipped, about 51 s. This agrees with README items 37 and 26.

### T11. Figures (fork3 script: 165 in new lines, about 45 that count something; all of those redone)

| Figure | Redone | Value |
|---|---|---|
| eight files | FILES | 8, true |
| Four children | children script | **6** |
| two lines (item 15) | OTHER | **3** |
| eight rules | L783 | **7** |
| two `return 1` and one | `returns.py` | true |
| 125, 127, 126 | env/run L120, 170, 175, 180 | true |
| `gates/run:1897` | L1897 | true |
| line 43 | OC8 L198 | true |
| nine renamed | TR7 L154 | 9, true |
| three characters | H347 | 3, true |
| main's six | H481, H484-488 | 6, true |
| Thirteen | listed in T3 | 13, true |
| three shapes | gates/run | 3, true |
| Two (item 33) | H499, H500 | true |
| two conditions | H489, H490 | true |
| Eleven, twelfth | none-found list | 11 + 1, true |
| twice (125) | L120, L170 | true |
| 334 | TR9 script not kept | today 413 heads |
| 22, 1, 23 | run 1 | 0 to 22 |
| 840 / 840 / 56 / none refused | run 1 `list.txt` | true |
| 75 of 75 | run 1 `breaks.txt` | true |
| 61 tests | run 2 | 61 OK, twice, same names |
| 313 | run 2 | 313 OK, 845.7 s, load 2.1-2.7 |
| 909, skipped 2 | run 4 | "Ran 909 tests in 2185.932s", "OK (skipped=2)" |
| 187 | run 3 | 187 of 187 |
| 243 | run 3 | 243; by file 7, 74, 9, 40, 57, 56 (the report's 52 and 49 are wrong) |

**Estimates.**
- The plan map: about 21 minutes. That is the 351 s of the 187, plus 56 × 12.8 s (TR7's rate), plus the unbroken runs of gates/run. It rests on TR7's mislabelled 57 and an unstated load.
- The whole removal run: 121 × 2000 s ≈ 67 h, for TR7's 121 removals only. It has not been redone for 840.

## Points

1. **The by-hand list:** fork1 read all 280 added or requoted entries and all 11 removed ones, and the exit rule's 69 exits. Findings: H381 (Group 1), H467-472, and the two lines with no removal of their own (Group 2).
2. **Is the list whole:** 195 changed refusing lines and 100 random places, in T6.
3. **Do the tests fail for the reason their names give:** 58 changed methods (36 tests) and 32 marked loops. Findings 2, 7 and 8, and Group 2.
4. **Removals run:**
   - the tr9 map's 187;
   - three of the list's survivors (H544, H546, H370), which no test already in the tree catches;
   - H381;
   - 8 of my own: 3 survived (RW3, RW4, RW7) and 5 were caught, RW2 only by another writer's test.
5. **Can the harness count wrongly:** T8. With `--names-for` and `--ids`, an id the map lacks is dropped in silence.
6. **Can the harness's own tests fail:**
   - The harness tests passed twice: 61 of 61, the same names.
   - `breaks.py`: "75 of 75 breaks caught by the tests named for them", the same as the report.
   - My 13 breaks: 8 caught by an assertion, 0 by an error, 5 missed.
   - `breaks.py` can count an error as a catch for the 29 breaks not marked "assert", and a helper's AssertionError even for the marked ones.
7. **Fixtures and starts:** T9. The fixtures' hidden reach (spice's mocks, env's image, the parcels' work) is held outside the refusal tests by test_sim and test_env (the tr9 map), but is not stated in the README.
8. **What is left behind:**
   - Runs 2 and 4 listed the tree before and after: no difference, so no compiled file was left.
   - `/tmp`: 22 `openphy-mut-*` left by `breaks.py` (run 1), and 1 by my unknown `--weaken`.
   - `tree\`'s files beyond `before\` are the two gate files and the two maps: no stray script.
9. **Is the text true:** Group 1 findings 3, 4, 5, 6 and 9, and Group 2.
10. **The whole on this tree:**
    - Six modules: 313 OK (run 2).
    - Whole of `tests/`: 909, OK, skipped=2, in 2185.9 s at load 3.1 to 6.4 (run 4).
    - Two skips: `test_env.OneCall.test_output_exit_code_…` and `test_p0a.Seams.test_a_profile_written_by_a_…`.
    - No other writer's test failed.
11. **Nothing more.**

## What I did not check

- I did not start the plan map's run or a whole removal run.
- H388 was not run against the whole of test_run.
- Which `breaks.py` breaks were caught only by an error: its output does not say.
- Fork2's test-by-test judgments are by reading only.
- TR9's "745 figures" and "334" cannot be redone without its scripts.

Kept in my folder:
- Run outputs: `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WTR9\work\a\build\r1`, `...\work\a\build\r2`, `...\work\b\build\r3` and `...\work\a\build\r4`.
- My scripts and lists: `...\work\my-limits.md`, `...\work\b\wtr9\probe.py` (moved out of the copy during run 3) and `...\work\nonefound.txt`.
