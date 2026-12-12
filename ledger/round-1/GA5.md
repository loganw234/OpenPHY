## 2026-12-10 03:17:34 -0700 | GA5 starts: gate A round 5, worktree gate-A5 at ed92c16

Measured: git log --oneline -1 in C:/Users/logan/source/repos/OpenPHY-parcels/gate-A5 printed ed92c16 (the lead's spec commit), as the brief says. Read: brief-machines-2, brief-gates-common, brief-GA, WA-report, the last two entries of GA.md, the gate A block of audit-break-harnesses.md.
Measured (aibox, one process at a time, pinned image): part runs on the new stubs and on the passing stub, in scratchpad GA5/run_*.txt: pass_tool part run 92 passed 0 failed; fail_reads_the_gate fails only the line named run; fail_vague_refusal fails 24 lines of check 2 only; fail_any_pin fails 3 lines of 1d only (the NAND's second input of each kit); fail_clamp 24 of check 2; fail_axes_file_order 3 of 3b.
Believed: the work below (toolworker watch, check 2 near cases and message contract, NAND pins, pass lines read from spec, harness rules, README) is not done yet at this entry.
For: GA5.
## 2026-12-10 04:50:05 -0700 | GA5 done: gate A round 5 committed on gate-A5

Measured (aibox, pinned image): full tests on the final tree: Ran 7 tests, OK, 275 of 275 breaks caught, baseline 50 of 50, 0 skipped (controls/tests.txt). Kept controls regenerated on the same tree: pass_tool 98 passed 0 failed GATE A: PASSED; fail_axes_file_order 3 failed (3b); fail_clamp 24 (check 2); fail_vague_refusal 24 (check 2); fail_any_pin 3 (1d); fail_reads_the_gate 1 (run); fail_speaks 3 (4b); all NOT PASSED.
Believed: uncovered.py not rerun; gate hash not computed; gates/parcels.json not edited (not mine), so the three new controls are unregistered.
For: lead.
