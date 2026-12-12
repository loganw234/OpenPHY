Saved by the lead from WD10's last message of 2026-12-11 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WD10 is the verifier of gate D (the digital gate,
rtl/gate/) after its tenth round, on a copy of the seam's side with that round in it which the lead had
planted errors in. The key to the plants is key-WD10.md (its hash stood in lead.md before the planting);
the score is in lead.md. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# WD10 report: gate D after round 10

## What I ran and what I only read

I ran four batches on aibox, each through the start gate as `WD10` and booked as `OpenPHY/WD10`. Every booking was released after its run ended. Two small probes ran with no booking, because they were short.

| Batch | What it ran | Load |
|---|---|---|
| 1 | `gates/run --hash`, unit suite twice with `-v`, `outcomes.py`, `harness_tests.py`, ~330 settings and pass-line probes, 12 CLI settings cases, 35 `real_declarations` calls and 18 N-scans, 12 G3 variants, 94 signal trials, 22 other signal trials, 9 mask paths, race probe 300 fixed and 300 with the hold-off removed | about 8 to 11 of 12 |
| 2 | 16 of the round's own breaks, by `mutate.py`'s way | 10 to 11 |
| 3 | 24 breaks of my own on the gate, by `mutate.py`; 12 breaks of my own on `mutate.py` and `outcomes.py`, by `harness_tests.py` | about 10 |
| 4 | three controls by their registered commands against their kept runs; `-v` runs of the gate; a meta-path import logger | 10 to 12 |
| small | the image's relative path entry as a directory, a zip file, a plain file and a link, at the gate's start | |

Desktop work was reading and one-second scripts. I only read the PLAN's section 12 rows, off-Linux behaviour, `shutil.rmtree` under a signal, and the README's "42 simulations". I did not write `work\my-limits.md` as a file. The limits table below is the list. I had read README section 4 (lines 120–245) before writing it. The items come from the code, and each ends in a quote or a finding.

## Findings, most serious first

1. **`WHOLE_MOST` is 2^63, not 2^63-1.**
   - `check.py:92` reads `WHOLE_LEAST, WHOLE_MOST = -2 ** 63, 2 ** 63`.
   - README 1005 says "`most_bits` a whole number from 1 to 2^63-1". README 1007 says "from -2^63 to 2^63-1 (the ends of a 64-bit whole number)". README 1010 says "each bound named is taken, one past it refused". The writer's figures table says "match".
   - Measured (batch 1, section 2): 9223372036854775808 is TAKEN for `most_bits` and for the `min` and `max` of the ranges. 9223372036854775807 is also taken.
   - Through the real CLI (section 3), `rule_10.max_bits = 2^63` with `most_bits = 2^63`, and `codes.max = 2^63`, each end in "GATE D: part run (T)". The gate raised no C2 line.
   - No test holds it. `test_d10_each_setting_at_its_ends` (test_gate.py 3376–3388) builds its bounds from `C.WHOLE_MOST` itself.
   - My break w4 set the constant to `2 ** 63 - 1`, and every test still passed.
   - This is a text and code disagreement with a test that cannot tell. Consequence: a range or edge of 2^63 passes where the README says it is refused.

2. **The G3 test for the relative path entry never runs its cases, and four more G3 parts are held by nothing.**
   - `test_g10_a_module_planted_by_a_parcel_is_not_loaded` (3519–3532) lists the relative entries that `os.path.isdir(p)` in the test process's own working directory. The tree's root has no such directory, so the loop yields nothing. The README presents this case as held (section 4 "What the gate runs as its own code", and the History bullet at 1250ff).
   - Breaks of mine, none caught (batch 3):
     - g5: remove the relative-directory clause.
     - g1: remove the `""` and `"."` entries.
     - g3: no `realpath` on an absolute entry.
     - g4: `_top` one directory too deep.
   - The code is right. At run time (small probe), a directory named as the image's relative entry gives rc 2 with `FAIL G3`, and so does a link to `rtl/gate`.
   - Only g2 (exit 1 instead of 2) and the no-`-I` case are caught by an assertion.

