Saved by the lead from WD8's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WD8 is the
verifier of gate D after its eighth round, reading a copy of the seam branch (seam-5 at ca7d098) the lead had
planted errors in. The key to the plants is key-WD8.md; the score is in lead.md.
# WD8 report: gate D after round 8

Rule 10's octal fault is real. A parcel source can pass N1 holding an unsized literal of 33 bits, and on that literal Icarus and Yosys's netlist disagree. A source that hangs the compiler leaves a process running after the gate ends. Eight of my 14 breaks are not caught by the tests. The README and the writer's report get two figures and two citations wrong.

## Findings, most serious first

1. **Rule 10 lets through an unsized octal literal of x, z or ? digits of 33 bits or more.**
   - **The fault.** `check.py` `wide_unsized_literals` counts an octal x, z or ? digit as 1 bit (`{"b": 1, "o": 1, "h": 4, "d": 0}`). `literals()` counts it as 3 bits. README 289 says "for a literal of x or z digits its digits' bits count".
   - **Probe (`build/wd8/probe_funcs.txt`).** Rule 10 returns `[]` for `'oxxxxxxxxxxx`, `'o???????????`, `'o4??????????` and `'o3x777777777`, all 33 bits. It returns `[]` for `'ozzzzzzzzzzzzzzzzzzzzzz` at 66 bits. `literals()` gives each of them 33 or 66.
   - **The tools disagree on it (`lit_probe.txt`).** `'o4??????????` as a casez item passes rule 10. At the gate's flags, Icarus's source and Yosys's netlist differ: `z33@x0(1/0)` and `z48@x0(1/0)`. The binary form `'b1????…` of the same value is refused.
   - **Through the whole gate.** Stub `wd8_sat_oct` saturates with `casez (sum33) 'o4??????????`. It passes N1, L1 and L2 (`gateprobe.txt`). In the full N,L,P run it fails only P2, P3 and L3: "the source gave 'K 0 20008 4294967295 1', the netlist 'K 0 20008 0 1'" (`variant_wd8_sat_oct.txt`).
   - So today L3 and the counts are the only backstop for the very difference rule 10 exists to refuse. They catch it only where a printed line changes (README 142).
   - **No test holds it.** No rule 10 case uses an octal or binary x, z or ? literal. My breaks W1 (octal counts 0 bits) and W2 (binary counts 0 bits) were not caught (`breaks.txt`).
2. **A parcel source that passes N1 leaves a process running after the gate ends.** This is the added point's route 2, and it is open.
   - Stub `wd8_hang` puts a constant function with an endless `while` into `prbs_gen.v`. It passes N1.
   - With the limits set to 5 s in a scratch copy, the gate printed `FAIL L1 … did not finish in 5 s` and ended with rc 1 after 56.7 s.
   - After the gate ended, iverilog's `sh -c ivlpp | ivl` and `ivl` (PID 1074 and 1076, parent now 1) were still running. Their CPU ticks went from 4607 to 5590 in 12 s, about one processor.
   - Cause: `subprocess.run(timeout=)` at check.py:257 and :710 kills only the iverilog driver, not its children. Yosys was killed cleanly.
   - With the real limits, every compile that hits its 300 s limit would leave one such `ivl` behind. The README's limits (50–67, 140–141) say only that the compile fails. A process outliving the gate is not stated.
   - I stopped both processes by the PIDs my run recorded; none is left.
3. **The tests do not hold round 8's new code at its edges: 8 of my 14 breaks were not caught.** W1, W2, W5, W8, W9, W10, W11 and W14 got through; break by break below:
   - **W5:** a pass line of 0 accepted. No case sits at a range bound; `test_pass_lines_are_read_whole` tries only -1 and 10^9.
   - **W8:** P2 judged over only the first 200 cycles. The unit cases are 6 lines long, and `fail_synced_falls` falls at cycle 100.
   - **W9:** rule 11 reads only a file's first module. The unbroken code does catch a second module: probe `wd8_r11_second` fails N1.
   - **W10:** C2 removed. No test reads C2.
   - **W11:** the "not an object" guard removed.
   - **W14:** z after rising is not a fall. The cases have x, never z; the code catches z today.
   - W6 and W7 (a range raised in authority.json) were caught only because the messages for -1 and 10^9 quote the range. Nothing holds authority.json's range values to their reasons.
