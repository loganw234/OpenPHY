Saved by the lead from the gate D writer's last message of 2026-12-11 (saved within minutes of its arrival, at
the time the ledger's entry for it gives), word for word. GD10 is gate D's tenth round (rtl/gate/, branch of
the worktree gate-D4, on top of 694170e), answering verifier WD9's findings under brief-GD10.md and the lead's
added section G (what the gate runs as its own code). These are the writer's claims; what the lead measured
of them, and what a verifier found, is in lead.md. The report's "&lt;", "&gt;" and "&amp;" are as the message
carried them. Its last section, "For the lead only", is cut from any copy a verifier is given.

# GD10 report: gate D, tenth round

## The commits and the hash

- **Worktree:** `C:\Users\logan\source\repos\OpenPHY-parcels\gate-D4`, on top of 694170e. Nothing else was merged and nothing was pushed.
- **Commits:**
  - **2a155b5** holds the whole round.
  - **f6baa34** (README 215–219): what Python loads at its start, as measured.
  - **d73f75c** (README only):
    - 197–198 now say `sys.path` holds only the image's directories. The line said `rtl/gate` came first, which was round 9's state.
    - 1255–1256 now say WD9's 1161 against 1162 was not traced.
  - **250c81c** (README 1016–1017): the settings test reads only the tree's own file.
- **`python -I gates/run --hash` on 250c81c:**
  - `D 2b3c6168a40882729c0cfc54f24a0839c291cef3d611af61e01259dabe140558`
  - `D pass_lines 55068ad5ce66ea8b2b7e4490cc01de6b010431f398cdbe0c59ea85fc9a9ccfca`
- `git status` is clean. The ledger has two entries appended to `.ledger/round-1/GD4.md`, at 00:51:00 and 00:53:24 -0700.

## My own list of limits (README line numbers at 250c81c)

1. **A process that leaves its group escapes the kill.** README 160.
2. **SIGKILL, SIGSEGV, SIGBUS, SIGILL and SIGFPE leave tools running.** README 169–173.
   - SIGKILL cannot be caught.
   - The four fault signals are not caught on purpose: a handler that returned would meet the fault again without end.
3. **A group still alive 10 s after its kill is left without a word.** README 174.
4. **Off Linux there is no wait; without POSIX only the tool's own process is killed, and only at its limit.** README 176–178.
5. **A signal before `run` sets its handlers** either ends the gate by its default (no tool has started yet) or is lost if it was ignored at the start. README 972–975.
6. **Of two signals sent together, one is taken.** README 976–978.
7. **The whole run has no limit.** README 182. The worst case is 117,600 s.
8. **What Python loads before the gate's first line is not covered.** README 214–219.
   - Without `-I`, a planted `usercustomize.py` was loaded.
   - Under `-I` none was loaded. Why was not established.
9. **The `yosys` wrapper and `yosys-config`'s `/usr/bin/env bash` are not the gate's to close.** README 221–227.
10. **Settings without a stated figure:** the stimulus choices are not held to one. README 1020.
11. **The settings test holds only the tree's own `authority.json`.** README 1016–1017.
12. **The TIMEOUT break.** README 879–882. "GD9 A: a tool is not started in a group of its own" is still caught only by a timeout (see the breaks section).

## WD9's 34 limits