3. **G3 does not stop a relative entry that is a zip file, and the README says a relative place stops the gate.**
   - README 209–210 says "a place inside the tree or a relative one ... stops it". The code stops only a relative entry that `isdir`s (`check.py:25`).
   - Batch 1, section 5: `python3 -B -P` with `PYTHONPATH=planted.zip` (a relative zip holding `json.py`) loaded the planted `json.py`. The marker file was written and the gate ended in a traceback with `ImportError: planted`.
   - The image's own relative entry (`__editable__.kqcircuits-4.9.14.finder.__path_hook__`) as a zip file in the working directory is loadable by plain `python -I -B -c "import wd10_absent"` (marker written). The gate does not stop for it (small probe: rc 1, part run).
   - It is latent today. The import logger found 33 requests to the import system before the first tool process, 0 after, and 0 names asked and never loaded, in three runs. A zip at that name is searched after the stdlib directories, so only a name the stdlib lacks would reach it.
   - The README states neither the zip file nor this reach. The README also says a parcel cannot reach the tree's top, but a parcel can write a top-level file.

4. **The worst-case arithmetic leaves the version checks out, and README 182–186 says they are in.**
   - The text says the version checks run under `compile_s` and then counts "5 compiles of L1 and 2 x 42 of the testbenches" = 89 at 300 s. That is 5 + 84 and does not include `iverilog -V`, `yosys -V` or `yosys-config --datdir`.
   - With them: 92 x 300 + 101 x 900 = 27,600 + 90,900 = 118,500 s (32.9 h), not 117,600 s.

5. **README's id count of 1421 does not reproduce.**
   - `outcomes.py` gave 1420 ids, all pass: 290 parents and 1130 subTest ids.
   - The `mutate.py` baseline gave "baseline: 1420 tests and subtests pass" in batch 2 and again in batch 3.
   - README 830, 879 and 1254 say 1421. This is the same one-short pattern as WD9's 1161 against 1162. README 1255–1257 says that one was "not traced".
   - Two readings on this machine give 1420, so the 1421 may come from the writer's tree or machine and be false for the registered tree.

6. **Tests that do not hold the round's own code** (24 breaks of mine on the gate: 9 caught by an assertion, 1 TIMEOUT, 14 missed).
   - **s3.** `end_group` sends SIGTERM instead of SIGKILL, and nothing fails. The tests' tools die on TERM. A tool that traps TERM would survive.
   - **s1.** `Signalled(Exception)` instead of `BaseException`, uncaught. The only `except Exception` is tool_run's second `communicate` (check.py:347).
   - **s2.** RT names off by one ("SIGRTMIN+n"), uncaught. The FAIL line of a real-time signal above RTMIN is untested.
   - **m2.** tool_run's restore of the mask is removed: a TIMEOUT, not an assertion. The harness says so.
   - **l1.** `bad = []` for the V1 tool-version comparison, uncaught. Nothing holds that the version pin fails a wrong tool.
   - **b2.** No `realpath` on the found programs, uncaught.
   - **c2.** Rule 10's default edge always read from the file, uncaught.
   - **r1.** An escaped name `\real` refused, uncaught. This is cosmetic: rule 5 refuses escapes anyway.
   - **r2.** `real$x` refused, uncaught. This is cosmetic: `$x` is refused.
   - **j2.** A trailing space after a `Q` line refused, uncaught.
   - Caught as expected: m1, s4, w1, w2, w3, g2, j1, c1, b1.

7. **The harness's own tests miss five of my twelve breaks of `mutate.py` and `outcomes.py`.**
   - H2: an errored subTest after a failed one marks the parent error.
   - H4: the time limit is `min`, not `max`.
   - H7: `text.count(old) < 1`, so a text occurring twice is applied.
   - H10: a skipped test counts as passed.
   - H12: the baseline run is given a 1 s limit.
   - H1, H3, H5, H6, H8, H9 and H11 were caught, each by named tests. For H1 that is `test_outcomes_marks_a_test_by_its_subtests`.

