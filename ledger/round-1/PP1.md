# PP1 ledger (appended only)

## Thu Dec 10 13:29:57 USMST 2026
Started. Read brief-PP1.md whole. Worktree pubprep at 28b1e51 (branch public-prep), clean. research/ holds
37 tracked files; three stay (FINDINGS.md, plan_numbers.py, plan_numbers.txt).

## Thu Dec 10 13:40:08 USMST 2026
Gate hashes before (28b1e51, python -I -B gates/run --hash, desktop 13:39:33): M d584157d...2687 pass_lines e52a24da...ed53; A 96d60a57...557e pass_lines 399cdafe...9fe6; X f6466500...437d pass_lines 0cdc07c7...cbc2; D b6f7c843...6d75 pass_lines 55068ad5...fcfa; third_party/ c20015a2...3ec3a3b.
Run 1 on aibox (start PP1 13:38:45, pp1tmp/kitlic.py, untracked, read only): no licence file at the root of ihp-sg13g2, sky130A or gf180mcuD; output in scratchpad pp1/kitlic.out. Run 2 (kitlic2.py: licence lines in the first 80 lines of every manifest file) claimed slot for 13:50.
Misfit found: gates/run owns top-level files only through TOP_FILES (README.md, PLAN.md, LICENSE, LICENCE, .gitignore, .gitattributes); a registry entry must end in a slash, so NOTICE and CHANGES.txt at the top cannot be owned through gates/parcels.json. gates/run is not mine to touch. Plan: put them under docs/licence/ (docs/ is the lead's) and report.

## Thu Dec 10 13:52:36 USMST 2026
Correction to the entry of 13:40:08: gate D's pass_lines hash ends ...9ccfca (55068ad5ce66...9ccfca), not ...fcfa.
Run 2 (start 13:50:01, kitlic2.py): no licence file at any kit's root; headers: ihp-sg13g2 'Copyright 2023/2024/2025/2026 IHP PDK Authors' + Apache 2.0; sky130A 'Copyright 2020 The SkyWater PDK Authors' + Apache 2.0 + SPDX Apache-2.0 (magic tech: Copyright (c) 2020 R. Timothy Edwards); gf180mcuD 'Copyright 2022 GlobalFoundries PDK Authors' + Apache 2.0 (magic tech: Copyright (c) 2022 Efabless, Inc.). Output kept in scratchpad pp1/kitlic2.out. pp1tmp/ removed from the worktree.
Lead's message received: no 'commits name the models'; say Anthropic's Claude models; no counts the merge could falsify; stay on branch as cut. Applied.
Commits: 169860a licence files (hashes checked in tree: match); 9d583f3 NOTICE + CHANGES.txt under docs/licence/; e8ea834 research/ cut to three + FINDINGS head note; bc56294 PLAN A10 + six notes; 6c16e27 README.
Desktop checks at 6c16e27 (13:52): gates/run --hash identical to before; gates/run --no-tests: 'part run ... no pass given (5 notes)', exit 3, no FAIL; budget --check: matches; plan test: 7 OK. Booked aibox B1113 13:52-15:05 for the whole of tests/; run started through the start gate.

## Thu Dec 10 14:28:15 USMST 2026
Final run on aibox at 6c16e27 (start through the gate, container clock 22:01:19 to 22:24:24 CET): gates/run --no-tests exit 3, no FAIL; budget --check 0; plan test 7 OK; unittest discover: Ran 651 tests in 1377.092s, FAILED (failures=3, skipped=2), the three known refusal tests only. Booking B1113 released. Output in scratchpad pp1/final-run.out.
