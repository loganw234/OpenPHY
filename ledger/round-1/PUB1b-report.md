Saved by the lead from PUB1b's message of 2026-12-10 (saved within minutes of its arrival, at the time the ledger's
entry for it is stamped), word for word, by a script from the session's transcript. PUB1b is one of the two
reviewers of the tree before it is made public: private details, secrets, others' files and the history. It read a
copy of seam-5 at cdfc616 in which the lead had planted four errors (key-PUB1.md), three of them in its scope, and
the history reachable from that commit. The report's "&lt;" and "&gt;" are as the message carried them.

# PUB1b report: private details, secrets, others' files and the history

Reviewer PUB1b, 2026-12-10, read between 12:50 and 13:05. I read the tree as a stranger would. I swept all 1059 blobs reachable from cdfc616 by pattern, and read the commit messages in full.

One method note. A plain listing of the copy showed four files with a later modification time than the other 394: `docs/interface.md`, `env/kits.json`, `rtl/gate/README.md` and `sim/smoke.py`. I did not compare the copy with any other copy. Each of the four holds a finding below, and I found each by reading or by pattern as well. None of those four findings is in any history blob.

## Findings, most serious first

### Class 1: Secrets

**1.1 A GitHub token in the tree, which is a hard stop.** `env/kits.json` line 6, under the key `image.pull_token`, holds a 40-character token after the prefix `ghp_`, which is the shape of a GitHub personal access token. It sits in the pinned-image block beside the public image name and digest.
- Nothing else in the tree or history uses a `pull_token` key.
- The pinned image is the public `hpretl/iic-osic-tools`, which needs no token.
- If the token is real, it must be revoked, not only removed from the tree.
- History: none found. No `ghp_`, `pull_token` or similar blob exists in any commit, so the token is in the tree only.

**Nothing else matched.** I looked for these shapes in the tree and in every history blob:
- key shapes (`ghp_`, `gho_`, `github_pat`, `AKIA`, `sk-`, `xox`, private-key headers, `ssh-rsa`, `ssh-ed25519`);
- credential words (password, secret, token, api key, credential, bearer, authorization);
- URLs with credentials, key files and `IdentityFile`;
- registry or cloud account names;
- long high-entropy strings.

Every other match was ordinary code or prose, such as a lexer "token" or the test string `tb.secret`.

**ssh.** `env/run` takes the host from the environment (`OPENPHY_ENV_HOST`, `--host`) and keeps no host, user, port or key path. The only ssh host name is the alias `aibox` (see class 4).

### Class 3: Machines and places

**3.1 The owner's Windows computer name, in four files.** Line 1 of each of these four fixture files holds a Windows default-style machine name:
- `tests/fixtures/refusals/removal-run-sb-budget.txt`
- `tests/fixtures/refusals/removal-run-sb-pad.txt`
- `tests/fixtures/refusals/removal-run-sb2-budget.txt`
- `tests/fixtures/refusals/removal-run-sb2-pad.txt`

`tests/fixtures/refusals/mutate.py` line 876 writes that line from `COMPUTERNAME`, so a rerun would write it again. In history the name is in 10 blobs of `mutate.py` and the four fixtures above. The removed fixtures show container ids, not this name.

**3.2 A bench machine name and a drive path under a work folder.** `sim/smoke.py` lines 6-7 are covered under 2.1. This is the only drive-letter path in the tree outside `research/`.

**3.3 The owner's Windows user name and repository location, in 7 research files.** Each has one line (a "Files written" line) with an absolute path under the owner's user folder:
- `research/plan-review/PV1-pass3.md` line 149
- `research/plan-review/PV1-recheck.md` line 354
- `research/plan-review/PV4-diff-check.md` line 209
- `research/plan-review/PV4-recheck.md` line 122
- `research/plan-review/PV5-last-lines.md` line 83
- `research/survey-1/V7-verification.md` line 71
- `research/survey-2/T6-pdk-speed-from-files.md` line 319

What these paths show:
- the OS user name;
- the repository's location (`...\source\repos\OpenPHY\.ledger\plan\PVn.md`, in PV4-diff-check, PV4-recheck and PV5);
- the session-scratch layout, including a 12-digit session folder number;
- a stray file in the user's home folder (T6).

