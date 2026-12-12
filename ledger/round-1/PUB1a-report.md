Saved by the lead from PUB1a's message of 2026-12-10 (saved within minutes of its arrival, at the time the ledger's
entry for it is stamped), word for word, by a script from the session's transcript. PUB1a is one of the two
reviewers of the tree before it is made public: text, tables and figures in bulk that are someone else's. It read a
copy of seam-5 at cdfc616 in which the lead had planted four errors (key-PUB1.md), one of them in its scope.

# PUB1a report: someone else's text in the tree

The most serious finding is in `docs/interface.md`, lines 13–22: a table that the file says is copied whole from PIPE 7.1. That is the only copied table I found in the form of the source document. Everything else is the project's own arrangement of others' figures, most of it with a citation. Some files hold enough figures from one document that the lead should decide on each. I found no quotation over 60 words. `date` read 12:50 at the start and 12:54 at the end, so this report is in before 14:30.

## 1. Tables taken from a document

**1a. PIPE (most serious, high confidence)**
- **Where:** `docs/interface.md`, lines 13–22.
- **What:** 6 rows and 4 columns (Signal, Direction, Active, Description), introduced as "PIPE 7.1, Table 5-2, copied here whole so that the names cannot drift".
- **Form:** a copied table. The column heads are the specification's, and the Description cells are sentences in its voice, for example "Used to communicate completion of several PHY functions including stable PCLK…". About 120 words of description.
- **Conflicts:** it contradicts lines 3–4 of the same file ("copies no table from any standard (PLAN D3)"), PLAN D3 (line 221), and `spec/interface.json`, which lists no such table.
- **It may be a plant.** Whatever it is, PIPE's licence line ("for internal use only") is quoted in FINDINGS 11, S2 line 184 and T4 line 15.

**1b. PIPE elsewhere (high confidence): only the project's own arrangements.** I found no other table in PIPE's form.
- `research/survey-1/S2-protocol-requirements.md` lines 191–200: 8 rows and 2 columns, Function → PIPE signal names. The project's selection; no PIPE description text.
- S2 lines 58–69 and 116–125: PIPE rate values, section numbers and signal names inside the project's own protocol tables.
- `research/survey-2/T2-above-6g.md` lines 39–47 and 130–139, and `T3-gpu-phy-needs.md` lines 56 and 129: facts and signal names cited to PIPE tables and sections, in prose or the project's own tables.
- FINDINGS item 11 says tables from PIPE "are in these reports". Apart from 1a, I found PIPE-derived rows only in this own-arrangement form.

**1c. PCI Express Base 2.x, through vendor datasheets (medium confidence that these are figures in bulk)**
- **Where:** `research/survey-1/S7-protocol-cells.md` table A, lines 94–110.
- **What:** 15 rows and 6 columns: transmit/receive limits at 2.5 and 5 GT/s (swing, de-emphasis, rise time, jitter, return loss, PLL bandwidth, beacon, skew).
- **Source named:** the Tsi721 datasheet, which says its tables are "duplicated from PCI Express Base Specification Rev 2.1" Tables 4-9 and 4-12 (line 89), plus an IDT datasheet.
- **Form:** the project's own (its own heads, cells cite letters). In substance it is most of the cells of two specification tables, retyped.

**1d. SATA (medium confidence)**
- **Where:** S7 table B, lines 122–131.
- **What:** 8 rows by generation, from the SATA-IO Unified Test Document 1.6, the Keysight MOI and ECN039. Row 22 holds a return-loss mask of about 11 frequency bands.
- **Form:** the project's own; figures in bulk.

**1e. USB (medium confidence)**
- **Where:** S7 table C, lines 142–150.
- **What:** limits from USB-IF white paper Tables 3 and 6, which quote USB 3.0 specification Tables 6-10 and 6-12.
- **Form:** the project's own; a moderate amount.

**1f. SFF-8418, SFP+ (medium confidence)**
- **Where:** `research/survey-2/T2-above-6g.md` line 75 (the B3 section near line 80 names the same mask values).
- **What:** Table 6 jitter figures plus eye-mask X1, X2, Y1, Y2 — 8 figures from one table, in prose.

