Saved by the lead from GA9c's last message of 2026-12-10 (saved within minutes of its arrival, at the
time the ledger's entry for it gives), word for word. GA9c is a mend of gate A (the PDK profile's gate,
tools/profile/gate/) by the gate's writer, asked after the lead's run of the gate's whole suite found one
break that no scenario caught. Its claims are claims until a verifier has read them.

# GA9c report: gate A, a break the whole suite missed

The scenario `grid_entries_and_tuning` now catches "the sweep is the code's" again, by its own assertion. It ran twice on aibox and caught all 18 of its breaks both times.

**The cause, in one sentence.** In round 7 this break was caught only because `gridpoint.measure` crashed under it; my round 9 branch in `settle` (`gridpoint.py` 172–176, `no_load_missing`) now absorbs that crash, and round 8's branch (159–161, `no_figure`) would absorb the same failure for entries left with no figure, so the measure ends quietly; the scenario's own check (no slow entry reached) is true with the break in, so it misses.

**Commits on gate-A5** (nothing pushed or merged by me):
- merge **85a5334**: `git merge --no-ff 11cd438`, which touches nothing under `tools/profile/gate/`;
- final **8f60ea4**, with my Co-Authored-By line; status is clean.

## 1. Why the break went quiet
**What the code does with the break in.** The break replaces only the multiples in `pairs` (gridpoint.py 147) with nine hard-coded ones. `owner` (line 146) still uses the given sweep, `[0.0, 0.001]`.
- So `owner` has 16 slots and `pairs` has 72, and the `zip` at line 151 cuts the results to the first 16.
- Each entry is then given other entries' decks, and most entries get no deck with no load added.

**What happened in round 7.** In `settle`, an entry whose decks are all slower than its target and include no zero-load deck reached `lo, hi = below[-1], above[0]` with `below` empty. That is an IndexError. The `judged` wrapper (more_scenarios_d.py 23–33) turns any exception into "false", so the harness counted it as "caught".
- I ran round 7's `gridpoint.py` (from 1274269) with the break on aibox. It ends on `IndexError` at `gridpoint_r7.py` line 160, `lo, hi = below[-1], above[0]`.

**Today.** The branches named above settle those entries as "not reached", and nothing raises. Today's code with the break gives the four slow entries tunes of −74.57, −74.16, −74.71 and −74.43 percent. None is reached, so the case's only assertion (line 381) holds and the break is missed.

**Why that assertion could never catch it.** Without the break, the same case gives −59.94 percent (rise) and −59.95 percent (fall). Both sides are far from the 1 percent tolerance, so "no slow entry reached" is true either way. The catch was always the crash, never the assertion.

**`controls/tests.txt`** (round 7) records this break as "caught": that is the crash being counted as a catch.

## 2. The mend, and the margins of the case's siblings
Only the scenario changed (`tests/more_scenarios_d.py`); the break did not.

| Break | Without the break | With the break | How wide |
|---|---|---|---|
| **the sweep is the code's** (lines 377–388, new) | first deck holds 16 pairs; 8 added loads equal to each entry's first guess × 0.001 (0.01286 fF rise, 0.00939 fF fall) | 72 pairs, 64 added loads | Checked by the deck's shape, not by any simulated figure. The old assertion is kept. |
| **the rounds are the code's** (lines 370–375; one assertion added) | `rounds=0`: exactly 1 deck; all 4 slow entries unsettled (+11.52 percent rise, +9.01 percent fall) | `range(6)`: more than 1 deck; with the authority's rules everything settles after one round (−0.62 and −0.34 percent) | Now caught two ways: deck count 1 against more than 1, and 4 unsettled against 0. |
| **the tuning's tolerance is the code's** (lines 360–368, unchanged) | stand-in gives every input exactly 1.03 × its entry; at 1 percent, 0 of 8 reached | at 5 percent, all 8 reached | 2 points either side, and the figure is built into the stand-in, not simulated. |

The added rounds assertion was not in the request. I added it because the case's old catch rested only on how many entries happened to be unsettled.

