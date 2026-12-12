## 2026-12-09 20:17:26 -0700 | VB start: reading tree
Measured: listed files with git ls-files.
Believed: nothing yet.
For: VB itself.

## 2026-12-09 20:26:05 -0700 | Block A: gates/run mutation experiments (about 60 runs on scratch copies)
Findings so far: gate_hash skips every .json file (authority.json and fig17 readings changed with hash unchanged; --hash prints the registry hash); rate arithmetic message masked when spec/rates.json is edited (budget --check fails first and returns early); interface check is substring-based (width 4 passes for 40); a malformed JSON crashes gates/run with a traceback; lone CR not caught.
Measured: edited a copy per case, ran python -I gates/run, recorded FAIL lines and exit code.
Believed: the code reading of check_registry for the cases not run (merged parcel without work).
For: lead, report.

## 2026-12-09 20:31:40 -0700 | Blocks B, C, D, E, F, G: profile, extractors, figures, tests, README, approval text
Measured: ~55 malformed profiles through spec/profile.py; ~30 extractor files through spec/extractors.py; 20 source mutants against tests/ (8 survived); interface.json against FINDINGS table 2.3 and items 7-10, 26, 29 (65 to 157 mV vs 65 to 175 mV); PLAN lines 90-98 against the owner's five lines (section 1 has "Create it as private for now"); python -I gates/run --controls once (exit 0, 3 min); compared the fresh control outputs with model/gate/controls/*.txt (differ); bogus negative control passes gates/run.
Believed: that "confirmed" for item 26 is stronger than the finding's marks; that CRLF-in-third-party-files will bite in P0b.
For: lead; VA for the stale control outputs in model/gate.