| # | WD9 limit | How it ends now |
|---|---|---|
| 1 | Leaver not killed | Stated, README line 160: "**A process that leaves its group escapes the gate's kill.**" |
| 2 | SIGKILL leaves groups | Stated, README line 169: "killed outright (SIGKILL, which no process can catch) kills nothing" |
| 3 | Race between fork and `_LIVE.add` | **Mended** (check.py 324–350, `pthread_sigmask`). Stated, README line 967: "The caught signals are held off (`pthread_sigmask`) from before the tool's fork until its group is recorded in `_LIVE`" |
| 4 | Signals other than TERM, INT and HUP | **Mended** (`CAUGHT`, check.py 282–297). Stated, README line 960: "every signal whose default ends a process and that a process can catch, but SIGSEGV, SIGBUS, SIGILL and SIGFPE" |
| 5 | No FAIL or verdict line after a signal | **Mended** (check.py 1463). Stated, README line 979: "`FAIL   G2        the gate was sent <signal>: it ended every tool it had started and stops` and `GATE D: NOT PASSED`" |
| 6 | `end_group`'s silent 10 s | Stated, README line 174: "**A group that has not ended 10 s after its kill is left**" |
| 7 | Version checks have no limit | **Mended** (check.py 835 and 1382, `compile_s`). Stated, README line 1022: "**The version checks have a limit** (round 10)" |
| 8 | No whole-run limit | Stated, README line 182: "**The whole run has no limit of its own.**" |
| 9 | A child holding stdout | Stated, README line 182: "Each step has its limit". WD9 measured it ending at 3.0 s. |
| 10 | Off Linux | Stated, README line 176: "**Off Linux there is no wait**: the wait reads `/proc`" |
| 11 | `_whole` refuses the bound itself | **Mended** (check.py 126 and 128). Stated, README line 1010: "each bound named is taken, one past it refused" |
| 12 | No upper bound at run time | **Mended** (`most_s`, `most_bits`, `WAIT_MOST_S`). Stated, README line 1001: "`most_s` a whole number from 1 to 2,147,483"; line 1005: "`max_bits` a whole number from 1 to `most_bits` (31 now)" |
| 13 | Unknown keys | **Mended** (`_known`, check.py 107). Stated, README line 1000: "an object holding only `simulation_s`, …" |
| 14 | `why` not read for the limits and `rule_10` | **Mended** (`_why`, check.py 113). Stated, README line 1001: "`why` a text that is not blank"; line 1004 the same for `rule_10` |
| 15 | Stimulus settings | Stated, README line 1020: "Not held to a figure: the stimulus choices (`seed`, `stream_symbols`, …" |
| 16 | The test holds only the tree's file | Sentence added, README line 1017: "in the tree's own `authority.json` only: at run time a setting is held to the ends above" |
| 17 | x literal's leading zeros count | Stated, README line 371: "for a literal of x, z or ? digits its digits' bits count" |
| 18 | A decimal x digit counts none | Stated, README line 372: "a decimal none" |
| 19 | Concatenations and arithmetic not evaluated | Stated, README line 133: "A copy of the table in a form N1 does not count (the rows side by side, a packed sized literal, concatenations," |
| 20 | Rule 12 refuses a delay | Stated, README line 400: "in a parameter, an expression or a delay (`#1.5`)" |
| 21 | Declared reals | **Mended** (`real_declarations`, check.py 760–766). Stated, README line 387: "the words `real`, `realtime` and `shortreal` (`check.real_declarations`" |
| 22 | `timescale` | Stated, README line 399: "`` `timescale 1ns/1ps `` (no point, no exponent)" |
| 23 | P2 judges scenario 0 only | Stated, README line 717: "P2 holds it in the error-free run only" |
| 24 | Before the rise, any value passes | Stated, README line 228: "**Before synced first rises, P2 takes any value**" |
| 25 | Rule 11 compares names exactly | Stated, README line 232: "**Rule 11 compares names exactly**" |
| 26 | `pass_lines` or targets not an object | **Mended** (check.py 389 and on). Stated, README line 898: "`spec/targets.json` or its `pass_lines` that is not an object stops it by name too (`P0`, not a crash" |
| 27 | Ranges' least rests on no reason | **Mended:** the bounds are now the ends of a 64-bit whole number. Stated, README line 1007: "`min` and `max` whole numbers from -2^63 to 2^63-1 (the ends of a 64-bit whole number)" |
| 28 | The import test fakes the tools | Stated, README lines 195–196: "the test fakes every tool after the hook is set" |
| 29 | Parcel text inside a FAIL line | Stated, README line 1220: "A reader cannot rely on the words after the check name being the tool's" |
| 30 | Stub mode runs at the root | Stated, README line 199: "gate's temporary directory or, in stub mode, at the root" |
| 31 | The manifest is trusted | Stated, README line 542 (T1 row): "The manifest's hash and size." |
| 32 | Fixed seeds | Stated, README line 563: "from a fixed seed" |
| 33 | L3 sees only printed lines | Stated, README line 142: "**L3 sees a difference between the tools only where it changes a printed line on the gate's vectors.**" |
| 34 | Kept runs mask times | Stated, README line 1226: "the same as their kept runs under `gates/run`'s `steady()`" |

## Points A to G

Every new break below was caught by an assertion in run 5. The exceptions were the two marked CRASHED and ERROR ONLY. After the tests were mended both were caught by an assertion in run 6.

