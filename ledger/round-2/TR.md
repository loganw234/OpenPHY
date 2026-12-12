## 2026-12-10 01:59:15 -0700 | TR round 2: tests merged onto da85df4, 210 removals, 0 survive
Merged da85df4 (f571464, clean). Edits (b) d9d675a and (c) c8ac42a as own commits. Refusals at da85df4: 129 by the tree + 81 by hand = 210 (profile 55, extractors 19, gates/run 113, spice 9, env/run 14). Baseline with lead's tests alone: 132 caught, 78 survived (scratch TR/round1-fixtures/baseline-da85df4.txt). With mine: 210 of 210 caught, final run at the last commit (tests/fixtures/refusals/removal-run-da85df4.txt). Round-1 outputs (baseline-b01da60.txt, weakened-tests-runs.txt, removal-run-with-tests.txt) moved to scratch TR/round1-fixtures/.
Measured: in the image alone under load: test_refusals_run 111 s (94 tests), profile 0.4 s, spice 0.3 s, env 0.8 s; lead's test_run 85 s at the same time.
Believed: test_refusals_run is not worth restructuring; no test was weakened.
For: lead.