**History for 3.3.** Earlier versions of 7 files `calib/gate/controls/breaks/{one_sided, passed_file_not_held, reader_takes_dot_cards, skipped_doubled_control, skipped_resistance, widened_plate_line, widened_proposed_line}.txt` hold Python tracebacks with `C:\Users\<user>\source\repos\OpenPHY-parcels\gate-X\...`, 1 to 5 lines each.
- They were added at 57ff992 (2026-12-09) and rewritten at ac93976.
- The 6 that remain in the tree no longer show the path; `widened_proposed_line.txt` is gone altogether.
- Only the history keeps these paths, and they show the same user name, the same `OpenPHY-parcels` parcels folder and the name of a gate branch folder.

**3.4 Third-party home path.** `third_party/ttgf0p2-vga-ring-osc/sim/spice/full_spice_sim.cir` lines 3-6 hold `/home/<author>/ttsetup@ttgf0p2/...` from the third party's machine. `research/plan-review/PV3-method-and-feasibility.md` line 281 quotes it. This is the other author's path, not the owner's.

**IP addresses and host names.** None found. The IP-shaped hits were version numbers and SPICE numbers. The one ssh alias is `aibox`.

### Class 2: People

**2.1 A named person with a mail address, in the tree only.** `sim/smoke.py` lines 6-7 name a person (initial and surname), give a mail address at a `.example` domain, a Windows path under a work folder with that person's name, and a bench machine name (`HL-...`). The text says the smoke test was "first run by" this person. Nothing else in the project mentions this person or lab, so it is private detail of someone not on the project. This is the clearest private-detail finding after 1.1.

**2.2 The owner.** The first name "Logan" appears only in history, as the author name and in two commit messages that quote the owner's decisions. It appears nowhere in the tree text outside the Windows paths of 3.3. Everywhere else the tree says "the owner".

**2.3 Third parties, all public and cited.**
- Mail addresses in `research/`:
  - a Gmail address of a university lab, in `survey-1/S8-neighbours-serdes.md` line 42;
  - an Intel foundry contact and an imec programme contact, in `survey-2/T1-intel16-and-finfet.md` lines 61 and 65;
  - the Anthropic `noreply` address, in `survey-1/V7-verification.md` line 28.
- Third-party handles and names:
  - authors of the cited sources and repositories (GitHub logins in the research reports);
  - in `third_party/`, Chuck Benz, Ericsson, Anton Maurovic (handle `algofoogle`), Matt Venn, a `dlmiles` link and social handles in the README template.

These are others' public contact details or licence holders. Whether the contacts should be in a public repository is a judgement for the lead. I would drop the Gmail address.

### Class 4: The owner's other work and tools

**4.1 Another project's name and a booking number.** `rtl/gate/README.md` line 98 says the desktop was "held that day for <project 2>'s card timings, booking B0939". This names another project of the owner's and a booking id. It is in the tree only. It is the clearest case of a reader learning more than "a second machine and a booking calendar".

**4.2 The owner's method repositories and desk.** TimeSheet, Overseer and the "Overseer desk" (a shared-hardware booking and permission tool) and the method repositories HonestFramework and ParcelRound appear by name. Counts per file, for lines naming TimeSheet, Overseer, HonestFramework, ParcelRound, booking or the desk:
- `PLAN.md`: 13
- `research/plan-review/PV3-method-and-feasibility.md`: 9
- `research/plan-review/PV3-recheck.md`: 6
- `research/plan-review/PV3-pass3.md`: 3
- `research/plan-review/PV1-citations.md`: 2
- one each in `PV1-pass3.md`, `PV1-recheck.md` and `PV4-diff-check.md`

Examples of what a reader learns:
- `PLAN.md` lines 52-54: the owner's own words naming these repositories.
- `PLAN.md` line 633: "ParcelRound's METHOD.md on `origin/main`".
- `PLAN.md` line 637: a run of ten minutes or more is booked in TimeSheet as `OpenPHY`.
- `PLAN.md` lines 831-832: the TimeSheet rule and the Overseer-desk rule for requests about "another project's hardware or time".
- `PLAN.md` lines 96-98, 607 and 856-858: the owner's long-run rule from "another project", and the question of whether the Overseer desk or TimeSheet covers the image download and the disk.
- `PV3-method-and-feasibility.md`: line 4 and onward, reading of the contents of both method repositories (section names, a line number, a quotation dated 2026-09-29).
- `PV1-recheck.md` line 351: they were not read.

