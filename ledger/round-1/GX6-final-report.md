Saved by the lead from GX6's message of 2026-12-10 (saved within a few minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the session's transcript. GX6 is gate X's writer in
its sixth round (on gate-X4); this is its final report. The report's "&lt;" and "&gt;" are as the message carried them.

# GX6 report: gate X round 6, complete

All of round 6 and the lead's resume steps are done. Every round-6 commit is on gate-X4 (no remote, no push), and `git status` is clean at the last one.

## Commits and hash
| Commit | What it holds |
|---|---|
| c32bc58 | Round 6's code, tests, README and stubs |
| 5d7b67e | The "chosen after the margins were seen" sentence in `authority.json` and the README; the stale break file `doubled_and_made_or.txt` removed |
| d4c44b3 | The whole break run |
| **0c23c23** | The ten kept runs, made last, and `made.txt` |

`python -I -B gates/run --hash` at 0c23c23:
- X `f6466500c773f3818099fe5d66be4615cfd8be9a1e9770b8d308617dd29b437d`
- X pass_lines `bf45066872bb8506248e6514a1c9abfbdd48b7f1062499819f39021695948b00` (unchanged)

## Correction to the 08:00 report
The 08:00 report said the stopped break run wrote nothing into the tree. That was wrong.
- Stopping its task at 07:59 did not stop env/run. The run went on on aibox until about 08:07, and its files then reached the worktree: `result.txt` is dated 08:07:37 and ends "72 of 72 caught".
- It finished before 08:25, but it broke the lead's 07:58 rule of one process at a time.
- At 09:53 I put those files back to c32bc58's and kept none of them.
- The ledger has a correction entry.

## Points 1 to 3 of the resume
1. **Suite run twice, test names compared.** Both runs were on 5d7b67e, one after the other (09:54 to 09:57), as `breaks.py` runs it (`-v`).
   - Each run: 111 tests, OK.
   - The same 111 test ids came out in the same order. The whole output was identical apart from the "Ran" line.
   - No test id contains a temporary path.
2. **Whole break run** on 5d7b67e, booked as B1043, two processes, 10:00:06 to 10:22:10, exit 0.
   - Baseline line: `baseline: 111 tests, every one passed on the unchanged copy (Ran 111 tests in 66.249s; OK)`
   - Last line: `breaks: 72 of 72 caught`
3. **Kept runs made again, last.** All ten ran at seed 25 on d4c44b3 (clean tree), one at a time, through `env/run -- python3 -I -B calib/gate/check.py <the table's arguments>`.
   - First round 10:22 to 10:39, kept; a second fresh run of each 10:39 to 10:58.
   - Compared under `steady()`, copied exactly from gates/run lines 565–573: **no line differs in any of the ten.** The c32bc58 kept runs also equal the new ones under `steady()`.
   - The tests after the final commit: 111, OK.

Last lines of the kept runs (counts are passed / failed / reported):

| Kept run | Counts | Last line |
|---|---|---|
| pass | 30/0/53 | GATE X: PASSED |
| fail_gap | 39/2/61 | GATE X: NOT PASSED |
| fail_overclaim | 29/1/53 | GATE X: NOT PASSED |
| fail_voice | 8/5/41 | GATE X: NOT PASSED |
| fail_ignores_copy | 17/15/53 | GATE X: NOT PASSED |
| fail_table | 10/30/59 | GATE X: NOT PASSED |
| fail_one_number | 19/13/53 | GATE X: NOT PASSED |
| fail_mean | 17/15/53 | GATE X: NOT PASSED |
| fail_perimeter | 25/7/53 | GATE X: NOT PASSED |
| fail_sideoverlap | 27/5/53 | GATE X: NOT PASSED |

## Point 5: time of the ten controls
This branch's gates/run has no `--controls=X --jobs 1`, so I could not measure that command itself. Run one at a time through env/run, as it would run them:
- the ten took **1007 s** of wall time in the first round and **1159 s** in the second, about 17 to 19 minutes;
- the gate's own "in N s" lines add up to 919 s for the first round.

