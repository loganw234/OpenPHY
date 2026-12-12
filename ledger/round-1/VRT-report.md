Saved by the lead from VRT's message of 2026-12-10 (received at about 05:03 by the machine's clock), word for word, by a
script from the session's transcript. VRT is the verifier (Sonnet) of RT's research report, on a copy with four
planted errors (key-VRT.md, hashed before the copy was made). It read the saved documents only.

# VRT report: the transmit-limit figures checked

[cut from the public copy: figures from a document marked confidential; 1 line]

"Measured" below means I read it in the document. I rendered only the Tektronix MOI (A) pages 10, 11, 13 and 15 and the ASMedia pages 14 and 15 as images. All other documents I read as text layers, from my own pdftotext run or the writer's HTML extract.

## Findings, most serious first

1. **Receiver eye height at 5.0 GT/s is wrong.**
   - Report (section 3): "at least 150 mV (common clock) or 100 mV (data clocked) at 5.0 GT/s", marked [V] from B and A.
   - Document, B (`tsi721_p31_33.html`, Table 18, p.31 and 32, VRX-DIFF-PP-CC and -DC): 5.0 Gb/s is 0.120 V (common clock) and 0.100 V (data clocked). 2.5 Gb/s is 0.175 V.
   - Document, A (`tek_PCIe_DPOJET_MOI_55W-30712.pdf`, Table 4, PDF p.13, rendered): ".120 V (min)" at 5.0 GT/s, ".175 V" at 2.5.
   - Consequence: the common-clock figure is 120 mV, not 150 mV. The [V] mark itself stands, because B and A agree, but not on the report's number.

2. **The 5.0 GT/s smallest pulse (TMIN-PULSE) is 0.9 UI, not 0.8 UI.**
   - Report (section 2): "at least 0.8 UI", [V] from "B (note 10), G, A".
   - Documents:
     - B Table 19, p.35: 0.9 UI.
     - G (`idt_89HPES16NT16G2.html`, Table 12): 0.9 UI.
     - A Table 2, PDF p.10 (rendered): "0.9UI (min)".
   - Consequence: the report contradicts itself, because its Disagreements section says A reads 0.9 UI. 0.9 UI is 180 ps.
   - Related: the report says A's "150 ps" beside 0.9 UI is extraction bleed. In the render it is printed in the same cell, in italics. It is A's own inconsistent figure, not an extraction error.
   - The note on how it is measured (B note 10, p.38): the de-emphasis timing jitter is removed with an extra high-pass filter. The pulse is nominally 1 UI wide and bordered on both sides by pulses of opposite polarity (Fig. 4-29). The report gives only the filter part.

[cut from the public copy: figures from a document marked confidential; 4 lines]

4. **A [V] that rests on one publisher: the 5.0 GT/s TTX-UTJ.**
   - Report (section 2, "uncorrelated total jitter"): "[V]", with the only source E.
   - Document: Table 35 on PDF p.182 of the Keysight MOI (`keysight_D9050PCIC_gen5_moi.pdf`) gives 50 ps pp at 1e-12. No other saved document has it.
   - The report's own "Looked for, not found" list admits there is no second publisher for the Base 5.0 UTJ/UDJDD/PWJ limits.
   - Correct standing: [1]. Its 0.25 UI equivalent is the report's own arithmetic, not a document's statement.

5. **Where the de-emphasis crossing shift sits (item 6 i): B partly answers it, and the report says "not stated".**
   - B's Table 19 cites note 10 on the TTX-EYE row ("See Notes 2, 3, 4 and 10"), on the TTX-HF-DJ-DD row ("Notes 2 and 10"), and on TMIN-PULSE.
   - Note 10 (B p.38) says that for 5.0 Gb/s the de-emphasis timing jitter must be removed, by an additional high-pass function (Base 2.1 Fig. 4-21).
   - So for the 0.75 UI eye and the 30 ps HF DJ at 5.0 GT/s, B's text says the de-emphasis timing jitter is taken out before the figure is computed. It is not a clean statement of "inside or outside" the eye, but it is more than the report credits. The report attaches note 10 only to the pulse-width row, and its section 4 says the eye question "is not stated".
   - For USB I found no statement either way. M (2011) says the amount of de-emphasis changes ISI and DDJ and so the eye opening. That supports, but is not, a statement that it counts inside the limits.