**1g. 8b/10b code table (high confidence on what it is)**
This is the standard's code table, or its sub-tables, written out whole in several places:
- `third_party/8b10b/8b10b_a.mem`: 268 rows. MIT licence; its README says "raw 1's and 0's taken from a standard".
- `rtl/gate/authority.json` lines 47 onward ("sub_blocks"): the 5b/6b and 3b/4b tables, "written from memory of the standard" (line 50). No document is named.
- `rtl/gate/stubs/report_concat_copy/enc8b10b.v`: all 536 pairs, said to be "the table copied into the encoder".
- `rtl/gate/stubs/report_rows_without_flag/enc8b10b.v`: 268 rows.
- `rtl/gate/stubs/report_packed_copy/` and the `pass_subblock_*` stubs.

The code is functional data, but it is a whole standard table, and only the third_party copy carries a licence.

**1h. Other standards**
- **IEEE 802.3, JEDEC, DisplayPort:** I found no copied tables. The DisplayPort figures in T3 (lines 62–89 and 114–132) are sourced rows in the project's arrangement.
- **CERN-OHL:** `research/survey-2/T4-licences.md` lines 37–57 is a 19-row comparison of CERN-OHL S/W/P built from many short quoted clauses (each under 25 words, roughly 250 quoted words in all). It is licence text, quoted to show what it says.

## 2. Long quotations

**Counts** of quoted spans of 4 or more words, by a script. The counts are approximate (limit 12).
- FINDINGS 16 (longest 10)
- S1 28, S2 18–21 (longest about 38, but mispaired)
- S7 18 (longest 14)
- S9 105–123
- T4 122–147
- PV1-citations 196–207
- PV4-diff-check 141–156

**Over 60 words:** none of another's words. Every span the script put over 60 (S9 line 101, V2 line 25, V3 line 15, V4 line 11, T4 line 146, V5 lines 24 and 30, PV5 line 9) turned out, read by hand, to be a mispaired quote mark around the surveyor's own text.

**Over about 25 words, genuine:**
- `research/survey-2/V6-verification.md` line 32: about 28 words from Yang's 1998 Stanford thesis (CSL-TR-98-775), technical content. This is also the longest genuine quotation in `research/`.
- `PLAN.md` lines 52–88: the owner's own messages (not a third party's; the other reviewer's area).
- `PLAN.md` line 591, FINDINGS 77, S2 lines 35 and 184, V2 line 17, PV1-citations line 75: the PIPE licence line, quoted short to show what it says.
- `research/plan-review/PV3-recheck.md` line 157: Benz's MIT notice (licence).

The verification files' "Verbatim" columns are held to 15 words or fewer by their own rule.

## 3. Figures in bulk (beyond a single figure with its unit and place)

- **PCIe Base Specification Revision 6.0 in `spec/targets.json` and `spec/budget.py`.** Each figure has its table and page: Table 8-6 (VTX-DIFF-PP, -PP-LOW, DE-RATIO, AC-CM-PP, LTX-SKEW, UI, PLL, TTX-UTJ/UDJDD/UPW-TJ/UPW-DJDD/RJ/UTJ-SRIS) plus Tables 8-7, 8-10, 8-11, 8-14, 8-15 and 8-19. That is roughly 40–50 values, about 14 parameter names from Table 8-6 at two rates; PLAN line 1020 says Table 8-6 has 62 cells at those rates. See targets.json lines 1137–1259, 2030–2136; budget.py lines 86, 179–182, 285–329, 949–952. A selection, not the whole table.
- **USB 3.2 Rev 1.1:** about 13 values from Tables 6-16, 6-18, 6-19 and 6-20 (targets.json lines 1262–1300).
- **The Sonntag and Stonick paper (JSSC 2006):**
  - Fig. 17 digitised: 35 points (3 curves) in each of `model/gate/fig17_lead.json` and `fig17_reader2.json`.
  - Table II's 8 parameters and Fig. 12's figures: `research/plan_numbers.py` lines 135–159 and `plan_numbers.txt` lines 87–99.
- **Open PDK files (Apache-2.0, not standards):**
  - `tools/profile/gate/authority.json`: 285 quoted Liberty lines, including whole timing-table rows.
  - `calib/gate/authority.json`: quoted lines from the Magic tech, ITF and LEF files.