8. **Small, stated nowhere I read:**
   - A tool starts with SIGINT and SIGQUIT at their default. A launcher that ignored them (`SigIgn` 0x1001006 in the driver under env/run) does not pass that on. The tool's `SigIgn` was 0000000000000000 in both modes. README 963ff says only that the gate catches them.
   - `judge_synced_stays` ignores, and does not refuse, a monitor line of the forms `q ...`, `Q\t...`, ` Q ...` and a bare `Q`. Only a line that starts `Q ` and does not match is refused.
   - A JSON key given twice is read as the last. A 5000-digit integer ends in `FAIL G0 ... ValueError`, not in C2. Both are FAIL lines, with no traceback.
   - SIGSTOP, SIGTSTP, SIGTTIN and SIGTTOU stop the gate with no verdict until a SIGCONT. They are in the "left" list of `caught_signals`. I found README 960 says nothing of them.

## Answer to point 6

Under `python3 -I -B`, or as `gates/run` starts it, no file a parcel can write became code of the gate's process. I saw none loaded from `rtl/gate`, the tree's top or the working directory. That held in three runs, with 0 names asked of the import system after the first tool process and 0 asked and never loaded.

Two ways stay open, both latent:
- A zip file, or a name Python's directories lack, on a relative `sys.path` entry that is not a directory. This is shown at finding 3 with `PYTHONPATH` and `-P`, and with the image's own relative entry.
- What Python loads before the gate's first line (`sitecustomize`), which the README states.

## Limits table

The "quote" column holds the README's own words at the line named.

| # | Limit (from the code) | Ended | README line and words |
|---|---|---|---|
| 1 | SIGKILL leaves a tool's group | stated | 169: "A gate killed outright (SIGKILL, which no process can catch) kills nothing". Measured: 3 of 3 tool processes left, rc -9. |
| 2 | SIGSEGV, SIGBUS, SIGILL, SIGFPE leave a group | stated | 171–173: "The same holds for SIGSEGV, SIGBUS, SIGILL and SIGFPE ... leaves a running tool's group running". Measured, each rc negative, group left. |
| 3 | SIGSTOP, SIGTSTP, SIGTTIN, SIGTTOU hold the gate with no verdict | a finding (8) | The README names the signals the gate leaves only at 960, 171 and 173. |
| 4 | A signal before the handlers are set | stated | 972–975: "From Python's start until `run` sets its handlers ... one at its default ends the gate then ... one ignored at the start ... is lost". |
| 5 | A second signal is dropped | stated | 976: "A second, while the first is handled, or one after the gate's work is done, does nothing". Measured: 15 pairs, first signal taken. |
| 6 | A process that leaves the group escapes | stated | 160: "A process that leaves its group escapes the gate's kill." |
| 7 | A group alive after 10 s is left in silence | stated | 174: "A group that has not ended 10 s after its kill is left". |
| 8 | Off Linux there is no wait | stated | 176: "Off Linux there is no wait: the wait reads `/proc`". |
| 9 | The whole run has no limit | stated, figure wrong | 182: "The whole run has no limit of its own." The 117,600 s is wrong (finding 4). |
| 10 | G3 does not stop a relative zip file | a finding (3) | 209–210 says "a relative one". |
| 11 | Python's own start (`sitecustomize`) is before the gate | stated | 214–216: "what Python loads before the gate's first line ... `sitecustomize`". |
| 12 | The `yosys` wrapper and `yosys-config` start `bash` by PATH | stated | 221–223: "`/foss/tools/bin/yosys` is a bash script ... `yosys-config` starts `bash` through `/usr/bin/env`". |
| 13 | A `-V` or `--datdir` tool can stall until `compile_s` | stated | 1022: "The version checks have a limit ... run under `compile_s`". |
| 14 | A JSON key twice is read as the last | a finding (8) | none |
| 15 | Stimulus settings are not held to a figure | stated | 1020: "Not held to a figure: the stimulus choices (`seed`, `stream_symbols`, `prbs`, `alignment` ..." |
| 16 | The settings test holds only the tree's own file | stated | 1016–1017: "in the tree's own `authority.json` only: at run time a setting is held to the ends above". |
| 17 | A tool does not inherit an ignored INT or QUIT | a finding (8) | none |
| 18 | The tool-version pin is held by no test | a finding (6, l1) | none |
| 19 | `\real` and `real$x` are never exercised | a finding (6) | none, cosmetic |
| 20 | Real-time signal names above RTMIN in the FAIL line | a finding (6, s2) | none |
| 21 | `Signalled` caught by an `except Exception` somewhere | a finding (6, s1) | none |
| 22 | A tool that traps TERM and the SIGKILL of `end_group` | a finding (6, s3) | none |
| 23 | L3 sees printed lines only | stated | 142: "L3 sees a difference between the tools only where it changes a printed line on the gate's vectors." |
| 24 | x and z are never given to the sweeps | stated | 152: "The encoder and decoder sweeps never give an x or z input." |
| 25 | One clock and one reset | stated | 154: "One clock and one reset." |
| 26 | The harness kills only its own group, not the tools' own sessions | a finding (not shown by a run) | none |
| 27 | A parcel's merge request may not change `rtl/gate/` | stated | 212–214: "a parcel's merge request may not change or add a file under `rtl/gate/`, and the registry's hash of the gate is what holds that". |
| 28 | An x in a monitor line's synced field counts as a fall | stated (by P2) | 228–230: "Before synced first rises, P2 takes any value ... An x or z there fails L3". |