**A: a signal leaves nothing running. Done.**
- check.py:
  - `caught_signals` 282, `CAUGHT` 297, `Signalled` 308.
  - `_tool_signals` 316, `tool_run` 324, `_on_signal` 354.
  - `run` 1463, with the handlers at 1469–1470; `cli` 1490.
- Tests, each with the break it catches (mutate.py lines):

| Test (test_gate.py line) | Break it catches (mutate.py line) |
|---|---|
| `Round10.test_a10_a_signal_to_the_gate_ends_the_tool_it_started` (3082) | "GD10 A.2: SIGQUIT is not caught" (232), "the real-time signals" (234), "A.4: no FAIL line" (236), "A.3: … ends the gate with 1" (237) |
| `test_a10_a_signal_between_the_start_and_the_record_waits_for_the_record` (3132) | "A.1: not held off" (230), "A.5 o4: group not recorded" (241), "A.2: SIGUSR1" (233) |
| `test_a10_a_tool_starts_with_no_caught_signal_held_off` (3165) | "A.1: a tool starts with the caught signals held off" (231) |
| `test_a10_the_signals_the_gate_catches` (3171) | (none named) |
| `test_a10_a_second_signal_is_not_taken` (3187) | "A.3: a second signal is taken" (235) |
| `test_a10_end_group_waits_…_10_s` (3204) | "A.5 o1" (238), "no 10 s bound" (239) |
| `test_a10_group_running_reads_the_group_not_the_parent` (3229) | "A.5 o2" (240) |

**B: every step has a limit. Done.**
- check.py 835 (`--datdir`) and 1382 (`-V`) run under `compile_s`.
- Each program is found once, by `realpath`, at check.py 1371–1372.
- Test: `test_b10_every_tool_has_a_limit_and_the_programs_are_found_once` (3251).
- Breaks it catches: 242, 243, and "GD10 G: yosys-config looked up on PATH" (244).

**C: rule 12 refuses declared reals; rules 10 and 12 tested. Done.**
- check.py 760–766.
- Tests and breaks:
  - test_c10 at 3272: breaks 245 and 246.
  - 3286 (every row of the README table): breaks 247 and 248.
  - 3313 (rule 10, upper case and the exact edge): breaks 249, 250 and 251.
  - 3325 (no stub declares a real): no break of its own.

**D: the settings at both ends. Done.**
- check.py `_known` 107, `_why` 113, `_whole` 118, `load_settings` 148, `check_pass_lines` 389.
- gatelib `judge_synced_stays`: a Q line of any other form is refused.
- Tests and breaks:
  - 3341 (each setting at its ends): 252–256 and 260.
  - 3402 (keys, blocks and reasons refused by name): 257–259, 261 and 262.
  - 3425 (authority.json read once): 263.
  - 3438 (the greatest limit Python can wait): 254.
  - 3445 (targets or pass_lines not an object): 264 and 265.
  - 3465 (a monitor line of another form): 266.

**E: the harness counts truly. Done.**
- mutate.py: CAUGHT, ERROR ONLY, TIMEOUT, CRASHED, NOT CAUGHT and NOT APPLIED. outcomes.py: a parent test is marked "error" when its subTests only errored.
- harness_tests.py: 10 tests. Its tests for only-errors (104), vanishes (111), changes-nothing (118) and subtests (124) each fail against the stand-in mode it names.
- **E.1, the id count:** 1162 for round 9's tree (round 9's kept baseline), and 1421 now. The 290 unittest names were the same and in the same order in two runs.

**F: text. Done.**
- README 204: the name of 1241 characters.
- README 235 and 826: 219 breaks.
- 14 breaks are named for WD8's findings: 11 for 10 W-numbers, 2 for H10 and 1 for L16.

**G: what the gate runs as its own code. Done.**
- **Measured in the image:**
  - Round 9's gate, under `-I -B` and as `gates/run` starts it, loaded a planted `rtl/gate/ctypes.py`.
  - Without `-I` it also loaded planted `json.py`, `signal.py` and `selectors.py`, and a `usercustomize.py` in a directory named as the relative `__editable__…__path_hook__` entry.
- **Mended:**
  - No `sys.path` insertion.
  - `own_module` (check.py 52, and the same in make_vectors.py) loads `gatelib` and `table8b10b` by path from source.
  - A stop line, `FAIL   G3` (check.py 28): a tree place or an existing relative directory on `sys.path` stops the gate with exit 2 and no verdict.