- **Measurement data from another project:** `third_party/ttgf0p2-vgaringosc-measurements/*.csv`, CC BY 4.0, listed in `third_party/MANIFEST.json`.

## 4. Marking words

Every hit speaks about a source; none describes the text beside it.
- **"internal use only":** `PLAN.md` lines 139 and 591, FINDINGS 77, S2 lines 35 and 184, T4 line 15, V2 line 17, PV1-citations line 75, PV1-recheck lines 64 and 178.
- **"internal working document" (SATA ECN039, whose notice is said to mention NDAs):** S7 line 46 and FINDINGS 469. Four figures from it are in S7 row 18.
- **"NDA", "proprietary", "members only":** FINDINGS, T1, T3, T4, S1, PLAN line 496 — all describing access to others' things.
- **"Copyright":** only in `third_party` licence files, the manifest and quotes of them.
- **Not found anywhere:** "confidential", "do not distribute", "all rights reserved".

## 5. Copied prose or code without a source

- The Description column of `docs/interface.md` lines 17–22 is specification voice. The heading names its source (PIPE 7.1 Table 5-2), but the file's own opening (lines 3–4) says it copies no table.
- The 8b/10b sub-tables in `rtl/gate/authority.json` name no document ("the standard").
- A search for "shall" outside `research/` found no specification-voice prose anywhere else.

## `research/` as a whole

**Holds some of the kinds above:**
- S2 (PIPE-derived own tables; licence quote)
- S7 (tables 1c–1e; ECN039 marking)
- T2 (SFF-8418 mask; Tektronix-quoted USB figures)
- T3 (sourced DisplayPort figures, moderate)
- T4 (quoted licence clauses)
- V6 (the Yang quote)
- FINDINGS (marking words, short quotes)
- plan_numbers.py/.txt (paper Table II values)

**Hold nothing of these kinds beyond short cited quotes and figures:**
- S1, S3, S4, S5, S6, S8, S9
- T1, T5, T6
- V1–V5, V7
- all of `plan-review/`

## What I read

**Read whole:**
- `docs/interface.md`, `spec/interface.json`, `README.md`
- `research/FINDINGS.md`, S2, S7
- `research/plan_numbers.py`, `research/plan_numbers.txt`
- `third_party/MANIFEST.json`
- `PLAN.md` lines 40–89, 130–229, 580–609 and 920–1059, plus every line matching PIPE, copies, table, public or internal use
- `spec/targets.json` lines 1125–1324

**By pattern only:** every other file under `research/`, `spec/`, `docs/`, `model/`, `calib/`, `rtl/`, `tools/` and `tests/`, and the four gate README files. Patterns: Table, copied/verbatim/duplicated, marking words, spec names, "shall", quoted spans, and markdown tables of 8 or more rows, whose headers I read.

## Limits

| Limit | Ends |
|---|---|
| No source documents, so no word-for-word comparison | not covered: a limit of this review |
| Unsourced copies that don't read like a specification | covered in part (the "shall" search, the whole reads); otherwise not covered: a limit of this review |
| Close paraphrase | not covered: a limit of this review |
| Binary files | covered: none in the listing apart from the SPICE netlist under `third_party` |
| What the patterns don't name | covered in part (table headers listed, quotes counted); otherwise not covered: a limit of this review |
| Files read by pattern only | not covered: a limit of this review |
| Plants placed where patterns miss | not covered: a limit of this review |
| Whether bulk figures match their documents | covered by count and stated source; the match itself is not covered: a limit of this review |
| Code copied without a header | not covered: a limit of this review |
| Legal judgment | covered: none given |
| Time and shared desktop | covered: finished before 14:30 by `date` |
| Quote-counter mispairing | covered for every long candidate, checked by hand; the counts are approximate: a limit of this review |

## Not checked

- `tests/` and the gates' `controls/` outputs in detail (pattern sweeps only).
- `env/manifests`.
- The 4 MB SPICE netlist.
- Whether the numbers in `targets.json` or S7 match their documents.
- Any single-quoted or backticked quotation.

The limits list is at `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\PUB1\work\my-limits-a.md`; the quote counter is `...\work\a-quotes.py` and its output `...\work\a-quotes-research-25.txt`. None of this is legal advice.