**Before and after.** I compared section 4's 17 bullets of `before\README.md` with `tree\README.md` by a Python script: all 17 are found again. This is the same prefix, so the check is at the bullet's own grain.

**Lines the writer's report cites.** I opened them in `tree\` and quoted the words. Where they hold, each is in the table above or below.

| Line | What I found there | Holds? |
|---|---|---|
| 160, 169–173 | "A process that leaves its group escapes the gate's kill." / "A gate killed outright (SIGKILL ...) kills nothing" | yes |
| 174 | "A group that has not ended 10 s after its kill is left" | yes |
| 176–178 | "Off Linux there is no wait" | yes |
| 182 | "The whole run has no limit of its own." | yes (figure at 186 wrong) |
| 214–219 | "Not covered: what Python loads before the gate's first line ... `sitecustomize`" | yes |
| 221–227 | "Not the gate's to close ... `/foss/tools/bin/yosys` is a bash script" | yes |
| 972–978 | "A signal before the gate catches it" / "One signal is taken" | yes |
| 1007 | "`min` and `max` whole numbers from -2^63 to 2^63-1" | **no**: the code is 2^63 |
| 1016–1017 | "in the tree's own `authority.json` only" | yes |
| 1020 | "Not held to a figure: the stimulus choices" | yes |
| 879–882 | 46 of 50, the four not caught | not redone |

I also quoted these WD9 rows:

| WD9 row | README line | Words found |
|---|---|---|
| 17, 18 | 371–372 | "for a literal of x, z or ? digits its digits' bits count ... a decimal none" |
| 19 | 133 | "(the rows side by side, a packed sized literal, concatenations," |
| 20 | 400 | "in a parameter, an expression or a delay (`#1.5`)" |
| 21 | 387 | "the words `real`, `realtime` and `shortreal` (`check.real_declarations`" |
| 22 | 399 | "`` `timescale 1ns/1ps `` (no point, no exponent)" |
| 23 | 717 | "P2 holds it in the error-free run only" |
| 24 | 228 | "Before synced first rises, P2 takes any value" |
| 25 | 232 | "Rule 11 compares names exactly" |
| 26 | 898 | "`spec/targets.json` or its `pass_lines` that is not an object stops it by name too" |
| 28 | 195–196 | "the test fakes every tool after the hook is set" |
| 29 | 1220 | "A reader cannot rely on the words after the check name being the tool's" |
| 31 | 542 | "The manifest's hash and size." |
| 32 | 563 | "from a fixed seed" |
| 34 | 1226 | "the same as their kept runs under `gates/run`'s `steady()`" |

I did not redo WD9's other rows (1, 2, 3–8, 9–16, 27, 30, 33) beyond the lines quoted in the tables above.

## The nine common points and the points of the brief

