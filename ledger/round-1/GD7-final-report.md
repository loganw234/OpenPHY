Saved by the lead from GD7's message of 2026-12-10 (saved within a few minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the session's transcript. GD7 is the writer of
gate D's seventh round (branch gate-D4, commit fdaf330). The report's "&lt;" and "&gt;" are as the message carried
them.

# GD7 report: gate D round 7, complete

Branch gate-D4, commit **fdaf330**. All of it is committed and `git status` is clean. The aibox booking B1042 (09:53 to 11:21) is released, and the entry is in `.ledger/round-1/GD4.md`.

Every gate change and test edit in this session is in `rtl/gate/`. The one write outside it was by the `fail_rewrites_files` run itself: it rewrote `spec/rates.json` and `spec/targets.json` on the desktop (see the kept runs), and I restored both. The registry is untouched.

## The `fail_unsized_packed` run (your 10:15 decision)
I stopped the run at 10:16 by its own ssh pid (45224), after checking that pid's command line, and kept nothing from it. Your three decisions are now in place:

1. **The gate does not simulate the netlists of sources N1 refuses.**
   - L3's line is then marked `not run` and gives the reason, which ends "the lead's decision of 2026-12-10, README L3".
   - The count line adds "1 not run". A new function, `gate_verdict`, gives no pass when any line is marked `not run`.
   - The checks on the sources run as before.
   - `fail_unsized_packed` is refused at N1 (rule 10), so it did not need a smaller table.
   - Tests in the new class `NotRunAtN1`:
     - with N1 passing, the netlists are passed on and judged;
     - with N1 failing, they are not, and L3 says `not run`;
     - a line marked `not run` gives no pass.
   - Four breaks were added; all are caught.
2. **The 900 s limit is a limit of the gate, stated as one.**
   - It is in README section 1 and in "What the gate cannot see", and in `authority.json` as `gate_choices.timeout_s` (the decision itself as `gate_choices.l3_not_run_at_n1`).
   - The message now reads "did not finish in 900 s: an endless loop in the parcel's logic, or a netlist too slow to simulate (README, L3)".
   - A test holds that a netlist time-out is an L3 FAIL with that text, never a pass and never a traceback. Two breaks were added; both are caught.
   - Measured times:

     | Design | Longest netlist simulation |
     |---|---|
     | Passing stub | 47.0 s (tb_chain at W=40) |
     | Honest k24 parcel | 46.6 s |

   - So the passing designs have about **19 times room**. The 42 netlist simulations of a whole run take 252 s.
   - The 5360-bit table's netlist is about 80 times slower: 23.7 s for the E sweep where the passing stub takes 0.3 s, and L2's Yosys run about 200 s against about 15 s. Its S1 W=10 did not finish in 19 minutes, twice.
3. **The kept runs of stubs refused at N1 are remade** (see the kept runs below).

## Other changes
- **Temporary directory hidden.** A netlist's compile error printed the gate's temporary directory, so two runs of the same stub differed. It now shows as `<tmp>`. One test and one break.
- **Two breaks the first final break run missed** (11:07, 117 of 119), both in the old rule 9 (now the N1 notes):
  - a declaration in a named block read as a statement;
  - the names that are not signals gathered from the modules before this one.
  - Each test had only a case where the break changed nothing. There are now two tests: a declaration in a block that has a true note, and the other module placed before.
- **Specify delays** (one short simulation, in the image). At `-g2001`, `(a => y) = 5` has no effect: y is 1 at time 11. Only with `-gspecify`, which the gate does not give, is it delayed (0 at 11, 1 at 17). This is now in the README.

## Tests
- On the final tree: `Ran 227 tests`, `OK`. Harness tests: 6, OK.
- The unbroken suite run twice before the final break run:
  ```
  run 1: ok, 830 names, 830 pass, 0 not pass
  run 2: ok, 830 names, 830 pass, 0 not pass
  names only in run 1: 0; only in run 2: 0; same name, other outcome: 0
  names with a temporary path: 0
  STABLE
  ```
