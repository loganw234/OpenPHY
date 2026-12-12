Saved by the lead from GD9's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GD9 is the ninth
round of gate D (the digital gate, rtl/gate/), by the gate's writer, after the verifier WD8. Its claims are claims
until a verifier has read them. Its last section, "For the lead only", answers the lead's question about
particular findings of the last verifier and is cut from any copy given to a verifier. The report's "&gt;",
"&lt;" and "&amp;" are as the message carried them.
# GD9 report: gate D, ninth round

**Commit:** `d2c7000bdca4d525ed32b9c74f348a20e538a748` on branch `gate-D4`. `seam-5` (c3bd7db) was merged first, as a fast-forward. Nothing was pushed.

**Gate hash** from `gates/run --hash`, taken after the commit: D `a8e4a59dbeb4b6a4a84313f8da46ef6f7d1249900d1cfeff34b9778fae8c2f7e`. `git status` is clean.

**Where things are:**
- Ledger entry: `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GD4.md`, headed `2026-12-10 21:34:38 -0700`.
- TimeSheet bookings B1167 and B1181: both released, the last at 21:34:35.

**Outcome:**
- All of A to G is done.
- Tests: 270 tests, 1162 ids, run twice; both OK, and the two runs give the same 270 names.
- Break run: 179 of 179 caught.
- No kept run changed.

## Limits: my list, and where each ended

My list was written before I reread the README's own limits. Each entry gives the README line of this commit and its words, quoted.

