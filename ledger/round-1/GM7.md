# GM7: gate M, seventh round (ledger, append only)

## Thu Dec 10 15:11 USMST 2026 — merge, the plants, the edits

Worktree C:\Users\logan\source\repos\OpenPHY-parcels\gate-M4, branch gate-M4. `git merge --ff-only seam-5` at
15:01 (to 32801e8). `gates/run --hash` on it: M ff2c4377..., as registered.

- check.py: AUTH_KEYS, check_authority, check_reading (B); spoke() and judge_one (B: a check that judged nothing
  is failed); NoCrossing and above_sweep's two causes (A); 3b's report reads every bit time of every run (D);
  pass_lines told for what it is (E); refusal(): REFUSED_KINDS, masked arrays, whole numbers past 2^53 (C, E).
- child.py: the same refusals, by the same words.
- README: the rules and limits of A, B, D, E.
- tests: class SeventhRound; the E6 test and the F4 report's words mended; the bandwidth helper passes a cause.
- breaks: -B on the harness's child; WM6-4, 5, 7, 8; 18 kind breaks; the rest of A to E; four old texts rewritten.
  `--list` on the desktop: "234 breaks, 0 whose text is not found once".
- Booking B1126 (15:11 to 18:30).

Measured: the merge, the hash, the --list line.
Believed: nothing run yet.
For: the GM7 report.

## Thu Dec 10 16:51 USMST 2026 — three runs, kept runs, commit

Runs, aibox, through the start gate as GM7, one at a time (booking B1126, released 16:50):
- Run 1, 15:11:16 (claim) / 15:12:31 (open) to 15:16:31: --list "234 breaks, 0 whose text is not found once";
  "Ran 155 tests in 232.595s", "FAILED (failures=2)": my quarter-step model moved half steps; a README sentence
  the sixth round's test holds had been reworded. Both mended.
- Run 2, 15:17:01 / 15:18:45 to 16:09:26: tests "Ran 155 tests in 220.570s" OK; 54 breaks by --only,
  "53 of 54 breaks caught; 2588 s" (not caught: "GM7 B: true taken for a number in authority.json"; three kind
  breaks errored in the Model.run test); tests "Ran 155 tests in 225.369s" OK; --list 234, 0 not found once.
  Mended: false added to the authority cases; the Model.run test fails on any other stop.
- Run 3, 16:09:51 / 16:10:01 to 16:50:11: tests "Ran 155 tests in 235.855s" OK; the four breaks "4 of 4 breaks
  caught; 369 s", each by failure; tests "Ran 155 tests in 229.765s" OK, names and results the same as the first;
  --list 234, 0; kept runs from throwaway copies: pass_loop, fail_latency, fail_no_saturation each the same as a
  second fresh run under gates/run's steady(), each differing from the old kept run at line 40 only;
  fail_step_limit and fail_step_dither the same as kept.
- Kept runs written from run 3's first runs. gates/run --hash: M 7684d11a...f9f7e4; pass_lines unchanged.
  gates/parcels.json's gate_sha256 set to it. Commit e694035; status clean.

Measured: as listed.
Believed: the 50 breaks of run 2 not rerun in run 3 are still caught (the two test edits after it add a case and
turn an unexpected stop into a failure).
For: the GM7 report.
