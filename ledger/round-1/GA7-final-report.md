Saved by the lead from GA7's last message of 2026-12-10 (saved within a few minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the session's transcript. GA7 is the writer of
gate A's seventh round (branch gate-A5, commit 1274269). This is its final report; an earlier, part-way message is
GA7-report.md. The report's "&lt;" and "&gt;", if any, are as the message carried them.

# GA7 report: gate A, seventh round, complete

**Commit:** 1274269 on gate-A5, on top of your merge 412a2ec. `git status` is clean. I pushed nothing and did not touch `gates/parcels.json`. All my aibox runs ended by 12:51:45, before 14:30, so the start gate was never needed. Bookings B1048, B1054, B1057 and B1093 are released. The ledger entry is appended to `.ledger\round-1\GA6.md`.

## 1. Whole suite (aibox)
It ran twice: 09:57:49–10:22:03 (1453 s), and again 10:29:59–10:57:50 (1671 s) to become the `tests` kept run. The second run was needed because the new scenario left a file unclosed and printed a ResourceWarning; I fixed that in `more_scenarios_d.py`. Last lines of the second run, word for word, from `controls/tests.txt`:
- `baseline: 59 of 59 scenarios hold on the gate as it is (0 skipped for want of the image)`
- `breaks: 345 of 345 caught, each by a scenario that held on the gate as it is (baseline 59 of 59; 0 breaks skipped for want of the image)`
- `skipped for want of the image: 0 scenarios (in the image none may be skipped; this run is in the image)`
- `Ran 8 tests in 1664.014s` / `OK` / `exit 0`

## 2. uncovered.py
`uncovered.py --lines` ran 10:22:46–10:29:30. It lists 39 lines not run: 21 in check.py, 2 in libref.py, 3 in gridpoint.py, 12 in toolworker.py and 1 in sim/chain.py.
- The README's "Untested, by name" list is renumbered to match (check.py 1288, 1030, 1047, 1071–1073; gridpoint.py 131–132).
- It now also names `check_6_arcs` lines 950–952, the path taken when a kit's arcs cannot be read from Liberty.
- gridpoint.py lines 156 and 176–177 are covered now, by the new cases that allow no rounds after the sweep.
- The "last full run" line now says 345 of 345 and 59 of 59.

## 3. Kept runs, remade and checked against a second fresh run
- **Short ones:** the six short stubs and `fail_typical_as_slow` were remade 10:58–11:06. The six stubs were compared 11:06–11:13 and each is the same line for line after `steady()`.
- **Long ones, last:** `pass_tool` (859 s, `GATE A: PASSED`) and `fail_chain_at_typical` (990 s, `GATE A: NOT PASSED`) were remade 11:13–11:44.
- **Their second runs:** 920 s and 903 s, 11:44–12:14. Both are the same line for line after `steady()`.
- The two long ones together took about 62 minutes. I had estimated 35 minutes, so I did not warn you beforehand that they would pass an hour.
- The new header has the `python 3.12.3` line on its own. The grid time now prints as `ran in N s` and is masked.
- Two kept files that are not registered controls still cannot reproduce under `steady()`:
  - `tests.txt`: unittest's dashes land on the end of the grid-time line, so the mask misses it.
  - `fail_typical_as_slow.txt`: it contains `Ran 1 test in 79.157s`, which the mask does not cover.

## 4. The eight controls through the one command
`python -I gates/run --controls=A --jobs 1 --no-tests` ran 12:14:47–12:51:45.
- Each of the eight controls printed "as it must" and "the kept run … is what the gate prints now": pass_tool, axes_file_order, clamp, speaks, vague_refusal, any_pin, reads_the_gate, chain_at_typical.
- The run ended `2 FAILED`, `exit 1`. The two failures are the registry's hashes for A, which you expected.
- **Item 7:** gate A's eight controls took **2218 s (37 min)** in all under `--controls=A --jobs 1`.

## 5. sky130 per-arc figures, my own run
I computed these on aibox before the kept runs. The new `pass_tool.txt` prints exactly the same numbers, at lines 97–130. README line 298 now gives them as GA7's own figures, against each arc's Liberty figure:

| sky130 | slow | typical | fast |
|---|---|---|---|
| rising stage | +13.9 | +0.6 | −3.6 |
| falling stage | −7.1 | −20.4 | −27.9 |

- The chain's line holds only their mean: +3.7, −8.8 and −13.4.
- On the other kits the two arcs agree with each other: SG13G2 +15.1 to +18.7, gf180mcu −39.9 to −42.9.
- I rechecked the per-corner scale range on the new kept run and it is unchanged: slow 0.8782–1.1615, typical 0.9113–1.1384, fast 0.8893–1.1519.

## 6. Hashes
`python -I -B gates/run --hash` on 1274269, using the worktree's `spec/targets.json`:
- A `96d60a573138092e459dcc66f9930c60b0d0d0ccf9de80f2af5aec5bb67d557e`
- A pass_lines `779bc2a8bd01b244e5c9ede4a1f7ff57760bdb30724ad5c9f0490ee410dac1c4`

The pass-line hash is unchanged from 412a2ec. The gate hash changed from 5f2bd27d because the kept runs, the README and the test file changed.

## Unverified or open
- `test_budget`'s registered-hash test will keep failing until you register the two hashes above.
- The two unregistered kept files in item 3 still do not reproduce under `steady()`.
