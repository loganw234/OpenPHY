Saved by the lead from GD8's last message of 2026-12-10 (record time 2026-12-11T00:02:15Z; saved at the time
the ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. GD8 is the
writer of gate D's eighth round, on branch gate-D4. Unverified: no verifier has read it. The notice that carried
this message said the agent had work of its own still running and that the message might be interim; the lead
read the end of the agent's transcript first: this message is headed as its report and follows its own ledger
entry "GD8 report: gate D round 8 complete". If a later message of GD8's differs, it is saved beside this one
under another name. The report's "&lt;" is as the message carried it.
# GD8 report: gate D, eighth round

**Commit:** `f55b28f1868d3c3811ed4fe55f881b9b563dcb2e` on branch `gate-D4`, in the worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-D4`. Not pushed.

**Gate hash** from `python -I gates/run --hash` after the commit:
- D: `0a349a9707c6353588cd2cdcd442cb279e9722d3332822f300307131fa637406`
- D pass_lines: `55068ad5…`

`git status` is clean. The ledger entry is appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GD4.md`, headed `2026-12-10 17:00:54 -0700`. The aibox booking B1106 (13:28 to 19:00) was released at 17:00:42.

All 145 breaks are caught and every changed kept run is remade. Three things are for you:
- **PLAN.md line 1201** still names `gate_choices.timeout_s`, which this round renamed. It is yours to mend.
- **The two new controls** need registering (entries below).
- **The whole controls run** is yours, as agreed.

## The four plants are absent
- **Finding 4, code:** `rtl/gate/gatelib.py:229` reads `_UNKNOWN = re.compile(r"[xXzZ]")`.
- **Finding 4, test:** `rtl/gate/tests/test_gate.py:2272` has the z cases `"A 0 0 1 zzz"` and `"A 0 0 1 3Z0"`.
- **Finding 1(a):** the README states the `synced` limit at line 599, now restated for H10.
- **Finding 3:** `PLAN.md:1201` says 900 s, not 600 s.

## Limits list
Every item ends at a README line in `rtl/gate/README.md`; none is left as a finding. Lines are of the commit.

**WD7's items:**
1. Only printed lines are compared: stated, README 37 and 593.
2. Nothing is judged before or during reset: stated, 82–85.
3. Only the gate's vectors: stated, 142 and 593.
4. Enc/dec never get an x or z input: sentence added, 152.
5. z counts as unknown: stated, 85 (the code is at gatelib 229).
6. An honest x fails: stated, 174–176 and 609. The contradictions at the old 184–190, 552–553 and 558 are gone.
7. Memory initial values: stated, 82.
8. A register with an initial value and no reset: stated, 82–83 and 174.
9. Time limits: stated, 50 (simulation, compile, Yosys) and 138–141.
10. L3 is not run when N1 fails: stated, 42.
11. Only the gate's configurations: stated, 437.
12. Cell models are pessimistic about x: sentence added, 147. It errs toward a FAIL, never a pass.
13. Another synthesis tool: stated, 110 and 137.
14. A width difference is seen only if printed: sentence added (H1.d), 142; also 305–309 and 593.
15. The forms of a table copy N1 does not count: stated, 133.
16. N1's notes fail nothing: stated, 129.
17. The files G1 guards: stated, 797.
18. C1 is Linux only: stated, 812.
19. Orders and widths: stated, 437 and 448.
20. `--only` gives no verdict: stated, 21.
21. Timing, one clock: timing stated at 618; one clock and one reset is a sentence added, 154.
22. `dout` before `aligned`: sentence added, 603. It is not judged by A1 to A3 but must agree under L3.
23. `synced` after it rose: sentence added, 599. P2 now judges it in the error-free run only.

**My own items:**
- The compile limit: sentence added, 140.
- Rule 10 does not look at sized literals: sentence added, 292.
- The one counted width row that still differs: sentence added, 142–146 and 305.
- An output that is not judged must still be 0 or 1 and agree in both runs: sentence added, 174 and 609.
- The gate reserves exactly six module names: sentence added, 176.
- The pass-line ranges are the gate's own "assumed" choice: sentence added, 763.
- The room measurements are of a loaded machine: stated, 50–60.

## H1 to H11
Every test named below fails by its own assertion when its break is applied. Every break listed is CAUGHT in the final break run.

