
## 2026-12-09 18:06:05 -0700 | PV1 started

PV1 started. Read plan README, survey-1 README, urgent/ (empty), the draft. Now reading FINDINGS.md and the reports beneath.

Measured: read the three rule files and the draft.
Believed: nothing yet.
For: lead.

## 2026-12-09 18:17:57 -0700 | PV1 finished: report written

Finished. Counts. Part 1 (76 rows): HOLDS 41, OVERSTATED 23, WRONG 5, NOT THERE 4, 3 cross-references. Part 2: D5 table 15 of 16 cells agree, SG13G2 at 5 Gb/s is N=2 in the draft and N=4 by its own rule; D6 agrees; O2 has 4 weak cells. Part 3: 24 listed. Part 4: all quotes are exact substrings; GPU quote cut mid-sentence; TimeSheet/Overseer not in the named entries. Part 5 (79 rows): HOLDS 63, OVERSTATED 11, WRONG 1, MARK TOO STRONG 4.

Three that matter most: (1) D5 SG13G2 5 Gb/s cell and the O2/Parcel C rows that depend on it; (2) section 2 item 2 swaps the sky130 and SG13G2 silicon ratios, and O1 says CERN-OHL-W was used for a fabricated chip where F 67 says S and not established; (3) D10 "above 1 GHz" for F 42's 1.25 GHz on extracted or measured, and D6's "one clock band" contradicting D5 for sky130 and gf180mcu.

Measured: read FINDINGS, all seven verifier reports, relevant parts of S1, S2, S3, S4, S5, S6, S7, S8, T2, T5, T6; recomputed D5, D6, poles and ratios with my own scripts; compared the owner quotes by script.
Believed: the verifiers' reports on what the original sources say; nothing re-fetched.
For: lead.

## 2026-12-09 18:33:00 -0700 | PV1 re-check started

Started the re-check of PLAN-draft-2. Read draft 2 in full, plan_numbers.py and .txt, FINDINGS section 12, part of PV2. Report goes to research/plan-review/PV1-recheck.md.

Measured: read the files named.
Believed: nothing yet.
For: coordinator.

## 2026-12-09 18:41:15 -0700 | PV1 re-check finished: report written

Report at research/plan-review/PV1-recheck.md. Part A: 30 of 32 citation rows answered, 2 partly; 20 of 21 inconsistencies answered, 1 partly; FINDINGS corrections 16 of 16 correct. Part B: 99 citations, 85 hold, 8 overstated, 3 wrong, 1 not there, 2 unchecked. Part C: all numbers agree with my own recomputation. Wrong: item 7 says 0.01 where C 4 says 0.1; D12 swaps 1.9 ps and 3.95 ps frequencies; item 8 says Apache-2.0 where PV3 and O4 say GPL-3.0.

Measured: recomputed D5, D6 and blocks 1 to 11 with my own script; compared quotes by substring against the survey lead files; read PV2, PV3, plan_numbers and the corrected FINDINGS.
Believed: the reviewers' and verifiers' reports on what the sources say; nothing re-fetched.
For: coordinator.

## 2026-12-09 18:45:00 -0700 | PV1 pass 3 started

Started the check of draft 3 (diff against draft 2, new script blocks, PV2R and PV3R). Report will be research/plan-review/PV1-pass3.md.

Measured: nothing yet.
Believed: nothing yet.
For: coordinator.

## 2026-12-09 19:00:03 -0700 | PV1 pass 3 finished: report written

Report at research/plan-review/PV1-pass3.md. Of my ten findings 9 answered, 1 partly. Blocks 12 to 17 agree with my recomputation. Not fit yet: item 8 slope 1520 (should be 1250), D13 1.82 (C 15 says 1.92), item 10 "266 of 268" (PV3R: 268 of 268), plus smaller attribution and mark faults.

Measured: recomputed blocks 12 to 17 with rc3.py; read draft 3, PV2R, PV3R, script and output.
Believed: the re-check reports on what the papers and logs say; nothing re-fetched.
For: coordinator.
