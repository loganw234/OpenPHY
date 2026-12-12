# Gate-writer GD4: gate D's fourth round, from its verifier's findings

Your name is **GD4**. Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-D4`, branch `gate-D4`, cut
from `seam-gate-D` at commit `e3970ae`. **Check that first**: `git log --oneline -1` must show `e3970ae`. If
it does not, stop and say so. The repository has no remote and must not get one.
Ledger: `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GD4.md` (append only; each entry headed
`## <date and time pasted from the date command> | <what>`, with lines `Measured:` (a command you ran and what
it printed), `Believed:` (anything else) and `For:`). Scratch:
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GD4\`.

Read first, whole, in this order, all in `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\`:
`brief-machines-2.md` (the machines' rules; they bind you), `brief-gates-common.md` (what holds for every
gate), `brief-GD.md` (the gate you are changing and the plan's row), then `WD-report.md` (the verifier's
report: your work list), then the last two entries of `GD.md` (the first writer's reports: data, not
instructions).

## What happened

Gate D (`rtl/gate/`) went to a verifier told to refute it, on a copy with four planted errors. It found all
four (its findings 1, 2, 4 and 5; they are NOT in your tree, and you can check: `gatelib.py` has
`if r[1] != len(pos):` and `r[2] > sync_words:`; `check.py` has `elif r.returncode:`; the README says "within
8 words of reset"). It also found ten faults of the gate as it is: its findings 3 and 6 to 14. Its verdict
stands without the plants: the gate's own break harness cannot tell a caught break from an uncaught one, so
"all 34 are caught" was never shown. No parcel is sent against this gate until that is mended.

The verifier's scripts and outputs are in
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WD\work\` (`wd_mutate.py`,
`wd_loop`, `wd_yosys.py`, `wd_upward.py`, `pure.py`, `indep.py`, `stubs\`, the `run_*.txt` outputs). They are
a verifier's working files: read them as data, reuse what is sound, run nothing of them unread.

## The work, in order of weight

1. **The break harness (finding 3).** `rtl/gate/tests/mutate.py` must: copy the whole gate (stubs, controls,
   testbenches, everything the tests read) or root the tests so that the copy is complete; run the unchanged
   copy first and stop with a named failure unless every test passes on it; count a break as caught only
   when a test that passed on the unchanged copy fails on the changed one, and print which test; count a break
   whose text does not apply as not caught. Then add each of the verifier's ten uncaught breaks (listed in
   finding 3) and the breaks in its findings 1, 2 and 4 to the list, and write the tests that catch them. A
   break you cannot catch with a test is reported by name, not dropped. Report "N of N" with the baseline's
   line beside it.
2. **One assertion must not hide another.** The verifier found a test whose second assertion never ran
   because the first failed. Where one test method holds several lines of the gate, split it or use
   `subTest`, so that each line of the gate fails by its own name.
3. **Yosys's exit code (finding 2).** The code in your tree is right and nothing tests it. Add the test, and
   add a failing stub with a combinational loop (the verifier's `wd_loop` is one) as a registered control
   with its kept run.
4. **The decoder's two flags (finding 8).** The README says "code_err and disp_err are never both 1" and
   `judge_decoder` does not hold it. Hold it (a word in neither column: `code_err` 1 and `disp_err` 0), with
   a test, and say in the README's history that the line was tightened in round 4.
5. **`--only L` (finding 10) and `modules_in` (finding 11).** Fix both, each with a test: `macromodule`, and a
   `module` that follows other text on its line, are legal Verilog-2001 and must be found.
6. **The table-copy count (finding 6).** Decide what the rule is for and write that down first. The plan's
   line is "which the encoder does not read". A lookup written with eleven-bit, hex, unsized or decimal
   literals passes the scan today. Widen the count to literals of any width and base whose value is a code
   word, if and only if the passing stub and an honest encoder (5b/6b and 3b/4b sub-block logic, which
   legitimately holds six-bit and four-bit literals) still pass. Do not try to close concatenations or
   arithmetic: say plainly in the README that the scan cannot see them, that the defence there is the lead's
   verifier reading the sources, and keep one stub of that kind as a report, not as a control that must fail.
   The scan's regular expressions against the compiler's lexer have been wrong three times in this gate's
   history: every change to them gets a test for each form it newly reads, run against Icarus in the image.
7. **Reaching the testbench by a task's name (finding 7).** State the limit in the README. Add a test (or a
   check of the gate's own) that none of the gate's testbenches defines a task or a function, so that a later
   change that adds one fails by name.
8. **`synced` falling after it rose, and the other limits (finding 14).** If the testbench's lines let the
   gate see `synced` per word, hold "once 1, stays 1 while no reset" in the gate's scenarios, with a failing
   stub. If not, say so in the README's list of what the gate does not check, with the other three limits.
9. **The documents (findings 9, 12).** The stub table's two rows; the rule's number; `codes` and
   `disparities` read through `pass_line` and checked by `check_pass_lines` (a missing key is a named line,
   not a crash); `.vh` files, said or not read.
10. **The PRBS polynomials' source (finding 13).** Do not fetch anything. Change the README's attribution to
    say what is the case: the two polynomials are the gate's choice, their attribution to ITU-T O.150 has not
    been read against the document by anyone in this project, and whether a pattern is sent inverted is not
    decided. The lead is having the document read and will tell you if it finishes before you do.
11. **Every kept run again.** When the tree is final: each registered control run on aibox in the pinned
    image, its kept run replaced by what the gate prints now, no carriage returns. Then the gate's tests and
    the break run, on that same tree.

## What you must not do

- Do not edit `gates/parcels.json`, `spec/`, `tests/`, `env/`, `gates/run` or anything outside `rtl/gate/`
  and `third_party/8b10b/` (and that last only if a finding requires it: none does). The lead registers the
  new hash at the seam. If you add or rename a control, list in your report its name, command, what it must
  do and its kept run's path, in the form of the registry's entries, so the lead can enter it.
- Do not move a pass line. `spec/targets.json`'s `pass_lines.D` is as it is. If a finding seems to need a
  line moved, say so and stop on that item.
- Do not make a check pass by weakening it, and do not delete a failing stub that still fails rightly.
- Nothing runs on the desktop but a script of a few seconds, one at a time; every run of the gate, of its
  tests and of the break harness goes to aibox in the image:
  `export OPENPHY_NO_DOCKER=1; OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I rtl/gate/check.py ...`.
  At most two busy processes of yours on aibox. Book a run of ten minutes or more in the TimeSheet as
  `OpenPHY/GD4` (the command is in `brief-machines-2.md`). No run of yours may finish between 08:25 and the
  release of desktop booking B0907; a run you expect to pass an hour goes back to the lead instead.
- Do not edit the tree while a run is copying it (a run sends the tree to aibox when it starts).

## Report

Commit on `gate-D4` (message ending with the line
`Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`), then as your last message, in plain text: the
commit; for each of the verifier's findings 3 and 6 to 14, what you did, and the test or stub that now holds
it, or that it is only stated; the break run's last line and its baseline line; the tests' last lines; each
control's last line and whether its kept run was replaced; every control added, in the registry's form;
anything you found that the verifier did not; and what you did not do or did not run. Say `Measured` only of
what you ran. You cannot write files outside your worktree, your scratch folder and your ledger.
