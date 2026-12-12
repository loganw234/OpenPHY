Saved by the lead from WD9's last message of 2026-12-10 (saved within minutes of its arrival, at the time
the ledger's entry for it gives), word for word. WD9 is the verifier of gate D (the digital gate,
rtl/gate/) after its ninth round, on a copy of the gate's branch the lead had planted errors in. The key to
the plants is key-WD9.md; the score is in lead.md. The reading was made with the lead's message of 22:19
asking for a table of figures. The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# WD9 report: gate D after round 9

**What I ran.** Two starts on aibox, each through the start gate, one after the other. Nothing ran on the desktop except pure function calls of a second or two (`work\wd9_pure.py` → `work\pure_out.txt`) and file reading.

- **Run 1**, from `work\a`, booked as B1209 (released). Aibox clock 06:08:50 to 06:28:10, load 9.0 to 10.6.
  - `gates/run --hash`.
  - The unit suite twice with `-v`.
  - `harness_tests.py`.
  - Three controls by their registered commands: `pass_stub`, `fail_enc_entry` and `fail_synced_falls`.
  - A `__pycache__` search before and after.
- **Run 2**, from `work\b`, booked as B1213 (released). Aibox clock 06:32:34 to 06:46:15, load 8.0 to 12.2.
  - Signal and process probes on stand-in tools.
  - A race probe of 100 trials.
  - The import audit with the real tools.
  - `real_forms.py` made again.
  - Extra literal forms.
  - 28 breaks: 13 of the harness's and 15 of mine.
  - The end check: 718 PIDs recorded, none running at the end.

## Findings, most serious first

1. **A signal can leave a tool running after the gate exits, and only TERM, INT and HUP end the groups.**
   - **The race.** check.py 213–215 is `Popen(...)`, then `STARTED.append(p.pid)`, then `_LIVE.add(p.pid)`. A signal that lands after the fork and before `_LIVE.add` finds `_LIVE` without the new group. `_on_signal` (229–231) ends nothing for it.
   - **Measured.** I ran 100 trials of a driver that loops `tool_run(..., timeout=0.05)` with the gate's handlers installed, sending SIGTERM at a random 0.05–0.6 s (`probe_race.txt`). In trial 73 the gate exited 143 with a stand-in still running (PID 622, state S). The other 99 left nothing.
   - **Other signals.** SIGUSR1 to the real `check.py --stub` left both stand-in processes running (exit -10). SIGKILL did the same (exit -9), but SIGKILL is stated at README 167–168. SIGQUIT did not end the gate within 40 s. SIGQUIT is probably ignored by inheritance in the container; I did not establish the cause.
   - **Not stated.** README 891 names "SIGTERM, SIGINT and SIGHUP" only, and README 160–168 states only the leaver and SIGKILL. No test sends a signal to `run()`. The writer's report lists the race only under "unverified".
   - **Exit code.** README 891 says the gate "ends with 128 and the signal's number". With SIGTERM followed by SIGINT 2 ms later, the gate died by SIGINT (exit -2). No process was left in that case.
   - **The verdict.** After any caught signal the gate's last line is a report line: no FAIL and no verdict. `gates/run` 1327–1328 therefore reads it as "reached no verdict", a FAIL of D. So the verdict is safe; only the processes left behind are not.
2. **Each setting's own least is refused, against the README.**
   - **The code.** check.py 61, in `_whole`, is `if v <= least`. Limits and `max_bits` are read with least 1, so a value of 1 is refused with the message "is 1: it must be 1 or more" (`pure_out.txt`, for all three limits and for `max_bits`). A range `min` of -2^63 gets "is -9223372036854775808: it must be -9223372036854775808 or more".
   - **The README says otherwise:**
     - 52: "of 1 or more";
     - 900: "whole numbers of seconds, 1 or more";
     - 901: "a whole number, 1 or more";
     - 903: "a value below its least".
   - The docstring at check.py 55 says "of at least `least`".
   - **The tests.** They have cases 0 and -1 only. My break s1 (`v < least`) was caught by nothing.
   - README 893 says the tests make the limits 1 s by mock, which is a value `authority.json` cannot hold.