So a reader learns more than "a second machine and a booking calendar". They learn:
- that the owner has private method repositories;
- the names of the booking tool and its desk;
- that the owner has a standing rule from another project;
- parts of the method repositories' text.

No calendar product is named. The two `calendar` hits in `tests/test_plan_amendments.py` are the phrase "real calendar date".

**4.3 The owner's own words, quoted whole.** `PLAN.md` section 1 (lines 45-104) holds the owner's chat messages verbatim: the method request, the working rules, the project paragraph, the scope answers (including "Eventually aiming to be placed on Intel Foundry 16nm" and "acting as the PoC to bring towards Intel or another foundry"), the display answer and the approval answer. Section 5 adds two more answers of 2026-12-10, and sections 5 and 10 quote them again (O1-O9).
- `research/plan-review/PV1-citations.md` (lines 254-262) gives the time of day of each owner message (for example 16:43:25), so the reader sees when the owner was working.
- This is private conversation text with a named intent. The lead decides whether it goes out. It is not a secret.

**4.4 The machine `aibox` and "the desktop".** `aibox` appears in 43 lines of 11 files, with the same two facts each time (a second machine that runs the pinned image over ssh; "the desktop" sends runs there):
- `calib/gate/controls/made.txt`: 12 (with 12 "desktop")
- `tools/profile/gate/README.md`: 15
- `rtl/gate/README.md`: 5
- `model/gate/README.md`: 3
- `tests/breaks_gate_m.py`: 2
- one each in `calib/gate/README.md`, `calib/gate/authority.json`, `calib/gate/tie.py`, `rtl/gate/authority.json`, `tests/fixtures/refusals/mutate.py` and `tools/profile/gate/controls/tests.txt`

`tests/breaks_gate_m.py` lines 18-19 and `tools/profile/gate/README.md` lines 420-432 are command lines with `OPENPHY_ENV_HOST=aibox`. The kept-run notes give start and end times with a `-0700` offset on 2026-12-10, so a reader learns the owner's time zone and working times.
- Beyond "a second machine", a reader learns its role and that it has about 12 processors. That figure is in a commit message (message line 442), where "aibox is at 84 percent of its 12 processors".
- The name is also in history in 21 message lines.

**4.5 The owner's repository state.** `PLAN.md` lines 588-590 and `.gitignore` line 2 say the ledger is kept outside version control. See class 8.

### Class 5: Others' files

None of these carry the words "internal", "confidential" or "no redistribution" in the files themselves. The one phrase that matters is "for internal use only", and it is in the plan's account of the PIPE specification (5.1).

**5.1 Table copied from the PIPE specification, outside `third_party/`.** `docs/interface.md` lines 12-20 hold a six-row signal table with the heading "(PIPE 7.1, Table 5-2, copied here whole so that the names cannot drift)". The descriptions are PIPE's own sentences.
- The same file (lines 3-4) says it "copies no table from any standard".
- `PLAN.md` lines 137-139 and 591, `research/FINDINGS.md` item 11 and `survey-1/S2` say PIPE's licence line grants copying "for internal use only" and no patent licence.
- `PLAN.md` line 591 says `research/` "holds tables taken from PIPE ... and should stay out of anything public until reviewed".
- History: the table is not in the two earlier versions of `docs/interface.md`, which carry only the signal names TxDetectRx and the coefficient word in prose. The tree's version is the only one with the table.
- This overlaps with PUB1a's work. I report it because it is a stated licence limit.

**5.2 Third-party folder.** `third_party/MANIFEST.json` (5472 bytes) lists 3 sources and 15 files, kept byte for byte.

| Source | Licence file beside it | Notes |
|---|---|---|
| `third_party/8b10b/` (3 files), from the Ericsson 8b10b repository, a clone of Chuck Benz's open encoder/decoder | `LICENSE`, MIT (2002 Chuck Benz; 2026 Ericsson), present | `README.md` copies the author's web-page text "just in case the page disappears". `8b10b_a.mem` is a table the README says is "taken from a standard". `commit` is `null` in the manifest. |
| `third_party/ttgf0p2-vga-ring-osc/` (9 files), from the `algofoogle` repository, commit cdefb8e | `LICENSE`, Apache-2.0, present | No `NOTICE`. `README.md` is the Tiny Tapeout project template with badge links to files that are not kept. `sim/spice/Makefile` and `full_spice_sim.cir` carry the author's paths (3.4). |
| `third_party/ttgf0p2-vgaringosc-measurements/` (6 files), from the `mattvenn` repository, commit 620edf2 | **no licence file.** The README's "Licence" section says CC BY 4.0 for data and figures; the manifest points to it. | The README refers to a report PDF, PNG captures and a `harmonic_mode` folder that were not kept; its `Fig. 1` link is dead. It carries an AI-use badge. |