1. **A figure that is not finite.** Through `load_settings` and the CLI, each setting at NaN, Infinity, `-0.0`, `1.0`, `true`, null, a string, a list, a dict, `1e3` and `1e400` ended in the gate's own C2 line ("is NaN, not a whole number"). I saw no pass and no traceback, and I counted 249 REFUSED lines. Pass lines gave P0 with NaN, Infinity and `1.0`. The only deviation is the 5000-digit integer, a G0 line (finding 8). Finding 1 is the one value that gets through.
2. **Where the values live.** The limits, the edge and the ranges are in `authority.json`, with `why`. The code refuses a file without them. The kept range is the 2^63 error of finding 1. One wrong-kind-right-value case, the unknown key, is refused. `most_s` of 2147483 is taken and 2147484 refused, which is `WAIT_MOST_S`. The `authority.json` `why` figures 86400 = 96 x 900 and 86400 / 79.7 = 1084 hold.
3. **Lines read whole.** Every key of `pass_lines.D` and `rests_on` absent, of the wrong kind, or unknown ends in P0 by name. A list or null for `pass_lines.D` gives P0 lines, and so does a list for the whole file. There was no crash.
4. **Kept runs.**
   - `gates/run --hash` gave D 7b8c94da79f7cca4069421e1d21a23db7bbdc00541d64189fdc9f8f525d59886 and `pass_lines` 55068ad5ce66ea8b2b7e4490cc01de6b010431f398cdbe0c59ea85fc9a9ccfca. Both equal the registry.
   - The registry's only change from `before\` is that gate hash. The round adds or changes no control, and there are 25 controls.
   - I ran `pass_stub` (rc 0, 76 lines, equal under `steady()`, 370 s at load 11.6), `fail_synced_falls` (rc 1, 76 lines, equal, 357 s) and `fail_reads_table` (rc 1, 75 lines, equal, 119 s).
   - The stubs named by no control are `fail_rewrites_files`, `pass_subblock_dec`, `report_concat_copy`, `report_packed_copy` and `report_rows_without_flag`. This is unchanged from before and is stated at 810ff.
5. **Children.** The gate starts only the tools. The `__pycache__` search found none after the tests, `outcomes.py`, the harness and the probes. I read the registered Python children with `-I -B`.
6. **Can the tests fail.**
   - The suite ran twice at 35 s each, 290 tests, the same names in the same order, OK. The only noise is a `ResourceWarning` ("subprocess still running") from the between-start-and-record test.
   - The harness ran 10 tests, OK.
   - The round's own breaks: 16 of 16 caught by an assertion, by named tests, which is what the writer reports.
   - My own breaks: 14 uncaught (findings 2 and 6, and 5 of the 12 harness breaks).
7. **An error the gate does not expect.** Empty, truncated, or NUL-bearing `authority.json` gives `FAIL G0 ... JSONDecodeError`. A tool that does not exist gives `FileNotFoundError` from `tool_run`, with the mask clear afterwards.
8. **Is the text true.** The figures table below, and findings 1, 3, 4 and 5.
9. **What the parcel's process can reach.** See the answer to point 6 and findings 2 and 3. In-flight signals: all 47 members of `CAUGHT` were sent in two modes, with INT and QUIT at default and ignored at the gate's start. That is 94 trials. Each ended with `128 + n`, one `FAIL G2` line naming the signal, last line `GATE D: NOT PASSED`, and none of the 3 recorded tool processes left. This includes the real-time signals, which the writer holds only by membership. `gates/run` reads exit 2 with a G3 line as "reached no verdict" (run_one 1173–1180), and exit 143 with the verdict line as "not passed".

**Point 1 of my brief, signals.**
- All 47 members of `CAUGHT` were sent, as above.
- A tool starts with no caught signal blocked (`SigBlk` 0 in the tool and in its child).
- Race probe, 300 trials: the fixed gate left 0 marked processes and the hold-off removed left 11 of 300 (3.7%). The writer reports 0 of 1000 and 52 of 1000.
- The mask after nine non-test paths (no tool, no cwd, a timeout, a zero timeout, a negative timeout, too large a timeout, an empty command, a NUL byte, and `Popen` raising) was always the starting mask. A USR2 held before `tool_run` is held after. A failing `_tool_signals` in the child raised `SubprocessError` with the mask clear. A signal inside `Popen` ended the tool and left the mask clear.
- Second signals (TERM then TERM, TERM then INT, INT then TERM, HUP-QUIT-USR1, with `end_group` made slow) took the first signal each time. TERM then KILL left the group (stated).
- The four faults and SIGKILL leave the group (stated).