| # | Limit (WD8's number) | Where it ended |
|---|---|---|
| 1 | L3 sees a tool difference only on a printed line (L8) | stated, 142: "**L3 sees a difference between the tools only where it changes a printed line on the gate's vectors.**" |
| 2 | One counted width-table row still differs (L6) | stated, 144–146: "The width table names the one expression N1 lets through where Icarus … and Yosys's netlist still differ" |
| 3 | Copies of the table in forms N1 does not count; arithmetic of small literals (L1, L21) | stated, 133: "A copy of the table in a form N1 does not count (… concatenations, arithmetic, plain decimals …)"; and 146: "`(('h0_0000_0001 << 32) != 0)`: 0 in Icarus, 1 in Yosys" |
| 4 | Another synthesis tool, timing, analog (L9) | stated, 137: "A difference between Yosys and another synthesis tool; timing; anything analog." |
| 5 | A slow correct design fails; compile and Yosys limits (L11) | stated, 138: "it fails L3 whether or not it is correct"; and 140: "**The compile limit.**" |
| 6 | The cell models carry unknowns further than the source | stated, 147: "**The cell models carry an unknown further than the source does.**" |
| 7 | The sweeps never give an x or z input | stated, 152: "**The encoder and decoder sweeps never give an x or z input.**" |
| 8 | One clock and one reset | stated, 154: "**One clock and one reset.**" |
| 9 | A netlist of sources N1 refuses is not simulated (L10) | stated, 158: "A netlist of sources N1 refuses: it is not simulated" |
| 10 | Outputs not judged (L18) | stated, 221: "**This holds for an output whose value is not judged too**" |
| 11 | `synced` judged in the error-free run only (L15) | stated, 670: "P2 holds it in the error-free run only" |
| 12 | Before `synced` rises, any value passes P2 (L16) | sentence added, 196: "**Before synced first rises, P2 takes any value** … An x or z there fails L3 instead" |
| 13 | Rule 11: exact names; other name clashes (L17) | sentence added, 200: "**Rule 11 compares names exactly** … No other clash of names was found." |
| 14 | A process outliving the gate; the gate killed outright (WD8's new item) | sentence added, 160: "**A process that leaves its group escapes the gate's kill.** … A gate killed outright (SIGKILL …) kills nothing" |
| 15 | The whole run's bound | sentence added, 173: "**The whole run has no limit of its own.** … 117,600 s, about 33 hours." |
| 16 | What the parcel's sources can reach | sentence added, 183: "**What the parcel's sources can reach.** No module is imported after the gate's first process" |
| 17 | The breaks are the harness's own (L23) | sentence added, 203: "**The breaks are the harness's own.**" |
| 18 | Eight scenarios (L24) | sentence added, 205: "**Eight scenarios.** P runs the error-free run and the seven of P3" |
| 19 | Fixed seeds (L20) | stated, 516: "from a fixed seed" |
| 20 | Rule 10 measured on 36 literals; sized literals not looked at (L5) | stated, 329: "image on 36 literals"; and 342: "Rule 10 does not look at sized literals" |
| 21 | Reals (L4) | sentence added, 347: "**N1's rule 12 refuses every real literal** as the scan reads one", with a table of what is and is not taken for a real |
| 22 | Settings held to their reasons; stimulus choices are not (L13) | sentence added, 909: "Not held so: the stimulus choices (`seed`, `stream_symbols`, `prbs`, `alignment` and the rest)" |
| 23 | The version checks have no limit (mine) | sentence added, 911: "**The version checks have no limit.**" |
| 24 | Flag chosen after the results were seen (L7) | stated, 376: "the choice was made after the results were seen" |
| 25 | Stub mode rows can be forged | stated, 881–882: "In stub mode (the lead's stubs only) the rows can be forged" |
| 26 | `dout` before `aligned` | stated, 674: "`dout` before `aligned` is 1 is not judged by A1 to A3" |
| 27 | How far `dout` lags | stated, 673: "How many words `dout` of the aligner lags the line" |
| 28 | Stub mode is for stubs only (L19) | stated, 23: "`--stub` is for the lead's stubs only" |
| — | T8's 256, 12 and 2 (L14) | stated, 497: "The plan: 256 data and 12 control symbols" |
| — | Three widths, two orders (L22) | stated, 508 (the L2 row): "17 configurations" |
| — | Rule 10's edge set in the code (L2) | mended; sentence 338: "The edge, 31 bits, is `authority.json` `gate_choices.rule_10.max_bits`" |
| — | Octal unknown digits (L3) | mended; sentence 336: "a binary digit one bit, an octal three, a hex four, a decimal none" |
| — | Limit values not checked; an absent limit (L11b, L12) | mended; sentence 899: "**Settings.**" |
| — | Whose choice the ranges are (L13) | mended; sentence 835: "the ranges are the gate-writer's choice of round 8, assumed, the lead's and the owner's to overrule" |

## A. Nothing the gate starts outlives it: done

**How.**
- `check.tool_run` (check.py 207) starts every process in a session of its own. That now includes the version checks and `yosys-config`, which the brief's list of lines did not name.
- It records the group's id in `STARTED` and `_LIVE`.
- At the limit, and on any exception, it kills the whole group (`end_group`, 187) and waits until none of it runs.
- When a tool ends normally, `end_group` also kills whatever the tool left in its group.
- `run` installs handlers for SIGTERM, SIGINT and SIGHUP (`_on_signal` ends every live group, then exits with 128 plus the signal's number). Its `finally` calls `end_all_groups()`.

**Does `close_process()` change anything for killing children?** No. `PR_SET_DUMPABLE` governs `/proc/<gate>` and a debugger's attach. Signalling processes needs only the same user, and a child's own setting is reset when it starts its program. This is stated in the README.

**Tests, each with the break it catches** (all in `Round9`):
- `test_a_hung_tool_leaves_no_process_of_its_group`. Iverilog and Yosys run on a source with an endless constant function, with limits of 1 s set through `mock.patch.dict(C.LIMITS)`. The test records each group's id when the process starts, then reads `/proc` itself.
  - Catches "at a limit only the tool's own process is killed" (`os.killpg` changed to `os.kill`).
  - Catches "a tool is not started in a group of its own".
- `test_what_a_tool_leaves_in_its_group_is_ended_when_it_ends`: catches "what a tool left running … is not killed".
- `test_a_signal_ends_every_live_group`: catches "a caught signal ends no group".
- `test_run_ends_the_groups_on_every_way_out` (a verdict, a refusal, a crash; and the handlers installed): catches "run's way out does not end the live groups" and "the signals are not caught".

**Should this be a control?** No. At the real limits, a source that hangs the compiler holds the gate for hours. The tests run the gate's own function on the real tools.

**A.3, measured** (`groups.py` probe, 18:46, aibox load 12.6–13.7):
- iverilog on a hanging source runs `sh` and `ivl`, both in its group.
- Yosys and vvp each run as a single process.
- After `killpg`, nothing of any group was left.
- `objdump -T`: iverilog imports `system`; yosys-abc imports `fork`, `execvp`, `popen` and `system`; vvp imports none of these. None of the four imports `setsid`, `setpgid`, `setpgrp` or `daemon`. objdump refused the `yosys` binary, so Yosys itself was not read this way.

**A.4, the whole run's bound, counted and not run:**
- Worst case: 89 compiles × 300 s plus 101 Yosys runs and simulations × 900 s = 117,600 s, about 33 hours.
- A source that hangs both tools: 5 × 300 s plus 17 × 900 s = 4.7 hours for L1 and L2.
- WD8 counted six Yosys runs; L2 has 17 configurations.
- My choice: **no limit on the whole run**. One would make a slow but correct parcel's verdict depend on the machine's load, and would fail it without naming a step.

## B. Settings read whole: done

**B.1.**
- `load_settings` (check.py 81) runs in `main`, inside `run`'s guard. The import-time read is gone.
- It checks the three limits (whole numbers, at least 1), `rule_10.max_bits`, and each of the six ranges (`min` and `max` whole numbers, `min` not above `max`, `why` not blank).
- A bad setting prints one line, `FAIL   C2 … , so the gate cannot judge: it stops`, then the verdict.
- Tests:
  - `test_a_bad_setting_is_refused_by_name` (66 cases). It catches: a limit of 0 or less accepted; `true` read as 1; `min` above `max` accepted; a range with no reason accepted.
  - `test_c2_stops_the_gate_on_a_bad_setting`, through `run()`. It catches WD8's W10, with C2 taken out.

**B.2.** The edge is now `gate_choices.rule_10` (`max_bits` 31, with `standing`, `decided` and `why`). `test_rule_10_s_edge_is_read_from_authority_json` catches "edge typed in the code". The round-8 break "rule 10 from 2^32" now edits `authority.json` and is still caught.

**B.3.** `pass_line_ranges.decided` is added. The README sentence at 835 says whose choice the ranges are.

**B.4.** `test_the_settings_are_held_to_the_figures_their_reasons_give` holds 16 settings to the figure their own reason gives: 3 limits, 6 maxima, 6 minima and the edge. It catches WD8's W6 (`codes` max 2048) and W7 (`prbs_sync_words` max 16) by its own assertion.

## C. Rule 10 and reals: done

**C.1.** `test_rule_10_counts_unknown_digits_in_every_base` (44 cases) catches WD8's W1 (octal digit counted as 0 bits) and W2 (binary digit counted as 0 bits). A third break, hex counted as 1 bit, is also caught.

**C.2, measured first** (`tests/real_forms.py`, kept as `controls/real_forms.txt`; 18:46 and again 18:59, aibox load about 13). 14 forms, 5 contexts:

| Context | Result |
|---|---|
| Assignment to 16, 32 and 48 bits | Both tools agree, rounding half away from zero (0.5→1, 2.5→3); Yosys warns |
| Parameter | Both tools agree |
| Comparison and sum | Yosys stops with an internal error on all 14 forms |
| Delay | Yosys drops it; Icarus waits it out |

No measured use needs a real: no stub holds one. Rule 12 (check.py 671–675) refuses every real literal. The README table at 347 says what the pattern takes and what it does not.
- Tests: `test_rule_12_refuses_a_real` and `test_no_stub_holds_a_real`.
- Breaks caught: rule 12 taken out; exponent-only reals allowed.
- The older test `SourceScan.test_a_pasted_data_column_fails_in_the_ten_bit_forms_and_only_there` now expects its two real forms to fail, by rule 12 alone. Before, it expected them to pass.

## D. Round 8's code at its edges: done

Each break below is in the harness and was caught in the final run:

| WD8 break | Test that catches it |
|---|---|
| W1, W2 | C.1 above |
| W5 (one below the least, one above the greatest) | `test_w5_each_pass_line_at_its_bounds` |
| W8 (P2 over the first 200 cycles only) | `test_w8_w14_h10_synced_over_the_whole_run` |
| W9 (rule 11 reads the first module only) | `test_w9_rule_11_reads_every_module_of_a_file` |
| W10 | `test_c2_stops_the_gate_on_a_bad_setting` |
| W11 (not-an-object guard) | `test_w11_pass_lines_that_are_not_an_object` |
| W14 (z after the rise) | `test_w8_w14_h10_synced_over_the_whole_run` |

- **H10: mended.** `judge_synced_stays` (gatelib.py) refuses a cycle given twice or out of order. Two breaks, both caught.
- **L16: stated.** L3's `compare_runs` refuses an x before the rise. `test_l16_an_x_before_synced_rises_fails_l3` catches the break "L3 does not see x".
- **Should a control fall late too?** Not needed: the 300-cycle unit case holds it.

**Tables: each test's cases beside the code's own list or rule**

| Test | Cases | The code's list or rule |
|---|---|---|
| W5 bounds | 6 ranges × (min−1, min, max, max+1) | `ranges[n]["min"] <= held <= ranges[n]["max"]` for the 6 `PASS_LINES` |
| rule 10 unknown digits | b, o, h, d × {x, z, ?} at 31/32, 30/33, 28/32 bits and 0 bits; signed forms; 11 mixed | bits = digits × {b:1, o:3, h:4, d:0}, refused above `max_bits` |
| rule 12 | 14 reals in a parameter, 1 delay, 6 non-reals, 1 helper | `LITERAL`'s `real` part, on comment-stripped text |
| settings | 3 limits × 8 kinds, rule 10 ×3, 6 ranges × 7, 4 blocks absent | `_whole` (bool, not an int, below the least), `_block`, `min` ≤ `max`, `why` |
| synced | late fall (250), last cycle (300), z and x after the rise, x before it, a duplicate, out of order | `range(rose, nlong + 1)`, value ≠ "1", duplicate and order checks |
| W9 | 6 names, each as a second module in a file | every match of `MODULE_DECL` |
| W11 | list, string, int, None | `not isinstance(held, dict)` |
| pasted column (changed) | 2 real forms now expected to FAIL, by rule 12 only | rule 12 |

## E. What the parcel's sources can reach: done

**E.1.** `test_no_import_after_the_first_process` runs the gate in a child process with an audit hook, in stub mode, parcel mode and on the limit path. Tools are faked after the hook is set.
- Catches "a module imported after the first process".
- Catches "escape codec loaded at first use": `esc()`'s `unicode_escape` would otherwise be imported late. It is now loaded at import (check.py 34).

**E.2.** Stated in the README at 183, with what it rests on (rules 2 to 8; `sys.path`, beginning with `rtl/gate`) and what it does not cover.

**E.3, measured** (18:59, load about 13). A stub reading an undeclared name of 1241 characters:
- 23 lines, every one beginning with the gate's own mark.
- The name appears on the L1 line only, cut at 700 characters plus `...`.
- No process was left.
- What a reader may rely on: every line begins with the gate's mark; a tool's words never begin a line. A reader cannot rely on the words after the check name being the tool's rather than the parcel's.

## F. Text: done

- The `fail_synced_falls` quote now gives each configuration's first-rise cycle: "1, 4, 1, 2, 1 and 1". `test_the_readme_quotes_fail_synced_falls_as_it_runs` reads the kept run.
- WD8's unstated limits are stated: see the limits table above.
- `test_the_limits_round_9_states` catches the three README-removal breaks.
- **925 against 926:** round 8's tree (f55b28f), exported and run in the image this round, gives **926 ids, all passing**. 926 was right for this tree. The tree now has 1162.

## G. Kept runs: done

No printed line changed. Two kept runs were run fresh on this tree (direct `check.py`, not through the registry) and compared under `steady()`:

| Control | Time | Result |
|---|---|---|
| `pass_stub` | 19:02–19:08, 379 s | 76 lines, 0 differing, GATE D: PASSED |
| `fail_saturate_unsized` | 18:59–19:02 | 76 lines, 0 differing |

**Registry:** no new or changed control is proposed. `controls/real_forms.txt` is a kept table like `literal_forms.txt`, not a control.

## Runs

All runs were on aibox in the image, through the start gate as GD9, one process at a time. Times are local (aibox logs UTC).

1. **18:46:15–18:47:14** (load 12.6–13.7): group and reals probes.
   - Its `check.py` was sent half-edited, so its injection and count results were not used.
2. **18:57:30–20:11:50** (load 10.6–15.5):
   - Tests twice: `Ran 270 … OK`.
   - Harness: `Ran 6 … OK`.
   - The two counts, `real_forms`, the injection probe and the two controls.
   - Break run: `178 of 179`. One break timed out (the new hang test hung when the compile limit was taken out), and a subTest named by process id made every break look caught. Both were mended.
3. **Started 20:12:55, stopped 20:15 by its own task id** (it still had the process-id subTest). Not used.
4. **20:17:30–21:33:49**:
   - Tests twice: `Ran 270 tests in 23.6s` / `OK`, both runs; the same 270 names.
   - Subset of 9 breaks: `9 of 9 breaks caught`.
   - Break run with `--jobs 1`, 20:23:21–21:33:47 (70 min, load 11.8–13.4): first line `baseline: 1162 tests and subtests pass on the unchanged copy, 0 fail, 0 skipped`, last line `179 of 179 breaks caught`. Kept as `controls/break_run.txt`.

## Where the brief did not fit the code

- Two more tool calls ran with no limit (`yosys-config` and the `-V` version checks). Neither was on the lead's list; both now go through `tool_run`.
- C2 no longer means "limits changed after load", since there is only one read now. It now means a bad setting.
- B.4 asked for "each value under gate_choices". Only the 16 settings whose reasons give a figure are held. The stimulus choices are stated as not held.
- WD8's count of six Yosys runs: L2 has 17.

## Unverified

- A signal that lands between a tool's start and its group being recorded would leave that one group running. Not tested.
- A gate killed outright cannot kill its tools' groups. This is stated as a limit, not mended.
- Whether the stopped run's remote processes ended in aibox's container: WSL's process list at 20:15 showed none, but the container was not looked into.
- E.1's test fakes the tools. Imports with the real tools rest on WD8's round-8 run.
- "No other clash of names" (rule 11) is by reading only.
- The `yosys` binary's imports were not read (objdump refused it).

## For the lead only

The line of my tree that shows each plant absent:
- Octal factor: `rtl/gate/check.py` 611, `bits = value.bit_length() if value is not None else len(digits) * {"b": 1, "o": 3, "h": 4, "d": 0}[b]`.
- Yosys figure: `rtl/gate/README.md` 67, "took 0.1 s and Yosys 79.7 s and 70.0 s (the decoder and the encoder), 11 times room."
- The `dout` sentence: `rtl/gate/README.md` 674, "`dout` before `aligned` is 1 is not judged by A1 to A3".
- The plain decimal at 2^31: `rtl/gate/tests/test_gate.py` 1966, `("2147483648", "FAIL")`.
  - Measured: round 8's tree counts 926 ids in the image, which matches the lead's belief that this case is the whole of 925 against 926.
