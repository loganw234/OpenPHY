Saved by the lead from WPP1's last message of 2026-12-10 (saved within minutes of its arrival, at the time the
ledger's entry for it is stamped), word for word, by a script from the agent's own transcript. WPP1 is the verifier
of the tree made ready to be public (branch public-prep at 6a92c8c), on a copy in which the lead had planted errors
(key-WPP1.md, hashed in the ledger before the copy was planted; not shown to the verifier).

# WPP1 report: the tree made ready to be public

## Findings, most serious first

**1. Must not go out: this desktop's computer name is in four files.** It is on line 1 of each of `tests/fixtures/refusals/removal-run-sb-budget.txt`, `removal-run-sb-pad.txt`, `removal-run-sb2-budget.txt` and `removal-run-sb2-pad.txt`, as `machine: <name>;`.
- **How it was found:** a Python script (`work\cn.py`) compared every file of `tree\` (385 files, the PDF's deflate streams included) with `COMPUTERNAME`, ignoring case. It found it in these 4 files, once each, and nowhere else.
- **My first search missed it.** That was a Git Bash `grep -i -F` with no hits, and a later `grep -P` on this machine crashed. Only the Python search can be relied on.
- PP1's brief says another writer is dealing with this. It is still in this tree.

**2. Must not go out: a user-folder path in `research/FINDINGS.md:6`.** The note PP1 added at line 3 says the owner keeps the reports "on his desktop, under C:\Users\logan\source\repos\OpenPHY\research".
- The note is also untrue: it puts "the ledgers under `.ledger/`" under that `research` folder.
- The report says it searched its own files for user paths and "found none" ("A stranger should not learn"). This shows that claim is wrong.
- Found by the script search, then read. A `diff` with `before\FINDINGS.md` shows the note is the only change, as the note itself says.

**3. `LICENSE` is not the licence text the lead fetched.** In the tree it is 14538 bytes with SHA-256 `47347cfcaf3366176fd2b815c7ed0f9202928ae0f7692561629aa24d47cbe714`, against the lead's 14540 bytes and `9682f98d…0744ce` (`wc -c`, `sha256sum`).
- Three places say otherwise: `PLAN.md:1361` ("byte for byte as CERN publishes it"), `README.md:94`, and the report's A ("14540 bytes with SHA-256 9682f98d…").
- **I could not find which 2 bytes changed.** I read all 311 lines against my knowledge of the licence and saw no changed word. There are no trailing spaces and no non-ASCII bytes. The image holds no other copy of the text (a 200-second grep found none).
- The guide PDF does match: 73577 bytes, `d4bb9f31…71d993`.

**4. A10 misquotes the owner.** `PLAN.md:1331` reads "except for needed **and** safe items"; his words are "needed **or** safe items".
- Compared character by character by a script (`work\cmp1.py`, Python `difflib` on each brief quotation against A10's `> ` lines). The other four lines are exact.
- A10:1315 says each message is quoted "whole, as he wrote it", and the report's D says "a script confirmed each matches the brief". Neither is true of this tree.
- `tests/test_plan_amendments.py` passes with the misquote in place.

**5. NOTICE gives a wrong commit.** `docs/licence/NOTICE:52` gives the measurements repository's commit as `620edf28c333389d288054512ceb9085c62cf3dc`. `third_party/MANIFEST.json:89` has `…62cfd3c`.
- The report says the commit was taken "from MANIFEST". Read by eye; the two differ.

**6. NOTICE claims CERN's own files under Logan W.'s copyright and licence.**
- `NOTICE:23-24` and `README.md:229-230` say the notice ("Copyright Logan W. 2026", CERN-OHL-W v2) covers every file except what part 4 lists.
- Part 4 does not list `LICENSE` (CERN's text: "copyright CERN 2020 … in unmodified form only", `LICENSE:14-15`) or `docs/licence/cern_ohl_w_v2_howto.pdf` (CERN's guide).

**7. The README never says where the work has been run.** It does not say the runs were only on the owner's machines (the Windows desktop, and aibox in the image), nor that nothing was tried elsewhere.
- PP1's brief (C.5) asked for this sentence. The report does not mention it.
- `README.md` says only "3.12 is what the one command has been run on" (lines 111, 199). A grep for windows, linux, machine and tried found nothing else.

**8. The README does not say that a full run currently gives no pass.** By the writer's report, the whole of `tests/` on this branch gives "FAILED (failures=3)". A stranger running `python -I gates/run` will get no pass, and nothing in the README says so (`README.md:135-137`). I did not run the whole of `tests/`.

**9. NOTICE 4.3 leaves out one stub that holds part of the table.** It lists four stubs that hold the 8b/10b table written out. `rtl/gate/stubs/fail_escaped_hides/enc8b10b.v:1-2` also holds "20 code words of the table written out as literals" and is not listed, so the notice claims it as the project's own. Minor.

**10. A10's "word for word" covers less than all of NOTICE part 2.** `PLAN.md:1366-1368` says the lead put the notice's "first two parts" word for word into the README. The paragraphs it names are verbatim (script). Part 2's last paragraph (`NOTICE:18-19`, where the licence, guide and changes file are) is not carried word for word; the README has its own wording at lines 231-233. Minor.

## Limits (my list, written to `work\my-limits.md` before reading the caveats)

| # | What a stranger could wrongly conclude | Ended |
|---|---|---|
| L1 | that a PHY circuit exists | stated at README.md:14 |
| L2 | that silicon exists or a rate has been reached | stated at README.md:14 |
| L3 | that the gates have judged real work | stated at README.md:14-15 |
| L4 | that the checks were done by people | stated at README.md:68-73, PLAN.md:828-829 |
| L5 | where it was run; that it was tried on other machines | a finding (7) |
| L6 | that the full test run passes on this tree | a finding (8) |
| L7 | that the licence covers `third_party/` | stated at NOTICE:23-24, 31-59 |
| L8 | "v2 or later" | stated at PLAN.md:1346, NOTICE:9 |
| L9 | that the 8b/10b table, the paper and the spec figures are the project's own | stated at NOTICE:86-116 |
| L10 | that the specifications are included | stated at README.md:210-212, NOTICE:115-116 |
| L11 | that the owner approved the texts and decisions | stated at PLAN.md:1341, 1312, README.md:20-21 (the misquote is finding 4) |
| L12 | that the reports behind FINDINGS are public | stated at README.md:207-209, FINDINGS.md:3-7 |
| L13 | that the ledger is public | stated at README.md:205-206 |
| L14 | that there is a history to read | stated at PLAN.md:1357 |
| L15 | any warranty | stated at NOTICE:12-14 |
| L16 | that the kits are in the tree | stated at README.md:213, NOTICE:63 |
| L17 | that the quoted run output holds for any run | stated at README.md:127-128 (dated) |
| L18 | that `LICENSE` and the guide are the project's, under its licence | a finding (6) |
| L19 | that the state is final | stated at README.md:12 (dated heading) |
| L20 (from the guide) | that a qualified person read the licence | stated at PLAN.md:1371-1372 |

## The eight points

**1. What must not go out** (searched by script, then read by eye)
- **Computer name:** in 4 files, finding 1.
- **User-folder paths:** 1 in the project's own files (finding 2). In `third_party/`, kept byte for byte as fetched: `/home/anton` four times (`full_spice_sim.cir:3-6`), plus `~/` in `magicrc:1` and `Makefile:2`.
- **Mail addresses:** 0.
- **Tokens and key shapes:** 0. The words "password" and "secret" appear 7 times, all harmless (`env/run:19`, `LICENSE:217`, test fixtures).
- **Internet addresses (IPv4):** 0. All hits were section numbers.
- **Hosts:** the project's own files name only github.com/loganw234/OpenPHY, the three fetched repositories, cern.ch, creativecommons.org and apache.org. 20 hosts in all, the rest inside `third_party/`.
- **People:** none in the project's own files besides Logan W. and cited or fetched authors (Benz, Maurovic, Venn, R. T. Edwards, Sonntag, Stonick). This was a heuristic search for capitalised word pairs, not exhaustive.
- **Specifications:** `spec/` holds no nested quotation, Unicode or escaped (a script found 517 quoted strings near a spec mention; all are the project's own text). The longest PCI Express labels are symbol names: `VTX-DIFF-PP-LOW` and `TTX-UTJ-SRIS`. For USB 3.2 only test-point and table names (TP1, Table 6-19). The longest text marked as the spec's is "ISI, by the specification's own words" (`targets.json:913`). No table was copied.
- **Paraphrase I could not compare:** `targets.json:907` gives a definition ("the mean amplitude of transition bits at mid-bit over 500 repetitions…") without quotation marks. Without the specification I cannot say whether it is near-verbatim.

**2. `research/`**
- Exactly 3 files, with the sizes listed before (plan_numbers 12928 and 11230 bytes).
- No file of the removed 34 is elsewhere in the tree (searched by name and by size).
- No code, test or registry entry names a removed path.
- FINDINGS differs from `before\` only in the note, and the note is untrue and holds a path (finding 2).

**3. The licence**
- `LICENSE` fails its hash (finding 3). The guide passes.
- `pdftotext` is **not** in the image ("not found"), contrary to the brief. I read the guide with the desktop's `/mingw64/bin/pdftotext` (0.09 s).
- **What the guide asks to be distributed:**
  - the licence text: present, but altered (finding 3);
  - the guide itself: present, at `docs/licence/`;
  - a plain ASCII changes file: `docs/licence/CHANGES.txt`. It is ASCII, and its quotation of the guide is word for word. Its date is the placeholder `DATE-OF-FIRST-PUBLICATION`, for the lead to fill.
  - The guide's advice to pack everything in an archive is not addressed.
- **What the guide asks to be stated:**
  - a copyright notice: NOTICE:5;
  - the licence notice with the link: NOTICE:9-12, link written correctly;
  - the disclaimer: NOTICE:12-14;
  - the source location: NOTICE:16 (the repository does not exist yet);
  - the optional notice that the source location stay visible on a product: absent;
  - a notice on a visible part of a product: no product source exists yet, so it does not apply.
- **NOTICE facts checked:**
  - File counts 3, 9 and 6 are right.
  - URLs are right. Ring-osc commit is right; the measurements commit is wrong (finding 5).
  - The MIT lines and the Apache placeholder at line 189 are right. The CC BY line and its attribution are right (README lines 3-5 and 71).
  - The kits, from one read-only run in the image (`kits.out`): no licence file at any kit's root; the COMMIT and SOURCES values, the copyright and Apache lines, sky130's SPDX line (840 files), the Edwards and Efabless lines and the counts without such lines (9/103, 171/1532, 7/66) all match.
  - 8b/10b, the paper's citation and the specification revisions match the files they name, apart from finding 9.

**4. A10**
- Of the 5 quotation lines, 1 differs (finding 4).
- The decisions are given as the lead's, and nothing is attributed to the owner beyond his words.
- The sentence about `LICENSE` is false (finding 3); the other public/not-public sentences hold.
- The plan's test: 7 OK. On copies inside the container:
  - renumbering A10 to A11 was **seen** (check 5: four pointers to A10);
  - adding `` `LICENSE` `` in backticks was **seen** (check 6);
  - changing an owner quotation ("Leave as is" to "Scrub them") was **not seen**;
  - changing "v2", not "v2 or later" to "v2 or later" was **not seen**.
- The test holds nothing of A10's quotations.

**5. The README**
- "The one command" is identical to `before\` (63 lines, by script).
- `gates/run --no-tests` in the image prints `python 3.12.3`, the 7 named `ok` checks, the quoted `note  gate M not run…` line exactly, and a last line starting `part run (the tests were not run): no pass given (5 notes)`, then `EXIT 3`. This matches the README.
- The citations to the plan (sections 1, 5, 6, 8, 11) check out.
- The Licence section matches NOTICE except finding 10.
- Findings 6, 7 and 8 are about the README.

**6. Gates**
- `--hash` gives M d584157d…, A 96d60a57…, X f6466500…, D b6f7c843…, their pass-line hashes, and third_party c20015a2…. All equal `gates/parcels.json` and the report.
- `budget.py --check` gives "spec/targets.json matches spec/budget.py".

**7. The report's claims**
- **False of this tree:** A's licence hash (finding 3), D's script check (finding 4), the measurements commit "from MANIFEST" (finding 5), and "found none" on user paths (finding 2). The brief's C.5 is not mentioned (finding 7).
- **True:** the gate hashes, the kit counts, the citation line numbers, the six lead's notes, and the misfits it lists (O1 is in section 5; `TOP_FILES` in `gates/run:58`).

**8. Other**
- `third_party/…/full_spice_sim.cir` holds another person's home path; it is kept byte for byte from their public repository.
- I found no text in any file addressed to an agent.

## Not checked, and what my searches could not see
- I did not run the whole of `tests/` or `--controls`.
- I could not find where `LICENSE` changed, and I did not compare the specifications' text (no copy).
- I did not compare the owner's words with the session transcript.
- The searches read the PDF's text streams but not its fonts or images, and they cannot see a name or path that is encoded.
- The search for people's names was a heuristic.

## Ran and read
- **Ran on the desktop:** the one-second searches and scripts (grep, Python searches for the name, paths and quotations, `pdftotext`, `sha256sum`).
- **Ran on aibox:** one start through the gate (14:50:00 to 14:50:42), run on a copy inside the container: `gates/run --no-tests`, `--hash`, `budget.py --check`, the plan's test plus the four altered copies, and the kits' file headers. Booked as B1120 and released at 14:54:03.
- **Only read:** README, NOTICE, CHANGES.txt, LICENSE, A10 and the lead's notes, the FINDINGS head, MANIFEST.json, the stubs' first lines, and the authority files.
- **`tree\`:** a `grep.exe.stackdump` left by my crashed grep was removed. `tree\` now equals `work\a` apart from my probes and `build\`.
