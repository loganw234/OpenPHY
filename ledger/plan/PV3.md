
## 2026-12-09 18:07:38 -0700 | PV3 started

Started. Read plan README, survey-1 README, urgent/ (empty), the draft, FINDINGS.md, ParcelRound METHOD/checklists/verifier (origin/main) and HonestFramework METHOD/FAILURE-MODES. Starting Job B web checks now.

Measured: the above files.
Believed: nothing yet.
For: lead.

## 2026-12-09 18:19:11 -0700 | PV3 finished

Finished. Report: research/plan-review/PV3-method-and-feasibility.md. Counts: Job A checklist about 60 lines judged (NOT MET 14, MET 7, N/A 2, rest NOT YET); Job B facts FOUND about 40, NOT FOUND 9, DIFFERENT 9.
Five that matter most:
1. Parcel B cannot run as written: gf180mcu has no project simulated figure; IHP ring source is in an unreachable gitlab submodule and the repo LICENSE is GPL-3.0 (bars copying into calib/ under the plan's own rule); SG13G2 extraction was capacitance-only after a hand-split KLayout-PEX run, Magic gave caps about 100x too large; sky130 214 MHz has no testbench and the caravel netlist has no parasitics. B's second gate is a report, not an assertion.
2. Parcel C's gate would fail on D5's own table: SG13G2 5 Gb/s slow corner says N=2, the stated rule gives 4. The table comes from a lead script not in the tree. Section 2 item 2 swaps the 0.69 / 0.53 ratios.
3. The profile schema is prose, P0's example collides with A's profiles/*.json, no A-to-C seam test; D does not read the profile.
4. A's gate is undefined (FO4 cell, slew, which end of a range); its doubled-table control may be inert; container ships only .lib.gz; sky130 upstream Liberty is .lib.json.
5. Round 1 start needs O1 too; ledger is inside the future repo and not ignored; owner is not asked about effects (admin installs, 4 GB pull, 20 GB disk, three third-party downloads, repo visibility).
Scratch: all web text, extracted text and the METHOD copy deleted; the folder holds only this entry file.
Disclosure: my first command ran cat on PV1.md to /dev/null (wrong command, content never seen, nothing used).

Measured: files and pages read on their own text via curl and raw.githubusercontent.com; N table recomputed with a script.
Believed: Wikipedia licence (not read); Docker Hub tag state (not read).
For: lead.

## 2026-12-09 18:32:17 -0700 | PV3 re-check started

Re-check started: reading draft 2, PV1/PV2 reports, plan_numbers, corrected FINDINGS.

Measured: nothing yet.
Believed: nothing.
For: lead.

## 2026-12-09 18:41:54 -0700 | PV3 re-check of draft 2 done

Re-check of PLAN-draft-2 finished. Report: research/plan-review/PV3-recheck.md.
Job A: five top findings: 3 ANSWERED, 2 PARTLY (one restatement ANSWERED WRONGLY: section 2 item 8 says Apache-2.0 for the SG13G2 ring repo, GPL-3.0 is right). Checklist lines changed: 13 (3 MET or ANSWERED outright, 10 PARTLY or recommendation). NOT ANSWERED: sky130 .lib.json vs .lib.gz; CRLF and mount rule. DIFFERENT: O9 quote cut without a mark.
Five that matter: (1) item 8 licence wrong; (2) M's 972 ppm gate is circular, Table II reproduces Fig. 12 (peaking 1.08/1.97/3.56 dB vs 1.1/2/3.6); (3) F pass lines wait on M, F1 depends on A, X mark and gate paths unnamed; (4) X gate: IHP M2/M1 hand 37.8 vs Magic 67.2 and 73.9 aF/um2, controls do not bite, 0.240 ns is period per stage; (5) O9 truncated.
Job B: D: Benz table 268 lines (256+12), MIT repo plus Benz notice, Microchip AC135 agrees 256/256 and 12/12 on codes, one flip-column error (D24.6). IHP ITF, Magic tech, cornerMOSlv (no 1.08 V 125 C MOS corner), mismatch libs found. L: gdsfactory IHP Apache-2.0, no analog block shown. Not found: ngspice PSP run time, gf180 netlist run time, KLayout PEX deck for IHP.
Scratch: web text, PDF, images and scripts deleted; folder holds only entry.txt (deleted after this append).
Measured: tables read two ways for the PDF (layout, raw, rendered image); Table II model reproduced Fig. 12 within 0.1 dB and 0.1 MHz; Benz vs Microchip compared by script.
Believed: the Microchip D24.6 flip entry is the error, not Benz (disparity count of the code); X's 1.8x Magic/ITF gap is a fringe or definition effect, not checked.
For: lead (draft 3), coordinator.

## 2026-12-09 19:01:29 -0700 | PV3 pass 3 of draft 3 done

Pass 3 (draft 3) done. Report: research/plan-review/PV3-pass3.md.
Top five of re-check: 5 ANSWERED (one with a caveat on X check (c)). Open lines: ANSWERED 16, PARTLY 4, NOT ANSWERED 0.
Plate dispute settled for the lead: IHP sg13g2_for_EM.xs t_metal1 0.42 + t_via1 0.54 = imd1 0.96; gap 0.54; hand 67.2 vs Magic 67.225; line 264 under variants (), line 574 under variants (hrhc),(lrhc).
Wrong in what changed: item 10 "266 of 268" (I find 268/268 codes, one flip flag differs, Microchip wrong); item 8 slope 1520 vs 1250; P0 needs the image but Order says only O3; F1 loaded by F4, no load or stub; X (c) fallback has no coupling figure; O4 one repo vs two.
Scratch emptied (w3 deleted); folder holds only this entry's source, removed after append.
Measured: ran Benz vs Microchip comparison; read xsection script, LEF, Magic file sections; docker/wsl/df/which local checks.
Believed: Magic 67.225 derives from the same stack as the script, so check (a) tests the extractor, not the process.
For: lead, coordinator.