3. **A row of the writer's limits table cites a sentence that does not exist.** Row 23 cites "sentence added, 911: **The version checks have no limit.**"
   - README 911 is blank. A Python search of the whole README (lines joined, `**` removed) does not find the sentence.
   - The limit itself is real. `tool_run([tools[n], flag])` (check.py 1225) and `tool_run([yosys_config, "--datdir"])` (687) run with `timeout=None`.
   - README 173 says the opposite: "Each step has its limit (section 1)". README 888 says the version checks go through `tool_run` but not that they have no limit.
4. **Reals made by a declaration are not refused by rule 12, and this is not stated.** `localparam real P = 3` and `real v; v = 3;` pass `real_literals` (`extra_forms.txt`). In the image, at the gate's flags:
   - Yosys stops with an internal error on `x > P` and on `x + P`.
   - Yosys gives a syntax error (`TOK_REAL`) on the `real` variable.
   - On `assign a48 = P` with P = 2147483648, Icarus gives `ffff80000000` and the netlist `000080000000` (DIFFER). Rule 10 refuses that literal anyway; with P = 3 the two are the same.

   So, as WD8 found for literals, a declared real is left to L2 and L3. README 347 says "refuses every real literal as the scan reads one", which leaves declared reals out silently.
5. **Breaks that nothing catches (9 of my 15):**
   - o1: `end_group` does not wait;
   - o2: `_group_running` reads `rest[1]`, the parent, not the group;
   - o4: `_LIVE.add` removed, so a signal ends no tool's group;
   - s1: `v < least`;
   - s2: `_block` takes a non-object that is not absent;
   - s3: a range that is not an object is taken;
   - q1: rule 12 misses `1_0.5`;
   - q3: rule 12 misses `1.0_5`;
   - j2: a `Q` line with extra fields is read.

   The README's own table of rule 12 lists `1_0.5` as a real (README 355), yet no test has an underscore case. README 896 says the process-group tests are "each taken out by a break". That holds for the harness's breaks, but the wait and the recording of live groups are held by nothing.
6. **Settings accepted with no word (README 899–905 says the settings are read "whole"):**
   - limits of 10^30 s and `max_bits` 10^6 are accepted;
   - unknown keys in `time_limits_s`, `rule_10` and `pass_line_ranges` are accepted;
   - a missing `why` for the limits and for `rule_10` is accepted;
   - `min == max` is accepted.

   A limit of 10^20 passed to `tool_run` raises `OverflowError: timestamp too large` (`probe_tools.txt`, huge_timeout). So a value C2 accepts crashes the gate at its first timed tool. I did not observe the gate's own line for that.
7. **`load_settings` reads `authority.json` a second time.** When `gate_choices` is absent, or `auth` is not an object, `load_limits(choices=None)` reads the file from disk again (`pure_out.txt`: "auth not a dict: ... has no object rule_10", which names the wrong setting). README 1084–1085 says the limits are read once, with "no second reading to differ".
8. **`check_pass_lines` crashes on input it should name.** When `pass_lines`, or `targets.json` as a whole, is not an object, it raises `AttributeError: 'list' object has no attribute 'get'`, which becomes a G0 line, not a P0 line naming the key (`pure_out.txt`). Common point 3 asks for the gate's own FAIL naming the key.
9. **The text's figures (detail in the Figures table):**
   - README 194 says "a name of 1243 characters"; README 1098 and the arithmetic (41 + 1200) give 1241.
   - README 361 says "assigned to 16, 32 and 64 bits"; `real_forms.py` CTX assigns to a16, a32 and **a48** (the report says 48).
   - The report says `test_a_bad_setting_is_refused_by_name` has 66 cases; I count 72.
   - The report says "14 reals in a parameter"; the test has 13.
   - README 204 says "eight of WD8's"; `mutate.py` holds 11 breaks of 10 W-numbers, plus H10 ×2 and L16 (15 names with "WD8").
10. **The id count is one short again.** My baseline for the 28 breaks counted **1161** ids passing on a fresh copy (`breaks.txt` line 1). README 819 and 1108 and `controls\break_run.txt` line 1 say 1162. This is the same one-short pattern WD8 found (925 against 926). I did not find the cause.
11. **The harness can count a vanished id as caught.**
    - `mutate.py` counts a missing or renamed id as caught (`got.get(t) != "pass"`).
    - Break j3 (`mon_prbs` dropped from `GATE_MODULES`) made 2 subTest ids vanish. Another test also failed by assertion, so j3 is honestly caught; the effect is real but was not decisive here.
    - `outcomes.py` marks a parent test "fail" when a subTest only errored. So "fail" in the harness's output does not mean "by assertion": j1 shows parent "fail" and subTest `KeyError: 6`.
    - `harness_tests.py` (6 tests) has no case for either.