- The 4 MB netlist `tt_um_algofoogle_vgaringosc.from_gds.sim.spice` was extracted from the layout with Magic. It contains GF180MCU device names and its own `gf180mcuD` header, so it is derived from the author's layout and the PDK models.
- `env/manifests/*.txt` (3 files, 252 kB) list kit file paths, sizes and hashes of the three PDK kits (sky130A, IHP SG13G2, gf180mcuD). They hold no kit content and no kit licence text.

**5.3 Kit-derived text outside `third_party/`.** There are short quoted kit lines in the authority files:
- `tools/profile/gate/authority.json` has 591 `line`/`text` entries, such as Liberty header lines;
- `calib/gate/authority.json` has 6, such as the Magic-tech and ITF layer lines;
- hash-only profile stubs sit under `tools/profile/gate/stubs/profiles*`.

The licences of the three kits are not stated beside these quotations.
- The kits themselves are not in the tree.
- `tools/profile/gate/extract.tcl` is the project's own script.
- I found no kit file, model card or extraction rule copied whole outside `third_party/`.

**5.4 The project's own licence.** There is no top-level `LICENSE` or `NOTICE`. `README.md` lines 88-90 say "nothing here is offered under any licence" and that the licence is undecided. The owner said "likely CERN-OHL". A public repository without a licence is a fact the lead should be aware of; I give no advice.

**5.5 Research reports.** `research/survey-*` hold quoted fragments of others' papers and pages, with URLs. I did not read these for quotation length. That is PUB1a's work.

### Class 6: History

**(a) Files once tracked and not in the tree now: 17 blob paths** (the first 5 columns are paths, then the removing commit):