## Departures the lead took
`authority.json` (`why_kinds`) and the README now say that the range 2.25 to 6.00 and the 5/4 ratio were chosen in round 6. The choice came after WX3's cheats and the Magic probes, and the range and ratio were kept after the cheats' margins were computed over seeds 0 to 99999 on both kits. The margins seen are stated with them:
- another kind's factor: at least 20.0 % away;
- wires answered by area / overlap / sideoverlap / sidewall: at least 18.9 / 12.8 / 12.9 / 12.9 %;
- one number for all: at least 41.8 %;
- the mean: 52.4 %;
- a kind left at 1: at least 46.7 %;
- WX3's perimeter flow: 55.6 %;
- the wires answered by the perimeter kind alone met their lines at every draw.

It also records that the lead took the range and the two-copy side structure in place of the brief's. The README also says that env/run brings back files a run writes but not files it removes, so a stale break file has to be removed by hand.

## The rest of round 6
Unchanged from the 08:00 report:
- **The nine points.** All done. Point 1's open part (making the kept runs last and the second-run comparison) and point 8's final break run are now done above.
- **Kinds, structures and lines:**
  - plate per area: overlap;
  - side, first copy over a second copy with sideoverlap at 1: sideoverlap;
  - Metal1 square per area: area;
  - pair coupling: sidewall;
  - each wire: (f_area·A + f_perimeter·P)/(A+P);
  - resistance: 1;
  - all within 10 %.
- **Arithmetic over the draws:** 200000 kit-draws; every cheat in the brief failed at every draw, with the margins above.
- **New draw at seed 25:**
  - factors: area 4.73, overlap 2.97, perimeter 5.99, sideoverlap 3.75, sidewall 2.37;
  - SG13G2: plates 114/23, squares 75/38, side 200, long wire 362, wire 100, pair 194 µm;
  - sky130A: plates 83/37, squares 125/35, side 141, long wire 153, wire 184, pair 130 µm.
- **Planted findings:** none of the four is in the tree.
- **Registry entries.** Each command is `calib/gate/check.py --flow calib/gate/stubs/<flow> --passed calib/gate/stubs/<passed> --ring calib/gate/stubs/pass_ring.py --seed 25`; "kept" is `calib/gate/controls/<name>.txt`.

| name | flow | passed | must |
|---|---|---|---|
| pass | pass_flow.py | pass_passed.json | pass |
| fail_gap | fail_gap_flow.py | fail_gap_passed.json | fail |
| fail_overclaim | pass_flow.py | fail_overclaim_passed.json | fail |
| fail_voice | fail_voice_flow.py | pass_passed.json | fail |
| fail_ignores_copy | fail_ignores_copy_flow.py | pass_passed.json | fail |
| fail_table | fail_table_flow.py | fail_table_passed.json | fail |
| fail_one_number | fail_one_number_flow.py | pass_passed.json | fail |
| fail_mean | fail_mean_flow.py | pass_passed.json | fail |
| fail_perimeter | fail_perimeter_flow.py | pass_passed.json | fail |
| fail_sideoverlap | fail_sideoverlap_flow.py | pass_passed.json | fail |

- **Sentence for `pass_lines.X.rests_on.doubled_ratio_within_percent`:** "The changed-file control (GX6): each kit's extraction files copied with every capacitance figure times its kind's factor (five kinds, 2.25 to 6.00, any two in a ratio of at least 5/4), and for the side structure a second copy with the sideoverlap kind at 1; each structure must move by its own kind's factor (plate per area: overlap; side, first copy over second: sideoverlap; Metal1 square per area: area; pair coupling: sidewall; each wire: (f_area A + f_perimeter P)/(A+P) in the file's own terms) and the resistance by 1, within 10 %; Magic 8.3.706 followed each to four places at the probed seeds, and another kind's factor is at least 20 % away."
- **Where the brief did not fit:**
  - the range 2.25 to 6.00;
  - the side held by a ratio of two copies;
  - the break run with `-f` and two workers;
  - "must then miss (a)" and the nan branches removed, because they could not fail;
  - wires answered by the perimeter kind alone are not seen by the wire lines. That flow is caught by the square and side lines.

## Unverified
- **Magic's fringe rule is believed, not read from its source.** The two-copy cancellation was shown only at seeds 25, 101, 2026, 7, 1, 2 and 3.
- **`KeptRuns` cannot check the extractor's or FasterCap's figures.** Only the one command's comparison sees those.
- **The time under the seam's `--controls=X --jobs 1` was not measured.**

Booking B1043 was released at 11:01, and nothing of mine runs on aibox. The ledger entries are appended to `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\GX4.md`.
