Saved by the lead from PP1's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. PP1 made the tree
ready to be public (brief-PP1.md) on branch public-prep, cut from seam-5 at 28b1e51. No verifier has read its work
when this is saved.

# PP1 report: the tree made ready to be public

The tree is ready on branch `public-prep` in `C:\Users\logan\source\repos\OpenPHY-parcels\pubprep`, with one exception: the notice and the change record are under `docs/licence/`, not at the top. `gates/run` can only own a top-level file it lists itself, and I may not change `gates/run`. Nothing was pushed and `gh` was not used. All checks pass except the three refusal tests the brief expects to fail.

## Commits (on 28b1e51)
- `169860a`: LICENSE and `docs/licence/cern_ohl_w_v2_howto.pdf`
- `9d583f3`: `docs/licence/NOTICE` and `docs/licence/CHANGES.txt`
- `e8ea834`: `research/` cut to three files, plus a note at the head of FINDINGS.md
- `bc56294`: PLAN.md amendment A10, plus six lead's notes
- `6c16e27`: README.md

## A to F
- **A. Done.** In the tree, LICENSE is 14540 bytes with SHA-256 9682f98d…0744ce, and the guide is 73577 bytes with d4bb9f31…71d993; both match the brief. I extracted the guide's text myself and it is byte-identical to the lead's `howto.txt`; I read it whole.
  - CHANGES.txt has one first entry, dated `DATE-OF-FIRST-PUBLICATION`.
  - Its purpose is given in CERN's own words, citing section 3.3.b. It is plain ASCII.
- **B. Done, but under `docs/licence/` (reason above).** Everything in it is in the brief's order:
  - It keeps the guide's example wording, with "this source" in place of the example's "this documentation". I made that change deliberately.
  - The address is written correctly as `https://cern.ch/cern-ohl`; the guide's example has a single slash.
  - There is no notice about a product's case, and all lines are under 100 characters.
- **C. Done.** The lead's correction is applied: the README says the text and code are written by "AI agents (Anthropic's Claude models)", and it does not point at commits or history. It gives no file or test counts. "The one command" section is kept word for word: a script found the old section's lines 24 to 86 whole in the new file. No sentence of it was changed.
- **D. Done.**
  - A10 quotes the three messages whole; a script confirmed each matches the brief.
  - It states the lead's decisions as the lead's, says O1 is answered and by which words, and corrects O3's "until reviewed" sentence.
  - It says the reports and the ledger are kept by the owner.
  - It uses no backticked name without a slash, so the plan's check 6 is not tripped.
  - Lead's notes go at: the header's pointer to `research/plan-review/`, the [S n]/[T n]/[V n] marks, O1, O3, section 10, and section 11's pointer to PV4's report.
  - `tests/test_plan_amendments.py` passes unchanged (7 OK).
- **E. Done.** `git rm` removed `research/plan-review/`, `survey-1/` and `survey-2/`. FINDINGS.md got one dated note at its head and nothing else.
  - No code or test needs a removed file. `git grep` found only citations by name, in `plan_numbers.py` comments, `spec/` and the gate files, which can stay.
  - The full test run confirms nothing breaks.
- **F. No registry change was needed or made.** `docs/` is already the lead's, and the removed research files had no entries of their own. Gate hashes before (28b1e51, 13:39) and after (6c16e27, 13:52) are identical:
  - M d584157d…2687 / pass lines e52a24da…ed53
  - A 96d60a57…557e / 399cdafe…9fe6
  - X f6466500…437d / 0cdc07c7…cbc2
  - D b6f7c843…6d75 / 55068ad5…9ccfca
  - `third_party/` c20015a2…3ec3a3b

## Where each NOTICE fact was checked
- **8b10b:** the LICENSE text is in `third_party/8b10b/LICENSE` lines 1–7 (MIT; Benz 2002; Ericsson 2026). The URL is from `third_party/MANIFEST.json`.
- **ring-osc:** nine files, with URL and commit from MANIFEST. The LICENSE is Apache 2.0, and its copyright line at line 189 is left as the template's placeholder. A script found no copyright line in the other eight files. The author's name comes from the measurements README, line 4.
- **measurements:** six files, with URL and commit from MANIFEST. The README gives the creator at lines 4–5, and lines 70–71 read "The data and figures are released under CC BY 4.0". It has no licence file. That its pictures and PDF were not kept is from MANIFEST's "what".
- **Kits:** I made two read-only runs on aibox, starting 13:38:45 and 13:50:01. No kit has a licence file at its root. The first lines found in the image are below; the second run read the first 80 lines of every file the manifests list:
  - `/foss/pdks/ihp-sg13g2/COMMIT`: `63b8b4c493f8822b3fd3c1797a21e2768e7a1ad5`
  - ihp-sg13g2 headers, e.g. `sg13g2_io.cdl:3`: `* Copyright 2024 IHP PDK Authors`; `:5`: `* Licensed under the Apache License, Version 2.0 (the "License");`
  - sky130A, 1357 files at line 2: `* Copyright 2020 The SkyWater PDK Authors`, then the Apache 2.0 line, and in 840 files `SPDX-License-Identifier: Apache-2.0`
  - `sky130A.tech:2`: `# Copyright (c) 2020 R. Timothy Edwards`
  - gf180mcuD, 52 files: `* Copyright 2022 GlobalFoundries PDK Authors`, then the Apache 2.0 line
  - `gf180mcuD.tech:2`: `# Copyright (c) 2022 Efabless, Inc.`
  - Some files carry no such line: 9 of 103, 171 of 1532 and 7 of 66.