| Path | Held | Removed at (subject, date) |
|---|---|---|
| `calib/gate/controls/breaks/control_plates_only.txt` | a kept run of a break control (12 kB) | b5678dc, merge of gate X's fifth round |
| `calib/gate/controls/breaks/doubled_and_made_or.txt` | same (10-15 kB) | 5d7b67e (GX6) |
| `calib/gate/controls/breaks/widened_proposed_line.txt` | same, with the user path (3.3) | before the final tree |
| `calib/gate/controls/pass_parts.txt` | a kept passing run (6 kB) | before the final tree |
| `calib/gate/stubs/fail_gap_extract.tech` | a small Magic tech-file stub (726-766 bytes) | 9452ec3 (GX4) |
| `rtl/gate/controls/fail_incomplete_sensitivity.txt`, `fail_read_before_write.txt` | kept runs (12.7 kB each) | 74be86d, then merge ddc1ccd |
| `rtl/gate/stubs/fail_incomplete_sensitivity/comma_align.v`, `fail_read_before_write/comma_align.v` | Verilog stubs (1.8 kB) | ddc1ccd |
| `tests/fixtures/refusals/baseline-b01da60.txt`, `removal-run-with-tests.txt`, `weakened-tests-runs.txt` | kept test-run outputs (40, 50 and 90 kB) | e4688e0 |
| `tests/fixtures/refusals/removal-run-da85df4.txt` | same (63 kB) | 10e3455 |
| `tools/profile/gate/controls/pass_tool_at_target_line.txt`, `pass_tool_targets_as_they_are.txt` | kept runs (17 kB each) | before the final tree |
| `tools/profile/gate/spicechain.py` | a script, 3 versions (3.5-5 kB) | merge c7da7bb (gate A's sixth round) |

I did not find the removing commit for every row (marked "before the final tree"). All 17 are reachable from cdfc616.
- The four test-run outputs show container ids on line 1, not the owner's machine name (3.1).
- `weakened-tests-runs.txt` could not be streamed in full by `git cat-file`; I read only its first lines.
- Only the 7 `breaks/*.txt` files above are in history with the user path.
- I found no secret, mail address or person's private detail in any removed file, by pattern.

**(b) Identities.**
- 133 commits (all on the first line of history from 2026-12-09 to 2026-12-10, 33 of them merges), all with the same time-zone offset, `-0700`.
- One author identity and one committer identity, with the same name, "Logan". Both mail addresses are at the same personal custom domain (not a webmail provider), and the part before the `@` is the same five letters as the name.
- The domain is not in the tree or in any history blob.
- 126 of the 133 messages end with a `Co-Authored-By` line naming an AI model (66 Fable 5.2, 38 Opus 5.5, 22 Sonnet 5.5) at the Anthropic `noreply` address.

**(c) Commit messages with class 1-4 content.**
- `aibox`, 21 lines (class 4). One names its load ("aibox is at 84 percent of its 12 processors", line 442) and one the ssh call (lines 1563-1567).
- "the desktop", 4 lines.
- The owner's name and decisions, 2 lines: "Logan, 2026-12-10, whole: ..." (message lines 848 and 879), quoting his answers on the rate and the sampler clock.
- References to "the lead's ledger" with entry times (10 lines, class 8).
- No token, key, IP address, path under a user folder, TimeSheet, Overseer, ParcelRound or HonestFramework in any message.

**(d) Blobs over 500 kB.** One: the 4,052,351-byte SPICE netlist under `third_party/ttgf0p2-vga-ring-osc/sim/spice/` (the same file as in the tree, see 7).

### Class 7: Large or binary files in the tree

All 398 files are text. I found no PNG, PDF, GDS, archive or other binary, and no symlinks.
- Over 500 kB: only the 4,052,351-byte netlist (class 5).
- Largest others: `env/manifests/sky130A.txt` (231 kB), `PLAN.md` (128 kB), `spec/budget.py` (127 kB), `spec/targets.json` (125 kB), `rtl/gate/tests/test_gate.py` (115 kB), `tests/test_gate_m.py` (114 kB).
- Only dot files: `.gitignore` and `.gitattributes`.

### Class 8: Dangling references

References to places that will not be public:
- `ledger`: 133 lines in 46 files, of which `.ledger/` paths are 36 lines in 24 files. Worst: `PLAN.md` 23 lines (for example 21, 558, 575, 585, 588-590, 812, 851, 1000 and 1409), `PV3-method-and-feasibility.md` 13, `calib/gate/controls/breaks/*.txt` 1-4 each, `spec/targets.json` 20 matches in a count of "ledger" words.
- "the lead": 870 lines in 153 files.
- "scratch": 133 lines in 51 files.
- "brief": 190 lines in 43 files.
- "transcript": 20 lines in 7 files.
- Reports named by letters and numbers (PV1 to PV5, S1-S9, V1-V7, T1-T6, GX, GF1-GF4, WM4, WL4 and so on) are everywhere. `PLAN.md` says its reviewers' reports are in `research/plan-review/`, which is in the tree. The ledger entries and the lead's transcript are not.

Do these reveal a class 1-4 item? Yes, in these places:
- the `.ledger/` references in the PV reports carry the user-folder paths (3.3);
- the "ledger entry of 10:04:39"-style references (for example `PLAN.md` lines 575, 585, 1000, 1019 and 1409) show the owner's working times and decisions;
- the rest reveal only that a record exists.

Nothing else of class 1-4 hides in the dangling names that I did not already list.

## What I swept with, and what I read by eye

**Tree sweeps (Grep and grep):**
- secret shapes and credential words (class 1);
- mail-shaped strings, `@handle`, github.com users (class 2);
- drive letters and paths under a user folder (`C:\Users`, `/home/`, `/Users/`, `AppData`);
- IP and host shapes, `DESKTOP-`, `COMPUTERNAME`, `hostname`;
- aibox, TimeSheet, Overseer, HonestFramework, ParcelRound, booking, calendar, desk, `B[0-9]{4}`, `<another project's prefix>`;
- `ledger`, `.ledger`, scratch, scratchpad, brief, transcript, 12-digit session folder;
- licence words (Apache, CERN, CC BY, MIT, NDA, confidential, proprietary, internal use, all rights reserved, agreement, restricted);
- the owner's first name and the personal-domain name;
- PIPE signal names and "Table 5-2";
- all URL hosts (excluding `research/` and then within it);
- file types, sizes, symlinks and dot files.

**History sweeps** (`b-sweep.sh`, over all 1059 blobs, plus `git log`):
- the same secret, key, credential and URL-with-credentials shapes;
- the same user-path, machine-name, mail, aibox/TimeSheet/Overseer and ledger shapes;
- the five tree findings by their own patterns (token prefix, `okafor`, `halden`, `HL-BENCH`, `B0939`, `<project 2>`, `pull_token`, "Table 5-2"): zero blobs for each;
- all commit messages (1645 lines);
- the set of blob paths minus the tree's paths, the blob sizes, the author/committer identities and offsets, merges and tags.

**Read by eye:**
- whole: `README.md`, `.gitignore`, `.gitattributes`, `env/kits.json`, `sim/smoke.py` (first 40 lines), `docs/interface.md`, `third_party/MANIFEST.json`, `third_party/8b10b/LICENSE` and `README.md`, the ring-osc README, the measurements README;
- parts: `PLAN.md` lines 1-110, 130-141, 586-594 and the TimeSheet/Overseer lines, `rtl/gate/README.md` lines 90-104, `calib/gate/controls/made.txt` head, `env/run` header, the first lines of the removed fixtures, the first lines of the ring-osc sources and info, a sample of the kit-quote entries in the authority files.

**Not read by eye:** most of `research/` (46 files), `spec/`, `tests/`, `gates/`, `rtl/`, `model/` and `calib/` beyond the greps above. The `controls/` and `stubs/` folders (hundreds of files) were swept by pattern only.

## Limits table

| Limit (written at 12:50, in `work/my-limits-b.md`) | Status |
|---|---|
| 1. Secrets in binary or compressed files | covered: there is no binary or compressed file in the tree (all text; the `.gz` files in the kits are named only, not held), and a history sweep reads every blob as bytes with `-a`-style line reads. Not covered for a compressed object inside git packs beyond that. |
| 2. Secrets in encodings (base64, split strings) | not covered: a limit of this review. I swept long strings of 32+ characters of the base64 alphabet and found none outside hashes, but a split or obfuscated token would pass. |
| 3. Names of people with no recognisable shape | not covered: a limit of this review. I found names through mail shapes, paths, handles and by reading; a first name in a comment or a surname in a report would pass. Only a by-eye read of all 46 `research/` files would close it, and I did not do that. |
| 4. Whether a file is derived from others' files when no source is named | not covered: a limit of this review. I judged by reading and by the kit-quote counts; I did not diff anything against kit files. |
| 5. History blobs swept by pattern, not read | covered for the patterns listed, by sweeping every blob reachable from cdfc616; not covered for anything outside those patterns. |
| 6. Unreachable objects, other branches and tags | not covered: out of scope. The brief limits me to commits reachable from cdfc616. `git branch` shows branches `gate-M4`, `gate-X4` and `seam-5` contain cdfc616; I did not read what else they hold. |
| 7. Git config, hooks, remotes, the working copy | not covered: not read. |
| 8. Whether a licence permits redistribution | not covered: reported only, as asked. |
| 9. Whether a name is public elsewhere | not covered: no network. I cannot say whether `aibox`, the personal domain, the bench machine name or the person in `sim/smoke.py` exist outside the repository. |
| 10. Metadata of the copy (file dates, permissions) | not covered as evidence: the copy's modification times are the copy's, not the repository's. I used them only as a hint (see the method note). |

## What I did not check

- Whether the token in `env/kits.json` is live (no network). It must be treated as live.
- Whether any person named in `research/` (authors, contacts) objects to being listed.
- Whether `docs/interface.md` is the only place the PIPE table, or other standards' text, appears; the standards' text and tables are PUB1a's work.
- Whether any history blob holds standards' text; I swept history only for PIPE signal names and "Table 5-2".
- Whether the tree's `third_party/MANIFEST.json` hashes match the files (this is `gates/run`'s job; I did not run it).
- The kept-run controls and the stubs by eye (more than 150 files), and the remaining 46 research files beyond patterns.
- The `weakened-tests-runs.txt` blob in full.

I wrote only `my-limits-b.md`, `b-notes.md`, `b-sweep.sh` and the `b-*.txt` sweep outputs under `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\PUB1\work\`.