- **H1, done.**
  - (a) Measured with `tests/literal_forms.py`: 36 literals, 13 contexts.
  - (b) Rule 10 refuses any unsized literal of 2^31 or more. The FAIL line reads like: `prbs_chk.v: the unsized literal 'hFFFF_FFFF needs 32 bits: give it a size (…controls/literal_forms.txt)`.
    - Tests: `Round8.test_rule_10_refuses_an_unsized_literal_from_2_31`, `test_the_kept_literal_table_bears_out_the_edge`, `SourceScan.test_the_message_of_rule_10_gives_the_measured_reason`, `Round8.test_the_widths_report_holds_an_unsized_literal_at_its_value`.
    - Breaks: "rule 10 from 2^32 again", "skips a literal of x digits", "skips a plain decimal", "message does not ask for a size", "rule 10 counts leading zeros", WD3's "unsized literal allowed", WD4 B1.
  - (c) New stub `stubs/fail_saturate_unsized/` (WD7's a10). It fails N1 alone and L3 is "not run". Test: `Round8.test_the_saturating_checker_stub_fails_n1_by_rule_10_only`.
  - (d) README 142 and 309, and the comment above `ICARUS_FLAGS` in check.py (now about line 533). Test: `Round8.test_the_text_says_l3_sees_a_tool_difference_only_on_a_printed_line`. Break: "H1.d: the README says L3 fails every tool difference again".
- **H2, done.** The flags are `-g2001 -gstrict-expr-width`.
  - Tests: `Literals.test_the_measured_table_keeps_the_setting_that_agrees_more`, `test_no_counted_row_of_the_width_table_uses_a_literal_n1_refuses`, `test_each_counted_row_where_the_kept_setting_differs_is_named_in_the_readme`, `test_icarus_and_yosys_differ_on_an_unsized_one_shifted_by_32`.
  - Breaks: "the strict flag dropped against the table", "the README does not name the row".
- **H3, done.** WD7's B3, B5, B6, B8, B9, B10 and B11 are in the break set, each caught by a `Round8` test named after it:
  - B3: `test_b3_a_difference_on_a_monitor_line_fails`
  - B5: `test_b5_the_aligner_gets_the_netlist_of_its_own_width`
  - B6 and B10: `test_b6_b10_a_netlist_not_written_is_an_l3_failure`
  - B8: `test_b8_a_yosys_datdir_with_no_simcells_is_refused`
  - B9: `test_b9_a_decimal_ten_bit_literal_of_x_digits_stands_for_every_word`
  - B11: `test_b11_each_monitor_is_compiled_with_its_testbench`

  For "every guard round 7 added, which test fails without it": `controls/break_run.txt` names, for each of the 145 breaks, the tests that fail. That covers round 7's L3 breaks and these seven.
- **H4, done.** The rule is said at README 174–176, where a parcel's writer reads first, and at 210–217 and 609. Test: `Round8.test_an_output_not_judged_must_still_be_0_or_1_and_agree`. Break: "H4: the README says … not looked at".
- **H5, done.** `authority.json` `gate_choices.time_limits_s` holds simulation 900 s, compile 300 s and Yosys 900 s, with both room measurements, their conditions, and this round's compile and Yosys times. `check.py` reads them into `LIMITS`.
  - Tests: `OutputHonesty.test_the_limits_are_read_from_authority_json` (it also reads another authority.json), `test_each_limit_is_the_one_used`.
  - Breaks: four, for the simulation, Yosys and compile limits and "not read".
- **H6, done.** `check_pass_lines` reads `pass_lines.D` whole: unknown keys, `rests_on`, and stated ranges in `gate_choices.pass_line_ranges`, each with its reason. -1 and 10^9 are refused.
  - Ranges: codes 1–1024; disparities 1–2; max_run_length 1–20; max_running_sum 1–20; comma_lock_words 1–32; prbs_sync_words 1–15.
  - Tests: `Round8.test_pass_lines_are_read_whole`, `test_each_range_gives_its_reason`, `PassLines.*`.
  - Breaks: three for H6, plus the older "missing pass line".
- **H7, done.** README 176 lists the six names, and N1's rule 11 refuses them by name. Tests: `Round8.test_the_gate_s_module_names_are_its_benches_and_monitors`, `test_a_parcel_module_with_a_name_of_the_gate_s_fails_n1_by_name`. Break: "a parcel's module named like the gate's own is let through".
- **H8, done.** `test_files_are_lf` is now one assertion, and the cell-models test removes the directory it left in `stubs/`. README ("How the count is made") says how both counts are made.
  - From the final tree: `Ran 251 tests`, and 926 ids from `outcomes.py`. `controls/break_run.txt` is remade.
  - Test: `Hygiene.test_the_count_of_names_does_not_move_with_the_files`.
  - The harness refuses breaks to the tests themselves, so H8 and H11 are held by the Hygiene tests directly, not by breaks.
- **H9, done.** Sentences at README 140, 142, 147, 152 and 154. Test: `Round8.test_the_limits_round_8_states`. Breaks: the cell-model limit removed, and the clock/reset limit removed.
- **H10, done; it fails such a checker.** P2 reads the monitor's `Q` line at every cycle of the error-free run. No honest checker is failed by it: the passing stub, the k24 parcel and the sub-block parcel all pass P2. The new stub `stubs/fail_synced_falls/` fails P2 alone, six lines.
  - Tests: `Round8.test_synced_may_not_fall_after_it_first_rose`, `test_p2_fails_a_checker_whose_synced_falls`.
  - Breaks: "synced may fall", "an unknown synced is not a fall".
- **H11, done.**
  - Every temporary directory the tests make is under `_TMP`, which `tearDownModule` removes.
  - The child Python at test_gate 1646 now has `-B`.
  - The test at 1724 now uses a named stand-in instead of `sys.executable`, and asserts "changed while the simulation ran".
  - Test: `Hygiene.test_the_tests_leave_nothing_behind`.

## H1.a: the literal set and the runs behind it
`tests/literal_forms.py` ran in the image on aibox at 13:06 and again in the final probe (15:36). The two outputs are identical, and the output is kept as `controls/literal_forms.txt`.
- The literals were 2^31-1, 2^31, 2^32-1 and 2^32, in hex, decimal, octal and binary, signed and unsigned, and as a plain decimal.
- Every form of 2^31-1 reads the same in Icarus (at either setting) and in Yosys's netlist.
- From 2^31, which forms differ depends on the base, the sign and the flag. `'o20000000000` did not differ.
- Totals: 15 of 36 differ at `-g2001`, 25 with `-gstrict-expr-width`.
- So no edge by form holds, and the edge is by value: 2^31 and above is refused.

## The remade width table and the choice
`controls/expr_widths.txt` ran at 15:36 and is identical to the copy made earlier.
- 56 expressions. N1 refuses 15, which are marked and not counted.
- Of the 41 counted: plain `-g2001` agrees with the netlist in 38, `-gstrict-expr-width` in 40. **Kept: strict.**
- The README says the choice was made after the results were seen.
- The one counted row where strict still differs from Yosys is `(('h0_0000_0001 << 32) != 0)`: Icarus gives 0, Yosys 1. N1 does not refuse it; README 305–309 names it.
- Three rows of `controls/tool_differences.txt` moved with the flag. README row 522 is updated.

## Registry entries (for you to register)
```json
{"name": "failing stub: the checker saturates its count with an unsized 'hFFFF_FFFF that Yosys builds as 0 (WD7)",
 "command": ["rtl/gate/check.py", "--stub", "--rtl", "rtl/gate/stubs/pass", "--rtl", "rtl/gate/stubs/fail_saturate_unsized"],
 "must": "fail", "kept": "rtl/gate/controls/fail_saturate_unsized.txt"},
{"name": "failing stub: the checker's synced falls for one cycle in the error-free run (WD7)",
 "command": ["rtl/gate/check.py", "--stub", "--rtl", "rtl/gate/stubs/pass", "--rtl", "rtl/gate/stubs/fail_synced_falls"],
 "must": "fail", "kept": "rtl/gate/controls/fail_synced_falls.txt"}
```
All 23 registered controls keep their commands; only their kept texts changed.

## The tests twice and the controls run
**Tests twice.** In the image on aibox, from one start at 16:35, on the tree of the commit except three README passages written afterwards (two test counts, the break-run paragraph and the last History bullet; none is read by a test). Both runs ended `Ran 251 tests … OK`. Each had 926 ids, the same in both, all passing. `harness_tests.py` ended `Ran 6 tests … OK`.

**Controls run.** All in the image on aibox, one process at a time. These are the controls this round adds or whose kept run changed:
- Every full run changed in the same way: the L1 line now names the flags, and the P2 pass line now says `synced` does not fall.
- `fail_unsized_packed` changed more: it is now 42 passed, 24 failed, because the flags cut its literal and E, D, S and R2 fail on the source too.
- The remakes ran 13:43 to 15:33: `fail_synced_falls` on its own, then 29 in one start of env/run.
- Last lines:
  - `pass_stub`, `report_dec_k24_parcel`, `report_subblock_parcel`: `GATE D: PASSED`.
  - Every `fail_*`: `GATE D: NOT PASSED`.
  - The four `--only` reports: `GATE D: part run (…), no pass given`.
- `fail_rewrites_files`, as you asked, ran 15:55 to 15:57:
  - It ran from a throwaway copy made with tar outside the worktree; the copy was deleted afterwards.
  - The copy's `authority.json`, `targets.json` and `rates.json` came back rewritten.
  - The worktree's sha256 of those three files was unchanged, and `git status` showed nothing else changed.
  - Its kept text differs from round 7 only in the time, and it fails N1 alone.
- **Second fresh runs** of `pass_stub`, `fail_synced_falls`, `fail_saturate_unsized` and `fail_order_of_execution` (15:36 to 15:55): 76 lines each, 0 differing from their kept runs under `steady()`. You accepted that your whole run is the second run for the rest.
- Not run: the `old_scan_*` kept runs, which record round 4's gate.

**Break run.** 16:36 to 17:00, `--jobs 1`. First line `baseline: 926 tests and subtests pass on the unchanged copy, 0 fail, 0 skipped`, last line `145 of 145 breaks caught`.

## Where the brief did not fit the code as found
- **Line numbers had moved.** The flags paragraph was at README 255–262 and the comment at check.py about 533, not 260–262 and 477. The H4 passages were at 184–190 and about 560; 552–553 was the `synced` limit.
- **H2 "each kind again".** The README's kinds included "unsized literals of 32 and 33 bits", which N1 now refuses. Those kinds appear only as refused rows, or with leading zeros and a small value. The README's list is rewritten to say so.
- **H3.** The report does not give WD7's exact break texts. My B3 to B11 are written from its descriptions.
- **fail_unsized_packed** no longer fails N1 alone (see above).
- **PLAN.md:1201** names `gate_choices.timeout_s`, now `time_limits_s`. PLAN.md is not mine to change.
- **Two older breaks no longer applied** because round 8 moved their text: "a missing pass line does not stop the gate" and WD3's "unsized literal allowed". In the first final break run (16:08 to 16:34) they showed as NOT APPLIED. Two other breaks were not caught there:
  - WD4 B1: rule 10 no longer reads the widths report.
  - Limits typed equal to authority.json's.
  - I retargeted the two old breaks and added two tests; the second run caught 145 of 145.
- **One-busy-process rule.** `mutate.py` defaults to two breaks at once. I stopped that run, by its own task id, about 3 minutes after the break run began, and reran with `--jobs 1`. No gate D process was left on aibox.
- **The start gate.** Starting each of 30 runs through the shared queue would add minutes to each, so after the first run I put the other 29 into one start, as the coordinator's message allows.
- **A wrong time in my message to you.** I said the remakes started at 13:47; the log says 13:43.
- **Not addressed:** WD7's common point 1, that non-finite values in authority.json are not refused. It is not among H1 to H11.

## What is unverified
- **The `/tmp/pycache` entry.** It appears in the image's shared `/tmp` during the final runs. No gate D file names it, and the Hygiene test, which uses its own TMPDIR, passes. Its origin is not traced.
- **The H8 drift.** That 827/829/830 came from the stray `stubs/tmp*` directory and the per-file subtests is my belief; I did not reproduce it.
- **The cell-model sentence** (README 147) is reasoned from `simcells.v`'s definitions, not measured in this round.
- **Times are from a loaded machine**, load not recorded: compile at most 0.3 s, Yosys 1.3 s, and 79.7 s and 70.0 s on the 5360-bit stub.
- **H10 on other checkers.** "No honest checker is failed" is shown on the three honest parcels in the tree only.
- **26 of the 30 remade kept runs** have had no second fresh run; your whole controls run serves as their second run.