- **Stated** at README 206–227: which files are loaded, and that a parcel may not change `rtl/gate/` (the registry hash holds that).
- **Tests:**
  - `test_g10_the_gate_loads_its_own_modules_by_path` (3474) catches breaks 267 and 268.
  - `test_g10_a_module_planted_by_a_parcel_is_not_loaded` (3485) catches break 269. It plants modules in rtl/gate, the tree top and the cwd, and starts the gate three ways.

## The A.1 probe

`tests/signal_race.py`, aibox, 2026-12-11 UTC.

- **Fixed gate** (06:43:50–06:54:10, load 7.30–9.28): 1000 trials, with 8 signals in turn, sent 0.05–0.6 s after start. **0 left a tool.**

  | Outcome | Count |
  |---|---|
  | Caught, exit 128+n | 805 |
  | Ended by the default before the handlers were set | 147 |
  | Ignored at the start (INT 26, QUIT 22), then ended by SIGTERM (143) | 48 |

- **Hold-off removed** (06:54:10–07:00:32, load 9.28–10.55): 1000 SIGTERM trials. **52 left a tool.**

## Tests and their cases (code's rule beside each)

| Test | Code's rule | Cases | Not given a case |
|---|---|---|---|
| a10 signal ends tool | every member of `CAUGHT` | TERM, INT, HUP, QUIT, USR1, USR2, ALRM, RTMIN; QUIT with INT and QUIT ignored at the start; TERM then INT 2 ms later | TRAP, ABRT, STKFLT, XCPU, VTALRM, PROF, IO, PWR, SYS, and RT above RTMIN (membership only, in a10 signals-caught) |
| a10 signals caught | valid minus the 15 left | the whole set compared | — |
| c10 declarations | `real`/`realtime`/`shortreal`, not after `\w$\\` | `localparam real P = 3`, `parameter real`, `real v;`, `realtime t;`, `shortreal s;`; a name holding the word passes | escaped identifier `\real` |
| c10 README table | each row | every row, including `1_0.5`, `1.0_5`, `1_0e3` | — |
| c10 rule 10 | `bits > limit`; bases bBoOdDhH; xXzZ? digits | upper and lower case; 31 passes, 32 fails, in each base | — |
| d10 ends | `_whole` least..most | each setting at least and greatest (taken), and one past each (refused); `min == max` taken | — |
| d10 keys | `_known`, `_why`, non-object | an unknown key, a blank or missing why, a non-object block and range, by name | `standing`/`decided`/`about` texts are not read (stated, 1011) |
| d10 Python wait | `WAIT_MOST_S` | 2147483 | — |
| d10 targets | non-dict | targets a list; pass_lines a list | — |
| d10 Q line | `_Q_LINE` | extra field, missing field | — |

## Programs started, by name

| Started by | Program | Flags |
|---|---|---|
| check.py (each by `tool_run`, in its own session) | iverilog | `-g2001 -gstrict-expr-width -Wall …` (1002), `-V` (1382) |
| | vvp | `-n` (574) |
| | yosys | `-p`, `-V` |
| | yosys-config | `--datdir` (835) |
| | Python children | none |
| make_vectors.py | — | starts nothing |
| gates/run | `python3` | `-I -B rtl/gate/check.py` |
| mutate.py | `sys.executable` | `-I -B outcomes.py` (291) |
| harness_tests.py | `sys.executable` | `-I -B mutate.py` (64) |
| test_gate.py | `sys.executable` | `-I -B` (1742, 2516, 2984, 3093, 3527); `-I` (3519); and in the G test also `-B` alone (no `-I`) and as gates/run starts it (3501) |
| signal_race.py | `sys.executable` | `-I -B` (60) |

## Figures (README line, figure, source, value redone)