## 3. Other scenarios I would doubt (by reading, not run)
The danger is not mainly that simulator figures moved. It is this one shape: a break that counted as "caught" only because the scenario crashed, in code that rounds 8 and 9 made tolerant (non-finite figures, `no_figure`, `no_load_missing`, `finite()`, causes named instead of raised).

- **`grid_entries_and_tuning`'s other 17 breaks:** caught in both runs today, so they are not in doubt.
- **Doubtful, because each wraps code rounds 8–9 changed and turns any exception into false:**
  - `grid_points_are_held` and `chain_delay_is_held` (check 6 and `finite()`);
  - `hand_comparison_and_errors_in_5` (check 5's comparisons were rewritten);
  - `worksheet_against_the_files` and `own_reader_against_the_worksheet` (1a and 1d; 1a gained the missing-file guard);
  - `spice_errors_and_resolution` and `deck_text_and_chain_arithmetic` (number handling).

  The way to find such a catch is to look, in the lead's whole run, for breaks whose scenario fell over rather than returned false. The harness does not say which happened.
- **Resting on figures rather than on a built case:**
  - `grid_neighbour_self_check`: it uses SG13G2's real tables (smallest difference 24.2 percent against the 15 line). Its break "the self-check drops typical's entries" is caught only if a typical-side pair gives the smallest difference. These are pinned file figures, not simulator ones, but a new image could move them.
  - In `grid_entries_and_tuning` itself, the check that every slow entry is reached rests on the stand-in landing at −0.62 and −0.34 percent, inside a 1 percent window.

## 4. `controls/tests.txt`
README lines 721–725 now say the file is a record of round 7's tree (1274269) and its 345 breaks, not of today's 449 breaks in 71 scenarios. They note the one break the lead's run found missed on the seam. They propose that the lead's whole run on the final tree replaces the file. I did not remake it.

## 5. Runs
All on aibox through the start gate as GA9, booking B1201 (released 21:53:56).

- **Run GA9c-1**, 05:50:05 to 05:50:58 CET (21:50:05–21:50:58 MST), load 9.48 → 11.30:
  - **Diagnostic** (`ga9c_diag/diag.py`, run from the tree and then removed; a copy is at `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\ga9c_diag\diag.py`): today's code with and without the break, and round 7's code with the break. It ended on round 7's IndexError, "diag exit 1", which was the point of running it. This run was beyond the ones you named; it is the evidence for the cause.
  - **`one.py grid_entries_and_tuning`, first run:** "as it is: True"; "breaks: 18 judged: 18 caught, 0 missed, 0 anchor, 0 typing, 0 raised, 0 no baseline (0 skipped for want of the image): every break caught"; "one.py 1 exit 0".
  - **Second run:** the same last lines; "one.py 2 exit 0".
  - **Harness tests** (`-k test_harness`): "Ran 5 tests in 0.197s", "OK".
- **Run GA9c-2** on the committed 8f60ea4, 05:53:50 to 05:53:53 CET, load 9.36: `gates/run --hash` gave
  - **A `b8e8818c81e8c598db729d40b8ec0543c56183286e3e08e34ebf05fffb54c67e`**
  - A pass_lines `399cdafe12aef4089ffedfdedfe40dddf60e976f8574cf44b9ce69b8d3db9fe6`

**Registry line on this branch** (`gates/parcels.json`, yours, untouched): A `gate_sha256` 2627313f4cfc3f9d3f3c152581ac48ab905117167d00382b17289953a6822f1c (GA9b's), `pass_lines_sha256` 399cdafe… It needs your update to b8e8818c….

## Not verified
- **GA9c-1 ran on the mended tree before it was committed.** The gate's files then were the same as in 8f60ea4 except for the uncommitted README edit, plus the untracked `ga9c_diag/`. The hash run is the only one made on the commit itself.
- **No other scenario's breaks were run.** The doubts in section 3 come from reading alone.
- **Which branch absorbs each individual entry today** was reasoned from the code, not printed. What was measured is that round 7's code raises and today's does not.
- **The ledger:** one heading in GA9.md was written with a time before I read `date` (21:52:10 against `date`'s 21:52:06). A correction line was appended below it.