4. **The README and the kept break run say 926 test ids; I count 925 every time.** README 712 says "926 at this commit", and README 747 and the kept `break_run.txt` line 1 say "baseline: 926".
   - My two runs of `outcomes.py` count 925 ids, all passing. The harness's own baseline in my `--jobs 1` run says "925 tests and subtests pass".
   - Every one of the 237 test ids that `break_run.txt` names is present in my runs. I did not find the cause.
5. **README 67 gives the wrong Yosys figure.** It reads "Yosys 97.7 s and 70.0 s … 11 times room". `authority.json` `time_limits_s.why` and the writer's report say 79.7 s. 900/97.7 is 9.2, so "11 times" holds only for 79.7.
6. **Two of the writer's citations do not hold.**
   - Item 22 cites README 603 for a new sentence on dout before aligned. Line 603 holds only the rewrapped lag sentence, "windows on the comma's code word grid is accepted, from the first cycle". The general rule is at 173–174.
   - The writer cites 763 for "the gate's own assumed choice". Line 763 reads "(`authority.json gate_choices.pass_line_ranges`, each with its reason: `codes` 1 to 1024, …"; neither "assumed" nor whose choice appears.
   - In `authority.json`, `pass_line_ranges` has `"standing": "assumed"` but no `"decided"`. `time_limits_s` has one.
7. **Bad time limits are not refused by name.** `load_limits` runs at import, outside run()'s guard. If `simulation_s` or `time_limits_s` is absent, the gate ends with a Python traceback (`KeyError`), not a FAIL line (gateprobe "simulation_s absent").
   - Values are not checked when read. A string, or NaN, becomes a `G0` TypeError or ValueError.
   - `compile_s` of 0 or -1, or `yosys_s` of `true`, gives FAILs that say "did not finish in 0 s" or "in -1 s".
   - A pass-line range missing from authority.json gives a `G0` KeyError. A range of NaN gives a ValueError.
   - None of this is stated in the README, and no test covers it.
8. **Rule 10 does not look at reals.** `4294967295.0` and `2147483648.0` pass rule 10.
   - In all 13 literal contexts, Yosys stops with an internal error on them (`lit_probe.txt`). The stub `wd8_sat_real` fails L2 with "Found error in internal cell … $gt".
   - So today a real is refused by Yosys's own error, not by a rule. Rule 10's words (280: "based, or a plain decimal") leave reals out silently.
9. **Rule 10's edge (31, `limit=31`) is set in check.py.** It is not in authority.json, unlike the other choices round 8 moved there.
10. **README 667 quotes the control as "first rose at cycle 1, then was 0".** In the kept control (`fail_synced_falls.txt` 48 and 54), and in my re-run, it rose at cycle 4 (W=10, PRBS31) and cycle 2 (W=20, PRBS31). The quote holds for 4 of the 6 configurations.

## Limits table

These are my own limits, written in `work\my-limits.md` before I read the README's.