- **8b/10b in `rtl/`:** `authority.json` "table" and "sub_blocks" (the latter "written from memory of the standard"). The first lines of the stubs `report_concat_copy`, `report_packed_copy`, `report_rows_without_flag` and `fail_unsized_packed` say they hold the table.
- **Fig. 17:** the citation is from `model/gate/authority.json` line 2, and the readings' standing from line 70. The paper's parameters are in `plan_numbers.py` lines 135–138.
- **Specifications:** e.g. `spec/targets.json` line 2063 (Table 8-6, VTX-DIFF-PP, page 1348) and line 1277 (USB 3.2 Rev 1.1, Table 6-19). No PDF of a specification is in the tree.

## Sentences that state a standing, and where the tree carries them
- "approved by the owner on 2026-12-09": PLAN line 3.
- "section 12 … he has not read it": PLAN section 12, first paragraph.
- "No parcel's work is in the tree" and "each gate noted as not run": `gates/run --no-tests` output; the `cells/` parcels are reserved in `gates/parcels.json`.
- "approved its seventh draft, whose last changes no reviewer read": PLAN section 11, "What draft 7 changed".
- Gates "run against a stub that must fail and one that must pass before the parcel starts": PLAN section 6, "The gates".
- Verifiers and planted lines: PLAN section 8.
- First kit not decided: PLAN section 5, O2's answer paragraph.
- Who verified what is not summarised; the README points to PLAN section 12 and each gate's README.

## "A stranger should not learn"
I searched my files and diffs for user paths, mail addresses, machine names and tokens, and found none. "Logan W." appears, as the owner allowed. Two things in the tree I did not write:
- `third_party/ttgf0p2-vga-ring-osc/sim/spice/full_spice_sim.cir` lines 3–6 hold another person's path (`/home/anton/…`). It is kept byte for byte from their public repository.
- "aibox" stays in the gate READMEs, as the owner allowed.

## Checks
All ran at 6c16e27 on aibox in the image; the whole-of-tests run was booked as B1113 and released at 14:28.
- `gates/run --no-tests`: "part run (the tests were not run): no pass given (5 notes)", exit 3, no FAIL.
- `budget.py --check`: "spec/targets.json matches spec/budget.py".
- Plan test: "Ran 7 tests … OK".
- Whole of `tests/`: "Ran 651 tests in 1377.092s, FAILED (failures=3, skipped=2)". The three failures are exactly the known ones: `test_the_list_as_it_stands_…`, `test_an_argument_it_does_not_know_…` and `test_controls_are_not_run_unless_asked_for`.
- The same `gates/run`, budget and plan checks also passed on the desktop at 13:52.

## What the lead must still do
- Fill in `DATE-OF-FIRST-PUBLICATION` in `docs/licence/CHANGES.txt`.
- Create the repository `loganw234/OpenPHY`, or change the source location in NOTICE, CHANGES.txt and A10 if the name changes.
- Decide where the notice and the change record should live. To put them at the top, add `NOTICE` and `CHANGES.txt` to `TOP_FILES` in `gates/run` (a seam change) and move them.
- Update the README's state date at the push, and merge this branch with the moved seam.

## Where the brief did not fit the tree
- `README.md` and `PLAN.md` are owned through `TOP_FILES` in `gates/run`, not through the registry, so NOTICE and CHANGES.txt could not be placed at the top.
- O1 is in section 5, not section 10. Section 10 only says "Item 5 waits on O1".
- I marked O1 answered with lead's notes and put the full quotation in A10. I did not add answer text inside section 5, because the header paragraph lists everything that differs from the approved text, and only the lead may rewrite it.
- The brief gives no question that the owner's first message answered; A10 says so.
- The kits have no licence file at their roots in the image, so NOTICE quotes their file headers instead.

## Not verified
- That the three messages match the session transcript: I checked them only against the brief.
- "Two reviewers read them" is marked in A10 as the lead's word.
- That the four stubs' literals really equal the 8b/10b table: NOTICE cites only what their first lines say.
- That the tree holds nothing more from the specifications than figures and short labels: I checked by search, not line by line.
- No verifier has read A10, the README or NOTICE.

The kit-licence outputs and the final run's output are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\pp1\` (`kitlic.out`, `kitlic2.out`, `final-run.out`). My ledger is `C:\Users\logan\source\repos\OpenPHY\.ledger\round-1\PP1.md`; its 13:40 entry has a wrong tail on gate D's pass-lines hash, corrected in a later entry.