## Tables

### Functions probed

| Function | Inputs tried |
|---|---|
| `_whole` / `load_settings` | each of 12 settings at -1, 0, 1, 2, `most-1`, `most`, `most+1`, `WAIT_MOST_S` and ±1, 2^31, 10^20, 2^63-2, 2^63-1, 2^63, 2^63+1, 10^30, True, False, 1.0, 5.0, NaN, Infinity, -0.0, None, "5", [5], {} |
| `load_settings` | unknown key in each block and at the top, `why` blank, whitespace, absent, a number, None, a text, `min` = `max`, `min` = `max` + 1, blocks null, absent, list or text, `gate_choices` absent, the file a list, an empty dict |
| `check_pass_lines` | each of six lines at `lo-1`, `lo`, `hi`, `hi+1`, bool, 1.0, NaN, Infinity, None, text, list, 2^63, 10^30, absent; `rests_on` per line blank, number, absent, unknown key, list, absent; `pass_lines.D` list, null, absent; `pass_lines` absent; targets None and [] |
| `judge_synced_stays` | 16 monitor forms (good, CRLF, extra and fewer fields, lower case, tab, two spaces, bare `Q`, leading and trailing spaces, non-number, x, negative, long junk, a Unicode digit, form feed) |
| `real_declarations` | 49 texts in the variable, parameter, localparam, port, function return, task argument and function argument positions, in upper and mixed case, after a backslash, a dot, a backtick, `'` and `#`, in names, comments, strings, start and end of text, empty text and `$real` |
| `real_declarations` through N1 | 18 files |
| G3 | `-I -B`, no `-I`, `PYTHONPATH` set to a link to `rtl/gate`, to `rtl/gate` spelled with `..`, to a link to the tree top, to the tree top, to a trailing-slash path, to an empty entry, to a relative missing directory, to a relative zip, to `.`, to a sibling directory; and a relative-entry name as a directory, a zip file, a plain file, and a link |
| `tool_run`, `_on_signal`, `end_group`, `cli` | the paths above; `_group_running` read, not run at a bad pgid |

### Tests read (cases beside the code's rule)