**Confirmed true (run):**
- The suite runs 270 tests twice, all OK (21.7 s and 22.1 s, load about 10.3), with the same 270 names in the same order.
- `harness_tests.py`: 6 OK (4.1 s, load 10.0).
- The gate's own hash, from `gates/run --hash`, matches the registry: D 4827a6f7afd83421a22a9470f772ffcbd84775b18ede2be0c4f07dcd2a69cff2, pass_lines 55068ad5ce66ea8b2b7e4490cc01de6b010431f398cdbe0c59ea85fc9a9ccfca.
- The three controls are identical to their kept runs under `steady()`: 76 lines each, 0 differing lines.
  - `pass_stub`: exit 0, 5 min 57 s, load 10.3–10.6.
  - `fail_enc_entry`: exit 1, 6 min 47 s, load 9.0–10.3.
  - `fail_synced_falls`: exit 1, 5 min 43 s, load 9.8–10.0.
- No `__pycache__` was left after the tests or after all of run 1.
- `real_forms.py` made again is byte-identical to `controls/real_forms.txt` (156 lines).
- The import audit with the **real** tools found no import after the first process, in either mode.
  - "real": 29 processes, rc 1 for a part run (T,N,L,E).
  - "limit" (limits made 1 s): 27 processes, `GATE D: NOT PASSED`.
- TERM, INT and HUP each left nothing, with exits 143, 130 and 129.
- A child that ignores TERM was ended.
- A child holding stdout at a 3 s limit was ended after 3.0 s.
- A 1 s limit was ended after 1.0 s.
- The leaver escaped, as README 160 states.

## Limits: my list (34 items), each with how it ended

