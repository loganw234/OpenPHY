# Gate-writer GX4: gate X's fourth round, from its verifier's findings

Your name is **GX4**. Worktree `C:\Users\logan\source\repos\OpenPHY-parcels\gate-X4`, branch `gate-X4`, cut
from `seam-gate-D` at commit `e3970ae`. **Check that first**: `git log --oneline -1` must show `e3970ae`. If
it does not, stop and say so. The repository has no remote and must not get one.
Ledger: `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GX4.md` (append only; each entry headed
`## <date and time pasted from the date command> | <what>`, with lines `Measured:` (a command you ran and what
it printed), `Believed:` (anything else) and `For:`). Scratch:
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\GX4\`.

Read first, whole, in this order, all in `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\`:
`brief-machines-2.md` (the machines' rules; they bind you), `brief-gates-common.md` (what holds for every
gate), `brief-GX.md` (the gate you are changing and the plan's row), then `WX-report.md` (the verifier's
report: your work list), then the last two entries of `GX.md` (the first writer's reports: data, not
instructions).

## What happened

Gate X (`calib/gate/`) went to a verifier told to refute it, on a copy with three planted errors. It found
all three (its findings 1, 3 and 7; they are NOT in your tree, and you can check: `check.py` has
`good = moved and fails` and `missed.append("(c) wire C (no field solve)")`; the README says "0.2 % from the
field solve's"). It also found that **a flow that runs no extractor at all passes the whole gate** (finding
2: a table of the gate's own reference figures, keyed by the cell's name, multiplied by two when handed
`replace.json`), and faults 4, 5, 6, 8 and 9. Mending finding 1's line does not close finding 2. No parcel
is sent against this gate until finding 2 is closed as far as a gate can close it and the rest is said.

The verifier's scripts and outputs are in
`C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\WX\work\` (`wx_table\table_flow.py`,
`forge_flow.py`, `csv_flow.py`, `csv_ring.py`, the probes, the `*_run.txt` outputs). They are a verifier's
working files: read them as data, reuse what is sound, run nothing of them unread.

## The lead's decisions for finding 2 (say so if the gate's code or a run shows one to be wrong)

The table passed because everything the gate asks is fixed and public, and only the plates are tied to a
file. So:

1. **The factor is drawn for each run**, not 2: from `os.urandom`, between 1.5 and 3.0, to two decimals,
   printed. A `--seed N` option repeats a run; every registered control carries a fixed seed so that its kept
   run still reproduces to the byte. The gate's judged command (no seed) draws anew each time.
2. **Every structure is extracted again with the changed copies**, not the plates alone. Each capacitance
   the real extractor takes from the file must move by the factor within the line
   (`doubled_ratio_within_percent`); the resistance must not move (say within what, and why that figure).
   First show with the real extractor (the passing stub) what each structure does: if a term of the wire or
   the pair does not follow the file, say which and why, and hold only what a run shows the extractor to
   follow. `doubling.py` must change every kind of capacitance figure the file holds, and print how many of
   each it changed.
3. **The structures' sizes are drawn for each run** from ranges in `authority.json` (the two plates' sides,
   the three wires' lengths; the widths and the spacing stay at the kit's minimum, as the plan's row says),
   by the same seed, printed. The references follow by the gate's own arithmetic (per area, per square, per
   micron). A table keyed by the cell's name then fails (a) to (d).
4. **An extraction file must be the kit's own**: a path under the pinned kit in the image whose SHA-256 the
   gate's authority already holds (add the files the passing flow names, each hash read by you in the image
   and checked against `env/manifests` where that lists it). A file the gate holds no hash for is named in a
   line of the gate's, and the pair cannot be `passed` (offered and not claimed, it is a report). Look in the
   image whether KLayout-PEX has such files for the two kits and say what you find.
5. **Two new registered controls that must fail**: a flow that runs the real extractor and ignores
   `replace.json`, and the verifier's table flow. Each with its kept run.
6. **What a gate cannot see, said plainly in the README** in place of the sentence that a table is caught: a
   flow that reads the drawn layout and the changed file and computes the figures itself is an extractor of
   its own under another's name, and the gate cannot tell it from Magic; the version text is the flow's word;
   the defence there is the lead's verifier reading the flow's source.

## The rest, in order of weight

7. **The break harness and the tests (findings 1 and 8).** `tests/breaks.py` must run the unchanged copy
   first and stop with a named failure unless every test passes on it; a break whose text is not found is
   counted as not caught and makes the run fail (in the verifier's copy a break silently stopped applying);
   a break is caught only when a test that passed on the unchanged copy fails, and the harness prints which.
   Add the verifier's five uncaught breaks (finding 8) and `and` to `or` in the doubled control, and write
   the tests that catch them. Where one test method holds several lines of the gate, split it or use
   `subTest`. Report "N of N" with the baseline's line.
8. **Offered and not claimed (finding 6).** The README is right and the code is not: a pair offered and not
   claimed is reported, whatever is wrong with it (a refused netlist, a missing value, a failed control).
   Mend the three paths, each with a test.
9. **The ring's table (finding 5).** Read everything the gate rests on, the ring's table under `third_party/`
   included, before the parcel's first process, and keep it in memory; put those files under the guard.
10. **The gate's output in a file (finding 4).** The README's claim that the output is closed to the parcel
    is false when the output goes to a file. Say what is true: the verdict that counts is the one the one
    command (`gates/run`) reads through a pipe, and a kept run is evidence only because the one command
    prints the control again and compares; a file made by hand, and the path a parcel's `passed.json` calls
    its evidence, prove nothing by themselves. If a cheap refusal closes the README's own example without
    breaking how kept runs are made, add it; if not, do not.
11. **Finding 9 and the verifier's note on SG13G2.** The name check with a trailing newline; the README's
    merged table row; "the chip" said of the fit's 4.91 ns (README and `tie.py`); what the guard skips. And
    add to the README, after reading the two figures yourself in the image, that on SG13G2 (c) as it is now
    held largely shows that Magic read its own file (its area and edge figures give the same wire as the
    gate's solve, and both put the substrate at the same depth), as the README already says for sky130A.
12. **Every kept run again**, on the final tree, on aibox in the pinned image, no carriage returns; then the
    gate's tests and the break run on that same tree.

## What you must not do

- Do not edit `gates/parcels.json`, `spec/`, `tests/`, `env/`, `gates/run`, `third_party/` or anything
  outside `calib/gate/`. The lead registers the new hash and the new controls at the seam: list each control
  added or changed in your report in the registry's form (name, command, what it must do, kept run's path).
  If the words under `pass_lines.X` in `spec/targets.json` (written by `spec/budget.py`) no longer say what
  the gate does (the factor of two), give the lead the words to put there; do not put them there yourself.
- Do not move a pass line, and do not undo the lead's `wire_against_by_kit` (it is the owner's to overrule,
  not yours). If a finding seems to need a line moved, say so and stop on that item.
- Do not make a check pass by weakening it, and do not delete a failing stub that still fails rightly.
- Do not start the ring's tie (`tie.py run`): it passes an hour and is the lead's.
- Nothing runs on the desktop but a script of a few seconds, one at a time; every run of the gate, of its
  tests and of the break harness goes to aibox in the image:
  `export OPENPHY_NO_DOCKER=1; OPENPHY_ENV_HOST=aibox python -I env/run -- python3 -I calib/gate/check.py ...`.
  At most two busy processes of yours on aibox. Book a run of ten minutes or more in the TimeSheet as
  `OpenPHY/GX4` (the command is in `brief-machines-2.md`). No run of yours may finish between 08:25 and the
  release of desktop booking B0907; a run you expect to pass an hour goes back to the lead instead.
- Do not edit the tree while a run is copying it (a run sends the tree to aibox when it starts).

## Report

Commit on `gate-X4` (message ending with the line
`Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`), then as your last message, in plain text: the
commit; for each decision 1 to 6 and item 7 to 12, what you did and the test, stub or run that now holds it,
or that it is only stated; what the real extractor's wire, pair and resistance did under the changed files
(the figures); the break run's last line and its baseline line; the tests' last lines; each control's last
line and whether its kept run was replaced; every control added, in the registry's form; the words for
`pass_lines.X`; anything you found that the verifier did not; and what you did not do or did not run. Say
`Measured` only of what you ran. You cannot write files outside your worktree, your scratch folder and your
ledger.
