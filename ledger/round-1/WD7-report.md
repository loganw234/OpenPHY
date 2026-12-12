Saved by the lead from WD7's message of 2026-12-10 (saved within a few minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the session's transcript. WD7 is the verifier of
gate D after its seventh round, on a copy of seam-5 at 1efab3e in which the lead had planted four errors
(key-WD7.md). The report's "&lt;", "&gt;" and "&amp;" are as the message carried them.

# WD7 report: gate D after round 7

The most serious result: a whole parcel got **`GATE D: PASSED`** even though its checker has two faults. Its `synced` output drops for one cycle, and Yosys builds its saturation compare as a constant 0, so its netlist is not the source. Of my 11 breaks to the new L3 code, the suite misses 7. One of them stops comparing the monitors' Q lines, which are the only lines that show `synced` and the running disparities on every cycle.

All runs went to aibox through env/run in the pinned image, one at a time. They ran from my copy `work/run`, between 11:44 and 12:55 desktop time. The aibox booking was B1085 (11:50 to 14:25), released at 12:56. `tree\` was not touched: a recursive diff of `work/run` against `tree` shows no difference outside `build/` and `wd7/`, and there are no leftovers. I started no run after 12:42.

## Findings, most serious first

1. **A parcel passes the whole gate with a fault L3 cannot see. A limit the README dropped is still true.**
   - **Run:** `a10_whole` is the honest sub-block encoder and decoder, the passing stubs, and my `wd7/p/a10_chk/prbs_chk.v`. It gave `67 passed, 0 failed, 5 reports in 366 s` and `GATE D: PASSED`, exit 0 (`work/run/build/wd7/gate/a10_whole.txt`).
   - **What the checker does:**
     - (a) `assign synced = sy & (tick != 16'd100);` makes `synced` fall for one cycle, 100 cycles after reset.
     - (b) It saturates with `err <= (sum33 > 'hFFFF_FFFF) ? 32'hFFFF_FFFF : sum33[31:0];`.
   - **(a) is a removed limit that still holds.** "`synced` falling after it first rose" was stated in `before/rtl/gate/README.md` lines 413 and 593. It is gone from the tree's README: from "What this gate does not check" (546 to 570) and from History. No check judges a fall. `mon_prbs` prints `sy`, but source and netlist agree, so L3 passes too. The same result appears in the part run `a8_NLP`: all 18 P lines PASS and L3 PASS.
   - **(b) shows Yosys reading a legal 32-bit unsized literal differently from Icarus.**
     - `work/run/build/wd7/quick/demo_sat.txt`: the source gives `y=1` at sum = 33'h100000000 and 33'h100000005. The netlist from the gate's own L3 script gives `y=0`, and its text is `assign y = 1'h0;`.
     - Rule 10 lets this literal through, as it does `'h8000_0000`, `'sh8000_0000`, `'d4294967295`, `4294967295`, `'o37777777777` and the 32-digit binary form (`n1probe.txt`).
     - The README never says this. The GD7 part-way report knew that "Yosys sign-extends 'hFFFF_FFFF" and left it to L3. L3 sees it only when it changes a printed line. Here it does not: the count never passes 2^32, which README 563 states.
     - So **README 260 to 262** ("where Icarus and Yosys differ on an expression the parcel's output differs ... and L3 fails it") and the comment at **check.py 477** are overstated. README 546 states the true limit.

2. **The tests miss 7 of my 11 breaks to the L3 code.** Run: `mutate.py --jobs 1 --breaks`, 19:45 to 19:49 aibox time. Baseline 827; overall `14 of 21 breaks caught` (`work/run/build/wd7/suite/mutate.txt`). Not caught, all "every test that passed on the unchanged copy passes":

   | Break | What it does |
   |---|---|
   | B3 | Q dropped from `L3_LETTERS`: the monitors' lines are not compared |
   | B5 | The aligner's testbench gets the W=10 netlist at every width |
   | B6 | A netlist Yosys did not write is skipped silently |
   | B8 | A Yosys datdir with no `simcells.v` is accepted |
   | B9 | A decimal ten-bit literal of x digits is not counted |
   | B10 | `missing` (the run did not reach the netlist) is taken as a netlist |
   | B11 | `mon_prbs` is not compiled |

   - Caught: B1, B2, B4 and B7.
   - B6 swaps in an attribute that may not exist (`self.l3_skipped`). Either way, no test reaches that path.

3. **The plan's A6 paragraph is wrong on the limit and out of date.**
   - `PLAN.md` 1199 says "does not finish in 600 s". The code (check.py 36), authority.json timeout_s and README 51 and 129 all say 900 s.
   - `PLAN.md` 1204 says "no verifier has ... measured the 47 s yet". I measured the passing stub's tb_chain W=40 netlist run at 59.2, 58.5 and 55.2 s; the source runs took 6.3 to 6.9 s; aibox load was 11 to 12.5 on 12 CPUs (`quick/measure47.txt`). That leaves about 15 times room, not the 19 times authority.json states.
   - The lead's ledger entry of 10:14:36 says "For: ... the plan's A7", but the paragraph is in A6.

4. **z is not treated as an unknown, against the text.**
   - gatelib's `_UNKNOWN = re.compile(r"[xX]")` matches only x. `compare_runs`'s own docstring, README 77 to 78, 391, 647 and 825, and PLAN 1197 all say an x or z fails.
   - In demo_sat, two runs that both print `zzz` give `[]`, which is a pass. Two runs that both print `XXX` fail.
   - No test has a z case, so README 647 ("tested on ... an x or z in either") is untrue.
   - In practice my parcels with z outputs still failed, because Yosys turned the z into 0, and L3 caught that as a difference:
     - `a2_NLA` (dout z before aligned): source `A 0 0 0 zzz`, netlist `000`.
     - `a11_NLED` and `a11_whole` (encoder code z when k_err is set): source `E 0 1 0 z 0 1`, netlist `0`.
   - No gate-level pass came from this.

5. **The README says some outputs are not checked, but L3 now fails them.**
   - README 558 (and 184 to 190) says the encoder's outputs when `k_err` is set are not checked. README 552 to 553 says the same for dout before `aligned`.
   - L3 fails all of them:
     - `a5_NLED`: code is x when k_err is set, L3 FAIL.
     - `a11`: the same with z.
     - `a3_NLA`: an honest dout register with no reset, x before aligned, gives L3 FAIL "unknown value".
   - README 145 to 146 does state the stricter rule. The two passages contradict each other. This errs strict, not lax.

6. **Some numbers that decide a verdict are typed in code.**
   - `TIMEOUT_S = 900` is typed at check.py 36. The test only checks that it equals authority.json (test_gate 1353).
   - The Yosys timeout of 900 is typed again at check.py 657 and 659. It is in neither authority.json nor the README.
   - The iverilog compiles have no limit at all.

7. **The tree is not the commit the writer reported, and the test count does not match.**
   - `gates/run --hash` on the tree as received gives D `b9cf466d…` and pass_lines `55068ad5…`. Both match the registry. The writer's final report gives `b6f7c843…`, so the lines that differ are unknown (I had no git).
   - The suite gives **827** names in three runs: two plain and one in a mutate copy. All pass, with the same names, no temporary paths, and 227 tests.
   - The writer reported 830, and README 675 and `controls/break_run.txt` say 829. Neither number holds on this tree.
   - `test_files_are_lf` makes one subtest per file in rtl/gate: 100 files give 101 names. The count therefore moves with the number of files, and the writer's 830 against 829 fits a stray file. The reason for 827 is not shown.

8. **The decision to drop the strict-width flag rests on expressions N1 refuses.**
   - I remade the whole of `expr_widths` (all 36 rows, including the 7 rows the part-way report quotes). It is byte-identical to the kept table, at 27 against 23.
   - 10 of the 36 rows use unsized literals wider than 32 bits, which rule 10 refuses (rows 1, 4, 5, 6, 14, 22, 24, 25, 35, 36).
   - On the 26 rows a parcel may write, `-gstrict-expr-width` agrees with Yosys more often: 22 against 20. So 27 against 23 comes from the choice of expressions.
   - The honest expression the tools read differently is `sum33 > 'hFFFF_FFFF` (finding 1).

9. **The pass lines are not read whole.** `probe_lines.txt`, in a copy:
   - An unknown key (`codez`) is accepted silently.
   - `comma_lock_words -1` and `prbs_sync_words 10**9` are accepted, because P0 checks only for a whole number (check.py 131).
   - A missing `rests_on` is accepted.
   - NaN, a float, a string or a list is refused, which is correct.

10. **Some module names are reserved, and the README does not say so.**
    - `a6`: a helper module named `mon_chain` passes N1, L0, L1, L2, E and D. It then fails all of S at compile with "already declared" (`a6_NLS`).
    - An honest parcel can trip on this. It errs strict.

11. **Minor.**
    - Leftovers: tests make 14 `mkdtemp` directories and remove 2. `write_files` (test_gate 72) is never cleaned up, so each suite run leaves directories in /tmp.
    - test_gate 1646: a child Python started with `-I` and no `-B`.
    - test_gate 1724: `sys.executable` is used as vvp.
    - The README does not state that the cell models propagate x more pessimistically than the RTL. Zero delay is stated at 566.
    - The README does not state that the enc/dec sweeps never apply an x or z input.

## Limits table

My list is in `work/my-limits.md`. Each item is followed by where the README states it, or the finding it becomes.

| # | Limit | Where |
|---|---|---|
| 1 | Only printed lines are compared | stated at README 546-547 |
| 2 | Nothing judged before or during reset | stated at 75-77, 561 |
| 3 | Only the vectors the gate drives | stated at 546, 560-564 |
| 4 | Enc/dec never given an x or z input | a finding (11) |
| 5 | z is not an unknown | a finding (4) |
| 6 | An honest x on a printed line fails | stated at 145-146; contradicted at 184-190, 552-553, 558 (finding 5) |
| 7 | Memory initial values may survive | stated at 74, and measured true: `a1_NLP`'s memory-initialised netlist starts `xxx` and fails L3. My doubt was wrong |
| 8 | Register with an initial value and no reset fails | stated at 74-75, 146 (`a4_NLP` fails L3) |
| 9 | Time limits | 900 s simulation stated at 51-52, 129; Yosys 900 s and no compile limit are a finding (6) |
| 10 | L3 not run when N1 fails | stated at 42-48, 131 |
| 11 | Only the gate's configurations | stated at 390-391 |
| 12 | Cell-model x pessimism | a finding (11); zero delay stated at 566-567 |
| 13 | Another synthesis tool | stated at 102, 547 |
| 14 | Width differences seen only if printed | a finding (1, 8): overstated at 260-262 |
| 15 | N1's forms of a table copy | stated at 124-127, 326-346, 540-545 |
| 16 | N1 notes fail nothing | stated at 116-120 |
| 17 | Files G1 does not guard | stated at 716-722 |
| 18 | C1 on Linux only | stated at 733-736 |
| 19 | Orders and widths | stated at 390, 400-403, 562 |
| 20 | `--only` gives no verdict | stated at 20-21 |
| 21 | Timing, single clock | timing stated at 566-567; single clock and reset not stated, a finding (minor) |
| 22 | dout before aligned not checked | stated at 552-553 |
| + | `synced` falling after it rose | a finding (1): removed, still true |

## The eight common points

1. **Non-finite figures.** NaN, float and string pass lines are refused at P0 (run). Non-finite values in authority.json were checked by reading only: they are not refused.
2. **Where the verdict's values live.** Finding 6.
3. **Pass lines read whole.** Finding 9; 9 cases run.
4. **Kept runs, registry, hashes.**
   - The hash matches the registry; the writer's hash does not (finding 7).
   - The registry has 23 controls: 2 out and 4 in, as stated.
   - I read all 23 kept runs; each last line matches its `must`.
   - The 8 controls I reran are each identical to their kept run under `steady()`. Line counts: 76 each, 75 for fail_reads_table and report_dec_k24.
5. **Children `-I -B`, leftovers.** mutate and harness children carry `-I -B`. The minor gaps and the /tmp leftovers are in finding 11. The tree copy had no leftovers after the suite, mutate and every run.
6. **Can the tests fail.**
   - Suite once: 227 tests, OK. Harness: 6, OK.
   - My breaks: 11 made, 4 caught (finding 2).
   - The writer's breaks: 10 remade, including all 5 L3 ones, and 10 of 10 caught.
   - Suite twice: 827 names each, with names and outcomes identical.
7. **Unexpected errors.** No traceback in any of my runs. mutate's exit 1 is from the uncaught breaks.
8. **Is the text true.** Findings 1, 3, 4, 5, 7 and 8.

## The ten brief points

1. **Make L3 lie.** `a10_whole` passes with a netlist that differs from the source (finding 1). With z, L3 lies only in the unit probe (finding 4).
2. **Honest parcels that fail; one netlist time.** `a3` (no-reset dout), `a4` (initialised register), `a5`/`a11` (x or z when k_err), `a6` (helper named `mon_chain`) all fail. The tb_chain W=40 netlist run took 55 to 59 s.
3. **When L3 does not run.** Three controls show `not run L3` and NOT PASSED: hot_comment_newline, unsized_packed, reads_table. The test `NotRunAtN1` also covers it.
4. **The comparison itself.** Line order with `max()`, letters, and unknowns: B1, B2 and B7 are caught; B3 is not; z is not caught.
5. **Rules 7, 8, 10 at their boundaries.**
   - Rule 8: wherever the gate lets a whitespace or hot-comment form through, Yosys builds a latch, which L2 catches. CR, VT and FF are refused by rule 1.
   - Rule 7: `( * keep * )` is let through. I did not test whether Yosys acts on it.
   - Rule 10: finding 1.
   - The report that was rule 9: covered by the writer's breaks (caught) and by reading.
6. **`expr_widths`.** Finding 8.
7. **Stubs.** The new L3 stubs all fail on L3 alone, with the same first message, `A 1 1 0 000` against `3ff`.
8. **Controls.** I ran pass_stub, fail_order_of_execution, fail_name_from_another_module, fail_function_reads_signal, fail_hot_comment_newline, fail_unsized_packed, fail_reads_table and report_dec_k24_parcel; all are identical to their kept runs. The other 15 I checked by reading.
9. **Tests against their names; 830 against 829.** Findings 2 and 7.
10. **The text.** Findings 3, 5 and 7. The counts of 17 configurations and 42 runs are reproduced.

## Not checked

- fail_rewrites_files was not run. A throwaway copy exists at `work/throwaway`; I only read the kept run.
- Whether Yosys acts on `( * keep * )`.
- Non-finite values in authority.json (read, not run).
- The writer's claim about `specify`.
- The netlist simulation time on an idle aibox.
- Whether the 15 controls I did not rerun still reproduce.
- Which lines the lead altered: I made no attempt to tell them from real faults.

## What was run and what was only read

**Run on aibox:**
- The suite plan: outcomes ×3, `unittest -v`, harness, `expr_widths`, `--hash`, mutate.
- The attack runs:
  - Part runs: a1/a4/a7/a8 with N,L,P; a2/a3 with N,L,A; a5/a6/a11 with N,L,E,D; a6 with N,L,S.
  - Whole runs: a10 and a11.
- The probes: demo_sat, n1probe, probe_lines, measure47.
- 8 controls.

**Only read:** check.py, gatelib.py, the tests, the README, PLAN A6, the registry, the claims, the other 15 kept runs.

Output and scripts are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD7\work\`; run outputs are under `run\build\wd7\`.