| # | Limit | How it ended |
|---|---|---|
| 1 | A process leaving the tool's group is not killed | stated at README 160: "**A process that leaves its group escapes the gate's kill.**" (measured: the leaver was left running) |
| 2 | SIGKILL to the gate leaves every group | stated at 167–168: "A gate killed outright (SIGKILL, which no process can catch) kills nothing" (measured) |
| 3 | A signal between fork and `_LIVE.add` | **a finding** (F1; 1 of 100 trials) |
| 4 | Signals other than TERM, INT and HUP | **a finding** (F1; USR1 measured) |
| 5 | No FAIL or verdict line after a caught signal | **a finding** (minor). 891 says only "after which the gate ends with 128 and the signal's number", and a second signal breaks even that |
| 6 | `end_group` waits at most 10 s, then goes on silently | **a finding** (minor; only the docstring at check.py 188 says it) |
| 7 | Version checks and `yosys-config` have no time limit | **a finding** (F3). 173 says "Each step has its limit" |
| 8 | No limit on the whole run | stated at 173: "**The whole run has no limit of its own.**" |
| 9 | A tool's child holding stdout keeps the gate until the limit | measured: ended at 3.0 s; covered by the limit |
| 10 | Off Linux there is no /proc wait | a finding (trivial; 885 says only "Outside Linux the gate prints that nothing is closed") |
| 11 | `_whole` refuses the bound itself | **a finding** (F2): 52 "of 1 or more", 900, 901 |
| 12 | No upper bound on a setting at run time | partly stated at 907–908: "holds each limit, each range's bounds and rule 10's edge to the figure its own reason gives" (by a test on the tree's file only); **a finding** for the run time (F6, OverflowError) |
| 13 | Unknown keys in the settings | **a finding** (F6) |
| 14 | `why` not read for the limits and `rule_10` | **a finding** (minor; 902 names `why` for the ranges only) |
| 15 | Stimulus settings not read whole | stated at 909–910: "Not held so: the stimulus choices (`seed`, `stream_symbols`, `prbs`, `alignment` and the rest)" |
| 16 | The 16-settings test holds the tree's file only | stated at 907–908 (as 12) |
| 17 | Leading zeros of an x literal count | stated at 336: "for a literal of x, z or ? digits its digits' bits count" (measured: `'h0000_000?` refused, the tools agree) |
| 18 | A decimal x digit counts none | stated at 336–337: "a decimal none" |
| 19 | Concatenations and arithmetic are not evaluated | stated at 133: "A copy of the table in a form N1 does not count (… concatenations, arithmetic, plain decimals …)" |
| 20 | Rule 12 refuses a delay a right parcel may use | stated at 356: "in a parameter, an expression or a delay (`#1.5`)" |
| 21 | Declared reals (`localparam real`, `real v`) | **a finding** (F4) |
| 22 | Forms in `timescale` | stated at 355: "`` `timescale 1ns/1ps `` (no point, no exponent)" |
| 23 | P2 judges stays in scenario 0 only | stated at 670: "P2 holds it in the error-free run only" |
| 24 | Before the rise, any value passes | stated at 196: "**Before synced first rises, P2 takes any value**" |
| 25 | Rule 11 compares names exactly | stated at 200: "**Rule 11 compares names exactly**" (measured: `TB_COMB` passes, a name in a comment passes) |
| 26 | `pass_lines` or targets not an object | **a finding** (F8) |
| 27 | The ranges' minimum of 1 rests on no reason | a finding (minor; 837 gives the figures, no reason for the 1s) |
| 28 | The import test fakes the tools | stated at 186: "the test fakes every tool after the hook is set" (I measured with real tools: no import) |
| 29 | Parcel text inside a FAIL line | stated at 1104–1105: "A reader cannot rely on the words after the check name being the tool's own and not the parcel's" |
| 30 | Stub mode runs at the root | stated at 188–189: "in the gate's temporary directory or, in stub mode, at the root" |
| 31 | The table's manifest is trusted | stated (T1 row; not re-read this round) |
| 32 | Fixed seeds | stated at 516: "from a fixed seed" |
| 33 | L3 sees only printed lines | stated at 142: "**L3 sees a difference between the tools only where it changes a printed line on the gate's vectors.**" |
| 34 | Kept runs mask times | stated at 1110: "the same as their kept runs under `gates/run`'s `steady()`" |

## Limits: each line the writer's report cites, with the words found there

I checked these with a Python script (`work\cite_check.py`, output in `work\cite_out.txt`), joining wrapped lines.

| Row | Cites | Words found at that line | Holds? |
|---|---|---|---|
| 1 | 142 | "**L3 sees a difference between the tools only where it changes a printed line on the gate's vectors.**" | yes |
| 2 | 144–146 | "The width table names the one expression N1 lets through where Icarus at the gate's flags and Yosys's netlist still differ" (145) | yes |
| 3 | 133 | "A copy of the table in a form N1 does not count (the rows side by side, a packed sized literal, concatenations," | yes |
| 4 | 137 | "A difference between Yosys and another synthesis tool; timing; anything analog." | yes |
| 5 | 138 | "it fails L3 whether or not it is correct" | yes |
| 6 | 147 | "**The cell models carry an unknown further than the source does.**" | yes |
| 7 | 152 | "**The encoder and decoder sweeps never give an x or z input.**" | yes |
| 8 | 154 | "**One clock and one reset.**" | yes |
| 9 | 158 | "A netlist of sources N1 refuses: it is not simulated" | yes |
| 10 | 221 | "**This holds for an output whose value is not judged too**" | yes |
| 11 | 670 | "P2 holds it in the error-free run only" | yes |
| 12 | 196 | "**Before synced first rises, P2 takes any value**" | yes |
| 13 | 200 | "**Rule 11 compares names exactly**" | yes |
| 14 | 160 | "**A process that leaves its group escapes the gate's kill.**" | yes |
| 15 | 173 | "**The whole run has no limit of its own.**" | yes |
| 16 | 183 | "**What the parcel's sources can reach.** No module is imported after the gate's first process" | yes |
| 17 | 203 | "**The breaks are the harness's own.**" | yes |
| 18 | 205 | "**Eight scenarios.** P runs the error-free run and the seven of P3" | yes |
| 19 | 516 | "from a fixed seed" | yes |
| 20 | 329 | "image on 36 literals"; the report also cites 342 | yes |
| 21 | 347 | "**N1's rule 12 refuses every real literal** as the" | yes (but see F4) |
| 22 | 909 | "Not held so: the stimulus choices (`seed`, `stream_symbols`, `prbs`, `alignment` and the rest)" | yes |
| 23 | 911 | blank line; the sentence "The version checks have no limit" is nowhere in the README | **no** (F3) |
| 24 | 376 | "the choice was made after the results were seen" | yes |
| 25 | 881–882 | "In stub mode (the lead's stubs only) the rows can be forged" | yes |
| 26 | 674 | "`dout` before `aligned` is 1 is not judged by A1 to A3" | yes |
| 27 | 673 | "How many words `dout` of the aligner lags the line" | yes |
| 28 | 23 | "`--stub` is for the lead's stubs only (see N1)." | yes |
| – | 497 | "The plan: 256 data and 12 control symbols" | yes |
| – | 508 | "17 configurations" | yes |
| – | 338 | "The edge, 31 bits, is `authority.json` `gate_choices.rule_10.max_bits`" | yes |
| – | 336–337 | "a binary digit one bit, an octal three, a hex four, a decimal none" | yes |
| – | 899 | "**Settings.** `main` reads the settings the verdict rests on whole" | yes, but its "1 or more" is false (F2) |
| – | 835 | "the ranges are the gate-writer's choice of round 8" | yes |

## Limits: the README before the round, and WD8's findings, found again in the tree

| Item | Where in `tree\` | Words or mend |
|---|---|---|
| Before-README limits (L3 printed lines, the width table, copies in other forms, other tools, slow designs, cell models, sweeps, one clock, N1-refused netlist, outputs not judged, fixed seeds, the flag chosen after results, stub forgery, `dout` before `aligned`, lag, `--stub`) | 142, 144–146, 133, 137, 138, 147, 152, 154, 158, 221, 516, 376, 881–882, 674, 673, 23 (quotes above) | All found again at their own grain. I compared the before and tree READMEs by diff; no limit sentence of `before\` was removed. |
| WD8 F1: octal x counts 1 bit | check.py 611 `{b1, o3, h4, d0}`; test of 44 cases; W1 and W2 in the harness | mended (break GD9 C.1 caught by assertion) |
| WD8 F2: `ivl` outlives the gate | `tool_run` and `end_group`; README 887–898 | mended for limits and normal ends; **the race and other signals remain (F1)** |
| WD8 F3: tests at the edges (W5, W8, W9, W10, W11, W14) | Round9 tests; breaks in `mutate.py` | mended (the GD9 D breaks I ran were caught) |
| WD8 F4: 926 against 925 ids | README 1107: "926 on round 8's tree (f55b28f, counted again in the image in round 9)" | stated; **my count now is 1161 against 1162 (F10)** |
| WD8 F5: 97.7 s | README 67 now 79.7 s | mended |
| WD8 F6: wrong citations; no `decided` | `authority.json` `pass_line_ranges.decided` added; README 835 | mended |
| WD8 F7: bad limits give a traceback | `load_settings`, C2 | mended, except F2, F6 and F7 |
| WD8 F8: reals | rule 12 | mended for literals; **declared reals open (F4)** |
| WD8 F9: rule 10's edge in code | `authority.json` `rule_10.max_bits` | mended (break B.2 caught) |
| WD8 F10: the `fail_synced_falls` quote | README 738: per configuration, 1, 4, 1, 2, 1, 1 | mended (equal to the kept control and to my run) |
| WD8 L1–L24 | the writer's rows 1–28 (table above) | all found at the cited lines except row 23 |

## Figures

Every figure in the README paragraphs the round changed, and in the report's cited lines and counts.

| Where | Figure as written | Source | Redone |
|---|---|---|---|
| README 52 | limits "of 1 or more" | check.py 61 `v <= least` | 1 is refused. **WRONG** |
| 52–53 | 900 s, 300 s, 900 s | `authority.json` | 900, 300, 900 |
| 57–58 | 47.0 s, 46.6 s, "about 19 times room" | authority why; arithmetic | 900/47.0 = 19.1 |
| 59–60 | 59.2, 58.5, 55.2 s; "about 15 times" | same | 900/59.2 = 15.2 |
| 60 | 42 netlist simulations | count of runs | 1 + 6 + 9 + 6 + 20 = 42 |
| 60–61 | 252 s; 74 to 81 s | no kept source | not redone |
| 61 | 5360-bit | arithmetic | 1340 × 4 = 5360 |
| 62 | "about 80 times slower": 23.7 s against 0.3 s | arithmetic | 79 |
| 66 | "several hundred times room" | arithmetic | 300/0.3 = 1000; 900/1.3 = 692 |
| 67 | 79.7 s, 70.0 s, "11 times" | arithmetic | 11.3 |
| 174–176 | 5 compiles; 2 × 42; 17 Yosys runs; 89 × 300 + 101 × 900 = 117,600 s, about 33 h | code counts; arithmetic | 117,600 s = 32.7 h |
| 177–179 | 16,800 s, 4.7 h; WD8's 95 min | arithmetic | 16,800 s = 4.67 h; 300 + 6 × 900 = 5,700 s = 95 min |
| 194 | 1243 characters | 1098 and the report | 41 + 1200 = 1241. **WRONG** |
| 203 | 179 breaks | `len(MUTATIONS)` | 179 |
| 204 | "eight of WD8's" | names in `MUTATIONS` | 11 breaks of 10 W-numbers, plus H10 ×2 and L16. **Loose** |
| 205 | eight scenarios | `prbs_scenarios` | 8 |
| 336–338 | b 1, o 3, h 4, d 0; edge 31 | check.py 611; authority | same |
| 337 | "at 31 bits or under and over" | the test's cases | octal 30/33 and hex 28/32 are not at 31. Loose |
| 359–360 | 14 forms, 5 contexts | `real_forms.py` | 14, 5 |
| 359 | load 12.6 to 13.7 | report | not redone |
| 361 | 16, 32 and 64 bits | `real_forms.py` CTX | 16, 32, 48. **WRONG** |
| 362 | 0.5 → 1, 2.5 → 3 | kept table (remade identical) | 1, 3 |
| 363 | Yosys stops on all 14 in a comparison and a sum | kept table | 28 internal errors |
| 363–364 | delay: Yosys drops it, Icarus waits it out | kept table | SAME for 7 forms, DIFFER for 7 (only where the delay outlasts the wait) |
| 738 | 1, 4, 1, 2, 1, 1; cycle 100 | kept and my control run | same |
| 670–671 | cycle 20008 | `long_run_words` + `flush_words` | 20000 + 8 |
| 777–783 | 270 tests; 6 harness tests; 179 breaks | my run 1; `MUTATIONS` | 270 (twice), 6, 179 |
| 819–821, 1108 | 1162 ids; 179 of 179; 70 min; load 11.8–13.4 | `break_run.txt` | 1162 kept; **I count 1161 (F10)**; 20:23 to 21:34 = 71 min; load not redone |
| 835–837 | ranges 1–1024, 1–2, 1–20, 1–20, 1–32, 1–15 | `authority.json` | same |
| 900–901 | "1 or more" | check.py 61 | **WRONG** (F2) |
| 1093 | 300 cycles, falls at 250 and at the last | test | 300, 250, 300 |
| 1098 | 1241 characters | arithmetic | 1241 |
| 1100 | cut at 700; 23 lines | `MAX_LINE`; no kept run | 700; 23 not redone |
| 1107 | 926 on round 8's tree | not in this tree | not redone |
| 1110 | 76 lines each | kept files and my runs | 76 |
| report B.1 | 66 cases | the test | 72. **WRONG** |
| report C.1 | 44 cases | the test | 44 |
| report D | 14 reals in a parameter | the test | 13. **WRONG** |
| report B.4 | 16 settings | the test | 16 |
| authority comma_lock why | 6000 bits = 150 words at W = 40 | arithmetic | 150 |

## Breaks (28, run by hand in run 2 on a throwaway copy; 17–47 s each, load 9.7–12.9)

| Kind | Harness's (13) | Mine (15) |
|---|---|---|
| A test fails by its own assertion | 12: GD9 A killpg→kill; A no new session; A end-of-tool group not killed; A signals not caught; B.1/W10 C2 out; B.1 true read as 1; B.2 edge typed; C.1 hex one bit; C.2 exponent with no point; D W5 below least; D H10 twice; E.1 late import | 5: o7 SIGHUP not caught; r1 `>=`; r2 signed skipped; q2 upper-case E; j3 `mon_prbs` dropped (also 2 ids vanished) |
| Only errors or times out | 1: GD9 A "a caught signal ends no group" (TimeoutExpired) | 1: j1 one cycle missing (subTest `KeyError: 6`; the parent is marked "fail" by `outcomes.py`) |
| Nothing fails | 0 | 9: o1, o2, o4, s1, s2, s3, q1, q3, j2 |

The harness's breaks gave what `break_run.txt` reports (caught) in all 13; the one that only errors is counted "caught" by the harness.

## The nine common points

1. **Non-finite figures.** Pure calls: NaN, infinity, a fraction, a bool, a string, null and a list are refused for the settings and for `pass_lines` (P0, "no whole number"). An absent `pass_lines.D` gives P0 lines. A non-object `pass_lines` crashes (F8). The negative controls `fail_enc_entry` and `fail_synced_falls` fail as kept. I did not drive NaN through a parcel's output.
2. **Where the values live.** Limits, edge and ranges are in `authority.json` with reasons; `decided` was added. Wrong values of the right kind accepted without a word: 10^30 limits and `max_bits` 10^6, `min == max`, unknown keys (F6). A value at the bound is refused (F2). I found no verdict number typed in the code; `rule_10_bits` reads `authority.json`.
3. **Lines read whole.** 6 lines × 9 values = 54 pure calls: min-1 and max+1 give P0 naming the range; min and max are accepted. An unknown key in `rests_on` gives P0. A non-object `pass_lines` or targets gives a G0 crash (F8).
4. **Kept runs.** `gates/run --hash` matches the registry. The controls are unchanged from `before\` (23 fail, 2 pass). I ran 3 controls; all were identical to their kept runs.
5. **Children.** The gate starts no Python process. No `__pycache__` or output was left in the tree in run 1.
6. **Tests.** 270 twice, same names; 6 harness tests; 28 breaks, as in the table above.
7. **Unexpected errors.** An OverflowError from a huge limit (F6). After a caught signal, no FAIL line (F1). `-V` and `--datdir` have no limit (F3).
8. **The text.** See Figures and F3, F9 and F10. `spec/targets.json` `rests_on` and PLAN.md row D (line 733) were read; I found no conflict.
9. **Reach.** The audit with the real tools shows no import after the first process, in 2 modes. A tool message cannot begin a line; it is escaped and cut at 700 (pure calls of `emit` and `shown`: `\n`, `\r`, U+2028 and `\x85` are all escaped). The race and USR1 leave a process (F1). `sys.path` under `gates/run` was not re-checked this round.

## The brief's eight points

1. **A.** 9 signal probes, 5 tool probes and 100 race trials: 1 left a process by the race, 2 by SIGKILL and USR1, 1 by the leaver (stated). Group ids 0 and 1 cannot occur (`p.pid`). PID reuse after the leader is reaped is a theoretical window only.
2. **B.** 62 pure `load_settings` cases (F2, F6, F7). The 16-settings test set beside `authority.json`: `prbs_sync` max is held to `inject_after_words - 1` read from the same file, so the two changed together still pass.
3. **C.** 45 rule 10 literals and 43 rule 12 texts by pure call, plus 11 x/z/? forms and 3 declared-real forms in the image. Rule 10 holds in every base and case. Rule 12 misses declared reals (F4); its tests miss underscores (q1, q3). `[1.5:0]` and `1.5ns` are taken as reals (stated, since a delay is refused). The kept table was remade identical.
4. **D.** 17 `judge_synced_stays` texts. A missing cycle and a duplicate are refused. A line with extra fields is ignored, and then the count fails (that is right). Of rule 11's 9 texts, a third module and `macromodule` are caught; comments and other case pass.
5. **E.** The audit was run with the real tools (above). The 1241-character probe was not remade.
6. **Tests and harness.** As in points 6 and 11 above.
7. **Controls and the registry.** 3 of 3 identical; hash equal.
8. **Limits and text.** Three tables and Figures, above.

## Functions probed (pure calls on the desktop, unless marked aibox)

| Function | Inputs tried |
|---|---|
| `load_settings` / `_whole` / `_block` | null, 0, 1, 2, -1, 1.0, 1.5, "900", true, [900], 10^30 per limit; `max_bits` likewise, plus 31, 32, -5, 10^6; blocks as lists; a range as a list or a string; min = max; min -2^63 and -2^63+1; max 10^30; why 5; unknown keys; why removed; `auth` not a dict |
| `check_pass_lines` | each line at min-1, min, max, max+1, 2.0, true, None, NaN, 10^30; `pass_lines` or targets a list; absent; `rests_on` a list or with an extra key |
| `wide_unsized_literals` / `literals` | 45 forms: x/z/? in b, o, h, d at 31/32 bits, upper case, signed, with and without size, underscores, a space after the base |
| `real_literals` plus the dot rule | 43 texts: fractions, exponents with and without sign, underscores, delays, ranges, time literals, `a.0`, `1.`, `.5`, based literals with `e` digits |
| `judge_synced_stays` | 17 texts: fall at the last cycle, missing, extra, never rises, x before and after, `01`, extra field, leading space, CRLF, `05`, a duplicate, nlong 0, empty |
| `MODULE_DECL` / rule 11 | 9 texts: second module, `macromodule`, case, comment, newline, `#(`, a wire name, a prefix |
| `emit` / `shown` | newline, CR, U+2028, `\x85`, 700+ characters |
| `tool_run` / `end_group` / `_on_signal` (aibox) | leaver, child ignoring TERM, child holding stdout, 1 s limit, timeout 10^20, 100 race trials, TERM, INT, HUP, TERM+INT, TERM+TERM, KILL, QUIT, USR1 |

## Tests read, each list of cases beside the code's rule

| Test | Cases | The code's rule | Members, bounds or sides with no case |
|---|---|---|---|
| `test_a_bad_setting_is_refused_by_name` | 72: per limit absent, "900", true, NaN, Infinity, 1.5, 0, -1; per range absent, min "1", max NaN, max absent, min > max, why absent, why blank; rule_10 absent, "31", 0 | `_whole`; `_block`; lo > hi; why | the bound 1 itself; 2; null; a list; a huge value; min = max; a block that is a list; `gate_choices` absent; unknown keys |
| `test_c2_stops_the_gate_on_a_bad_setting` | 3 | C2 and verdict | rule_10 and a range block through `run()` |
| `test_the_settings_are_held_to_the_figures_their_reasons_give` | 16 | each value equals a figure in its why | `prbs_sync` max held to a value in the same file |
| `test_rule_10_counts_unknown_digits_in_every_base` | 44 | digits × {1, 3, 4, 0} > max_bits | upper-case X/Z and base letters; octal and hex at exactly 31 |
| `test_rule_12_refuses_a_real` | 13 in a parameter, 1 delay, 6 non-reals | LITERAL real part | underscores (`1_0.5`, `1.0_5`); ranges; declared reals |
| `test_w5_each_pass_line_at_its_bounds` | 6 × 4 | min ≤ v ≤ max | none; but the ids are built from authority's figures |
| `test_w8_w14_h10_synced_over_the_whole_run` | 7 | count, duplicate, order, fall | a missing line (held by Round8), extra fields, never rises |
| `test_w9_rule_11_reads_every_module_of_a_file` | 6 second modules | every `MODULE_DECL` | a third module; ids from `GATE_MODULES` |
| `test_w11_pass_lines_that_are_not_an_object` | 4 | not a dict | `pass_lines` or targets not an object |
| `test_a_signal_ends_every_live_group` | 1 group put into `_LIVE` by hand | handler → `end_all_groups` | a group recorded by `tool_run` (o4) |
| `test_run_ends_the_groups_on_every_way_out` | verdict, refusal, crash; handlers | finally; 3 handlers | a signal through `run()` |
| `test_what_a_tool_leaves_in_its_group_is_ended_when_it_ends` | sh + sleep | `end_group` at a normal end | a child outside the group |
| `test_a_hung_tool_leaves_no_process_of_its_group` | iverilog and yosys at 1 s | killpg at a limit | the wait (o1, o2) |
| `test_no_import_after_the_first_process` | stub, parcel, limit (faked tools) | no import after a process | real tools (I measured these: clean) |

## What I did not check

- **Only read, not run:** the full break run (179, about 70 min; not mine), the 1241-character name probe, and the 252 s, 74–81 s, 23-line and 926 figures.
- **Not established:** why SIGQUIT did not end the gate, and the gate's own line on the OverflowError.
- **Not checked this round:** `sys.path` under `gates/run`, and NaN through a parcel's printed output.
- **Not run:** the two stubs `fail_saturate_unsized` and `fail_hot_*`.
- **Cause not found:** why my baseline counts 1161 ids.

Every other result above is from my two aibox runs or from pure calls, as marked.