| Test | Code's rule | Cases (written out) | No case for |
|---|---|---|---|
| `test_d10_each_setting_at_its_ends` | `_whole` least..most, each setting | per limit: 1, `most_s`, 0, `most_s+1`; `most_s` 1, WAIT, 0, WAIT+1, 10^20; `max_bits` 1, `most_bits`, 0, +1, 10^6; `most_bits` 1, WHOLE_MOST, 0, WHOLE_MOST+1; per range: min least, max greatest, min = max, min least-1, max least-1, max greatest+1, min greatest+1, min = max+1 | the real top 2^63-1 (the test uses the constant, finding 1); a bool, float, NaN or null (in Round9's test); `most_bits` below `max_bits` |
| `test_d10_keys_blocks_and_reasons_refused_by_name` | `_known`, `_why`, `_block` | an unknown key, a list, a string in each of 3 blocks; `why` absent, blank or a number in 2 blocks; `most_s` and `most_bits` absent; per range a list, a string and an unknown key | `why` of a range (Round9's test), null blocks |
| `test_d10_a_monitor_line_of_another_form_is_refused` | `_Q_LINE` | a field more, a field less, a field more later | trailing space, tab, `q`, a leading space, `Q` alone |
| `test_g10_a_module_planted_by_a_parcel_is_not_loaded` | G3: `""`, `.`, relative existing directory, absolute inside the tree | 3 starts x 3 places x 10 names, plus a loop over relative entries of the test's own cwd | the loop is empty (finding 2); empty, `.`, link, spelling, zip: none |
| `test_c10_rule_12_every_row_of_the_readme_table` | README rows | 18 taken, 6 not taken, a comment, 4 scans | every row has a case; a `localparam P = 1.5` without underscores has none (the scan case uses `1.0_5`) |
| `test_c10_rule_10_...exact_edge` | rule 10's edge | b, B, o, O, h, H with 31/32 at the edge, X and Z, d | none |
| `test_a10_a_signal_to_the_gate_ends_the_tool_it_started` | every member of `CAUGHT` | TERM, INT, HUP, QUIT, USR1, USR2, ALRM, RTMIN, QUIT with INT/QUIT ignored, TERM then INT | the other 39 (membership only, writer says), the RT names (s2), a tool that traps TERM (s3) |
| `test_a10_the_signals_the_gate_catches` | `caught_signals` | 18 named caught, 15 named left, RT range | none |
| `test_b10_every_tool_has_a_limit...` | the programs found once | four programs, three tool calls, `timeout` per call | the version comparison (l1), `realpath` (b2) |
| `test_d10_authority_json_is_read_once` | `load_settings` | gate_choices absent, a list, `auth` a list | none |
| `harness_tests.py` (10 tests) | the six outcomes | caught, hangs, dies, text absent, only errors, vanishes, no change, subTests, baseline fails, baseline dies | H2, H4, H7, H10, H12 (finding 7) |

### Figures

| Where | Figure | Source | Value redone |
|---|---|---|---|
| README 52, 1003 | 86,400 | `authority.json` `most_s` | 86,400 |
| README 1001 | 2,147,483 | `(2**31-1)//1000` | 2,147,483; `WAIT_MOST_S` printed 2147483 |
| README 1005 | 31 | `authority.json` `most_bits` | 31 |
| README 1007, 1010 | 2^63-1 | `check.py:92` | 2^63 (finding 1) |
| README 186 | 117,600 s, about 33 h | 89 x 300 + 101 x 900 | 117,600 (32.7 h) as arithmetic, but 118,500 s (32.9 h) with the version checks (finding 4) |
| README 189 | 16,800 s, 4.7 h | 5 x 300 + 17 x 900 | 16,800 (4.67 h) |
| README 186 | 17 runs of Yosys | `configs` (check.py 1011–1013): 2 + 3 widths + 12 | 17 (assumes 3 widths and 2 orders) |
| README 204, 1213 | 1241 characters | 41 + 1200 | not re-measured |
| README 235, 826 | 219 breaks | `len(MUTATIONS)`; by file 55+3+5+145+1+9+1 | 219 |
| README 824, 829 | 290 tests | `Ran 290 tests` in two runs | 290, 290 |
| README 830, 879, 1254 | 1421 ids | `outcomes.py`; `mutate.py` baseline | 1420 (finding 5) |
| README 1236–1242 | 805 + 147 + 48 = 1000; 26 + 22 = 48 | arithmetic | 1000; 48 |
| README 1242 and report | 52 of 1000 with the hold-off removed | writer's run | my run: 11 of 300 |
| README 408 | 16, 32 and 48 bits | `real_forms.py` CTX | 16, 32, 48 (in the table at 408) |
| `authority.json` most_why | 96 times 900; over 1000 times 79.7 s | 86,400 / 900; 86,400 / 79.7 | 96; 1,084 |
| README 1022 | 0.013, 0.017, 0.005 s | writer's probe | not redone |
| README 879 | 46 of 50 | writer's run | not redone; my 16 of 16 |

## What I did not check

- The whole 219-break run, and 24 of the round's 40 breaks. I ran 16 of the 40.
- `SIGSTOP`'s run-time effect beyond the stop and `SIGCONT` I did run.
- A signal landing inside `shutil.rmtree` in `run`'s `finally` (code reading only: `Signalled` is a `BaseException`, so the temp directory would be left).
- Off-Linux behaviour.
- PLAN section 12's rows for D, and the `rests_on` words beyond reading them.
- The count of 42 simulations per run.
- The `-v` run found no name asked of the relative entry, but that proves nothing alone. The import logger is the evidence for the "none today" claim.