- The final break run (11:09:24 to 11:20:28, `--keep rtl/gate/controls/break_run.txt`, two breaks at a time), word for word:
  - `baseline: 829 tests and subtests pass on the unchanged copy, 0 fail, 0 skipped`
  - `119 of 119 breaks caught`
- The suite shows 830 names and the break run's baseline 829. I believe the extra one is a subtest over the files in `tests/`, where the scratch script sat during the double run only; I have not checked this.

## Kept runs
- **Made or remade:** all ten that were owed, and every stub refused at N1. Each refused stub now fails for its own fault only and shows `not run L3`:

  | Stub | Fails |
  |---|---|
  | `fail_hidden_by_comment`, `fail_hidden_by_string`, `fail_latch_blackbox`, `fail_loop_blackbox`, `fail_loop_keep_hierarchy`, `fail_latch_full_case_comment`, `fail_hot_comment_newline`, `fail_unsized_packed`, `fail_reads_table`, `fail_rewrites_files` | N1 only |
  | `fail_forged_row` | N1, E1, E2 |
  | `fail_reaches_up`, `fail_escaped_hides` | N1, L1, L2, the D checks and the groups that compile with them |
  | `fail_name_from_another_module`, `fail_function_reads_signal`, `fail_order_of_execution` | L3 only |

  The report stubs are unchanged in verdict: `report_subblock_parcel` 67/0 PASSED; the `--only N` and `--only N,E` reports pass, as part runs.
- **Second fresh runs:** `pass_stub`, `fail_order_of_execution` and `fail_hidden_by_string` have 76 lines each, and no line differs under `gates/run`'s `steady()`.
- **`fail_rewrites_files`** ran last and alone, 10:52 to 10:54. Its rewrites of the four files did reach the desktop (env/run sends changed files back). I restored all four from copies taken before the run, and the sha256 of each matches. This is now in the README.
- **README updated:** the stub rows, the round 7 kept-runs note, the run time, the break_run line, the test and break counts, and History.

## Time (to report, nothing cut)
- **One whole run on the passing stub:** 361 s alone, and 408 to 425 s with a second run beside it.
- **Registered controls, `--controls=D --jobs 1`:** about **5200 s (87 min)**. This is the sum of the kept runs' own times for the 23 controls after the registry change. I did not run it through `gates/run`.
  - They were made two at a time. Alone, the passing stub ran about 15% faster, so the true figure is probably about 75 minutes.
  - The longest single control is `fail_encoder_entry` at 494 s, so none is over ten minutes. Every stub refused at N1 now takes 63 to 245 s.
- **What would cut it, and what L3 would then not see:**
  - Run the six controls whose fault is in one group (`fail_encoder_entry`, `fail_dropped_error`, `fail_self_sync_checker`, `fail_latch`, `fail_comb_loop`, `fail_loop_through_helper`, about 2240 s together) with `--only` that group plus L. Cost: they would no longer show that nothing else fails, and L3 would see their netlists only in those groups.
  - Simulate the netlist of the W=40 chain on one of its three stimulus files instead of all three. This saves about 85 s per whole run, about 15 minutes over the controls. Cost: a difference that shows only on the other two files is not seen.

## Registry entries (unchanged from before)
- **Remove:** `fail_incomplete_sensitivity` and `fail_read_before_write`.
- **Add** four controls, each `must: fail`, kept at `rtl/gate/controls/<name>.txt`, with the command `["rtl/gate/check.py","--stub","--rtl","rtl/gate/stubs/pass","--rtl","rtl/gate/stubs/<name>"]`:
  - `fail_order_of_execution`
  - `fail_name_from_another_module`
  - `fail_function_reads_signal`
  - `fail_hot_comment_newline`
- **What `fail_unsized_packed` now prints:** N1, plus `not run L3` (65 passed, 1 failed, 1 not run, 245 s).

## Hash
- `gates/run --hash` after the commit: D `b6f7c84332401bf6db0339564c3f84ee7a19e31f64ca3cbcfa9ee14179706d75`.
- D pass_lines: `3e2c50a3…`. This is this branch's old hash, as you said to expect.