6. **The clock-recovery "disagreement" for the 5.0 GT/s eye is mis-framed (item 6 iii).**
   - A (Table 2, PDF p.10, rendered, and TTX-EYE procedure about PDF p.51) gives the tool setting for 5.0 GT/s: 2nd-order PLL, 0.707 damping, 1.0 MHz, plus a 3rd-order 1.5 MHz low-pass.
   - E's "Loop Bandwidth 5.0 MHz, first-order, or second-order with 0.707 damping with SSC" appears only in the Infiniium flows of the voltage tests (de-emphasis, Tables 49 to 54, PDF pp.203, 207, 211). E's jitter tests (Tables 35 to 39) use SigTest and state no filter.
   - So E gives no filter for the 150 ps eye, and the report's "A says 1.0 MHz and E says 5.0 MHz" is not a like-for-like conflict.
   - B note 4 says only "worst-case CDR tracking BW", with the function in Fig. 4-21 and no numbers. B notes 6 and 8 give the Tx PLL bandwidth, which is a different thing.
   - F's 16 MHz and 0.54 damping is a CEM report setting (verified).
   - No document names the filter in the specification's own words.

7. **Low-swing limit: A disagrees with B and the report does not say so.**
   - Report: "Low swing 0.4 to 1.2 V (no de-emphasis)", from B, A, C, E.
   - B Table 19 says 0.4 to 1.2 V at both rates.
   - A Table 2, PDF p.10 (rendered) says 0.4 V min and 0.7 V max at 5.0 GT/s, and Not Specified at 2.5.
   - C gives only 800 to 1200 mV for the normal swing, and E gives 0.8 to 1.2 V in Tables 51 and 52. Neither speaks for the low swing. The low-swing figure rests on B, with A in conflict.

8. **A misattributed quotation.** The report cites F for "5.0 GHz at -3.5 dB and 5.0 GHz at 6.0 dB". That sentence is in E only (the toggle-switch instructions in several chapters). F (`nxp_pcie2_test_report.pdf`) says nothing about de-emphasis dB. The two-level claim still stands on B, A and E.

9. **C does not give the de-emphasis tolerances.** The report's "[V] for 2.1; B, A, C" lists C for the tolerances. C (`ti_ds50pci402.pdf`, p.13) gives typical device values of 3.5 dB and 6 dB, and no min or max.
   - The tolerances, 3.0 to 4.0 dB and 5.5 to 6.5 dB, rest on B and A, which are still two publishers.
   - C's 50 ps minimum rise and fall time is a device spec, not the 0.15 UI.

10. **The USB mark standing "[V] (with FINDINGS)" is not supportable from the saved set.**
[cut from the public copy: figures from a document marked confidential; 1 line]
    - `ti_tusb1310.pdf` (p.30) lists a 0.8 to 1.2 V swing, which would give two publishers for the 0.8 to 1.2 V part. The report does not cite it.
[cut from the public copy: figures from a document marked confidential; 1 line]

11. **I is mostly one report.**
    - `ti_usb32_tx_compliance.pdf` (2024-04-12) is a run with only 5G LFPS tests and 10G jitter. It has no 5 Gb/s TJ, DJ, RJ or eye-height limits.
    - Everything the report takes from Keysight at 5 Gb/s (132 ps, 86 ps, the 14.069 formula, 100 mV to 1.2 V, "Information Only") is from `ti_3m_pre_compliance.pdf` (2026-07-30). All of it checks.

12. **K supports the "68 ps is derived" reading.** In `usbif_td1p3_hub_ufp_fail_ti.pdf` (p.6, 8), the reported minimum eye width is exactly 200 ps minus the total jitter at 1e-12. The long channel gives 109.648 against 90.352, and the short channel 127.932 against 72.068. H's Width@BER is 200 minus 51.264, which is 148.736. So the 68 ps (= 200 minus 132) is a derived limit.

[cut from the public copy: figures from a document marked confidential; 1 line]

14. **Hard-to-explain extra in L.** L's pages carry a diagonal "ASMEDIA CONFIDENTIAL" watermark, and the copyright is 2008. The report does not mention it, and it bears on how far a datasheet that quotes Rev 1.0 can be trusted.

## Figure table (items 1 to 4)

Standing: M means Measured, B means Believed (not fully readable by me).