| # | Limit | Answer |
|---|---|---|
| L1 | arithmetic of small literals (`(1<<32)-1`) | stated at README 145–146: "`(('h0_0000_0001 << 32) != 0)`: 0 in Icarus, 1 in Yosys". The `wd8_sat_arith` stub passed N, L and P, and the tools agree on `(1<<32)-1` (lit probe). |
| L2 | rule 10's edge set in code | a finding (9) |
| L3 | octal x, z, ? digits count 1 bit | a finding (1) |
| L4 | reals not looked at | a finding (8) |
| L5 | measured on one set of literals only | stated at 282: "Measured in the image on 36 literals … in thirteen contexts" |
| L6 | one width-table row still differs | stated at 145: "The width table names the one expression N1 lets through where Icarus … and Yosys's netlist still differ" |
| L7 | flag chosen after the results | stated at 305: "the choice was made after the results were seen" |
| L8 | L3 sees only printed lines | stated at 142: "**L3 sees a difference … only where it changes a printed line**" |
| L9 | Yosys only; no timing | stated at 137: "A difference between Yosys and another synthesis tool; timing; anything analog."; also 618 |
| L10 | L3 not run where N1 refuses | stated at 158: "A netlist of sources N1 refuses: it is not simulated" |
| L11 | a slow correct design fails | stated at 138 and 140–141: "whether or not it is correct" |
| L11 | limit values not checked | a finding (7) |
| L12 | an absent limit gives a traceback | a finding (7) |
| L13 | ranges are assumptions; whose choice | a finding (6). "Assumed" is in authority.json only. |
| L14 | T8 holds 256, 12 and 2 set in code | stated at 426: "The plan: 256 data and 12 control symbols" |
| L15 | synced judged in the error-free run only | stated at 599: "P2 holds it in the error-free run only" |
| L16 | before synced rises, any value passes | a finding (not stated; probe: x before rising passes) |
| L17 | rule 11 names only, case-sensitive | stated at 176: "**Names the gate keeps:**" (the six names). Other name clashes are a finding (not stated). |
| L18 | outputs not judged | stated at 174 and 609 |
| L19 | the parcel's sources are not in the tree | stated at 23: "`--stub` is for the lead's stubs only" |
| L20 | fixed seeds | stated at 445: "from a fixed seed" |
| L21 | forms N1 does not count | stated at 133: "A copy of the table in a form N1 does not count" |
| L22 | three widths, two orders | stated at 437 (L2 row) |
| L23 | the harness's own breaks only | a finding (not stated; finding 3 shows the cost) |
| L24 | 8 scenarios | a finding (not stated) |
| new | an iverilog process outlives the gate | a finding (2) |

## Writer-cited README lines and the words found there

- These hold:
  - 21 "E D encoder and decoder … gives no verdict"
  - 37 "**L3** fails when the netlist's output differs …"
  - 42 "**Not run on sources N1 refuses**"
  - 50 "**The time limits are limits of the gate**"
  - 82 "**Start-up:** `setattr -unset init` …"
  - 110 "What it cannot show: … another synthesis tool"
  - 129 "None of them fails the gate."
  - 133, 137, 138, 140, 142, 146, 147, 152, 154 (quoted above)
  - 173 "must be 0 or 1 on every line a testbench prints"
  - 174 "**This holds for an output whose value is not judged too**"
  - 176 "**Names the gate keeps:**"
  - 292 "Rule 10 does not look at sized literals"
  - 305 "the choice was made after the results were seen"
  - 309 "L3 sees a difference … only where it changes a line"
  - 437 L2 row; 448 P1 row; 449 P2 row: "`synced`, once 1, is 1 at every cycle after it in that run"
  - 593 "A difference between Yosys and Icarus that changes nothing the testbenches print"
  - 599 the synced limit; 609 "The value of the decoder's `rd_next` …"; 618 "Timing of the synthesised logic."
  - 797 G1: "checked after every simulation"
  - 812 "open `/proc/<gate>/fd/1` for writing before this and gets `PermissionError` after"
- These do not hold:
  - 603: finding 6.
  - 763: finding 6.
  - 67: wrong figure, finding 5.
  - 667: partly true, finding 10.

## Points, with counts

**Common points:**
1. **Non-finite figures:** I tried 6 limit values and 11 pass-line value kinds. A NaN or infinite pass line is refused by name. A NaN limit or range is not refused by name (finding 7).
2. **Where the verdict's values live:** in authority.json and spec/targets.json, except rule 10's edge (finding 9).
3. **Lines read whole:** every new and changed function was read; see the table of functions.
4. **Kept runs:** 3 controls re-run, all 76 lines the same under `steady`, no new files:
   - fail_saturate_unsized: 87.9 s
   - fail_synced_falls: 328.0 s
   - pass: 370.4 s
   - The 1-minute load on aibox was 7.6 to 11.4.
   - The two remade tables (`literal_forms.py`, `expr_widths.py`) are byte-identical to the kept ones.
   - `gates/run --hash` gives D `7e301a6d…`, matching the registry.