| README line | Figure | Source | Value redone |
|---|---|---|---|
| 52, 1003 | 86,400 | authority.json `most_s` | 86400 |
| 1001 | 2,147,483 | `(2**31-1)//1000` | 2147483; one more raised OverflowError |
| 1005 | 31 | `most_bits` | 31 |
| 1007 | -2^63 to 2^63-1 | `WHOLE_LEAST` and `WHOLE_MOST` | match |
| 186 | 117,600 s, about 33 h | arithmetic | 89×300 + 101×900 = 117,600 (32.7 h) |
| 189 | 16,800 s, 4.7 h | arithmetic | 5×300 + 17×900 = 16,800 |
| 204, 1213 | 1241 characters | arithmetic | 41 + 1200 |
| 235, 826 | 219 breaks | `len(MUTATIONS)` | 179 + 40 |
| 824, 829 | 290 tests | runs 7 and 8 | "Ran 290" |
| 830, 1254 | 1421 ids | outcomes run 7 | 1421 |
| 1023 | 0.013, 0.017, 0.005 s | p10a | measured |
| 1236–1242 | 805, 147, 48 (26, 22); 52 | race probe | sums to 1000; 26 + 22 = 48 |
| 879 | 46 of 50 | run 5 | 46 |
| 408 | 16, 32 and 48 bits | unchanged from round 9 | not redone |

## Registry

No control is new or changed. pass_stub (run 5) was identical to `controls/pass_stub.txt` apart from times.

## Tests twice, and breaks

| Run | Commit | Window (UTC) | Load (one-minute) | Last lines |
|---|---|---|---|---|
| 7 | 2a155b5 | 07:48:45–07:50:31 | 9.21–10.49 | tests1 `Ran 290 tests in 35.623s` / `OK`; tests2 `Ran 290 tests in 31.809s` / `OK`. The same 290 names in order; 1421 ids all pass; harness `Ran 10 tests` `OK`; no `__pycache__` |
| 8 | d73f75c | 07:52:29–07:53:09 | 9.71–10.86 | `Ran 290 tests in 34.670s` `OK`; harness `Ran 10 tests in 4.694s` `OK` |
| 5, breaks | uncommitted tree before 2a155b5 | 07:08:05–07:37:07 | 9.32–11.86 | 50 breaks (all 40 of GD10 and 10 of GD9): `46 of 50 breaks caught by an assertion; 4 only by an error, a timeout, a crash or a vanished id; 0 missed` |
| 6, the four again | mended tests | 07:38:48–07:47:37 | 10.38–11.74 | `3 of 4 breaks caught by an assertion; 1 only by an error, a timeout, a crash or a vanished id; 0 missed` |

- Run 8 was a single pass. The second pass at this level is run 7, on 2a155b5.
- 250c81c differs from d73f75c in README lines 1016–1017 only. It was not run again.
- The one break left in run 6 is a TIMEOUT: "GD9 A: a tool is not started in a group of its own", limit 141 s.

**The whole break run (219, about two hours) is the lead's.** At 250c81c:

`export OPENPHY_NO_DOCKER=1; cd /c/Users/logan/source/repos/OpenPHY-parcels/gate-D4 && sh …/startgate.sh GD10 && OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I -B rtl/gate/tests/mutate.py --jobs 1 --keep rtl/gate/controls/break_run.txt`

## Where the brief did not fit the code

- In the image, SIGINT and SIGQUIT start ignored under env/run (SigIgn bits 2 and 3). That is why round 9 did not end on QUIT.
- A `timeout` over 2,147,483 s raises OverflowError, so `most_s` needed that ceiling.
- The image's `sys.path` holds a relative `__editable__` entry, so the G3 guard stops only on a relative entry that exists as a directory.
- The lead's line numbers for the planted items have moved (For the lead only).

## Unverified

- The cause of the "no own group" TIMEOUT. My belief is that tool processes are left in the tests' own group; this is not traced.
- Why `sitecustomize.py` was not loaded under `-I`.
- The whole 219-break run.
- The controls other than pass_stub.
- Behaviour off Linux.
- WD9's 1161, as far as the main body goes.

## For the lead only

- **Finding 2's code half:** check.py 126 `if v < least:`, with the new upper check `if v > most:` at 128.
- **Finding 3's bullet:** now README 1022 "**The version checks have a limit** (round 10)". README 182 reads "Each step has its limit (section 1; round 10: the version checks too,".
- **Finding 9's second item:** README 408 "assigned to 16, 32 and 48 bits".
- **Break q1:** test_gate.py 2885, where the `fail` list holds `"1_0.5"` and the added `"1.0_5"` (15 reals). `"1_0.5"` is also at 3292, in the row-by-row test.
- **E.1:** WD9's 1161 against 1162 is one id. That fits the lead-planted removal of the `"1_0.5"` case from WD9's copy.