| Figure | Report | Document | Same? | Standing |
|---|---|---|---|---|
| PCIe 5.0 eye width TTX-EYE | ≥0.75 UI (150 ps) | B Tbl 19 p.35: 0.75 UI. A Tbl 2 PDF p.10: .75 UI and 150 ps | Same | [V], M |
| What the eye includes and leaves out | includes Rj at 1e-12; not SSC or refclk | B Tbl 19 p.35 (and D, 2.5 GT/s) | Same | M. Pin and load notes: B notes 2, 3; Keysight (E) PDF p.178 Fig. 54 |
| Where measured | compliance load, ≥12.5 GHz scope, deconvolve to Tx pins | B notes 2 and 3 p.37 | Same | [V] with E, M |
| HF DJ >1.5 MHz | ≤0.15 UI (30 ps) | B, G, C: 0.15 UI. A: 0.15 UI / 30 ps | Same | [V], M |
| Low-frequency RMS jitter | ≤3.0 ps RMS, 10 kHz to 1.5 MHz | B: 3.0 ps, 10 kHz to 1.5 MHz. A and C: 3.0 ps | Same | [V], M |
| Smallest pulse | ≥0.8 UI | 0.9 UI in B, G, A | **No** | Wrong; correct is 0.9 UI, [V], M |
| Rise and fall | ≥0.15 UI; mismatch ≤0.1 UI | B and A | Same | [V], M |
| Swing | 0.8 to 1.2 V | B, E Tbl 51/52 | Same | [V], M |
| Low swing | 0.4 to 1.2 V | B yes; A says 0.4 to 0.7 V | Partly | B-only, conflicts with A (finding 7) |
| De-emphasis levels | -3.5 and -6 dB, both allowed | B, A, E (not F) | Same | [V], M. "Required" not stated (item 6) |
| De-emphasis tolerances, Base 2.1 | 3.0 to 4.0; 5.5 to 6.5 dB | B, A | Same | [V], M |
| Same, Base 5.0 | -4.5 to -2.5; -7.5 to -4.5 dB | E Tbl 49 and 50, PDF p.202 | Same | [1], M (also E PDF p.297: Table 8-1 tolerances apply) |
| Base 5.0 TTX-UTJ | 50 ps pp at 1e-12, [V] | E Tbl 35 only | Value yes, mark no | [1] |
| Base 5.0 UDJDD | 30 ps pp | E Tbl 36 | Same | [1] for the Base 5.0 term |
| Base 5.0 pulse-width jitter | UPW-TJ 40 ps pp at 1e-12; UPW-DJDD 40 ps pp | E Tbl 37 and 38 | Same | [1], M |
| Base 5.0 RJ range | 1.4 to 3.6 ps RMS | E Tbl 39, informative | Same | [1], M |
| PCIe 2.5 GT/s eye width | ≥0.75 UI (300 ps) | B, D, A | Same | [V], M |
| 2.5 median-to-max | ≤0.125 UI; not at 5.0 | B, D, A | Same | [V], M |
| USB TJ | ≤132 ps (0.66 UI) at 1e-12 | H, J, I (2026), K | Same | [V], M |
| USB DJ | ≤86 ps (0.43 UI) | H, J, I, K | Same | [V], M |
| USB TJ formula | DJ(CP0) + 14.069 × RJrms(CP1) | I p.5; M-2011 14.069. K shows 14.068 | Same | [V] with M, M |
| USB RJ | 3.27 ps RMS; limit in Tek H, K; informative in J; Keysight "Information Only" | H and K high limit 3.27; J "Informative"; I "Information Only" | Same | 3.27 is Tek-based (K's publisher not established) |
| USB eye height | 100 mV to 1.2 V | H, I, J, K | Same | [V], M |
| USB test point, equaliser, filter | TP1 far end; CTLE; M's CDR | M, H, J (TP4), I | Same | [V] for TP1 and CTLE. Filter [1], M |
[cut from the public copy: figures from a document marked confidential; 1 line]
| PCIe Rx eye height | 150/100 mV; 175 mV at 2.5 | B and A: 120/100 mV; 175 mV | **No (150)** | Wrong |
| PCIe Rx jitter and pulse | TJ 0.40/0.34 UI; DJ-DD 0.30/0.24 UI; MIN-PULSE 0.6 UI | B p.32; A Tbl 4 (0.30 UI = 60 ps; 0.6 UI = 120 ps) | Same | [V] for 0.30 and 0.6; others [1], M |
| PCIe Rx eye time | N/A at 5.0; 0.40 UI at 2.5 | B, A | Same | [V], M |
| USB stressed eye | 180 mV, 3.00 dB, RJ 2.42 ps (2.25 ps) | H p.1 | Same | [V] for 2.42 (H plus TI N), [1] for 180 mV, M |
[cut from the public copy: figures from a document marked confidential; 1 line]

## Items 5 to 8

**Item 5 ([V] marks).**
- A [V] rests on one publisher in the 5.0 GT/s UTJ (finding 4).
- The 3.27 ps RJ rests on Tektronix, plus K, whose publisher is unstated.
- The USB swing and "3.5 dB nominal" cannot be shown from the cited pair (finding 10).
- Several PCIe [V] marks use B and G, both IDT, but A (Tektronix) or C (TI) is the independent second publisher.
- A and B copy the same Base specification, so their independence is only of publication, not of source.
- The rest I confirmed as two publishers: TJ and DJ (Tektronix and Keysight), eye height, UI, the 5.0 GT/s eye width (IDT and Tektronix), the LF RMS term (IDT, TI, Tektronix), and the de-emphasis tolerances (IDT and Tektronix).

**Item 6 (not-found statements).**
- (i) B note 10 partly answers it (finding 5). For USB, nothing is stated.
- (ii) I looked in every saved document and found no statement of which 5.0 GT/s de-emphasis level is required or optional. What exists:
  - B Table 19 lists both levels at 5.0 Gb/s, with -6 dB as N/A at 2.5.
  - B note 11 says the root complex Tx is configured from the upstream controller, and a downstream Tx by a command issued at 2.5 Gb/s.
  - E offers three compliance modes (2.5 GHz at -3.5 dB, 5.0 GHz at -3.5 dB, 5.0 GHz at 6.0 dB).
  - `tek_PCIExpress_MOI_DPOJET.pdf` (§5.6) says the CEM Gen2 eye must be met for both 3.5 and 6 dB.
- (iii) A gives the tool filter. E gives none for the jitter tests (finding 6).

**Item 7 (the report against itself).**
- Smallest pulse: 0.8 UI in the table against "0.9 UI" in Disagreements.
- UTJ marked [V] against "no second publisher" in the not-found list.
- The report says A's "150 ps" with 0.9 UI is extraction bleed, but it is printed in the PDF.
- The report says Base 2.1 stress is "Tables 4-11 and 4-12", while B note 1 names Tables 4-10 and 4-11, and 4-12 is the receiver table itself.
- 14.069 and 14.068 both appear, quoted faithfully from I and M against K.

**Item 8 (document identity).** Each is what the report says, by its own first pages:
- A: Tektronix DPOJET PCE/PCE3 MOI v4.2, 8/2014.
- B and G: IDT datasheets, 4 Apr 2016 and 17 Dec 2013, hosted on an omo-ic.com distributor mirror.
- C: TI DS50PCI402, SNLS320H, March 2013.
- D: TI XIO2001, JAJSQ97J, January 2021, Japanese-language.
- E: Keysight D9050PCIC MOI, v5.8.0.0, Twenty Third Edition, June 2026. It also covers Gen6 and Gen7 chapters. The report used only the PCI-E 5.0 chapters, and I checked only those.
- F: Keysight Infiniium report, 2015-01-28 (the NXP hosting is not shown in the file).
- H: Tektronix BERTScope and TekExpress reports inside TI's TIDA-00882, December 2015.
- I: two Keysight D9020USBC reports (finding 11).
- J: Tektronix TekExpress, 2026-07-22.
- K: attributed to USB-IF by file name only.
- L: ASMedia ASM1074 datasheet, 2008.
- M: Tektronix authors, 1 Jan 2009 and 23 Feb 2011.
- N: TUSB1310 SLLSE16E and TUSB1310A SLLSE32G.

I met no text addressed to an agent.

## What I could not check

- G's Rx eye "0.4 0.4" column assignment (Gen1 or Gen2). The HTML text layer cannot settle it, and I did not render it.
- The NXP hosting of F, and K's publisher.
- B, G, C, D, E, F, H, I, J, K, M and N I read as text layers only. Their table columns are mostly clear, but I did not view them as images.
- E's Gen6 and Gen7 chapters.
- Items outside the brief's list: return loss, the full Tx PLL table, and the unit-interval and SSC rows. Those I only spot-checked, and the SSC figures match E Tables 45 to 48.
- The USB and PCI Express specifications themselves were not available.

Work files are in `C:\Users\logan\AppData\Local\Temp\claude\s\454168899592\scratchpad\verify\VRT\work\`: the page-finder and page-print scripts (`pgfind.py`, `pg.py`), the pdftotext outputs in `t\`, and the page renders in `img\`.
