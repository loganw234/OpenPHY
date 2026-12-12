# GM6: gate M, sixth round (ledger, append only)

## Thu Dec 10 12:08 USMST 2026 — merge, the plants, the edits, two test runs

Worktree C:\Users\logan\source\repos\OpenPHY-parcels\gate-M4, branch gate-M4. `git merge seam-5` (cdfc616) at
11:53: no conflict; model/gate and the two test files unchanged by it.

- The plants, none in this tree: check.py `decimator` gives `number(v.get("gain"))` for a gain; the test of
  1a, 1b and 1c's unreadable figures loops over 1a and 1c; README says a bandwidth with no crossing is failed
  the same way; README has "A model that hangs. There is no timeout". `gates/run --hash` before any edit:
  M d584157d..., as registered on the seam.
- check.py: read_object (E3), LINE_KEYS/CONTROL_KEYS/check_lines (E2), main reads every file whole and runs no
  model on a fault of the gate's own files; whole() and number() refuse numbers past 2^53; latency_words a
  whole number at least 1, dpc_steps_per_ui a whole number at least 2, and the bounds between keys (E5b);
  above_sweep for 1a and 1c (E6); the report to F4 gives the measured change beside the declared (E5a,
  authority gate_choices.declared_steps_tolerance_steps 1e-6); Model.run refuses a result not of real numbers.
- child.py: refuses a result not of real numbers before any cast (E4).
- tests: class SixthRound (16 tests); two existing tests mended (TheVerdict's reading test now patches
  read_object and a part run without 3b reads no setting; the lane test's 128.0 is int); `-B` on the two
  subprocesses (E8).
- breaks: WM5's eight with this tree's texts; 23 GM6 breaks; five old breaks' texts rewritten for the new code.
  191 in all, each text found once.

Runs, aibox, image, one at a time (booking B1090, 12:03 to 14:15):
- 11:59 to 12:02: `Ran 136 tests in 218.351s`, `FAILED (failures=2)`: my 1a/1c figure test took the check
  from a stale copy; TheVerdict's reading test patched read_json. Both mended.
- 12:03 to 12:06: `Ran 138 tests in 209.323s`, `OK`.

Measured: as listed.
Believed: the 36 breaks this round adds or touches are caught; not yet run.
For: the GM6 report.

## Thu Dec 10 13:32 USMST 2026 — kept runs, breaks, the final tests, commit

- Kept runs pass_loop, fail_latency and fail_no_saturation, two fresh runs each (12:06 to 12:41): each pair the
  same line for line (" in N s" masked); each differs from the old kept run at line 40 only (the report to F4).
  Written as the new kept runs. fail_step_limit and fail_step_dither (--only 3c, 12:47, 12:48): the same as kept.
- After the kept runs: a vote's group_ui bound changed from "divides the update" to "divides the word" (the
  passing stub's own rule; pass_setting is a boxcar, so the kept text is untouched).
- Breaks, 36 named (--only, --jobs 1 --quick), 12:50 to 13:11: "35 of 36 breaks caught; 1283 s". Not caught:
  "GM6 E1: 3a's settled error tested only for an infinity" (the test's poison replaces the figure inside
  unread, so a call site's change before it is not seen); two caught only by an error. Mended: the break made
  "3a's settled error not tested"; main_with records an unexpected stop as a code. Rerun 13:19 to 13:26:
  "3 of 3 breaks caught; 253 s", each by failure.
- Tests on the final tree, twice: 13:12 to 13:19 "Ran 138 tests in 188.043s" OK; 13:26 to 13:31 "Ran 138
  tests in 171.701s" OK; names and results identical.
- Hash: M ff2c4377db855501a3c7787c7d7c257abaddd8a8c171231fe41ef03c2f1c25c2, pass_lines e52a24da...deed53
  (unchanged). Commit eedeece on gate-M4; status clean. Booking B1090 released 13:32.

Measured: as listed.
Believed: the 33 breaks not rerun after the last test-file change are still caught (the change only turns an
unexpected stop into a failed assertion).
For: the GM6 report.