5. **Children and leftovers:** the gate starts every Python child with -I -B. Nothing was left in my copies. /tmp gained `pycache` once; another user may have made it. The iverilog leftover is finding 2.
6. **Can the tests fail:** 14 breaks of my own, 6 caught and 8 not (finding 3). The harness's whole run with `--jobs 1`: 145 of 145 caught, in 1656 s at load 13.2 to 13.5. Its list matches the kept `break_run.txt` line for line.
7. **Unexpected errors:** a traceback on an absent limit, and G0 lines on bad ranges (finding 7).
8. **Is the text true:** findings 4, 5, 6 and 10.

**Brief points:**
- **H1 (rule 10 and its edge):** 55 forms probed. Rule 10 is right for hex, decimal, plain decimal and binary, at both sides of the edge. It is wrong for octal x/z/? (finding 1), and silent on reals (finding 8).
- **H2 (flags and width table):** my own count of expr_widths matches: 56 rows, 15 refused, 41 counted, 38 differ plain and 40 strict. One row still differs.
- **H3 (WD7's L3 breaks):** all seven named at README 950 (B3, B5, B6, B8, B9, B10, B11) are in the harness and caught by name.
- **H4 and H7 (outputs not judged, rule 11):** I probed 9 rule-11 sources and ran 3 gate probes. A second module is caught, and so is `macromodule`; `Tb_comb` passes (Verilog names are case-sensitive). No test covers a second module (W9).
- **H5 (time limits):** limits are read from authority.json. C2 is untested (W10). Bad values are not refused by name (finding 7).
- **H6 (pass lines):** 24 bound cases pass and fail as the ranges say. No test sits at a bound (W5).
- **H10 (synced):** 18 texts probed. A later duplicate line can hide a fall ("fall hidden by a later duplicate" gives `[]`); the monitor cannot print a duplicate today. z after rising is caught but untested (W14).
- **H8 and H11 (counts and harness):** 251 tests, twice, all OK. 925 ids against the 926 stated (finding 4).
- **Controls and registry:** 25 controls, 23 must-fail and 2 must-pass. The two new ones are present with their kept files.

### Functions probed, with inputs the gate does not meet today

| Function | Inputs tried |
|---|---|
| `wide_unsized_literals`, `literals` | 55 forms: every base and sign at 2^31-1 and 2^31, white space, leading zeros, x/z/? in hex, binary, octal and decimal, reals, shifts and products |
| `check_pass_lines` | min-1, min, max and max+1 for all six lines; string, float, None, list, dict, bool, NaN, inf, ±10^30; rests_on as a string, a list, an int reason, an unknown key; D as a list or absent; a range absent, a string min, `why` absent, a NaN max |
| `judge_synced_stays` | 18 texts: rise at 0, fall at the last cycle, x before rising, z after rising, duplicates, out of order, CRLF, a 5-field line, a leading space, "01", the next scenario's line, one line too many, nlong 0 |
| `load_limits` | key absent, block absent, string, 0, -1, true, NaN |
| rule 11 (`MODULE_DECL`) | second module, macromodule, case, a name in a comment, a comment or newline after `module`, after endmodule, `#(`, `mon_chain_x` |
| the whole gate | 6 probe stubs, 6 authority edits, 1 hang stub |

### Tests read, each list of cases beside its rule

| Test | Cases | The code's own list or rule | Missing |
|---|---|---|---|
| rule 10 | 10 pass, 10 fail | value ≥ 2^31, x/z/? counted by digit bits, all bases | octal or binary x/z/?; z and ? digits; plain decimal at 2^31 (only at 2^32-1) |
| pass lines | 9 | 6 ranges × 2 bounds, kinds, D an object, rests_on | every bound; the not-an-object guard; a missing range |
| synced (n=6) | 6 | rise, stays, any value other than 1 is a fall, line count | z; a duplicate |
| rule 11 | 6 names + 1 pass | every module declaration in every file | a second module in a file |
| C2 | none | limits compared at main | everything |

## Added point: what the parcel's sources can reach

**Route 1, closed.**
- **(a) Writing a file outside the work directory.** By reading the rules, and the existing tests `test_readmem_fails` and `test_path_fails_even_without_readmem`; I ran no probe of my own for (a).
  - Every Verilog way to touch a file needs one of these, and N1 refuses each:
    - a system task (`$fopen`, `$fwrite`, `$dumpfile`, `$writememh`, `$readmem*` outside stub mode): rule 2;
    - a quoted path: rule 3;
    - `` `include`` or `` `define``: rule 4;
    - an escaped name: rule 5;
    - a hierarchical dot: rule 6;
    - an attribute: rule 7;
    - a hot comment: rule 8.
  - The gate sets iverilog's `-o` and Yosys's commands itself. In stub mode the tools run in ROOT, otherwise in `tmp/empty`.
- **(b) Imports after the first tool process.** Run with an audit hook (`build/wd8c/route.txt`):
  - No module is imported after the gate's first process. That process is `iverilog -V`, before any process on the parcel's sources. This held in stub mode, in non-stub mode with an honest parcel, and on the time-out path.
  - check.py has no `--jobs`; its options are `--rtl`, `--table`, `--only` and `--stub`. Its only late import is `ctypes`, in `close_process()`, which runs first.
  - `sys.path` is `['<copy>/rtl/gate', '/usr/lib/python3.12', '/usr/lib/python3.12/lib-dynload', '/usr/local/lib/python3.12/dist-packages', '__editable__.kqcircuits-4.9.14.finder.__path_hook__', '/usr/lib/python3/dist-packages']`. So rtl/gate comes first, but the tools cannot write there.
  - (a) and (b) do not meet.
  - The README does not discuss this route.

**Route 2, open for a leftover process; holding the gate is bounded per step only.**
- **A line into what a reader sees.** A parcel cannot `$display` (rule 2). Tool output is captured and reaches the reader only inside FAIL lines passed through `esc()` and cut at 700 characters. A Verilog name cannot hold a newline, so it cannot start a line of its own. /proc of the shell above needs file access (rules 2 and 3). This is by reading; I did not run a probe that puts crafted words into a tool's error text.
- **A leftover process:** shown, finding 2. Not stated in the README.
- **Holding the gate.** Each tool run stops at its limit; there is no limit on the whole run. With 5 s limits, N and L took 56.7 s. At the real limits, a source that hangs both tools costs 300 s + 6 × 900 s at N and L alone, about 95 minutes. That is arithmetic, not a run, and the README does not state a whole-run bound.

## What I did not check

- A full gate run of the hang stub at the real limits; it would take over an hour and is the lead's.
- Whether Docker's container ends the leftover `ivl`. My runs used `OPENPHY_NO_DOCKER=1`.
- iverilog's `/tmp/ivrl*` files left after its kill.
- The cause of 925 against 926.
- A crafted-identifier injection into FAIL text.
- The lead's run of the 25 controls; that run is the lead's, not mine.
- The full gate on `wd8_sat_real`; L2 refused it.

## What I ran and what I only read

- **Ran on aibox through the start gate, one process, `--jobs 1`, booked as B1151 and released at 18:33:**
  - **Run A, 1494 s, load 7.6 to 12.8:** hash; tests twice; the harness's own tests; function probes; gate probes; literal probe; the two table remakes; 14 breaks; 3 controls; 2 variants.
  - **Run C, 1834 s, load 12.2 to 13.7:** route probes; the harness's whole run.
- **Read only, on the desktop:** the README, check.py, gatelib.py, authority.json, test_gate.py, mutate.py, break_run.txt and parcels.json. tree\ was not changed.

The results are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD8\work\a\build\wd8\` and `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD8\work\b\build\wd8c\`. The probe stubs are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD8\work\a\wd8\stubs\` and `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD8\work\b\wd8\stubs\wd8_hang\`.
